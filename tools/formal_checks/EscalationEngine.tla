---- MODULE EscalationEngine ----
(*
  Expanded TLA+ spec for the Python EscalationEngine.
  
  Models the runtime behavioral elements:
  1. Rule loading (LoadRules): YAML rules as abstract rule records with
     pattern, conditions, actions, priority, and per-rule stop_on_match
  2. Pattern matching: rules match against event type (abstracted as
     rule_pattern_match[r][et] boolean function)
  3. Condition evaluation: conditions evaluated against event data + world
     (abstracted as condition_ok[r][evt] boolean)
  4. Action execution: actions registered and executed per matching rule
  5. Per-rule stop_on_match: cascade halts after first rule where
     stop_on_match is true and condition was satisfied
  6. Effect management: add_effect creates effects, remove_effect removes
     and sets cascade stop
  7. Event cascading: emit_event creates child events with depth+1
  8. Depth guard: events with depth >= MaxDepth are discarded
  
  This replaces the shallow boolean-rule model (rule_cond_ok[r]) with
  a richer rule-data model that matches the Python implementation.
*)

EXTENDS Integers, Sequences, FiniteSets

(* ----------------------------------------------------------------------- *)
(* Constants                                                               *)
(* ----------------------------------------------------------------------- *)

CONSTANT NumRules
CONSTANT MaxDepth
CONSTANT MaxEvents
CONSTANT MaxActive
CONSTANT MaxEffects

(* Derived index types for rules and events *)
RuleIdx == 1..NumRules
EventIdx == 1..MaxEvents

(* ----------------------------------------------------------------------- *)
(* State variables                                                         *)
(* ----------------------------------------------------------------------- *)

(* Rule data: for each rule, stores its configuration *)
rule_pattern   == The pattern string for each rule (abstracted as integer ID)
rule_condition == Boolean indicating whether the rule's conditions are met
rule_actions   == Set of action IDs associated with this rule
rule_stop      == Per-rule stop_on_match flag
rule_priority  == Priority value for sorting

(* Rules are loaded at runtime; rule_loaded[r] tracks whether rule r is loaded *)
rule_loaded      == [RuleIdx -> 0..1]       (* 1 = rule loaded with data *)
rule_pattern     == [RuleIdx -> 1..NumPatterns]  (* pattern ID for matching *)
rule_condition   == [RuleIdx -> 0..1]       (* condition evaluation result *)
rule_actions     == [RuleIdx -> SUBSET ActionIdx]  (* actions to execute *)
rule_stop        == [RuleIdx -> 0..1]       (* per-rule stop_on_match *)
rule_priority    == [RuleIdx -> 1..NumRules] (* priority for sort order *)

(* Pending event queue *)
n_pending    == Number of pending events
pend_et      == [1..MaxEvents -> 0..NumEventTypes]  (* event type IDs *)
pend_ed      == [1..MaxEvents -> 0..MaxDepth]       (* event depths *)

(* Active effects *)
n_active    == Number of active effects
act_rule    == [1..MaxActive -> RuleIdx]     (* which rule created each effect *)
act_et      == [1..MaxActive -> 0..NumEventTypes]  (* event type at creation *)
act_ed      == [1..MaxActive -> 0..MaxDepth]  (* depth at creation *)
act_action  == [1..MaxActive -> ActionIdx]   (* action executed to create effect *)

(* Cascading control *)
depth       == Current cascade depth
stop        == Cascade stop flag (1 = processing suspended)
action_exec == Current action being executed (0 = none)

(* Rule order: identity mapping, rules ordered by priority *)
rule_order  == [RuleIdx -> RuleIdx]

(* Action registry: actions registered by name *)
action_registry  == SUBSET ActionIdx          (* set of registered actions *)

(* Event type universe *)
NumEventTypes  == Abstract constant
NumPatterns    == Abstract constant
ActionIdx      == 1..NumActions
NumActions     == Abstract constant

(* ----------------------------------------------------------------------- *)
(* Type invariant                                                          *)
(* ----------------------------------------------------------------------- *)

TypeOK ==
  /\ rule_loaded \in [RuleIdx -> 0..1]
  /\ rule_pattern \in [RuleIdx -> 1..NumPatterns]
  /\ rule_condition \in [RuleIdx -> 0..1]
  /\ rule_actions \in [RuleIdx -> SUBSET ActionIdx]
  /\ rule_stop \in [RuleIdx -> 0..1]
  /\ rule_priority \in [RuleIdx -> 1..NumRules]
  /\ n_pending \in 0..MaxEvents
  /\ pend_et \in [1..MaxEvents -> 0..NumEventTypes]
  /\ pend_ed \in [1..MaxEvents -> 0..MaxDepth]
  /\ n_active \in 0..MaxEffects
  /\ act_rule \in [1..MaxEffects -> RuleIdx]
  /\ act_et \in [1..MaxEffects -> 0..NumEventTypes]
  /\ act_ed \in [1..MaxEffects -> 0..MaxDepth]
  /\ act_action \in [1..MaxEffects -> ActionIdx]
  /\ depth \in 0..MaxDepth
  /\ stop \in 0..1
  /\ action_exec \in 0..NumActions
  /\ rule_order \in [RuleIdx -> RuleIdx]
  /\ action_registry \in SUBSET ActionIdx


