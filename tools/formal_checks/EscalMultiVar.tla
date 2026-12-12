---- MODULE EscMultiVar ----
EXTENDS Integers

VARIABLE x, y

TypeOK == x \in 0..5 /\ y \in 0..1

Init == x = 0 /\ y = 0

Next ==
  \/ x' = x + 1 /\ y' = y
  \/ x' = x /\ y' = y + 1
  \/ x' = x /\ y' = y

Spec == Init /\ [][Next]_<x,y>
====
