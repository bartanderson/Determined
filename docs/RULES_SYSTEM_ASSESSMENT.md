# Rules System Assessment

**Date:** 2026-12-12  
**Status:** Assessment Complete  
**Purpose:** Identify gaps in rules framework and plan implementation for story-rich, simple-to-adjudicate gameplay

## Executive Summary

The dj2 codebase has a **solid foundation** with the OG System rules framework already defined in JSON configuration files. However, there are **critical gaps** in implementation that prevent the rules from being usable in actual gameplay.

## Current State: What Exists

### ✅ Complete (Framework & Data)

**1. Core Rules Framework (OG System)**
- **Location:** `og_system/01_core.json`
- **Contents:**
  - Six-ability model (STR, DEX, CON, INT, WIS, CHA)
  - Ability generation methods (point buy, standard array, rolling)
  - Resolution mechanic: d20 + modifier vs target number
  - Target numbers: Easy (10), Medium (14), Hard (18), Very Hard (22), Legendary (26)
  - Critical success/failure rules
  - 17 skills with ability associations
  - Proficiency bonus progression
  - Combat rules (initiative, attack, defense, armor, health)
  - Saving throws
  - Healing rules
  - Conditions (blinded, deafened, frightened, grappled, prone, etc.)
  - Progression system (levels 1-20, XP awards)

**2. Monster Data**
- **Location:** `og_system/06_monsters.json`
- **Contents:**
  - Monster definitions with attributes (brawn, finesse, wits, will)
  - HP, defense, armor, damage dice
  - Special abilities
  - Challenge ratings (CR)
  - Tags for encounter generation

**3. Encounter System**
- **Location:** `og_system/07_encounter.json`
- **Contents:**
  - Encounter balance formula (CR = party_level + difficulty_mod)
  - Difficulty modifiers (easy, medium, hard, deadly)
  - Multipliers for group sizes
  - AI protocol with escalation ladder
  - Scene structure (Setup → Choice → Roll → Consequence → Twist)
  - Generation rules (monster scaling, loot, narrative tags)

**4. Character System**
- **Location:** `world/character.py`
- **Status:** Implemented
- **Features:**
  - Six-ability character model
  - HP, SP (spell points), defense calculations
  - Initiative calculation
  - Inventory and equipment
  - Conditions tracking
  - Save proficiencies

**5. Authority System**
- **Location:** `world/authority_system.py`
- **Status:** Implemented
- **Features:**
  - Action validation
  - Roll specification and execution
  - Tool execution validation
  - Movement, combat, interaction validation

### ⚠️ Partial (Framework Exists, Implementation Missing)

**1. Combat Resolution**
- **Status:** FSM transitions exist but no combat loop
- **What's Missing:**
  - Turn-based combat loop
  - Initiative tracking and ordering
  - Attack resolution (d20 + modifier vs defense)
  - Damage calculation
  - HP tracking and death
  - Condition application and removal
  - Combat end detection

**2. Action Resolution**
- **Status:** Authority system validates but doesn't resolve
- **What's Missing:**
  - Skill check resolution (d20 + ability + proficiency vs TN)
  - Saving throw resolution
  - Contested checks (opposed rolls)
  - Group checks
  - Advantage/disadvantage mechanics

**3. Event-Driven Rules**
- **Status:** Event system works but no rule enforcement
- **What's Missing:**
  - Escalation rules for consequences
  - Faction reputation tracking
  - Time progression effects
  - Resource tracking (rations, torches, ammunition)
  - Encounter generation triggers

### ❌ Missing (No Implementation)

**1. Story & Consequence System**
- **What's Missing:**
  - Character backstory tracking and revelations
  - Faction reputation and standing
  - Quest progression and completion
  - Consequence tracking (unpaid choices, story complications)
  - Time progression (days, seasons, events)
  - Monster faction behavior
  - Long-term consequences from decisions

**2. Simulation & Testing**
- **What's Missing:**
  - Character persona system for simulated playtesting
  - Automated playtesting harness
  - Balance testing tools
  - Encounter simulation
  - Faction behavior simulation
  - Random event generation

**3. Roll Oracles**
- **What's Missing:**
  - Random encounter tables
  - Random loot generation
  - Random event tables
  - Random NPC generation
  - Random complication tables
  - Oracle-driven scene generation

## Gap Analysis

### Critical Gaps (Must Fix First)

1. **Combat System Implementation**
   - Without this, encounters cannot be resolved
   - Blocks all combat-based gameplay
   - **Priority:** CRITICAL

2. **Action Resolution**
   - Without this, skills and abilities have no mechanical effect
   - Blocks all skill-based gameplay
   - **Priority:** CRITICAL

3. **Roll Oracles**
   - Without this, the world feels static and unresponsive
   - Blocks emergent storytelling
   - **Priority:** HIGH

### High-Priority Gaps (Next Phase)

4. **Story & Consequence System**
   - Without this, decisions have no lasting impact
   - Blocks rich storytelling
   - **Priority:** HIGH

5. **Simulation & Testing**
   - Without this, balance is guesswork
   - Blocks iterative design
   - **Priority:** MEDIUM

### Nice-to-Have Gaps (Later Phase)

6. **Advanced Rules**
   - Optional rules (death saves, variant encumbrance, etc.)
   - **Priority:** LOW

