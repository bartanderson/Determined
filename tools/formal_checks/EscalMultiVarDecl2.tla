---- MODULE EscMultiVarDecl2 ----
EXTENDS Integers

CONSTANT N

VARIABLES x, y

TypeOK == x \in 0..N  /\  y \in 0..N

Init == x = 0  /\  y = 0

Next ==
    \/ x < N  /\  x' = x + 1  /\  y' = y
    \/ y < N  /\  x' = x  /\  y' = y + 1
    \/ x' = x  /\  y' = y

Spec == Init /\ [][Next]_x
====
