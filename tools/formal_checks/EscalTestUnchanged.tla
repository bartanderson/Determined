---- MODULE EscalTestUnchanged ----
EXTENDS Integers

CONSTANT N

VARIABLE x

TypeOK == x \in 0..N

Init == x = 0

Next ==
  \/ x < N  /\  x' = x + 1
  \/ x' = x

Spec == Init /\ [][Next]_x

====
