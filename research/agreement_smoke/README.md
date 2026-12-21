# Agreement smoke test

Four throwaway checks run on 2026-12-20 to test whether [`research-plan.md`](../../research-plan.md) is feasible. They are evidence for the plan, not results for a paper.

The first three need `z3-solver`, which is not in this repository's requirements:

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
| Planted ambiguities where all five outputs are equivalent | 5 of 8 |
| Planted ambiguities where four runs chose one reading and the fifth matched none | 1 of 8 (`P20`) |

The two outputs that matched no reading (`small-2` on `P15`, `small-1` on `P20`) each differ from a gold reading only by a `data_class` test: one omitted a test the decision definition asked for, the other added a test it was told to leave out.

## 3. Does deciding per case help?

```bash
python research/agreement_smoke/set_valued.py
```

[`set_valued.py`](set_valued.py) treats the five outputs for a provision as a set of readings and answers a case only where every reading in the set gives the same decision. It then adds structural variants of each output (a mixed `and`/`or` re-bracketed, `and` swapped for `or` over or under a negation, a strict bound swapped for a non-strict one), groups them by solver equivalence, and repeats. Cases are sampled: enums and booleans uniformly, numbers from a short list that hits every threshold in the task.

On an ambiguous provision the error is reported two ways: averaged over the gold readings, and counting a case as wrong if the answer differs from any gold reading.

| Set of readings | Readings per provision, clear / ambiguous | Gold readings in the set | Cases answered, clear / ambiguous | Answered and wrong on ambiguous text, averaged / any reading |
| --- | --- | --- | --- | --- |
| The five outputs | 1.1 / 1.4 | 26 of 34 | 99.1% / 88.4% | 4.41% / 8.82% |
| Plus variants one rewrite away | 8.0 / 5.0 | 33 of 34 | 66.2% / 63.5% | 0.00% / 0.00% |
| Plus variants two rewrites away | 31.9 / 9.0 | 34 of 34 | 44.6% / 50.8% | 0.00% / 0.00% |
| The gold readings themselves | 1.0 / 2.2 | 34 of 34 | 100.0% / 81.6% | 0.00% / 0.00% |

Nothing is answered wrongly on the clear provisions in any row. Always answering gives 9.19% wrong (averaged) on the ambiguous provisions by majority vote and 9.59% for a single output. The last row is a reference point, not a ceiling: a set that misses a reading can answer more cases, as the first row does, and be wrong on some of them.

## 4. Is the calibration valid?

```bash
python research/agreement_smoke/crc_simulation.py        # optional argument: a seed
```

[`crc_simulation.py`](crc_simulation.py) involves no language model and no solver. It draws 1,500 gold formulas at random from the task grammar and simulates five samples each. In 15% of provisions the samples share a wrong preferred reading, and each sample independently strays with probability 15%. A wrong reading is a structural rewrite 60% of the time and an added, dropped or changed test 40% of the time; the expander can undo the first kind and not the second. The script calibrates each policy by conformal risk control on 200 provisions and measures the share of cases answered wrongly on 500 others, over 200 random splits.

Four policies are compared. Two decide per case: one over the sampled readings only, one that also adds structural variants. Two answer or refuse a whole provision: one by the vote share of its top reading, and one given the same readings as the per-case policy, refusing when they disagree on more than a calibrated share of cases.

In this run the top reading alone is wrong on 2.35% of cases.

| α | Policy | Mean risk on test provisions | Cases answered | Splits where it refuses everything |
| --- | --- | --- | --- | --- |
| 0.005 | Per case, sampled readings | 0.0000 | 0.0% | 200 of 200 |
| 0.005 | Per case, with variants | 0.0000 | 0.0% | 200 of 200 |
| 0.005 | Whole provision, vote share | 0.0000 | 0.0% | 200 of 200 |
| 0.005 | Whole provision, same readings | 0.0003 | 0.4% | 146 of 200 |
| 0.01 | Per case, sampled readings | 0.0000 | 0.0% | 200 of 200 |
| 0.01 | Per case, with variants | 0.0032 | 38.6% | 56 of 200 |
| 0.01 | Whole provision, vote share | 0.0012 | 5.9% | 174 of 200 |
| 0.01 | Whole provision, same readings | 0.0041 | 15.0% | 0 of 200 |
| 0.02 | Per case, sampled readings | 0.0066 | 30.5% | 133 of 200 |
| 0.02 | Per case, with variants | 0.0088 | 64.9% | 0 of 200 |
| 0.02 | Whole provision, vote share | 0.0107 | 51.6% | 4 of 200 |
| 0.02 | Whole provision, same readings | 0.0114 | 47.7% | 0 of 200 |
| 0.05 | All four | 0.0234 to 0.0238 | 100.0% | 0 of 200 |

With seeds 1, 2 and 3 the pattern is the same. At α = 0.02 the per-case policy with variants answers 55.9% to 66.2% of cases and the better whole-provision policy 38.8% to 49.9%. At α = 0.01 the figures are 25.6% to 37.0% against 10.0% to 15.1%.

The script asserts that the loss never increases as the set grows, for every simulated provision and policy.

## What this does not show

- **Twenty-four items.** No rate here has a usable interval. Zero wrong among 15 agreeing provisions is compatible with a true rate near 20%.
- **One model family, and the same family wrote the provisions and the gold.** A shared reading preference between author and formalizers would produce the agreement seen on the ambiguous items.
- **Planted ambiguity is not validated by people.** A reading that every run chose may simply be the one ordinary usage supports.
- **Agent runs, not API calls.** Sampling settings were not controlled.
- **The expander is circular on the smoke-test data.** The planted ambiguities were written from the same three variant families the expander applies, so its recovery of the gold readings in check 3 is not evidence that it reaches real ones. The only two wrong outputs in the five runs (`P15`, `P20`) were an omitted and an added test, which no structural variant produces.
- **Check 4 is a noise model with rates chosen by hand.** It shows that the calibration behaves as the theorem says. Which policy answers more depends on those rates: deciding per case without the expander answers less than refusing whole provisions, and with every error inside the expander's reach it would look far better than it does here.
- **Sampled cases.** Shares of cases are shares of a sample, not of a stated real-world case distribution. In check 4 two formulas count as the same reading when they agree on all 200 sampled cases.
- **The task supplies what real text does not.** Each provision comes with its vocabulary and a statement of the decision to formalize.
