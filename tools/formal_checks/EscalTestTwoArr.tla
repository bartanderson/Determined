---- MODULE EscTestTwoArr ----
EXTENDS Integers

VARIABLE f, g

TypeOK == f \in [1..3 -> 0..5]  /\  g \in [1..3 -> 0..5]

Init == f = [i \in 1..3 |-> 0]  /\  g = [i \in 1..3 |-> 0]

Next ==
  \/ f' = [f EXCEPT ![1] = f[1] + 1]  /\  f[1] < 5  /\  g' = g
  \/ f' = f  /\  g' = [g EXCEPT ![1] = g[1] + 1]  /\  g[1] < 5
  \/ f' = f  /\  g' = g

Spec == Init /\ [][Next]_f

====
