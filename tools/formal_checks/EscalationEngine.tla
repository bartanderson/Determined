---- MODULE EscalationEngine ----

EXTENDS Integers

CONSTANT NumRules
CONSTANT NumEventTypes
CONSTANT MaxDepth
CONSTANT MaxEvents
CONSTANT MaxActive

RuleIdx == 1..NumRules
EventIdx == 1..NumEventTypes

VARIABLE rule_cond_ok, n_pending, pend_et, pend_ed,
          n_active, act_rule, act_et, act_ed,
          depth, stop, rule_order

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
        /\ stop' = 0
        /\ rule_cond_ok' = rule_cond_ok

StopTransition ==
  stop' = 1
  /\ rule_cond_ok' = rule_cond_ok
  /\ n_pending' = n_pending
  /\ pend_et' = pend_et
  /\ pend_ed' = pend_ed
  /\ n_active' = n_active
  /\ act_rule' = act_rule
  /\ act_et' = act_et
  /\ act_ed' = act_ed
  /\ depth' = depth

Next == EventArrival \/ ProcessEvent \/ StopTransition

INV1_Termination == depth <= MaxActive
INV2_NActiveBounded == n_active <= MaxActive
INV3_PendingBounded == n_pending <= MaxEvents

Spec == Init /\ [][Next]_depth

====