## Implementation Plan

### Phase 1: Core Mechanics (Critical)

**1.1 Combat System**
- Create `world/combat_system.py`
- Implement:
  - `CombatState` - Tracks initiative, turns, HP
  - `CombatEngine` - Runs combat rounds
  - `CombatResolver` - Handles attacks, damage, death
  - Event emission for combat updates
- Wire into FSM and AdjudicationEngine
- **Estimated Effort:** 2-3 sessions

**1.2 Action Resolution**
- Create `world/action_resolver.py`
- Implement:
  - `resolve_skill_check()` - d20 + ability + proficiency vs TN
  - `resolve_saving_throw()` - d20 + ability + save proficiency vs DC
  - `resolve_contested_check()` - Opposed rolls
  - `apply_advantage_disadvantage()` - Roll 2d20, take higher/lower
- Wire into AuthoritySystem
- **Estimated Effort:** 1-2 sessions

**1.3 Roll Oracles**
- Create `world/oracles.py`
- Implement:
  - Random encounter tables
  - Random loot generation
  - Random event tables
  - Random complication tables
  - Oracle-driven scene generation
- Integrate with encounter generator
- **Estimated Effort:** 1-2 sessions

### Phase 2: Story & Consequences (High Priority)

**2.1 Character Persona System**
- Create `world/character_persona.py`
- Implement:
  - Persona-driven simulated characters
  - Personality traits that drive decisions
  - Automated playtesting harness
  - Random behavior generation
- **Estimated Effort:** 2-3 sessions

**2.2 Consequence Tracking**
- Extend `world/consequence_engine.py`
- Implement:
  - Unpaid choice tracking
  - Story complication generation
  - Faction reputation changes
  - Long-term consequence propagation
- **Estimated Effort:** 2-3 sessions

**2.3 Time & Faction Simulation**
- Create `world/time_system.py`
- Implement:
  - Time progression (days, weeks, seasons)
  - Faction actions and moves
  - World events triggered by time
  - Monster faction behavior
- **Estimated Effort:** 2-3 sessions

### Phase 3: Balance & Testing (Medium Priority)

**3.1 Simulation Harness**
- Create `tools/simulation_harness.py`
- Implement:
  - Automated playtesting
  - Encounter simulation
  - Balance testing
  - Metrics collection
- **Estimated Effort:** 2-3 sessions

**3.2 Balance Tuning**
- Analyze simulation results
- Tune encounter difficulty
- Adjust XP progression
- Balance loot tables
- **Estimated Effort:** Ongoing

## Alignment with Existing Framework

### How This Fits Your Framework

**1. Event-Driven Architecture**
- All rules emit events (combat.started, action.resolved, consequence.triggered)
- EscalationEngine processes events for cascading effects
- ContextBuilder reads events for awareness

**2. FSM-Based State Management**
- Combat uses FSM for state transitions (initiating → resolving_fight → completed)
- Actions use FSM for multi-step interactions (trade, negotiation)
- Quests can use FSM for progression tracking

**3. Authority System Integration**
- AuthoritySystem validates actions before resolution
- Roll specifications come from AuthoritySystem
- Tool execution validated before effects applied

**4. EventLog as Single Source of Truth**
- All rule resolutions emit events
- Events are immutable and append-only
- ContextBuilder reads events for player awareness
- EscalationEngine processes events for consequences

## Key Design Principles

### 1. Simple to Adjudicate
- **Old School Flavor:** d20 + modifier vs TN, not complex 5e rules
- **Roll Oracles:** Simple tables for random outcomes
- **Clear Consequences:** Every action has a traceable effect

### 2. Story-Rich
- **Consequences:** Decisions have lasting impact
- **Factions:** Monsters and NPCs have goals and react
- **Time:** World progresses, events happen
- **Character Lives:** Backstories, relationships, secrets matter

### 3. Simulation-Driven Balance
- **Persona Testing:** Simulated characters test rules
- **Automated Playtesting:** Find unexpected outcomes
- **Iterative Tuning:** Adjust balance based on data

### 4. Player Agency
- **Choices Matter:** Every decision has consequences
- **Multiple Solutions:** Combat, social, stealth options
- **Creative Use:** Rules support creative problem-solving

## Next Steps

1. **Review this assessment** - Confirm priorities and approach
2. **Start with Phase 1** - Core mechanics (combat, action resolution, oracles)
3. **Build incrementally** - Test each component as it's built
4. **Use simulation** - Test balance with persona-driven characters
5. **Iterate based on testing** - Tune rules based on playtest results

## Related Files

- `og_system/01_core.json` - Core rules framework
- `og_system/06_monsters.json` - Monster data
- `og_system/07_encounter.json` - Encounter system
- `world/character.py` - Character model
- `world/authority_system.py` - Action validation
- `world/adjudication_engine.py` - Event routing
- `world/fsm/builtins.py` - FSM actions
- `config/escalation_rules.yaml` - Escalation rules (minimal)

## Notes

- **Framework is solid** - OG System rules are well-defined
- **Implementation is the gap** - Rules exist but aren't usable yet
- **Incremental approach** - Build and test each component
- **Simulation-driven** - Use personas to test and balance
- **Story-focused** - Consequences and factions drive engagement
