---- MODULE EscPairVar ----
EXTENDS Integers

VARIABLE pair

TypeOK == pair \in [1..2 -> 0..5]

Init == pair = [i \in 1..2 |-> 0]

Next ==
  \/ pair'[1] = pair[1] + 1 /\ pair'[2] = pair[2]
  \/ pair'[1] = pair[1] /\ pair'[2] = pair[2] + 1
  \/ pair' = pair

Spec == Init /\ [][Next]_pair
====
