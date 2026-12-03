---- MODULE EscTest3 ----
EXTENDS Integers, Sequences, FiniteSets

CONSTANT N

VARIABLE f

TypeOK == f \in [1..N -> 0..10]

Init == f = [i \in 1..N |-> 0]

Next ==
  \E i \in 1..N, v \in 1..10 :
    f' = [f EXCEPT ![i] = v]

Spec == Init /\\ [][Next]_f
====
