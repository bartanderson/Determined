---- MODULE EscFuncTest ----
EXTENDS Integers

VARIABLE rules

TypeOK == rules \in [1..3 -> 0..5]

Init == rules = [i \in 1..3 |-> 0]

Next ==
  \E i \in 1..3, v \in 0..5 :
    rules' = [rules EXCEPT ![i] = v]

Spec == Init /\ [][Next]_rules
====
