---- MODULE EscTestManyVars ----
EXTENDS Integers

CONSTANT N

VARIABLE f, g, h, x, y

TypeOK ==
  /\ f \in [1..N -> 0..5]
  /\ g \in [1..N -> 0..1]
  /\ h \in [1..N -> 0..1]
  /\ x \in 0..N
  /\ y \in 0..1

Init ==
  /\ f = [i \in 1..N |-> 0]
  /\ g = [i \in 1..N |-> 0]
  /\ h = [i \in 1..N |-> 0]
  /\ x = 0
  /\ y = 0

Next ==
  \/ x < N  /\  f' = [f EXCEPT ![1] = f[1] + 1]  /\  f[1] < 5  /\  g' = g  /\  h' = h  /\  y' = y
  \/ y' = 1  /\  x' = x  /\  f' = f  /\  g' = g  /\  h' = h
  \/ x' = x  /\  y' = y  /\  f' = f  /\  g' = g  /\  h' = h

Spec == Init /\ [][Next]_x

====
