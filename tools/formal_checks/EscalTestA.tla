---- MODULE EscTestA ----

EXTENDS Integers

CONSTANT NR
CONSTANT NE
CONSTANT ND
CONSTANT MNE

RuleIdx == 1..NR

VARIABLE rule_priority, rule_cond_ok, n_pending, pend_et, pend_ed,
         n_active, act_rule, act_et, act_ed, depth, stop

TypeOK ==
  rule_priority \in [RuleIdx -> 0..10]
  /\ rule_cond_ok \in [RuleIdx -> 0..1]
  /\ n_pending \in 0..MNE
  /\ pend_et \in [1..MNE -> 0..1]
  /\ pend_ed \in [1..MNE -> 0..ND]
  /\ n_active \in 0..MNE
  /\ act_rule \in [1..MNE -> RuleIdx]
  /\ act_et \in [1..MNE -> 0..1]
  /\ act_ed \in [1..MNE -> 0..ND]
  /\ depth \in 0..ND
  /\ stop \in 0..1

Init ==
  rule_priority \in [RuleIdx -> 0..10]
  /\ rule_cond_ok \in [RuleIdx -> 0..1]
  /\ n_pending \in 0..MNE
  /\ pend_et \in [1..MNE -> 0..1]
  /\ pend_ed \in [1..MNE -> 0..ND]
  /\ n_active \in 0..MNE
  /\ act_rule \in [1..MNE -> RuleIdx]
  /\ act_et \in [1..MNE -> 0..1]
  /\ act_ed \in [1..MNE -> 0..ND]
  /\ depth \in 0..ND
  /\ stop \in 0..1
  /\ rule_priority = [i \in RuleIdx |-> 1]
  /\ rule_cond_ok = [i \in RuleIdx |-> 1]
  /\ n_pending = 0
  /\ pend_et = [i \in 1..MNE |-> 0]
  /\ pend_ed = [i \in 1..MNE |-> 0]
  /\ n_active = 0
  /\ act_rule = [i \in 1..MNE |-> 1]
  /\ act_et = [i \in 1..MNE |-> 0]
  /\ act_ed = [i \in 1..MNE |-> 0]
  /\ depth = 0
  /\ stop = 0

EventArrival ==
  n_pending < MNE
  /\ \E idx \in 1..NE, ed \in 0..ND :
        n_pending' = n_pending + 1
        /\ pend_et' = [pend_et EXCEPT ![n_pending + 1] = idx]
        /\ pend_ed' = [pend_ed EXCEPT ![n_pending + 1] = ed]
        /\ rule_priority' = rule_priority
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
        /\ pend_ed[1] < ND
        /\ n_pending' = n_pending - 1
        /\ pend_et' = [pend_et EXCEPT ![1] = pend_et[2]]
        /\ pend_ed' = [pend_ed EXCEPT ![1] = pend_ed[2]]
        /\ n_active' = n_active + 1
        /\ act_rule' = [act_rule EXCEPT ![n_active + 1] = r]
        /\ act_et' = [act_et EXCEPT ![n_active + 1] = pend_et[1]]
        /\ act_ed' = [act_ed EXCEPT ![n_active + 1] = pend_ed[1]]
        /\ depth' = depth + 1
        /\ stop' = 0
        /\ rule_priority' = rule_priority
        /\ rule_cond_ok' = rule_cond_ok

StopTransition ==
  stop' = 1
  /\ rule_priority' = rule_priority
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

Spec == Init /\ [][Next]_depth

====
