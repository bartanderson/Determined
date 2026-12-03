---- MODULE EscTest2 ----
EXTENDS Integers, Sequences, FiniteSets

CONSTANT N

VARIABLE x

TypeOK == x \in 0..N

Init == x = 0

Next == x' = IF x < N THEN x + 1 ELSE x

Spec == Init /\ [][Next]_x
====
