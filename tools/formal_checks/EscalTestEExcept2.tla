---- MODULE EscTestEExcept2 ----
EXTENDS Integers

CONSTANT N

VARIABLE f, n

TypeOK == 
  n \in 0..N
  /\ f \in [1..N -> 0..10]

Init == 
  n = 0
  /\ f = [i \in 1..N |-> 0]

Next ==
  \/ n < N  /\  n' = n + 1  /\  f'[n+1] = 1  /\  f'[i] = f[i]  /\  UNCHANGED <<>>
  \/ n' = n  /\  f' = f

Spec == Init /\ [][Next]_n

====