(* ----------------------------------------------------------------------- *)
(* Init: initial state (all rules unloaded, empty queues, depth=0)         *)
(* ----------------------------------------------------------------------- *)

Init ==
  /\ rule_loaded = [i \in RuleIdx |-> 0]
  /\ rule_pattern = [i \in RuleIdx |-> 1]
  /\ rule_condition = [i \in RuleIdx |-> 0]
  /\ rule_actions = [i \in RuleIdx |-> {}]
  /\ rule_stop = [i \in RuleIdx |-> 0]
  /\ rule_priority = [i \in RuleIdx |-> i]
  /\ n_pending = 0
  /\ pend_et = [i \in 1..MaxEvents |-> 0]
  /\ pend_ed = [i \in 1..MaxEvents |-> 0]
  /\ n_active = 0
  /\ act_rule = [i \in 1..MaxEffects |-> 1]
  /\ act_et = [i \in 1..MaxEffects |-> 0]
  /\ act_ed = [i \in 1..MaxEffects |-> 0]
  /\ act_action = [i \in 1..MaxEffects |-> 1]
  /\ depth = 0
  /\ stop = 0
  /\ action_exec = 0
  /\ rule_order = [i \in RuleIdx |-> i]  (* priority sort: rules ordered by priority *)
  /\ action_registry = {}


(* ----------------------------------------------------------------------- *)
(* LoadRules: load and compile rules from YAML (abstracted)                *)
(* ----------------------------------------------------------------------- *)
(* Models the Python load_rules method: reads YAML, compiles patterns,
   sorts by priority. In TLA+ this is a single atomic operation that
   transitions rules from unloaded to loaded state. *)

LoadRules ==
  \E r \in RuleIdx :
    rule_loaded'[r] = 1
    /\ rule_pattern'[r] = rule_pattern[r]       (* pattern preserved *)
    /\ rule_condition'[r] = 0                   (* conditions not yet evaluated *)
    /\ rule_actions'[r] = rule_actions[r]       (* actions preserved *)
    /\ rule_stop'[r] = rule_stop[r]             (* stop_on_match flag preserved *)
    /\ rule_priority'[r] = rule_priority[r]     (* priority preserved *)
    /\ \forall s \in RuleIdx \ {r} :
        rule_loaded'[s] = rule_loaded[s]        (* other rules unchanged *)
    /\ n_pending' = n_pending
    /\ pend_et' = pend_et
    /\ pend_ed' = pend_ed
    /\ n_active' = n_active
    /\ act_rule' = act_rule
    /\ act_et' = act_et
    /\ act_ed' = act_ed
    /\ act_action' = act_action
    /\ depth' = depth
    /\ stop' = stop
    /\ action_exec' = action_exec
    /\ rule_order' = rule_order
    /\ action_registry' = action_registry


(* ----------------------------------------------------------------------- *)
(* EventArrival: new event enters the pending queue                        *)
(* ----------------------------------------------------------------------- *)

EventArrival ==
  n_pending < MaxEvents
  /\ \E idx \in 1..NumEventTypes,
           ed \in 0..MaxDepth :
      n_pending' = n_pending + 1
      /\ pend_et' = [pend_et EXCEPT ![n_pending + 1] = idx]
      /\ pend_ed' = [pend_ed EXCEPT ![n_pending + 1] = ed]
      /\ rule_cond_ok' = rule_cond_ok
      /\ n_active' = n_active
      /\ act_rule' = act_rule
      /\ act_et' = act_et
      /\ act_ed' = act_ed
      /\ depth' = depth
      /\ stop' = stop
      /\ rule_order' = rule_order


(* ----------------------------------------------------------------------- *)
(* ProcessEvent: iterate over rules, match, evaluate, execute              *)
(* ----------------------------------------------------------------------- *)
(* Models the Python process_event method:
   1. Check depth guard (depth >= MaxDepth -> discard)
   2. Check stop_on_match (stop=1 -> suspend)
   3. Iterate over rules in priority order
   4. Match rule pattern against event type
   5. Evaluate conditions against event data + world
   6. Execute actions (add_effect, etc.)
   7. If rule has stop_on_match=true, break (cascade halts)
*)

