---- MODULE TestSpec ----
EXTENDS Naturals

VARIABLE x

TypeOK == x \in 0..10

Init == x = 0

Next == x' = IF x < 10 THEN x + 1 ELSE x

Spec == Init /\ [][Next]_x
====
