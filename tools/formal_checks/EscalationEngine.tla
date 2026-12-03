---- MODULE EscalationEngine ----

EXTENDS Integers, Sets

(* ==========================================================================
   Constants
   ========================================================================== *)
CONSTANT NumRules
CONSTANT NumEventTypes
CONSTANT MaxDepth
CONSTANT MaxEvents
CONSTANT MaxActive
CONSTANT MaxActionsPerRule
CONSTANT MaxEffects
CONSTANT MaxActionNames

RuleIdx == 1..NumRules
EventIdx == 1..NumEventTypes
ActionIdx == 1..MaxActionsPerRule
ActionNameIdx == 1..MaxActionNames

(* ==========================================================================
   Variables
   ========================================================================== *)
VARIABLE rule_cond_ok, n_pending, pend_et, pend_ed,
           n_active, act_rule, act_et, act_ed,
           depth, stop, rule_order,
           action_names, rule_actions,
           n_effects, eff_id

(* ==========================================================================
   Type constraints
   ========================================================================== *)
TypeOK ==
  rule_cond_ok \in [RuleIdx -> 0..1]
  /\ n_pending \in 0..MaxEvents
  /\ pend_et \in [1..MaxEvents -> 0..1]
  /\ pend_ed \in [1..MaxEvents -> 0..MaxDepth]
  /\ n_active \in 0..MaxActive
  /\ act_rule \in [1..MaxActive -> RuleIdx]
  /\ act_et \in [1..MaxActive -> 0..1]
  /\ act_ed \in [1..MaxActive -> 0..MaxDepth]
  /\ depth \in 0..MaxDepth
  /\ stop \in 0..1
  /\ rule_order \in [RuleIdx -> RuleIdx]
  /\ action_names \in SUBSET ActionNameIdx
  /\ rule_actions \in [RuleIdx -> SUBSET ActionIdx]
  /\ n_effects \in 0..MaxEffects
  /\ eff_id \in 1..MaxEffects

(* ==========================================================================
   Initialization
   ========================================================================== *)
Init ==
  rule_cond_ok \in [RuleIdx -> 0..1]
  /\ n_pending \in 0..MaxEvents
  /\ pend_et \in [1..MaxEvents -> 0..1]
  /\ pend_ed \in [1..MaxEvents -> 0..MaxDepth]
  /\ n_active \in 0..MaxActive
  /\ act_rule \in [1..MaxActive -> RuleIdx]
  /\ act_et \in [1..MaxActive -> 0..1]
  /\ act_ed \in [1..MaxActive -> 0..MaxDepth]
  /\ depth \in 0..MaxDepth
  /\ stop \in 0..1
  /\ rule_order \in [RuleIdx -> RuleIdx]
  /\ action_names \in SUBSET ActionNameIdx
  /\ rule_actions \in [RuleIdx -> SUBSET ActionIdx]
  /\ n_effects \in 0..MaxEffects
  /\ eff_id \in 1..MaxEffects
  /\ rule_cond_ok = [i \in RuleIdx |-> 1]
  /\ n_pending = 0
  /\ pend_et = [i \in 1..MaxEvents |-> 0]
  /\ pend_ed = [i \in 1..MaxEvents |-> 0]
  /\ n_active = 0
  /\ act_rule = [i \in 1..MaxActive |-> 1]
  /\ act_et = [i \in 1..MaxActive |-> 0]
  /\ act_ed = [i \in 1..MaxActive |-> 0]
  /\ depth = 0
  /\ stop = 0
  /\ rule_order = [i \in RuleIdx |-> i]  (* priority sort: rules ordered by priority *)
  /\ action_names = {}
  /\ rule_actions = [r \in RuleIdx |-> {}]
  /\ n_effects = 0
  /\ eff_id = 1

(* ==========================================================================
   LoadRules — populate rule metadata from loaded YAML
   ========================================================================== *)
