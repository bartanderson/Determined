---- MODULE EscTestEExcept ----
EXTENDS Integers

VARIABLE f

TypeOK == f \in [1..5 -> 0..10]

Init == f = [i \in 1..5 |-> 0]

Next ==
  \/ \E k \in 2..5 :
        f' = [f EXCEPT ![k-1] = f[k]]
        /\ f[k] > 0
  \/ f' = f

Spec == Init /\ [][Next]_f

====
