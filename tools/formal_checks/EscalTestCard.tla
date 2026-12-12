---- MODULE EscalSimple ----
EXTENDS Integers

CONSTANT N
CONSTANT M

VARIABLE f

TypeOK == f \in [1..N -> 0..M]

Init == f = [i \in 1..N |-> 0]

Next ==
  \/ f' = [f EXCEPT ![1] = f[1] + 1]  /\  f[1] < M
  \/ f' = f

Spec == Init /\ [][Next]_f

====