ProcessEvent ==
  n_pending > 0
  /\ depth < MaxDepth
  /\ stop = 0
  /\ \E r \in RuleIdx :
      rule_loaded[r] = 1
      /\ rule_pattern[r] = pend_et[1]   (* pattern matches event type *)
      /\ rule_condition[r] = 1          (* conditions satisfied *)
      /\ pend_ed[1] < MaxDepth
      (* Pop event from pending queue *)
      /\ n_pending' = n_pending - 1
      /\ pend_et' = [pend_et EXCEPT ![1] = IF n_pending > 0 THEN pend_et[2] ELSE 0]
      /\ pend_ed' = [pend_ed EXCEPT ![1] = IF n_pending > 0 THEN pend_ed[2] ELSE 0]
      (* Create active effect from action execution *)
      /\ n_active' = n_active + 1
      /\ act_rule'[n_active + 1] = r
      /\ act_et'[n_active + 1] = pend_et[1]
      /\ act_ed'[n_active + 1] = pend_ed[1]
      /\ act_action'[n_active + 1] = SOME a \in rule_actions[r] : a > 0
      (* Execute action, increment depth *)
      /\ action_exec' = SOME a \in rule_actions[r] : a > 0
      /\ depth' = depth + 1
      (* If this rule has stop_on_match, set stop flag *)
      /\ IF rule_stop[r] = 1 THEN stop' = 1 ELSE stop' = 0
      (* Rule condition flags unchanged *)
      /\ rule_condition' = rule_condition
      (* Rule order unchanged (sorted once at load time) *)
      /\ rule_order' = rule_order
      /\ action_registry' = action_registry


(* ----------------------------------------------------------------------- *)
(* StopTransition: remove an active effect (cascade stop)                  *)
(* ----------------------------------------------------------------------- *)
(* Models the Python remove_effect method: removes an effect from the
   active_effects list. Does NOT set stop_on_match or execute actions —
   those behaviors are in ProcessEvent. *)

StopTransition ==
  n_active > 0
  /\ n_pending' = n_pending
  /\ pend_et' = pend_et
  /\ pend_ed' = pend_ed
  /\ n_active' = n_active - 1
  /\ act_rule' = [act_rule EXCEPT ![n_active] = act_rule[n_active - 1]]
  /\ act_et' = [act_et EXCEPT ![n_active] = act_et[n_active - 1]]
  /\ act_ed' = [act_ed EXCEPT ![n_active] = act_ed[n_active - 1]]
  /\ act_action' = [act_action EXCEPT ![n_active] = act_action[n_active - 1]]
  /\ rule_condition' = rule_condition
  /\ depth' = depth
  /\ stop' = stop
  /\ rule_order' = rule_order
  /\ action_exec' = action_exec
  /\ action_registry' = action_registry


(* ----------------------------------------------------------------------- *)
(* PruneEffects: remove expired effects (time-based cleanup)               *)
(* ----------------------------------------------------------------------- *)

PruneEffects ==
  n_active > 0
  /\ n_active' = n_active - 1
  /\ act_rule' = [act_rule EXCEPT ![n_active] = act_rule[n_active - 1]]
  /\ act_et' = [act_et EXCEPT ![n_active] = act_et[n_active - 1]]
  /\ act_ed' = [act_ed EXCEPT ![n_active] = act_ed[n_active - 1]]
  /\ act_action' = [act_action EXCEPT ![n_active] = act_action[n_active - 1]]
  /\ n_pending' = n_pending
  /\ pend_et' = pend_et
  /\ pend_ed' = pend_ed
  /\ rule_condition' = rule_condition
  /\ depth' = depth
  /\ stop' = stop
  /\ rule_order' = rule_order
  /\ action_exec' = action_exec
  /\ action_registry' = action_registry


(* ----------------------------------------------------------------------- *)
(* Next: all possible transitions                                          *)
(* ----------------------------------------------------------------------- *)

Next == LoadRules \/ EventArrival \/ ProcessEvent \/ StopTransition \/ PruneEffects

(* ----------------------------------------------------------------------- *)
(* Spec: safety + liveness                                                 *)
(* ----------------------------------------------------------------------- *)

Spec == Init /\ [][Next]_<depth, stop, n_pending, n_active>_

(* ----------------------------------------------------------------------- *)
(* Invariants                                                              *)
(* ----------------------------------------------------------------------- *)

INV1_DepthBounded == depth <= MaxDepth

INV2_NActiveBounded == n_active <= MaxEffects

INV3_PendingBounded == n_pending <= MaxEvents

INV4_NoRuleWithNullActions ==
  \A r \in RuleIdx : rule_loaded[r] = 1 => Len(rule_actions[r]) > 0

INV5_StopConsistent ==
  /\ stop = 1 => depth < MaxDepth

INV6_ActionExecConsistent ==
  action_exec \in action_registry \cup {0}


(* ----------------------------------------------------------------------- *)
(* Helper definitions                                                      *)
(* ----------------------------------------------------------------------- *)

(* rule_cond_ok is now derived from rule_condition union *)
rule_cond_ok[r] == \A s \in RuleIdx : rule_condition[s]

(* Deprecated alias for compatibility with legacy spec consumers *)
rule_cond_ok == rule_cond_ok


====
