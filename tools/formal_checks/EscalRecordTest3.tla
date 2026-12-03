---- MODULE EscRecordTest3 ----
EXTENDS Integers

VARIABLE x, y

TypeOK == x \in 0..5 /\ y \in 0..1

Init == x = 0 /\ y = 0

Next ==
  \E v \in 0..5, t \in 0..1 :
    x' = v /\ y' = t

Spec == Init /\ [][Next]_<x,y>
====
