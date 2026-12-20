# Agreement smoke test

Two throwaway checks run on 2026-12-20 to test whether [`research-plan.md`](../../research-plan.md) is feasible. They are evidence for the plan, not results for a paper.

Both need `z3-solver`, which is not in this repository's requirements:

```bash
pip install z3-solver
```

## 1. Can a real solver decide this repository's rules?

```bash
PYTHONPATH=. python research/agreement_smoke/ir_z3_probe.py
```

[`ir_z3_probe.py`](ir_z3_probe.py) lowers the committed fixture pairs under [`fixtures/regdelta`](../../fixtures/regdelta) with the existing compiler, translates the IR to Z3 using the Kleene encoding in [`docs/ir-semantics-v1.md`](../../docs/ir-semantics-v1.md), and runs equivalence, overlap, dead-rule and mutation queries. It writes nothing.

Output on 2026-12-20, Z3 5.5.0, Python 3.14:

| Query | Result |
| --- | --- |
| `ltv > 80 ∧ ltv < 50` | `unsat` |
| Old against new, mortgage, 47 aligned rules | 45 equivalent, 2 different (the two hand-edited rules that compile) |
| Old against new, mobile privacy, 18 aligned rules | 16 equivalent, 2 different (the two edited rules) |
| Reordered conjuncts; De Morgan with negated comparisons, 32 mortgage rules | All proved equivalent |
| `and` swapped for `or` at the root, 32 rules | 31 distinguishing cases, 1 equivalent |
| Rules that can never definitely fire | 6 mortgage, 1 mobile |
| Median time per equivalence query | About 0.2 ms |

The translator is not validated against the reference interpreter. Its "different" verdicts on the fixtures match the edit manifests; nothing else about it has been checked.

## 2. Does the formalize-then-compare loop work on model output?

```bash
python research/agreement_smoke/score.py
```

[`task.md`](task.md) holds 24 short provisions in two invented domains, each with a typed vocabulary. Sixteen have one reading. Eight have a planted structural ambiguity (`P02`, `P05`, `P08`, `P12`, `P14`, `P17`, `P20`, `P23`). The task file does not say which.

Five independent runs each formalized all 24 from the task file alone. The outputs are in [`runs/`](runs): three from the smallest Claude tier, one mid tier, one large tier, each started as a separate agent with no access to the others' output or to the gold. Exact model versions were not recorded.

[`score.py`](score.py) holds the gold formulas and the reading sets, and uses Z3 to decide which reading, if any, each output is equivalent to.

| Measure | Result |
| --- | --- |
| Outputs parsed and decided | 120 of 120 |
| Correct on the 16 unambiguous provisions | 79 of 80 |
| Unambiguous provisions where all five runs agree | 15 of 16, none of them wrong |
| Planted ambiguities where the runs split between readings | 2 of 8 (`P02`, `P14`) |
| Planted ambiguities where all five runs chose the same reading | 6 of 8 |

The two outputs that matched no reading (`small-2` on `P15`, `small-1` on `P20`) each differ from a gold reading only by a `data_class` test: one omitted a test the decision definition asked for, the other added a test it was told to leave out.

## What this does not show

- **Twenty-four items.** No rate here has a usable interval. Zero wrong among 15 agreeing provisions is compatible with a true rate near 20%.
- **One model family, and the same family wrote the provisions and the gold.** A shared reading preference between author and formalizers would produce the agreement seen on the ambiguous items.
- **Planted ambiguity is not validated by people.** A reading that every run chose may simply be the one ordinary usage supports.
- **Agent runs, not API calls.** Sampling settings were not controlled.