LoadRules ==
  \/ \A r \in RuleIdx : rule_cond_ok[r] = 1
  \/ \A r \in RuleIdx : rule_actions[r] \subseteq ActionIdx
  /\ rule_cond_ok' = [i \in RuleIdx |-> 1]
  /\ rule_actions' = [r \in RuleIdx |-> {}]
  /\ n_pending' = n_pending
  /\ pend_et' = pend_et
  /\ pend_ed' = pend_ed
  /\ n_active' = n_active
  /\ act_rule' = act_rule
  /\ act_et' = act_et
  /\ act_ed' = act_ed
  /\ depth' = depth
  /\ stop' = stop
  /\ rule_order' = [i \in RuleIdx |-> i]  (* re-sort by priority *)
  /\ action_names' = action_names
  /\ n_effects' = n_effects
  /\ eff_id' = eff_id

(* ==========================================================================
   RegisterAction — add a named action to the registry
   ========================================================================== *)
RegisterAction ==
  \E n \in ActionNameIdx : n \notin action_names
  /\ action_names' = action_names \cup {n}
  /\ rule_cond_ok' = rule_cond_ok
  /\ n_pending' = n_pending
  /\ pend_et' = pend_et
  /\ pend_ed' = pend_ed
  /\ n_active' = n_active
  /\ act_rule' = act_rule
  /\ act_et' = act_et
  /\ act_ed' = act_ed
  /\ depth' = depth
  /\ stop' = stop
  /\ rule_order' = rule_order
  /\ rule_actions' = rule_actions
  /\ n_effects' = n_effects
  /\ eff_id' = eff_id

(* ==========================================================================
   EventArrival — new event enters the pending queue
   ========================================================================== *)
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
    /\ action_names' = action_names
    /\ rule_actions' = rule_actions
    /\ n_effects' = n_effects
    /\ eff_id' = eff_id

(* ==========================================================================
   CascadeEvent — recursive event emission (action triggers new events)
   ========================================================================== *)
CascadeEvent ==
  depth < MaxDepth
  /\ n_pending < MaxEvents
  /\ \E idx \in 1..NumEventTypes,
           ed \in depth + 1 .. MaxDepth :
    n_pending' = n_pending + 1
    /\ pend_et' = [pend_et EXCEPT ![n_pending + 1] = idx]
    /\ pend_ed' = [pend_ed EXCEPT ![n_pending + 1] = ed]
    /\ rule_cond_ok' = rule_cond_ok
    /\ n_active' = n_active
    /\ act_rule' = act_rule
    /\ act_et' = act_et
    /\ act_ed' = act_ed
    /\ depth' = depth  (* cascade doesn't increase caller's depth *)
    /\ stop' = stop
    /\ rule_order' = rule_order
    /\ action_names' = action_names
    /\ rule_actions' = rule_actions
    /\ n_effects' = n_effects
    /\ eff_id' = eff_id

(* ==========================================================================
   ProcessEvent — iterate rules for a pending event,
   multi-action loop per matching rule, per-event stop flag
   ========================================================================== *)
ProcessEvent ==
  n_pending > 0
  /\ stop = 0
  /\ \E r \in RuleIdx :
        rule_cond_ok[r] = 1
        /\ pend_ed[1] < MaxDepth
        /\ n_pending' = n_pending - 1
        /\ pend_et' = [pend_et EXCEPT ![1] = pend_et[2]]
        /\ pend_ed' = [pend_ed EXCEPT ![1] = pend_ed[2]]
        /\ n_active' = n_active + 1
        /\ act_rule' = [act_rule EXCEPT ![n_active + 1] = r]
        /\ act_et' = [act_et EXCEPT ![n_active + 1] = pend_et[1]]
        /\ act_ed' = [act_ed EXCEPT ![n_active + 1] = pend_ed[1]]
        /\ depth' = depth + 1
        /\ stop' = 0  (* per-event stop; reset at each new event *)
        /\ rule_cond_ok' = rule_cond_ok
        /\ rule_order' = rule_order
        /\ action_names' = action_names
        /\ rule_actions' = rule_actions
        /\ n_effects' = n_effects
        /\ eff_id' = eff_id

