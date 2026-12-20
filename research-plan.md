# Research plan: a main-track paper from Policy Logic Forge

Written 2026-12-20. Status: proposal, not started.

## Verdict

A machine-learning paper is plausible from this project, but it is not a paper about the compiler, and whether its claims hold is decided by experiments that have not been run.

- **The paper.** A measurement of what solver-checked agreement between LLM formalizations misses on policy text, a method that recovers part of it, and a benchmark others can run.
- **Plan of record.** A main-track submission to ICML 2028 (deadline projected for late January 2028) at about 30 focused hours a week in total.
- **Earlier finish.** ICLR 2028 (projected late September 2027) is reachable only at about 40 hours a week and only if the effort estimates land in their lower half. It is not the plan.
- **First public result.** A workshop paper and preprint in mid 2027, to establish priority.
- **Not targeted.** ICML 2027 main track (papers due 22 January 2027) and NeurIPS 2027 (projected early May 2027). Neither fits the effort estimates below.
- **What decides it.** Four gates, each with a test that stops or redirects the work.

The plan was checked six ways before it was finalised; see [Feasibility checks](#feasibility-checks). The last check was an independent review of the first draft, which found the draft not feasible as written. This version incorporates its findings: later dates, one more work package, a redesigned second gate, and no NeurIPS 2027 target.

## How to read the evidence labels

| Label | Meaning |
| --- | --- |
| **run** | Executed on 2026-12-20; scripts and outputs are in [`research/agreement_smoke`](research/agreement_smoke/README.md) |
| **fetched** | Read on the official page or primary source on 2026-12-20 |
| **projected** | The call is not published; extrapolated from the previous edition |
| **abstract**, **snippet** | Only the abstract or a search-result summary was read |
| **estimate** | My own estimate, with no precedent behind it |
| **hypothesis** | Suggested by a small run; not established |

## The paper

### Thesis

Verification by agreement treats several LLM formalizations that an SMT solver proves equivalent as probably right. It has two strata it cannot see.

1. **Agreed and wrong.** All the formalizations are equivalent to each other and none matches what the text means.
2. **Agreed on one reading.** The text has two defensible readings and every formalization picks the same one, so nothing disagrees and no reviewer is asked.

Prior work has observed the first and named the second. Neither has been measured on policy text against gold written by someone else.

### Claims

| # | Claim | Kind | Priority |
| --- | --- | --- | --- |
| C1 | Among formalization sets a solver proves mutually equivalent, a measured share is not equivalent to independently written gold. Reported for same-model and cross-provider sets of equal size. | Measurement | Must have |
| C2 | On provisions with a structural ambiguity that human readers confirm, detection by disagreement has low recall, because models converge on one reading. | Measurement | Must have |
| C3 | Attribution by intervention separates three causes of disagreement (vocabulary defect, model error, textual ambiguity) and raises ambiguity recall at fixed precision over entropy thresholds and direct LLM classification. | Method | Needed for the full paper; without it the paper is measurement and benchmark |
| C4 | A typed vocabulary enforced by a type checker changes C1 and C2, compared with the same vocabulary only pasted into the prompt. | Ablation | Should have |

The interventions in C3 are: supply the typed vocabulary and see whether the disagreement disappears; compare resamples of one model with runs of different providers' models; rewrite the sentence along known ambiguity axes and see whether the formalization moves.

A third C4 arm with no vocabulary at all is not budgeted. Without a shared vocabulary a solver cannot compare a formalization with gold, so that arm would need a separate scoring method.

### What the paper is not

- **Not the compiler.** No Lean proofs, no DMN emitters, no certified execution. Those belong in a formal-methods paper and are not prerequisites.
- **Not built on the existing extraction pipeline.** The pipeline refuses too much to be the instrument: 47 of 65 mortgage rules and 18 of 88 mobile-privacy rules compile on the committed fixtures, and the statute pilot compiled 0 of 9 rules as shipped and 3 of 9 after an allowlist patch, with the rest failing on arithmetic and list types ([`research/pilot`](research/pilot/README.md)). The paper uses a small formula language of its own, shown in [`research/agreement_smoke/task.md`](research/agreement_smoke/task.md), with the same three-valued semantics. The pipeline can be evaluated as one system among several.
- **Not the version-equivalence benchmark.** That is a second paper; see [After this paper](#after-this-paper).

### Position against the closest work

The prior-work search found each claim open as stated and a close neighbour for each.

| Work | What it did | What it left open |
| --- | --- | --- |
| SIRNA, FMCAD 2026 ([2608.00396](https://arxiv.org/abs/2608.00396)) | Three translations, Z3 equivalence classes; reports cases "caused by a unanimous but incorrect autoformalization" | No rate as a result; no same-model versus cross-provider comparison; no mitigation |
| Acar and Goldweber ([2611.31571](https://arxiv.org/abs/2611.31571)) | Majority vote over equivalence clusters is unsafe in 5 of 20 adjudicated properties; proposes entailment-graph selection | Results cover properties where candidates disagree; one model |
| NoTB, MLCAD 2026 ([2608.21962](https://arxiv.org/abs/2608.21962)) | Error under equivalence-checked cross-family consensus: precision 94.7% with four families | Hardware, not text to logic; no error classes |
| Shen et al. ([2611.00340](https://arxiv.org/abs/2611.00340)) | 1,000 inputs over five structural ambiguity types with reference reading sets | Every input is ambiguous, so no detection precision; no policy text; no attribution |
| Kiro requirements analysis ([blog](https://kiro.dev/blog/deep-spec-analysis/)) | Triage by semantic-entropy thresholds | No evaluation; no vocabulary arm; no perturbation |
| CLUES ([2602.12015](https://arxiv.org/abs/2602.12015), abstract) | Splits text-to-SQL uncertainty into ambiguity and instability | Two-way; no solver; single model |
| VeriMed ([2605.13817](https://arxiv.org/abs/2605.13817)) | Flags 12 of 64 requirements by SMT disagreement among five samples | One model; no human labels; ambiguity not separated from error |
| Vernie and Grabmair ([2605.25186](https://arxiv.org/abs/2605.25186)) | Nine models on ten EU provisions, compared by SAT | No gold: "errors they share stay invisible" |

Limits of that search: OpenReview was not queried, so work under review at ICLR 2027 is a blind spot, and CLUES was read only as an abstract. Until G0 is done, "not yet measured" is a search result, not a fact.

## Feasibility checks

| # | Question | How | Result |
| --- | --- | --- | --- |
| 1 | Can a real solver decide this repository's rules? | Existing IR translated to Z3 5.5.0, run on the committed fixtures (**run**) | Yes |
| 2 | Does the formalize-then-compare loop work on model output? | 24 provisions, five independent model runs, scored by Z3 (**run**) | Yes; it also reshaped the claims |
| 3 | Are the claims still open? | Adversarial prior-work search (**fetched**, some **abstract**) | Open as stated; crowded |
| 4 | Does enough gold data exist? | Repositories, licences and APIs opened (**fetched**) | Partly; see [Benchmark](#benchmark) |
| 5 | Do the deadlines fit? | Official calls (**fetched**; later ones **projected**) | ICML 2027 and NeurIPS 2027 do not |
| 6 | Is the plan itself sound? | Independent review of the first draft, with its arithmetic recomputed and its repository claims re-run | Not as first written; revised |

### Check 1: the solver

Full table in [`research/agreement_smoke`](research/agreement_smoke/README.md). In short: the numeric query the current enumerator cannot decide returns `unsat`; on both fixture pairs the solver marks as different exactly the hand-edited rules that compile; rewrites that the structural diff reports as changes are proved equivalent; the median equivalence query takes about 0.2 ms.

It also reported that 7 of the 65 compiled fixture rules can never definitely fire. In the two inspected, the causes were an enum declared with a single allowed value and a multi-predicate exception lowered as separate defeaters. The other five are undiagnosed, and the translator itself is unvalidated.

Z3 and cvc5 1.5.0 install from wheels on Python 3.14. CI uses Python 3.11, which was not tested.

### Check 2: the loop

| Measure | Result |
| --- | --- |
| Outputs parsed and decided by the solver | 120 of 120 |
| Correct on the 16 unambiguous provisions | 79 of 80 |
| Unambiguous provisions where all five runs agree | 15 of 16, none wrong |
| Planted ambiguities where the runs split between readings | 2 of 8 |
| Planted ambiguities where all five runs chose the same reading | 6 of 8 |

This is 24 items written by the same model family that formalized them. It establishes that the loop runs. Beyond that it supports two hypotheses and no conclusions.

- **Hypothesis: short, clean provisions with a supplied vocabulary will not show the agreed-and-wrong stratum.** Zero wrong among 15 agreeing provisions is weak evidence; a true rate of 10% would produce it about one time in five. The plan still puts C1 on real text and on synthetic text made deliberately hard.
- **Hypothesis: models converge on one reading of an ambiguous provision.** Two splits in eight has an interval of roughly 3% to 65%. The provisions were not checked with human readers, so the reading every run chose may be the one ordinary usage supports. Gate G0 tests this across providers with human validation.

### Check 6: what the review changed

| Finding | Change |
| --- | --- |
| Three of four gates did not fit the plan's own effort estimates | Gates re-dated against a package table with 20% contingency |
| The only method claim had no work package and no labels for vocabulary defects | WP7 added; vocabulary defects planted in tier S |
| The method would be developed and scored on the same ambiguity axes | One axis held out; external validation on Shen et al.'s data if it is released |
| Planted ambiguity might be resolved by ordinary usage | Human forced-choice validation of planted items, budgeted as WP5b |
| Gold translated by the author is not fully independent, and gold encodes one reading | Every agreed-and-wrong case adjudicated; gold noise estimated on a sample |
| The second gate was nearly unfalsifiable | Redesigned with sample sizes and intervals |
| The NeurIPS 2027 stretch had no contingency | Dropped |
| The smoke test was stated as a result | Restated as hypotheses; scripts committed |

## Benchmark

| Tier | Source | Target size | Labels | Supports |
| --- | --- | --- | --- | --- |
| S, by construction | Typed rule sets sampled from the formula grammar, rendered to text; ambiguity planted along five axes; vocabulary defects planted; difficulty raised in steps | 1,500 provisions: about 600 with planted ambiguity, 300 with a planted vocabulary defect, 600 controls | Exact, because the formal rule comes first; ambiguity additionally confirmed by people | C2, C3, C4 |
| G, independent gold | Human formalizations of real law, translated to the core | 250 to 400 provisions from two sources | Solver equivalence to gold; every disagreement with gold adjudicated | C1, C4 |
| N, natural | Real provisions with no formalization | 120 provisions | Three annotators each decide a concrete case | External validity for C3 only; too few positives for a headline number |

### Tier S safeguards

- **Human validation.** Planted ambiguities are shown to five readers as a forced choice between the two readings on a concrete case. An item counts as ambiguous only if the minority reading gets at least 20%. Target: 300 validated items.
- **Independent rendering.** Text is produced by template and edited by hand, or paraphrased by a model that is not among those evaluated.
- **Held-out axis.** One of the five ambiguity axes is excluded from method development and used only for the final test.
- **Planted vocabulary defects.** Missing variable, single-valued enum, duplicated synonym, wrong unit. These give C3 a ground truth for its third class.
- **Difficulty steps.** Length, definitions sections, cross-references and nested exceptions are added in steps, with results reported per step.

### Tier G sources (**fetched**)

| Source | Size | Licence | Obstacle |
| --- | --- | --- | --- |
| [Catala examples](https://github.com/CatalaLang/catala-examples) | 1,091 code blocks over 523 French statute articles | Apache-2.0; no separate statement for the embedded legal text | French; money, dates, default logic, aggregation; blocks depend on shared declarations |
| [SARA](https://nlp.jhu.edu/law/sara/) | 9 US tax sections, about 190 subsection predicates in Prolog, 376 cases | Version 1 MIT-style; version 3.1 ships no licence file | Arithmetic, aggregation, event encoding |

Held in reserve: 95 Dutch decision models ([repository](https://github.com/opengov-lab/legal-text-to-decision-model); upstream licence unstated, activity-level alignment) and 200 AutoCedar cases ([repository](https://github.com/neselab/cedar-synthesis-engine); the text is synthetic, so it serves as a control, not as real text).

Not gold, despite appearances: DeonticBench reference programs are LLM-generated and written per case; the Texas-statute and EU-provision datasets contain model outputs only; no public release was found for VeriMed or the AWS benchmark.

### Tier G limits

- **Translation is untested.** Whether Catala and SARA translate soundly to a quantifier-free core is gate G1. Lists, aggregation and recursion are excluded from the core, which will exclude part of both sources.
- **The translator becomes part of the gold.** Passing a source's own test cases is tested agreement, not proof.
- **Gold encodes one reading.** A formalization that agrees with its peers and differs from gold may be a defensible alternative. A legally trained adjudicator classifies every such case as error, alternative reading, or gold error, and a random sample of 50 gold items is audited to estimate gold noise.
- **Supplying the gold's vocabulary leaks part of its reading.** This is stated as a limitation of C1 and C4 on tier G.
- **Two real domains.** French social benefits and US federal tax. Per-domain results are possible for these two only.
- **Licences are resolved before any translation work**, as part of G1.

### Sample sizes (**estimate**)

| Quantity | n | 95% interval | Note |
| --- | --- | --- | --- |
| C1 rate near 10% | 150 agreeing sets | ±4.8 points | Assumes half of 300 tier G items reach full agreement; that share is unknown |
| C1, detecting a rate above 2% | 150 agreeing sets | Needs 8 or more errors | Power about 0.99 if the true rate is 10%, about 0.5 if it is 5% |
| C2 recall near 40% | 300 validated items | ±5.5 points | ±12 points per axis at 60 items |
| C1 by error class | About 15 errors | — | Descriptive only |
| Tier N ambiguity | About 24 positives at 20% prevalence | ±20 points | Not a headline |

## Experiments

| Element | Design |
| --- | --- |
| Models | At least five from at least three providers and at least two open-weight models; exact dated versions pinned |
| Ensembles | Size fixed at five. Same-model sets reported for every model; cross-provider sets matched to them on single-model accuracy, so that diversity is not confounded with strength |
| Sampling | The pipeline client drops `temperature` for reasoning models, so resamples are not a controlled source of diversity. Three prompt wordings are added as a controlled one, and variance across them is reported |
| Arms | Vocabulary: type-checked, prompt only. Ensemble: same-model, cross-provider. Perturbation: on, off |
| Baselines | Direct LLM ambiguity classifier; single-model resampling (VeriMed); cross-model comparison (Vernie and Grabmair); entropy thresholds (Kiro); two-way decomposition (CLUES); round-trip check. Several are reimplemented from public descriptions, which is stated in the paper |
| Metrics | Error given full agreement; ambiguity recall at 90% precision; three-way attribution accuracy on tier S; refusal and "not decided" rates beside every figure |
| Protocol | Tier S split into development, test and a private held-back set. Hypotheses and gate rules merged in their own pull request before any full run. The pilot in this repository committed its rule and its result together and then set the rule aside; that is the practice to avoid |
| Stability | All main runs inside one four-week window; every model output cached; versions and dates reported |

Scale (**estimate**): about 110,000 model calls. Base runs are 2,000 items by six models by five samples (60,000). The second vocabulary arm and the perturbation arm run on a 600-item subset each (18,000 each), prompt-wording variance on 300 items (5,400), baselines about 10,000. Token volume is not estimated: reasoning tokens dominate and vary by model. G0 measures tokens per item so the runs can be priced.

## What has to be built

New code goes in a package under `research/`, one pull request per row. None of it blocks on changing [`utils/lexec_ir.py`](utils/lexec_ir.py).

| Package | Work | Effort (**estimate**, person-weeks) |
| --- | --- | --- |
| WP1 | Formula language and solver core: Z3 and cvc5, three-valued and total modes, equivalence, every witness replayed through a reference interpreter | 2–3 |
| WP2 | Typed vocabulary: loader, type checker, two prompt arms | 1.5–2.5 |
| WP3 | Linear arithmetic and dates in the core; lists, aggregation and recursion explicitly excluded | 1.5–3 |
| WP4 | Harness: several models and samples, every candidate kept, clustering by equivalence, token logging; a third provider added to [`utils/llm_client.py`](utils/llm_client.py) | 1–2 |
| WP5a | Tier S generator: rules, rendering, ambiguity injection, vocabulary defects, difficulty steps | 3–4 |
| WP5b | Tier S human validation | 1–1.5, plus about 25 reader hours |
| WP5c | Tier G: licences, census, two translators, adjudication | 3–5 |
| WP5d | Tier N: guidelines, recruiting, adjudication | 2–3, plus about 60 annotator hours |
| WP6 | Baselines | 1.5–2.5 |
| WP7 | The C3 method: perturbation rewriter and attribution logic | 2–3 |
| WP8 | Runs and analysis | 2–3 |
| WP9 | Writing, dataset hosting, metadata, reproduction package | 3–4 |

| Scope | Packages | Person-weeks | With 20% contingency |
| --- | --- | --- | --- |
| Full paper | All | 23.5–36.5 | 28–44 |
| Measurement paper (C1, C2, C4) | All except WP5d and WP7; WP6 reduced | 19–29 | 23–35 |
| Workshop paper (C2 on validated tier S) | WP1, WP4, reduced WP5a, WP5b, reduced WP8 and WP9 | 8–11 | 10–13 |

A person-week is about 40 focused hours. The contingency covers review and merge time for each pull request, which is otherwise uncounted. Coding agents may shorten WP1 to WP7; that is not quantified, and validation, adjudication, analysis and writing do not compress.

## Gates and timeline

### Gates

| Gate | Must be finished first | Test | If it fails |
| --- | --- | --- | --- |
| G0 | The eight works above read in full; first cut of WP1 and WP4 with three providers; 200 tier S items, 60 of them human-validated ambiguities | The loop runs through provider APIs; tokens per item are measured; hypotheses are merged. No prior work already reports detection recall on mixed ambiguous and unambiguous policy-like text | If one does, C2 stops being the headline and the paper leads with C1 and C3 |
| G1 | Licences settled for both tier G sources; a census of 50 Catala blocks and 50 SARA predicates | At least 40% of the sample falls inside the core, which would yield about 280 of the roughly 710 candidate items | Below 20% (about 140 items): measure C1 by agreement with the sources' own case outcomes, and say so. Between 20% and 40%: bring in a reserve source |
| G2 | WP1, WP3, reduced WP5a, WP5b; at least 150 adjudicated agreeing sets from one tier G source | Arm A: on at least 150 validated ambiguities, cross-provider disagreement recall has a 95% upper bound below 75%, so at least a quarter of confirmed ambiguities are demonstrably missed. Arm B: at least 8 adjudicated agreed-and-wrong cases among 150 agreeing sets | Both fail: there is no paper on this thesis; switch to the version-equivalence benchmark. One fails: the paper leads with the arm that passed and reports the other with its interval |
| G3 | WP2, WP6, WP7, full WP5a | On the held-out axis, the method's recall at 90% precision exceeds the best baseline by at least 10 points, with a paired bootstrap interval excluding zero | The paper becomes the measurement paper |

### Dates by capacity (**estimate**)

Cumulative effort includes the contingency. Dates use the upper end of each range, counted from 21 December 2026.

| Gate | Cumulative person-weeks | At 40 hours a week | At 30 hours a week | At 20 hours a week |
| --- | --- | --- | --- | --- |
| G0 | 4–5 | 25 Jan 2027 | 5 Feb 2027 | 1 Mar 2027 |
| G1 | 6–7 | 8 Feb 2027 | 24 Feb 2027 | 29 Mar 2027 |
| G2 | 15–20 | 10 May 2027 | 25 Jun 2027 | 27 Sep 2027 |
| G3 | 22–31 | 26 Jul 2027 | 6 Oct 2027 | 28 Feb 2028 |
| Full paper ready | 28–44 | 5 Jul to 25 Oct 2027 | 8 Sep 2027 to 4 Feb 2028 | 17 Jan to 28 Aug 2028 |

### What that means for venues

| Hours a week | Workshop paper, mid 2027 | ICLR 2028, projected late Sep 2027 | ICML 2028, projected late Jan 2028 |
| --- | --- | --- | --- |
| 40 | Yes | Full paper, if estimates land in their lower three quarters | Full paper |
| 30 | Yes | Measurement paper, if estimates land in their lower half | Full paper, except at the very top of the range |
| 20 | Borderline | No | Measurement paper, if estimates land in their lower half |
| 10 | No; a NeurIPS 2027 workshop only with cuts | No | No |

Hours are totals across contributors. Two people at 15 hours each are the 30-hour row.

### Cut order

When the schedule slips, cut in this order and state each cut in the paper.

1. Tier N. C3's external validity then rests on the held-out axis and on Shen et al.'s data.
2. The prompt-wording variance runs beyond one model.
3. C4.
4. C3, which turns the paper into the measurement paper.

### Venue facts (**fetched** unless marked)

| Venue | Dates | Constraint |
| --- | --- | --- |
| ICML 2027 | Abstract 14 Jan, paper 22 Jan 2027 ([call](https://icml.cc/Conferences/2027/CallForPapers)) | Not targeted. An author who is not an eligible reciprocal reviewer may be on at most two papers, and on one paper with no eligible reviewer among its authors |
| NeurIPS 2027 | No call; "Europe" announced. Early May **projected** from 2026 | Not targeted. In 2026 the Evaluations & Datasets track accepted 25.8% overall and 7% of single-author papers ([reflections](https://blog.neurips.cc/2026/12/04/reflections-on-the-neurips-2026-evaluations-datasets-track/)) |
| ICML 2027 workshops | Late May to mid June 2027, **projected** from 2026 | Non-archival in 2026, so a workshop version does not block a later submission. Whether an AI-and-law workshop recurs is not announced |
| ICLR 2028 | Mid to late September 2027, **projected** from 2027 (18 and 25 Sep) | — |
| ICML 2028 | Late January 2028, **projected** from 2027 | The eligibility rule above may carry over |
| TMLR | Rolling | A journal-to-conference route to ICML, NeurIPS and ICLR exists; the fallback if a deadline is missed |
| ICAIL 2027 | 28 Jan 2027 | Not targeted: it forbids open-access preprints before notification, which conflicts with an early preprint |

## People, money and access

None of these is in place. The plan assumes all of them.

- **A co-author who has published at ICML, NeurIPS or ICLR.** For the eligibility rule, the single-author acceptance gap, and judgment about framing.
- **A legally trained adjudicator who did not build the system and reads French.** For tier G adjudication and tier N labels. Without a French reader, tier G falls back to SARA alone, about 190 items before exclusions.
- **Readers and annotators.** About 25 hours for tier S validation and 60 for tier N (**estimate**), paid, with consent and an agreement statistic reported. Whether ethics review applies depends on the owner's affiliation and has not been checked.
- **Someone other than the author to reproduce the results** from a clean checkout before submission.
- **API access to at least three providers**, and the means to run two open-weight models.
- **A budget ceiling**, set after G0 measures tokens per item. No dollar figure is given in this plan.
- **Dataset hosting and a licence review** before G1.

## Risks

| Risk | Likelihood | Response |
| --- | --- | --- |
| A neighbouring group publishes the measurement first | High, and higher on the slower rows of the venue table | Hypotheses merged at G0; workshop paper and preprint in mid 2027; narrow claims |
| The agreed-and-wrong rate is too small to report | Medium | G2 arm B, before the main investment |
| Models do not converge on one reading once people validate the items | Medium | G0 and G2 arm A |
| Catala and SARA mostly fall outside the core | Medium to high, given the statute pilot | G1 census; reserve sources; case-outcome fallback |
| Planted ambiguity measures only what the generator planted | Medium | Human validation; held-out axis; external data |
| Reviewers discount synthetic text | Medium | Tier G; results per tier and per difficulty step |
| Models have seen the public gold | Medium | Per-tier reporting; private held-back split of tier S |
| A pinned model is retired mid-study | Medium | One run window; cached outputs |
| No co-author or adjudicator is found | Unknown | Without the adjudicator, C1 on real text is not credible and the paper narrows to C2 and C3 on tier S |

## The first two weeks

1. Read the eight closest works in full, starting with Shen et al. and Acar and Goldweber. Write one paragraph each on what was measured.
2. Check the licences of the Catala examples' embedded legal text and of SARA 3.1; write to the maintainers if unclear.
3. Run the census: 50 Catala blocks and 50 SARA predicates, recording every construct outside a quantifier-free linear core.
4. Open the first pull request for WP1: the formula language, the Z3 encoder from [`research/agreement_smoke`](research/agreement_smoke/README.md) rebuilt with tests, and a reference interpreter to replay witnesses.
5. Draft the hypotheses and the G2 rule as a pull request of their own.
6. Start conversations with a possible ML co-author and a possible legal adjudicator.

## Decisions needed from the owner

- **Capacity.** Total hours a week, which selects a row in the venue table.
- **People.** Whether to bring in a co-author and an adjudicator, and who.
- **Budget.** A ceiling for model calls and paid readers, after G0.
- **Preprint timing.** Whether to post a preprint with the workshop paper.

## After this paper

- **Version-equivalence benchmark.** Pairs of text versions with solver-derived labels and witnesses, covering "small edit, different meaning" and "large rewrite, same meaning". LexFlip ([2609.05296](https://arxiv.org/abs/2609.05296), abstract) covers the first without solver labels; nothing found covers the second. Dated versions of real text are available from the eCFR API, EUR-Lex consolidated texts (CC BY 4.0) and legislation.gov.uk (Open Government Licence). Pairs with gold on both sides exist only in the Catala archives, about 90 to 100. It reuses WP1, WP2 and WP5a, and it is the fallback if G2 fails.
- **Verified compiler.** The mechanized IR and proved encoder, for a formal-methods venue.

## Not verified

- **Venues.** NeurIPS 2027, ICLR 2028, ICML 2028 and the 2027 workshops have no published calls; their dates are projected. Whether ICLR accepts benchmark-led papers in its main track was not checked.
- **Prior work.** OpenReview was not searched. LexFlip and CLUES were read as abstracts. The statement that Acar and Goldweber's results cover only properties where candidates disagree comes from a partial reading of the full text.
- **Data.** Translation of Catala and SARA to the core was not attempted. Three licence questions are open: the legal text embedded in the Catala examples, SARA 3.1, and the upstream Dutch data. Whether Shen et al.'s data is released was not checked.
- **Tooling.** The solver packages were not tested on Python 3.11. The Z3 translator used in check 1 is not validated against the reference interpreter.
- **Effort and scale.** Every person-week, hour and call count is my estimate. No dollar cost is given.
- **The background survey** behind this plan is `reports/policy-to-code-compiler-feasibility.md`. It is in pull request #180, which is open and unmerged, so the file is not on this branch.
