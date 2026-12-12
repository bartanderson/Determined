---- MODULE EscTest5 ----
EXTENDS Integers

VARIABLE x

TypeOK == x \in 0..10

Init == x = 0

Next == x' = x + 1

Spec == Init /\\ [][Next]_x
====
