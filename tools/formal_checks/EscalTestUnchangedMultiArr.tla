---- MODULE EscTestUnchangedMultiArr ----
EXTENDS Integers

VARIABLE f, g, h

TypeOK == 
  f \in [1..3 -> 0..5]
  /\ g \in [1..3 -> 0..5]
  /\ h \in [1..3 -> 0..5]

Init == 
  f = [i \in 1..3 |-> 0]
  /\ g = [i \in 1..3 |-> 0]
  /\ h = [i \in 1..3 |-> 0]

Next ==
  \/ f' = [f EXCEPT ![1] = f[1] + 1] /\ f[1] < 5 /\ UNCHANGED <<g, h>>
  \/ g' = g /\ h' = h /\ f' = f
  \/ f' = f /\ g' = g /\ h' = h

Spec == Init /\ [][Next]_f

====
