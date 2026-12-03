---- MODULE EscEscalationLite ----
EXTENDS Integers

CONSTANT MaxDepth

VARIABLE rule_val, rule_tag, depth, stop

TypeOK == rule_val \in [1..3 -> 0..5]  /\  rule_tag \in [1..3 -> 0..1]  /\  depth \in 0..MaxDepth  /\  stop \in {0, 1}

Init == rule_val = [i \in 1..3 |-> 0]  /\  rule_tag = [i \in 1..3 |-> 0]  /\  depth = 0  /\  stop = 0

Next ==
    \/ depth < MaxDepth  /\  rule_val' = [rule_val EXCEPT ![1] = 3]  /\  rule_tag' = rule_tag  /\  depth' = depth + 1  /\  stop' = stop
    \/ stop' = 1  /\  depth' = depth  /\  rule_val' = rule_val  /\  rule_tag' = rule_tag
    \/ depth' = depth  /\  stop' = stop  /\  rule_val' = rule_val  /\  rule_tag' = rule_tag

Spec == Init /\ [][Next]_depth
====
