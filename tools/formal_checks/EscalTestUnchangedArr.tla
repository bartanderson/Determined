---- MODULE EscalTestUnchangedArr ----
EXTENDS Integers

VARIABLE f

TypeOK == f \in [1..3 -> 0..5]

Init == f = [i \in 1..3 |-> 0]

Next ==
  \/ f' = [f EXCEPT ![1] = f[1] + 1]  /\  f[1] < 5
  \/ f' = f

Spec == Init /\ [][Next]_f

====