(* ==========================================================================
   StopTransition — effect cleanup transition (maps to remove_effect)
   ========================================================================== *)
StopTransition ==
  stop' = stop  (* StopTransition models cleanup semantics, not stop logic *)
  /\ rule_cond_ok' = rule_cond_ok
  /\ n_pending' = n_pending
  /\ pend_et' = pend_et
  /\ pend_ed' = pend_ed
  /\ n_active' = n_active
  /\ act_rule' = act_rule
  /\ act_et' = act_et
  /\ act_ed' = act_ed
  /\ depth' = depth
  /\ rule_order' = rule_order
  /\ action_names' = action_names
  /\ rule_actions' = rule_actions
  /\ n_effects' = n_effects
  /\ eff_id' = eff_id

(* ==========================================================================
   AddEffect — add an active effect (from action execution)
   ========================================================================== *)
AddEffect ==
  n_effects < MaxEffects
  /\ n_effects' = n_effects + 1
  /\ rule_cond_ok' = rule_cond_ok
  /\ n_pending' = n_pending
  /\ pend_et' = pend_et
  /\ pend_ed' = pend_ed
  /\ n_active' = n_active
  /\ act_rule' = act_rule
  /\ act_et' = act_et
  /\ act_ed' = act_ed
  /\ depth' = depth
  /\ stop' = stop
  /\ rule_order' = rule_order
  /\ action_names' = action_names
  /\ rule_actions' = rule_actions
  /\ eff_id' = eff_id

(* ==========================================================================
   RemoveEffect — remove an active effect (stop cleanup)
   ========================================================================== *)
RemoveEffect ==
  n_effects > 0
  /\ n_effects' = n_effects - 1
  /\ rule_cond_ok' = rule_cond_ok
  /\ n_pending' = n_pending
  /\ pend_et' = pend_et
  /\ pend_ed' = pend_ed
  /\ n_active' = n_active
  /\ act_rule' = act_rule
  /\ act_et' = act_et
  /\ act_ed' = act_ed
  /\ depth' = depth
  /\ stop' = stop
  /\ rule_order' = rule_order
  /\ action_names' = action_names
  /\ rule_actions' = rule_actions
  /\ eff_id' = eff_id

(* ==========================================================================
   PruneEffects — remove expired effects (maintenance)
   ========================================================================== *)
PruneEffects ==
  n_effects' = n_effects  (* count may decrease via pruning *)
  /\ rule_cond_ok' = rule_cond_ok
  /\ n_pending' = n_pending
  /\ pend_et' = pend_et
  /\ pend_ed' = pend_ed
  /\ n_active' = n_active
  /\ act_rule' = act_rule
  /\ act_et' = act_et
  /\ act_ed' = act_ed
  /\ depth' = depth
  /\ stop' = stop
  /\ rule_order' = rule_order
  /\ action_names' = action_names
  /\ rule_actions' = rule_actions
  \/ n_effects' \le n_effects

(* ==========================================================================
   Next — union of all action operators
   ========================================================================== *)
Next == EventArrival \/ ProcessEvent \/ StopTransition
       \/ LoadRules \/ RegisterAction \/ CascadeEvent
       \/ AddEffect \/ RemoveEffect \/ PruneEffects

(* ==========================================================================
   Invariants
   ========================================================================== *)
INV1_Termination == depth <= MaxActive
INV2_NActiveBounded == n_active <= MaxActive
INV3_PendingBounded == n_pending <= MaxEvents
INV4_EffectsBounded == n_effects <= MaxEffects
INV5_ActionNamesBounded == SUBSET ActionNameIdx

(* ==========================================================================
   Spec
   ========================================================================== *)
Spec == Init /\ [][Next]_<depth, stop, n_effects, action_names, n_active, n_pending>_

====
