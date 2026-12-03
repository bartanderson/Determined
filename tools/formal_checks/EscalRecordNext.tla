---- MODULE EscRecordNext ----
EXTENDS Integers

VARIABLE rules

TypeOK == rules \in [1..3 -> [val: 0..5, tag: 0..1]]

Init == rules = [i \in 1..3 |-> [val: 0, tag: 0]]

Next ==
  \/ \E i \in 1..3 : rules'[i].val = 5
  \/ rules' = rules

Spec == Init /\ [][Next]_rules
====
