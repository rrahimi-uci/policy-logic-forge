# PostgreSQL graph probe

A small experiment run on 2026-12-22 for [the execution plan](../../pilicy-formal-development-simulation.md#2-storage-postgresql-as-the-system-of-record). It asks whether PostgreSQL can hold the policy model and answer its graph questions without a graph database, and how Apache AGE compares on one of them. It is evidence for the plan and is not part of the product.

## Files

| File | Purpose |
| --- | --- |
| [`probe.py`](probe.py) | Writes the SQL, computes every expected figure in plain Python, and compares the two |
| [`run.sh`](run.sh) | Runs the SQL in two throwaway containers with no network |
| [`results/summary.json`](results/summary.json) | The checked result |

## Run it

Needs Docker and the public `postgres:19` and `apache/age` images. No Python package is needed.

```bash
python research/pg_graph_probe/probe.py sql /tmp/pg_probe
research/pg_graph_probe/run.sh /tmp/pg_probe
python research/pg_graph_probe/probe.py check /tmp/pg_probe
```

## Results on 2026-12-22

PostgreSQL 19.0 for everything except the last two rows, which ran on the `apache/age` image: Apache AGE 1.8.0 on PostgreSQL 18.6.

| Check | Result |
| --- | --- |
| Rules, facts, read and write edges, facts with two writers, facts read and never written, rule-to-rule dataflow dependencies, size of the transitive closure | Equal to the Python figures on both fixtures, 16 of 16 |
| Difference, intersection and union of the old and new revisions with `EXCEPT`, `INTERSECT` and `UNION` | Equal on both fixtures, 8 of 8. The difference names exactly the rules in each edit manifest |
| A cycle | Found by the `CYCLE` clause, and the query ended |
| A publication overlapping one in force, under `PRIMARY KEY (policy, valid WITHOUT OVERLAPS)` | Refused |
| An update to the hash-chained event log | Refused by a trigger. With the trigger off and one entry altered, the chain check reported one break |
| `CREATE PROPERTY GRAPH` | Syntax error on PostgreSQL 19.0 |
| Downstream of one node, 200,000 nodes and 597,000 edges | 182,137 nodes in 187 ms |
| Upstream of one node, same graph | 194,199 nodes in 195 ms |
| Within three steps, same graph | 39 nodes in under 1 ms |
| Reachable nodes on a ladder of 12, 16, 20 and 24 layers, recursive SQL | Under 1 ms each |
| The same question in Cypher on Apache AGE | 5 ms, 75 ms, 1.2 s and 22 s. The ladders have 4,094, 65,534, 1,048,574 and 16,777,214 paths |

A ladder has two nodes per layer, each joined to both nodes of the next layer. It has few nodes and very many paths, which is the shape many rules reading the same facts produce.

## Limits

- Single runs in a container on a laptop. The timings show an order of magnitude.
- The edges are derived for this probe from each rule's predicates and outcomes, and the fixture's declared edges are added. The counts follow that definition and differ from the repository's own dependency derivation.
- The Cypher timing reflects how a variable-length match is defined, over paths. Other engines may prune where AGE 1.8.0 did not.
- The first comparison of the difference failed on sort order: PostgreSQL used its locale and Python used bytes. The query now orders with `COLLATE "C"`.
