# Research plan: a main-track paper from Policy Logic Forge

Written 2026-12-20, revised the same day. Status: proposal, not started.

This version replaces the first plan, which proposed a measurement study of what solver-checked agreement misses. The owner judged that study to be engineering more than research. The first plan is in this file's history at commit `7608a31`; its two findings survive here as motivation.

## Verdict

There is a method paper here with a statistical guarantee. Its novelty margin is narrow, and the part that would make it a main-track paper is unproven.

- **The paper.** A way to turn several LLM formalizations of a policy into a procedure that either decides a case or hands it to a person, with a distribution-free bound on the share of cases it decides wrongly.
- **Why it is research.** It has a guarantee, a new quantity to control, and a learning problem (which candidate readings to keep) that determines how useful the guarantee is.
- **Novelty.** Partly done. Each half exists as a preprint from November 2026; no work found joins them or abstains per case. A conformal text-to-SQL paper was rejected at ICLR 2027 for limited novelty and for showing its guarantee mainly on one dataset.
- **Evidence without annotators.** The evaluation uses only open data whose gold was written by people: production policy libraries with prose descriptions, formal rules and pass/fail cases, and an ambiguity benchmark with human-written readings. Nothing in the plan needs an annotator, an adjudicator or private data.
- **Plan of record.** A preprint as early as the evidence allows, then ICML 2028 (deadline projected for late January 2028) at about 30 focused hours a week. That date is met only if the effort estimates land in their lower three fifths.
- **What decides it.** Four gates. The first is a desk check of about a month; the second is a kill test on real model output.

