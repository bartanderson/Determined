---- MODULE EscMultiVarDecl ----
EXTENDS Integers

CONSTANT N

VARIABLES x, y

TypeOK == x \in 0..N  /\  y \in 0..N

Init == x = 0  /\  y = 0

Next ==
    \/ x' = x + 1  /\  y' = y
    \/ x' = x  /\  y' = y + 1
    \/ x' = x  /\  y' = y

Spec == Init /\ [][Next]_x
====
