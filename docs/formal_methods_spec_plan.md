# Formal Methods Spec Plan — GPU-Accelerated Model Checking

**Date:** 2026-12-02
**Method:** TLA+ specs compiled via **warpspec** (GPU-accelerated TLC model checking)
**Target:** Lightweight design-phase formal reasoning — expose errors, contradictions, and ambiguities before implementation.

---

## 1. Method Overview

### 1.1 Why warpspec?

- Compiles TLA+ specs into bit-packed Rust state machines
- Runs on NVIDIA GPU (RTX 5090 class) with ~4,600x speedup over TLC CPU
- First compile ~6s, incremental ~1.5s — fine for design iteration
- Reports TLC-format counterexample traces — immediately actionable
- Safety properties only on GPU (liveness on CPU) — sufficient for our use case
- **Constraint:** State must have fixed shape (finite sets, enums, bounded integers)

### 1.2 Approach

1. Model each subsystem as a **transition system** (states + transitions)
2. Write **safety invariants** (things that must never be false)
3. Write **property tests** as TLA+ `Assert` / `[]` box operators
4. Run `warpspec` — if a property fails, the counterexample trace pinpoints the exact sequence
5. Fix the spec or the implementation, not both

### 1.3 Toolchain

```
TLA+ spec (.tla)
    ↓ warpspec compile
Rust state machine (GPU + CPU)
    ↓ warpspec run
Counterexample traces or "OK"
```

## 2. Target Priority Matrix

| Priority | Target | Why | TLA+ Approach |
|----------|--------|-----|---------------|
| **P0** | EscalationEngine | Rule engine with priority ordering, depth guards, condition evaluation, stop_on_match | Full model check: state graph, invariants, counterexamples |
| **P1** | dnd_data.py | 5 stubs for race/subrace/fitting style cross-references — graph invariant problems | Graph invariant checking (finite set coverage) |
| **P1** | CampaignState | Party state + faction standings — state machine consistency | FSM invariant checking |
| **P2** | ContextBuilder | Information flow gate — invariant on context integrity | Information flow invariant |
| **P2** | Dungeon pipeline | Phase ordering contracts — sequential correctness | Phase ordering invariant |
| **P3** | NarrativeEngine | Story arc FSM — already has FSM, needs invariant spec | FSM property checking |

---

## 3. P0: EscalationEngine — Full TLA+ Spec

### 3.1 State Model

```tla
---- MODULE EscalationEngine ----
EXTENDS Integers, Sequences, FiniteSets

(* --- Finite domains (must be bounded for model checking) --- *)
CONSTANT Rules, Actions, EventTypes
ASSUME RulesFin == FiniteSet(Rules)
ASSUME ActionsFin == FiniteSet(Actions)
ASSUME EventTypesFin == FiniteSet(EventTypes)

(* --- State variables --- *)
(* rules: mapping Rule -> {event_pattern, priority, stop, condition, action} *)
(* active: sequence of triggered action records *)
(* depth: current escalation depth *)
(* processed: set of event-types already handled in this cascade *)

Vars == <<rules, active, depth, processed>>

### 3.2 Transition System

The engine processes events through a cascade:

```
Init:
  rules = {}  (loaded from YAML at startup)
  active = <<>>
  depth = 0
  processed = {}

Next (on incoming event e):
  IF depth >= MAX_DEPTH(10) THEN skip (silently discard)
  ELSE
    sorted_rules := SortBy(rules, -priority)
    matched := FIRST rule in sorted_rules where fnmatch(rule.event_pattern, e.type)
               AND Evaluate(rule.condition, context)
    IF matched THEN
      Execute(matched.action, e.data)
      Add <<matched.name, matched.action, e.type>> to active
      processed := processed ∪ {e.type}
      depth := depth + 1
      IF matched.stop = TRUE THEN stop cascade
    ELSE
      depth := depth (unchanged, no action taken)
