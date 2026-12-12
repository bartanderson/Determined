---- MODULE EscTest8 ----
EXTENDS Integers

VARIABLE x

TypeOK == x \in 0..5

Init == x = 0

Next == x' = x + 1

Spec == Init /\ [][Next]_x
====