The plan was checked eight ways, the last an independent review whose findings are in [Check 8](#check-8-what-the-review-changed).

## How to read the evidence labels

| Label | Meaning |
| --- | --- |
| **run** | Executed on 2026-12-20; scripts and outputs are in [`research/agreement_smoke`](research/agreement_smoke/README.md) |
| **simulated** | Executed on 2026-12-20 with a noise model in place of a language model |
| **repo** | Counted in a clone of the named repository on 2026-12-20 |
| **fetched** | Read on the official page or primary source on 2026-12-20 |
| **full text**, **abstract**, **snippet** | How much of a paper was read. Full texts were read through a tool that summarises, not verbatim |
| **projected** | The call is not published; extrapolated from the previous edition |
| **estimate** | My own estimate, with no precedent behind it |
| **hypothesis** | Suggested by a small run; not established |

## The paper

### The problem

An LLM can translate a policy statement into a formula, and a solver can prove what follows from the formula. Nothing proves the formula says what the statement means. Current practice samples several formalizations and trusts them when a solver proves them equivalent. The first plan identified two ways that fails:

1. **Agreed and wrong.** All the formalizations are equivalent and none matches the text.
2. **Agreed on one reading.** The text has two defensible readings and every formalization picks the same one.

Methods that attach a statistical guarantee to this step accept or refuse the whole statement.

### The idea

Keep a set of readings, and decide per case.

1. **Candidates.** Sample formalizations from several models and add structural variants of each: a different attachment, a different scope for an exception, a strict bound in place of a non-strict one.
2. **Readings.** Group the candidates into classes a solver proves equivalent. Each class is one reading.
3. **Nested sets.** Score the readings and order them, so that a single number says how many are kept.
4. **Calibration.** On policies with known gold, choose that number so that the share of cases answered wrongly is at most α.
5. **Decision.** For a new policy, the solver computes the region of cases on which every kept reading gives the same decision. Inside it, answer. Outside it, abstain and show a person the case and the readings that disagree.

```mermaid
flowchart TD
    T[Policy statement] --> F[Formalize several times,<br/>several models]
    V[Typed vocabulary] --> F
    F --> E[Add structural variants<br/>of each output]
    E --> Q[Group into readings<br/>by solver equivalence]
    Q --> S[Score the readings and<br/>nest them into sets]
    G[Calibration policies<br/>with human-written gold] --> K[Risk control chooses<br/>how many readings to keep]
    S --> K
    K --> R[Calibrated set of readings]
    R --> C[Solver compiles the region<br/>where all kept readings agree]
    C --> D{New case:<br/>inside the region?}
    D -- yes --> A([Answer])
    D -- no --> H([Abstain. A person sees the case<br/>and the readings that disagree])
```

The bound is on the two outcomes together: for a new policy and a new case, the probability of answering and being wrong is at most α.

### The guarantee

Take calibration policies with gold and one new policy, exchangeable with them. For each policy fix a distribution over cases. For a set of readings, the loss is the probability that a case falls where all kept readings agree and their shared decision differs from gold. Gold may be a formula or a set of cases with correct outcomes; the loss needs only the second.

Adding a reading can only shrink the region where all agree, and it cannot change the decision on what remains. So the loss never increases as the set grows. One extra level is added at the top that refuses every case, with loss zero. Those are the conditions of conformal risk control (Angelopoulos et al.). Choosing the smallest level whose calibration loss, inflated by one extra worst-case policy, is at most α gives the bound stated above.

Conditions and limits, each to be written into the paper:

- **Everything that builds the sets is fixed first.** The prompts, model versions, expander, scoring rule and α must be chosen without using the calibration or test policies. A score trained on overlapping data, or the best of several scores picked on the calibration set, voids the bound.
- **It is joint, not conditional.** It bounds "answered and wrong". It does not bound the error rate among answered cases.
- **It is an average.** It holds over the draw of calibration policies and the new policy, not for each policy separately. On a single split the test risk can exceed α.
- **It is relative to the gold.** If the gold is wrong or encodes one reading of an ambiguous text, the bound inherits that. One study of text-to-SQL calibration reports a nominal 10% becoming 17 to 20 points of risk under expert relabelling ([2609.25938](https://arxiv.org/abs/2609.25938), **abstract**).
- **It depends on the case distribution.** If deployed cases are, for every policy, at most ρ times as likely as under the calibration distribution and never fall outside its support, the bound becomes ρα. Otherwise there is no bound. A strict bound and a non-strict one differ only at a single value, which a continuous distribution never draws.
- **It needs exchangeability.** Policies from the same document are not independent, so splits are made by document. A change of domain, or a model updated after calibration, voids the bound.

The theorem is short: an existing result applied to a new loss. The research weight is in C2 and C3.

### Claims

| # | Claim | Kind | Priority |
| --- | --- | --- | --- |
| C1 | The "answered and wrong" loss over nested sets of readings is monotone, so risk control bounds it at α for any scoring rule and any source of candidates fixed before calibration. The same holds when an answer must be right under every admissible reading. | Theory | Must have |
| C2 | Structural expansion with a learned score, ordered by how much each reading shrinks the agreed region, answers more cases at the same α than sets ranked by sample frequency. | Method | Must have; this decides whether the paper is main-track |
| C3 | At the same α, deciding per case answers more than accepting or refusing whole policies, when α is below the error of a single formalization. | Empirical | Must have |
| C4 | Measured behaviour under a change of policy library, gold noise, calibration-set size and a mismatched case distribution, with the size of each violation. | Robustness | Must have; reviewers of comparable papers asked for it |

### What the paper is not

- **Not the compiler.** No Lean proofs of a compiler, no DMN emitters, no certified execution. The paper supplies what a verified compiler cannot: a statement about the step from text to formula.
- **Not built on the existing extraction pipeline.** The pipeline refuses too much to be the instrument: 47 of 65 mortgage rules and 18 of 88 mobile-privacy rules compile on the committed fixtures, and the statute pilot compiled 0 of 9 rules as shipped ([`research/pilot`](research/pilot/README.md)).
- **Not a detector of ambiguity.** It does not label a text ambiguous. It abstains on the cases where readings differ, whatever the cause.
- **Not evaluated on private policy sets.** Company policy documents have no formal gold and no labelled cases, cannot be released, and so cannot be reproduced. They are not used.

### Position against the closest work

| Work | What it did | What it left open |
| --- | --- | --- |
| NL2RCtrl, Bayat and Jungers ([2611.20748](https://arxiv.org/abs/2611.20748), **full text**) | Samples temporal-logic candidates, groups them by equivalence, uses risk control to bound "issued and violates intent" | Accepts or refuses a whole requirement, and is reported to refuse everything at α = 0.10 on its case study. One-sided sets, binary loss, one model |
| Safe Autoformalization, Acar and Goldweber ([2611.31571](https://arxiv.org/abs/2611.31571), **full text**) | Brackets the intended formula between a sufficient and a necessary one; proves every case is certified one way, the other, or in an "ambiguity residue" | No statistical guarantee; depends on an LLM entailment check observed wrong three times; the residue is never measured or used to abstain |
| ConformalNL2LTL ([2504.21022](https://arxiv.org/abs/2504.21022), **full text**) | Conformal sets containing the correct formula with probability 1 − α | Sets are merged by embedding similarity, not by a solver; nothing per case. Not accepted at any venue found |
| SCP-NL2TL ([2608.05439](https://arxiv.org/abs/2608.05439), **full text**) | Risk-controlled accept or abstain on one formula | Rejects sets on the grounds that a planner needs one formula |
| Feasibility-aware coverage ([2603.22966](https://arxiv.org/abs/2603.22966), **full text**) | Defines the lowest risk level reachable when no sample is correct | It already covers "the right reading was never sampled", so that is not a contribution here |
| Bortolotti et al. ([2610.01519](https://arxiv.org/abs/2610.01519), **full text**) | Scores LLM formulas against gold by model counting | Evaluation only. Counting as a graded score is not a contribution here |
| Fushimi et al. ([2603.28426](https://arxiv.org/abs/2603.28426), **abstract**) | Outputs a scored set of candidate temporal-logic formulas for ambiguous instructions | No guarantee stated |
| El-Yaniv and Wiener, 2010 (**snippet**) | Abstain where a version space disagrees | The classical ancestor. No language model, no calibration of an incomplete hypothesis set |

A reviewer's short form of the objection is "NL2RCtrl plus Safe Autoformalization". The answer has to be C2 and C3 with evidence, not the theorem.

## Feasibility checks

| # | Question | How | Result |
| --- | --- | --- | --- |
| 1 | Can a real solver decide this repository's rules? | Existing IR translated to Z3 5.5.0 on the committed fixtures (**run**) | Yes |
| 2 | Does formalize-then-compare work on model output? | 24 provisions, five model runs, scored by Z3 (**run**) | Yes |
| 3 | Does deciding per case help on that data? | Agreed region of the five outputs, with and without structural variants (**run**) | Yes, with a cost that defines C2 |
| 4 | Is the calibration valid, and does it separate from whole-policy rules? | 1,500 random formulas under a noise model, 200 random splits, four seeds (**simulated**) | Bound held; separation only below the single-reading error, and only with the expander |
| 5 | Is the idea open? | Two adversarial prior-work searches | Partly done; narrow |
| 6 | Is there open gold written by people? | Four research passes; about thirty repositories cloned and counted | Yes for policy and for ambiguity; not for ambiguous policy text |
| 7 | Do the deadlines fit? | Official calls (**fetched**; later ones **projected**) | ICML 2027 and NeurIPS 2027 do not |
| 8 | Is this plan sound? | Independent review of the previous revision, with every script re-run and all arithmetic recomputed | Three blocking faults, fixed here |

### Checks 1 and 2

Unchanged from the first plan; full tables are in [`research/agreement_smoke`](research/agreement_smoke/README.md). The solver decides the fixture rules in about 0.2 ms per query. On 24 invented provisions, 79 of 80 outputs on unambiguous text were correct. On the 8 planted ambiguities the five outputs were all equivalent in 5, split between readings in 2, and in 1 four chose one reading while the fifth matched none.

### Check 3: deciding per case (**run**)

Error on ambiguous text is given two ways: averaged over the gold readings, and counting a case as wrong if the answer differs from any gold reading.

| Set of readings | Gold readings in the set | Cases answered, clear text | Cases answered, ambiguous text | Answered and wrong, ambiguous text (averaged / any reading) |
| --- | --- | --- | --- | --- |
| The five model outputs | 26 of 34 | 99.1% | 88.4% | 4.41% / 8.82% |
| Plus every structural variant one rewrite away | 33 of 34 | 66.2% | 63.5% | 0.00% / 0.00% |
| Plus variants two rewrites away | 34 of 34 | 44.6% | 50.8% | 0.00% / 0.00% |
| The gold readings themselves (reference) | 34 of 34 | 100% | 81.6% | 0.00% / 0.00% |

All of the following are **hypotheses** at this size.

- **Model samples miss readings.** On the ambiguous provisions 10 of 18 planted readings appear among the outputs, so the agreed region still contains wrong answers.
- **Blind expansion removes the errors and over-abstains.** It refuses a third of cases even on clear text.
- **The distance between the second row and the last is C2.** A score that keeps the variants that are real readings of this text, and drops the rest, would close it.

Two cautions. The expander was written from the same three variant families used to plant the ambiguities, so its recovery of them is circular. And the only two wrong outputs in the five runs were an omitted and an added test, which no structural variant produces.

### Check 4: the calibration (**simulated**)

Gold formulas were drawn at random. In 15% of policies all five simulated samples share a wrong reading, and each sample independently strays with probability 15%. Of the wrong readings, 60% are structural rewrites the expander can undo and 40% are added, dropped or changed tests it cannot. The top reading alone is wrong on 2.35% of cases.

Two policies decide per case, without and with the expander. Two answer or refuse a whole policy: by the vote share of its top reading, and with the same readings the per-case policy has.

| α | Policy | Mean risk on test policies | Cases answered | Splits where it refuses everything |
| --- | --- | --- | --- | --- |
| 0.01 | Per case, sampled readings | 0.0000 | 0.0% | 200 of 200 |
| 0.01 | Per case, with variants | 0.0032 | 38.6% | 56 of 200 |
| 0.01 | Whole policy, vote share | 0.0012 | 5.9% | 174 of 200 |
| 0.01 | Whole policy, same readings | 0.0041 | 15.0% | 0 of 200 |
| 0.02 | Per case, sampled readings | 0.0066 | 30.5% | 133 of 200 |
| 0.02 | Per case, with variants | 0.0088 | 64.9% | 0 of 200 |
| 0.02 | Whole policy, vote share | 0.0107 | 51.6% | 4 of 200 |
| 0.02 | Whole policy, same readings | 0.0114 | 47.7% | 0 of 200 |
| 0.05 | All four | 0.0234 to 0.0238 | 100% | 0 of 200 |

- **The mean risk stayed at or below α** in every row and with three other seeds. The code asserts the loss is monotone for every simulated policy.
- **Deciding per case helps only with the expander.** On sampled readings alone it answers less than refusing whole policies.
- **The gain is moderate against a fair baseline.** Over four seeds at α = 0.02, the per-case policy with variants answers 56% to 66% of cases and the better whole-policy rule 39% to 52%.
- **Nothing separates above the single-reading error.** At α = 0.05 every policy answers everything. Gates are therefore set at an α below the measured error of one formalization.
- **It is a noise model with rates chosen by hand.** With every error inside the expander's reach the per-case policy looked far better, which is what the first version of this check showed and the review caught.

### Check 5: prior work

Two searches were run to show the idea had been done. The table above is their result for this idea. For the alternatives considered:

| Alternative | Finding | Decision |
| --- | --- | --- |
| Asking a person the fewest solver-chosen questions | The pipeline exists for SQL (APEL, [2205.12422](https://arxiv.org/abs/2205.12422)) and program synthesis (Ji et al., PLDI 2020). Only the case where the right reading is missing from the candidates is open | A later paper |
| Training a model to output every reading | Published for SQL with a recall and precision reward (Saparina and Lapata, [2511.10453](https://arxiv.org/abs/2511.10453)) | Dropped |
| A theory of when agreement can detect ambiguity | Error floors for correlated committees exist in generic form ([2607.23931](https://arxiv.org/abs/2607.23931)) | Motivation only |

### Check 6: open gold written by people

The full survey is in [`reports/human-written-formal-policy-datasets.md`](reports/human-written-formal-policy-datasets.md). Its three findings for this plan:

- **Production policy libraries are usable gold with no annotators.** Engineers wrote a prose description, a formal policy and labelled pass/fail cases, under permissive licences. No peer-reviewed benchmark was found that uses them this way; the security and software-engineering venues were not searched systematically.
- **One ambiguity benchmark has human-written readings.** AMBROSIA is the only sizeable one. No policy, legal or requirements corpus with human-written sets of readings was found.
- **Several sources that look like gold are not.** CedarBench's text was rewritten by an LLM. DeonticBench's reference programs are LLM-generated. PolicyEngine and one Dutch machine-law project are LLM-assisted at their current versions.

The survey recommends a wider suite than the core paper here, adding statutes and government rule text; those are in the full paper's scope below. Its closing suggestion of NeurIPS 2027 does not fit the effort estimated in this plan.

### Check 8: what the review changed

| Finding | Change |
| --- | --- |
| The simulation's errors were all ones the expander could undo, and its baseline lacked the expander's information | Errors outside the expander's reach added; a no-expander row and a same-information baseline added; results restated |
| Gates tested at an α where no policy can separate | Each gate's α is set below the measured single-formalization error, by a rule fixed before the run |
| The first gate was not decidable and not budgeted | Split into a desk check and a kill test with a fully specified rule; effort recomputed |
| The guarantee's conditions were incomplete | Section rewritten: fixed-in-advance requirement, explicit refuse-all level, document-level splits, conditions for ρα |
| The schedule contradicted itself on what the preprint contains | Preprint follows the kill test and excludes the learned score |
| "All five chose the same reading on 6 of 8" was wrong | Corrected to 5 of 8, with the sixth described |
| Unhedged statements about prior work and the simulation | Reworded |

## Data

The evaluation suite uses existing public data with existing labels. That is the norm in accepted papers on calibrated methods for structured output, which typically use two or three datasets and one to five models.

| Tier | Source | Size | Gold, and who wrote it | Licence |
| --- | --- | --- | --- | --- |
| P1, policy with shipped cases | [Kyverno policies](https://github.com/kyverno/policies), release 1.13 snapshot of September 2024 | 358 validation policies, 303 of them with tests; 1,689 passing and 1,650 failing resources (**repo**) | A description, a policy and pass and fail fixtures, all written by the policy authors | Apache-2.0 |
| P2, policy with gold formulas | [Azure built-in policy definitions](https://github.com/Azure/azure-policy) | 718 active audit or deny policies; 458 are plain field conditions (**repo**) | The rule itself, written by the vendor's engineers. No cases ship, so cases are generated and decided by that rule | MIT |
| A, ambiguity | [AMBROSIA](https://ambrosia-benchmark.github.io/) | 1,277 ambiguous questions, 2,965 interpretations, 846 databases | Questions and interpretations written by recruited participants | CC BY 4.0; download is password-gated, with a request not to re-upload |
| S, controlled | Formulas sampled from the grammar and rendered to text | 1,000 | Exact, by construction | — |

Headline results are on tier P1, where every part of the gold was written by people and nothing is added by this project. Tier P2 is the one source whose gold is already a Boolean combination of typed comparisons, so it is where the solver-compiled region is exact; its cases are computed from a human-written rule, and the paper labels them so. Tier S is for controlled analysis only. An area chair for a synthetic ambiguity benchmark called the authors' defence of synthetic data unconvincing, so no headline number rests on it.

### Added for the full paper

| Source | Size | Why it is not in the core |
| --- | --- | --- |
| [AWS CloudFormation Guard rules](https://github.com/aws-cloudformation/aws-guard-rules-registry) | 209 rules, 193 with tests; 366 passing and 576 failing cases (**repo**) | A second library with shipped cases, for a different cloud. Dormant since March 2024; one-line descriptions need the accompanying scenario text |
| Kubernetes Pod Security Standards | 20 checks; 4,841 fixtures (**repo**) | Four projects implement it independently, so agreement between human implementations estimates gold quality |
| Dutch environmental-permit decision models | 95 production models, about 66 rules each | Real law, nearly pure conditions, used as gold at ICAIL 2026. Dutch; upstream licence unstated |
| [SARA](https://nlp.jhu.edu/law/sara_v3/) v3.1 | 9 US tax sections; 376 cases with structured facts and gold outcomes | Real statutes, recognised by reviewers. Needs arithmetic, dates and events; nine sections only |
| ShARC | 948 government rule snippets with crowd-labelled yes or no answers | Many distinct rule texts, CC BY-SA 3.0. Cases are free text, so facts must be extracted first |
| [AmbiQT](https://github.com/testzer0/AmbiQT) | 3,046 questions, two SQL readings each | Readings were generated by rules and a chat model, so it is a secondary check |

### Safeguards

- **Dated snapshots.** No library records who wrote each item, and several now show AI-assistant activity. Every library is pinned to a dated commit, and results are repeated on Kyverno's September 2022 release (191 policies), which predates ChatGPT.
- **Parameters supplied.** Some descriptions say "the specified range" where the policy hard-codes 5000 to 6000. Parameter values are given with the description, and the count of such policies is reported.
- **Vocabulary without leakage.** The typed vocabulary given to the formalizer is every field of the resource type, not the fields the gold rule happens to use.
- **Description quality reported.** Some descriptions do not determine their policy. This is real underspecification and is what the method should abstain on. The paper reports results by description length and for the subset a fixed rule marks as fully specified.
- **Splits by source document or policy family**, not by item.
- **Case distribution stated.** Tier P1 uses the shipped fixtures. Tier P2 uses random cases plus solver-generated cases at every threshold of the gold rule, fixed before the run. Tier A uses the rows of the supplied databases.
- **Contamination reported.** All of this data is public and may be in training sets. Results are given per model release date, and tier S serves as an unseen control.

### Known obstacles

- **Policy libraries quantify over lists.** A Kubernetes rule often says "every container". The formula language needs bounded quantifiers over list elements, which the smoke-test grammar lacks.
- **67 Kyverno policies need external data** and are excluded, with the count reported.
- **AMBROSIA is SQL.** Equivalence is decided by running queries, the databases are LLM-generated with few rows, and per-row decisions are undefined for aggregate queries, which are excluded and counted.
- **No ambiguous policy text with human-confirmed readings exists in the open.** The paper says so. Ambiguity is tested on AMBROSIA and tier S, and underspecification on real policy descriptions.
- **Task format.** The smoke test supplied each decision's definition, which real descriptions do not.

### Sample sizes (**estimate**)

| Quantity | n | Effect |
| --- | --- | --- |
| Calibration set, tier P1 | 100 of 303 | The correction term in risk control is 1/(n+1), about 0.010 |
| Calibration set, tier P2 | 150 of 458 | About 0.007 |
| Score training | A third of each tier, disjoint from calibration and test | Required by the guarantee |
| Difference in cases answered | Paired on test policies | Paired bootstrap interval, resampling policy families |

## Experiments

| Element | Design |
| --- | --- |
| Models | At least four from at least three providers, including one open-weight model; exact dated versions pinned |
| Candidates | Five samples per model, spread over three prompt wordings, because the pipeline client drops `temperature` for reasoning models |
| Scores compared | Sample frequency; model-stated plausibility; round-trip check (verbalize the formula, test entailment against the text); a learned combination; the same with region-aware ordering |
| Baselines | Whole-policy accept or abstain by vote share, and with the same readings as the per-case method, both under the same risk control; one-sided conjunction of top classes (NL2RCtrl); single-formula risk control (SCP-NL2TL); sufficient and necessary bracket without calibration (Safe Autoformalization); majority vote and a single model with no guarantee. Reimplemented from public descriptions, which the paper states |
| Choice of α | Half and a quarter of the measured share of cases one formalization gets wrong on the calibration split, fixed before any comparison |
| Metrics | Test risk against α; share of cases answered; both by tier, by description length and by model |
| Robustness | Calibrate on one library and test on another; vary the calibration-set size; flip a controlled share of gold labels; change the case distribution |
| Protocol | Splits, prompts, expander and gate rules merged in their own pull request before any full run |
| Stability | All main runs inside one four-week window; every model output cached |

Scale (**estimate**): about 95,000 model calls. Candidates are 2,661 policies (303 + 458 + 900 from AMBROSIA + 1,000 synthetic) by four models by five samples, about 53,000. Round-trip features are two calls for each of about eight readings on 1,500 policies, about 24,000. Baselines about 16,000. Token volume is not estimated; the kill test measures tokens per policy so the runs can be priced.

## What has to be built

New code goes in a package under `research/`, one pull request per row. None of it blocks on changing [`utils/lexec_ir.py`](utils/lexec_ir.py).

| Package | Work | Effort (**estimate**, person-weeks) |
| --- | --- | --- |
| WP0 | Desk check: prior-work search including ICLR 2027 submissions, five papers read verbatim, proof written, the monotonicity lemma mechanised in Lean, gate rules registered | 1.5–2.5 |
| WP1 | Formula language and solver core: typed fields over records, bounded quantifiers over lists, Z3 and cvc5, equivalence, the agreed region, a reference interpreter | 2.5–4 |
| WP2 | Case distributions and region measure | 1–1.5 |
| WP3 | Harness: several models and samples, clustering by equivalence, token logging; a third provider in [`utils/llm_client.py`](utils/llm_client.py) | 1.5–2.5 |
| WP4 | Reading expander: variant families, including added and dropped tests | 2–3 |
| WP5 | Scores and nested sets: features, learned score, region-aware ordering | 2–3 |
| WP6 | Calibration code and validity tests | 1–1.5 |
| WP7a | Tier P2 adapter: rule JSON to the core, field aliases to a typed vocabulary, case generation | 2–3 |
| WP7b | Tier P1 adapter: resources as cases, shipped pass and fail labels | 2–3 |
| WP7c | Tier A adapter: execution-based equivalence, per-row decisions | 2–3 |
| WP7d | Tier S generator | 1.5–2.5 |
| WP7e | One legal or government-rule source, chosen by a census of the Dutch models, SARA and ShARC | 3–5 |
| WP7f | Guard rules, Pod Security cross-check, AmbiQT | 2–3 |
| WP8 | Baselines | 2–3 |
| WP9 | Runs and analysis, including robustness | 2.5–3.5 |
| WP10 | Writing, proof appendix, reproduction package, snapshot manifest | 3–4 |

| Scope | Packages | Person-weeks | With 20% contingency |
| --- | --- | --- | --- |
| Full paper | All | 31.5–48 | 38–58 |
| Core paper | All except WP7e and WP7f | 26.5–40 | 32–48 |
| Preprint | WP0, WP2, WP6, WP7a; reduced WP1, WP3, WP4, WP7d, WP8, WP9, WP10; a slice of WP7b or WP7c | 13.5–21 | 16–25 |
| Kill test | WP0; a 150-policy slice of WP7a; a provider harness; the existing throwaway scripts | 5.5–7.5 | 6.6–9 |

A person-week is about 40 focused hours. The contingency covers review and merge time for each pull request. Coding agents may shorten WP1 to WP8; that is not quantified, and analysis and writing do not compress. No allowance is made for holidays.

## Gates and timeline

```mermaid
flowchart TD
    G0{G0 desk check:<br/>still open, proof written,<br/>rules registered}
    G0 -- fail --> X0([Stop or reposition])
    G0 -- pass --> K[Kill test on 150 real policies<br/>with the throwaway scripts]
    K --> G1{G1: per-case answers<br/>10 points more than the<br/>better whole-policy rule}
    G1 -- fail --> X1([Stop, or return to the<br/>measurement plan])
    G1 -- pass --> P[Preprint: theorem, Azure policies,<br/>one more real slice]
    P --> B1[Build the learned score]
    B1 --> G2{G2: learned score beats<br/>sample frequency}
    G2 -- fail --> X2([Shorter calibration paper,<br/>workshop or journal])
    G2 -- pass --> B2[Second library, AMBROSIA,<br/>baselines, robustness runs]
    B2 --> G3{G3: bound holds and the gain<br/>persists across libraries}
    G3 -- fail --> X3([Claims limited to text like<br/>the calibration text])
    G3 -- pass --> C[Core paper: ICML 2028]
    C --> F[Full paper adds a legal source<br/>and a third library]
```

### Gates

Every gate uses the same α rule: half the share of cases that the best single model's top reading gets wrong on the calibration split, computed before any policy is compared.

| Gate | Must be finished first | Test | If it fails |
| --- | --- | --- | --- |
| G0 | WP0 | A search of ICLR 2027 submissions and arXiv finds no work that calibrates a per-case region for formalization. The proof is written and the lemma is mechanised. The G1 rule below is merged before any model call | Prior work found: stop or reposition |
| G1 | 150 Azure plain-condition policies drawn with a fixed seed; 200 generated cases each; two providers, five samples each; structural variants ordered by sample frequency; both whole-policy baselines | Over 200 splits into 75 calibration and 75 test policies, the per-case policy answers at least 10 points more cases than the better whole-policy rule, and the 95% paired bootstrap interval over policies excludes zero | Stop, or return to the measurement plan. If the single-reading error is under 1%, there is nothing to separate: repeat once on the Kyverno slice, then stop |
| G2 | WP1 to WP6, WP7a, WP7d | On test policies from tiers P2 and S, the learned score with region-aware ordering answers at least 10 points more cases than frequency ordering over the same candidates, with the paired bootstrap interval excluding zero. The score is trained on a disjoint split | The method is risk control on structural variants. That is a shorter paper for a workshop or journal |
| G3 | WP7b, WP7c, WP8, WP9 | On tiers P1 and A, the bootstrap 95% interval for test risk, resampling policy families, contains or lies below α. On at least one of them the per-case gain over the best whole-policy baseline is at least 10 points with an interval excluding zero. Calibrating on P2 and testing on P1 is reported whatever it shows | Claims are limited to text like the calibration text, and the paper says so |

### Dates by capacity (**estimate**)

Cumulative effort includes the contingency. Dates use the upper end of each range, counted from 21 December 2026.

| Milestone | Cumulative person-weeks | At 40 hours a week | At 30 hours a week | At 20 hours a week |
| --- | --- | --- | --- | --- |
| G0 | 1.8–3 | 11 Jan 2027 | 18 Jan 2027 | 1 Feb 2027 |
| G1 | 6.6–9 | 22 Feb 2027 | 15 Mar 2027 | 26 Apr 2027 |
| Preprint ready | 16–25 | 12 Apr to 14 Jun 2027 | 20 May to 12 Aug 2027 | 2 Aug to 6 Dec 2027 |
| G2 | 22–35 | 23 Aug 2027 | 13 Nov 2027 | 24 Apr 2028 |
| G3 | 28–43 | 18 Oct 2027 | 27 Jan 2028 | 14 Aug 2028 |
| Core paper ready | 32–48 | 2 Aug to 22 Nov 2027 | 16 Oct 2027 to 13 Mar 2028 | 13 Mar to 23 Oct 2028 |
| Full paper ready | 38–58 | 13 Sep 2027 to 31 Jan 2028 | 11 Dec 2027 to 15 Jun 2028 | 5 Jun 2028 to 12 Mar 2029 |

### What that means for venues

| Hours a week | Preprint | ICLR 2028, projected late Sep 2027 | ICML 2028, projected late Jan 2028 |
| --- | --- | --- | --- |
| 40 | April to June 2027 | Core paper, if estimates land in their lower two fifths | Core paper |
| 30 | May to August 2027 | No | Core paper, if estimates land in their lower three fifths |
| 20 | August to December 2027 | No | No |

For a single author the hours are that person's. Where a row says no, the fallbacks are TMLR, which has a journal-to-conference route, and the conference deadlines after January 2028, which are not projected here.

### Cut order

1. WP7e and WP7f. Both are already outside the core paper.
2. The label-noise and case-distribution runs, keeping the cross-library and calibration-size runs.
3. Region-aware ordering, keeping the learned score.
4. Tier A, which removes the ambiguity result on human-written readings and leaves it on tier S alone. This weakens the paper materially.

### Venue facts (**fetched** unless marked)

| Venue | Dates | Constraint |
| --- | --- | --- |
| ICML 2027 | Abstract 14 Jan, paper 22 Jan 2027 ([call](https://icml.cc/Conferences/2027/CallForPapers)) | Not targeted |
| NeurIPS 2027 | No call; early May **projected** from 2026 | Not targeted. Its Evaluations & Datasets track requires bundled datasets to meet accessibility rules, which collides with AMBROSIA's no-re-upload request; a main-track submission avoids that |
| ICLR 2028 | Mid to late September 2027, **projected** | — |
| ICML 2028 | Late January 2028, **projected** | In 2027, an author who is not an eligible reciprocal reviewer may be on at most two papers, and on one paper with no eligible reviewer among its authors; the rule may carry over |
| TMLR | Rolling | The fallback if a deadline is missed |

No page read forbids evaluating on a dataset that may not be redistributed. NeurIPS asks that licences of existing assets be respected and stated, and that results with closed models have some path to verification.

## What reviewers of comparable papers asked for

From public reviews of 28 submissions on calibrated or selective methods for structured output (reviews were read through a keyword filter, meta-reviews in full).

| Objection | How this plan answers it |
| --- | --- |
| Too few datasets or a single domain | Two policy libraries from different platforms and an ambiguity benchmark in the core paper; a third library and a legal source in the full paper |
| Synthetic data only | Tier S is a control; headline results are on human-written gold |
| One model, or closed models only | At least four models, one open-weight |
| No simple baselines | Majority vote, a single model, and two whole-policy rules under the same calibration |
| Exchangeability asserted, not tested | Cross-library calibration and document-level splits (C4) |
| Calibration labels are costly | Calibration uses shipped pass and fail cases; the calibration-size run shows how few are needed |
| Label noise | Pod Security cross-check and noise injection |
| Limited novelty, in the one closely related rejection | C2 and C3; decided at G2 |

## Resources

The plan assumes one person and no annotators.

- **Proof checking.** With no second reader, the monotonicity lemma is mechanised in Lean and the risk-control theorem is cited, not re-proved.
- **API access to at least three providers**, and the means to run one open-weight model.
- **A budget ceiling**, set after the kill test measures tokens per policy. No dollar figure is given in this plan.
- **A co-author is recommended, not assumed.** One who works on conformal prediction would help position the paper, and the reviewer-eligibility rule above may limit a single author who is not an eligible reviewer.

## Risks

| Risk | Likelihood | Response |
| --- | --- | --- |
| The learned score cannot tell real readings from spurious variants | High. It is close to the original formalization problem | G2. The method then falls back to blind expansion, which stays valid and answers less |
| The per-case gain appears only in simulation | High | G1 tests it on real policies and real model output before the build |
| Real model errors are added or omitted tests, outside structural variants | Medium to high; both wrong outputs in the smoke test were of this kind | The expander includes test-level variants; calibration then abstains more, and the answered share is reported |
| Another group publishes the combination first | High. The two closest papers appeared within a month of each other, and this plan is in a public repository | G0 and G1 early; preprint after G1 |
| The theorem is judged a corollary and the paper incremental | High unless C2 is strong | G2 decides main track or not |
| Single-formalization error on policy descriptions is too low for anything to separate | Medium | G1's stop condition; Kyverno as the harder slice |
| Descriptions do not determine their policies, so "wrong" partly means "underspecified" | Medium | Reported by description quality; this is also the case the method is for |
| The case distribution is a free choice that drives both risk and gain | Medium | Fixed before each run and varied in C4 |
| Models have seen the public libraries | Medium | Dated snapshots, results by model release date, tier S as a control |
| A pinned model is retired mid-study | Medium | One run window; cached outputs |

## The first month

1. Search ICLR 2027 submissions on OpenReview, now public, for conformal or risk-controlled formalization, semantic parsing and policy synthesis.
2. Read NL2RCtrl, Safe Autoformalization, SCP-NL2TL, ConformalNL2LTL and the feasibility-aware coverage paper verbatim. Write one paragraph each on what is guaranteed and for what unit.
3. Write the proof of C1 in full, including the multi-reading variant and the case-distribution bound. Mechanise the monotonicity lemma.
4. Pin the Azure snapshot, draw the 150 policies, and write the adapter for plain field conditions.
5. Merge the G1 rule in its own pull request.
6. Run the kill test through provider APIs and apply the rule.

## Decisions needed from the owner

- **Capacity.** Hours a week, which selects a row in the venue table.
- **Budget.** A ceiling for model calls, after the kill test.
- **Preprint timing.** Whether to post after G1 with the structural expander only, which claims priority earlier and shows less.
- **Visibility.** Whether this plan should stay in a public repository while the idea is unpublished.
- **Co-author.** Whether to look for one.

## After this paper

- **Clarifying questions over the abstention region.** When the procedure abstains, a solver can synthesize the case that best separates the remaining readings and ask a person. The open part is what to do when the right reading is not among the candidates.
- **A benchmark paper** from the policy libraries, since none was found that uses them.
- **The measurement study** from the first plan, as a shorter companion.
- **Verified compiler.** The mechanized IR and proved encoder, for a formal-methods venue.

## Not verified

- **Prior work.** OpenReview could not be searched by the automated passes; it asked for human verification. Full texts were read through a summarising tool, some truncated. The statement that NL2RCtrl refuses everything at α = 0.10 comes from that reading. Several papers were read only as abstracts or snippets, as labelled.
- **The theorem.** The proof is sketched above and exercised in simulation. Nobody else has checked it.
- **The evidence.** Check 3 is 24 invented provisions formalized by one model family. Check 4 uses a noise model. Neither shows the method works on real model output.
- **Data.** Library counts come from clones; nothing was executed, and no policy was translated to the core. Whether a description determines its policy was judged from about 30 pairs. Who wrote each library item is not recorded anywhere. AMBROSIA was not downloaded.
- **Reviewer evidence.** Reviews were filtered by keyword, and reviews for ICML 2023 and 2024 are not public.
- **Venues.** NeurIPS 2027, ICLR 2028 and ICML 2028 have no published calls.
- **Tooling.** The solver packages were not tested on Python 3.11, which CI uses.
- **Effort and scale.** Every person-week, hour and call count is my estimate.
- **The background survey** behind the first plan is `reports/policy-to-code-compiler-feasibility.md`. It is in pull request #180, which is open and unmerged, so the file is not on this branch.