```

### 3.3 Safety Invariants

| # | Invariant | TLA+ Operator | Maps to Test |
|---|-----------|---------------|--------------|
| INV-1 | **Termination:** `depth <= MAX_DEPTH` always | `[] (depth \le 10)` | `test_depth_guard_discards_high_depth_events` |
| INV-2 | **Priority ordering:** higher priority rules always checked before lower | `[] (∀ r1, r2 ∈ rules : r1.priority > r2.priority => r1 checked before r2)` | `test_priority_ordering` |
| INV-3 | **Equal-priority stability:** same-priority rules fire in YAML definition order | `[] (stable sort on (priority, -yaml_index))` | `test_equal_priority_stability` |
| INV-4 | **Stop halts cascade:** no rules fire after `stop_on_match = TRUE` | `[] (∀ e ∈ active : e.stop => ¬∃ later e' with same event)` | `test_stop_on_match_halts` |
| INV-5 | **Condition guard:** bad conditions don't crash (return false) | `[] (∀ rule ∈ rules : ¬Evaluate(condition) => action not executed)` | `test_condition_evaluation_fails_safe` |
| INV-6 | **Unknown action logged, not crash:** action always in registry | `[] (∀ act ∈ active.act : act.action ∈ ActionRegistry)` | `test_unknown_action_logged` |
| INV-7 | **No double-fire:** same rule never fires twice for same event | `[] (Card(Filter(active, λa: a.event_type ∈ processed)) = 0)` | Implicit in single-pass cascade |
| INV-8 | **Depth increments per action:** depth equals count of executed actions | `[] (depth = Len(Filter(active, λa: a.executed = TRUE)))` | Structural |

### 3.4 TLA+ Spec Skeleton

```tla
==== MODULE EscalationEngine ====
EXTENDS Integers, Sequences, FiniteSets

CONSTANT Rules, Actions, EventTypes, MaxDepth
ASSUME RulesFin == FiniteSet(Rules)
ASSume ActionsFin == FiniteSet(Actions)
ASSUME EventTypesFin == FiniteSet(EventTypes)

TYPEOF rules == Rules -> [event_pattern: EventTypes, 
                          priority: 0..MaxDepth,
                          stop: BOOLEAN, 
                          condition: BOOLEAN,
                          action: Actions]

StateType == {rules: Dictionary, active: Seq(ActRec), 
              depth: 0..MaxDepth, processed: SUBSET EventTypes}
```

---

## 4. P1: dnd_data.py — Graph Invariant Spec

### 4.1 Problem

5 stubs for race/subrace/finding style cross-references. The data graph has:
- Races → Subraces (parent-child)
- Fighting styles → applicable contexts
- Cross-references between entities

### 4.2 Invariants

| # | Invariant | TLA+ Form |
|---|-----------|-----------|
| G-1 | Every subrace has exactly one parent race | `[] (∀ s ∈ Subraces: ∃! r ∈ Races : parent(s) = r)` |
| G-2 | No dangling references | `[] (∀ ref ∈ all_refs: ref.target ∈ known_entities)` |
| G-3 | Fighting style context is non-empty | `[] (∀ fs ∈ FightingStyles: fs.contexts # {})` |

---

## 5. P1: CampaignState — FSM Spec

### 5.1 State Model

```
CampaignState tracks:
  - Party HP/status per member
  - Faction standings (enum: Friendly, Neutral, Hostile)
  - Active quests (set of quest IDs with state)
  - World phase (enum: Exploration, Combat, Social, Rest)
```

### 5.2 Invariants

| # | Invariant | TLA+ Form |
|---|-----------|-----------|
| C-1 | HP never negative | `[] (∀ m ∈ Party: m.hp ≥ 0)` |
| C-2 | Faction is always one of {Friendly, Neutral, Hostile} | `[] (∀ f ∈ Factions: f.standing ∈ {Friendly, Neutral, Hostile})` |
| C-3 | Quest state is total on its ID | `[] (∀ q ∈ Quests: q.state ∈ {Active, Completed, Failed})` |
| C-4 | World phase is mutually exclusive | `[] (Card({Exploration, Combat, Social, Rest} ∩ current_phase) = 1)` |

---

## 6. P2: ContextBuilder — Information Flow Spec

### 6.1 Problem

ContextBuilder gates information flow between subsystems. Key concern: does any subsystem receive information it shouldn't?

### 6.2 Invariants

| # | Invariant | TLA+ Form |
|---|-----------|-----------|
| I-1 | Context is never None when accessed | `[] (ctx # {})` |
| I-2 | Sensitive data not leaked to low-trust callers | `[] (∀ c ∈ callers: c.trust_level < threshold ⇒ ¬ctx.contains(secret))` |
| I-3 | Context grows monotonically (no unexpected removals) | `[] (ctx ⊆ ctx')` |

---

## 7. P2: Dungeon Pipeline — Phase Ordering Spec

### 7.1 Problem

Dungeon pipeline has sequential phases: Input → Interpretation → Mutation → Consequence → View → Persistence. Order matters.

### 7.2 Invariants

| # | Invariant | TLA+ Form |
|---|-----------|-----------|
| D-1 | Phases execute in order | `[] (phase_index' = phase_index + 1)` |
| D-2 | No phase skips | `[] (∀ i: 1≤i<N ⇒ phase_i fires before phase_{i+1})` |
| D-3 | Persistence always follows View | `[] (View ⇒ ◇ Persistence)` |

---

## 8. P3: NarrativeEngine — Story Arc FSM Spec

### 8.1 State Model

```
StoryArc FSM states:
  - Setup → Development → Climax → Resolution → [Cleanup]
```

### 8.2 Invariants

| # | Invariant | TLA+ Form |
|---|-----------|-----------|
| N-1 | Arcs only advance forward (no back-jumps) | `[] (state' ∉ PrevStates(state))` |
| N-2 | Every arc reaches Resolution (liveness, CPU) | `[] ◇ (state = Resolution)` |
| N-3 | Resolution is terminal | `[] (state = Resolution ⇒ state' = Resolution)` |

---

## 9. Implementation Plan

### Phase 1: EscalationEngine TLA+ Spec (Week 1)
1. Write `EscalationEngine.tla` with state model, init, next, and INV-1..INV-8
2. Configure warpspec compile/run
3. Validate all 8 invariants — fix spec if any fail
4. Cross-reference counterexamples against `test_escalation_properties.py`

### Phase 2: dnd_data.py Graph Invariants (Week 2)
1. Extract entity graph from `dnd_data.py`
2. Write graph invariant spec
3. Model check against actual data

### Phase 3: CampaignState + ContextBuilder + Dungeon Pipeline (Week 3)
1. Parallel spec writing for CampaignState, ContextBuilder, Dungeon pipeline
2. Model check each independently

### Phase 4: NarrativeEngine + Integration (Week 4)
1. Write FSM spec for NarrativeEngine
2. Integrate all specs into CI pipeline (pre-commit model check)
3. Document results

---

## 10. Validation Against Existing Tests

The EscalationEngine spec directly maps to these existing property tests:

| Test | Invariant |
|------|-----------|
| `test_priority_ordering` | INV-2 |
| `test_equal_priority_stability` | INV-3 |
| `test_stop_on_match_halts` | INV-4 |
| `test_condition_evaluation_fails_safe` | INV-5 |
| `test_depth_guard_discards_high_depth_events` | INV-1 |
| `test_unknown_action_logged` | INV-6 |
| (structural) | INV-7, INV-8 |

---

## 11. File Structure

```
tools/formal_checks/
├── EscalationEngine.tla       # P0: Full TLA+ spec
├── dnd_data_graph.tla         # P1: Graph invariants
├── CampaignState.tla          # P1: FSM invariants
├── ContextBuilder.tla         # P2: Information flow
├── DungeonPipeline.tla        # P2: Phase ordering
├── NarrativeEngine.tla        # P3: Arc FSM
└── warpspec_config.yaml       # Build configuration
```
