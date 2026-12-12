---- MODULE EscRecordTest2 ----
EXTENDS Integers, FiniteSets

CONSTANT N

VARIABLE f

TypeOK == f \in [1..N -> [val: 0..5, tag: 0..1]]

Init == f = [i \in 1..N |-> [val: 0, tag: 0]]

Next ==
  \E i \in 1..N, v \in 0..5, t \in 0..1 :
    f' = [f EXCEPT ![i].val = v, ![i].tag = t]

Spec == Init /\ [][Next]_f
====
