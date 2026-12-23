# Open datasets pairing rule/policy text with cases and gold decisions (no formal encoding required)

Research date: 2026-12-20. Scope: datasets where a method that formalizes a rule text and then decides cases only needs (rule text, case, correct outcome).

**Verification tags used on every fact**

- `[P]` read on the primary page, dataset card, repository README/LICENSE, or inside the downloaded archive itself
- `[F]` read in the paper's full text (arXiv/ar5iv HTML)
- `[A]` read in the paper's abstract only
- `[API]` repository/hub metadata returned by the GitHub or Hugging Face API (licence field, gating, dates)
- `[S]` search-engine snippet only — not opened; treat as unverified

**Gold-type codes**: `H-exp` human experts · `H-crowd` crowd workers · `H-court` real adjudicator decision · `PROG-H` computed by a human-written program · `LLM` LLM-generated or LLM-collected (with or without human audit) · `SYN` synthetic template.

---

## 1. Inventory: which datasets exist, and how do they score on every key question at a glance?

### Takeaway
No single open dataset gives all of: many distinct real rule texts, structured case facts, human or human-program gold, and a clean licence. The closest fits are SARA (structured Prolog facts, expert gold, one statute corpus), ShARC (948 real rule snippets, crowd gold, free-text scenarios), ConditionalQA (652 real policy pages, hidden test), DeonticBench v2 (packages four sources under CC BY 4.0; its Prolog references are LLM-generated but its labels are inherited), and the LegalBench rule-application tasks (expert-written, CC BY 4.0, one rule per task).

### Cited Findings

**Tier A — real rule text + cases + human/program gold, openly downloadable**

| Dataset | Rule text (author) | Case form | Gold (producer) | Distinct rule texts / cases | Licence · hidden test | Verification |
|---|---|---|---|---|---|---|
| SARA v1–v3.1 | 9 sections of the US Internal Revenue Code, ~4.4k words (US Congress) | Free-text case **and** hand-written Prolog facts per case | Entailment/contradiction (276) or tax owed in $ (100); `H-exp`, each case executable against a hand-written Prolog statute program | 1 corpus, 9 sections, 138 subsection targets × 2 cases; 376 cases | MIT-style "Dataset" licence in archive · test public | [P] archive inspected |
| ShARC | 948 rule snippets from gov.uk, irs.gov, usa.gov, uscis.gov, etc. (government agencies) | Free-text scenario + yes/no follow-up dialog history | Yes / No / Irrelevant / follow-up question; `H-crowd` (AMT), Fleiss κ 0.71 | 948 rule texts; 32,436 utterances; 6,637 scenarios | CC BY-SA 3.0 · test released Feb 2024 | [F] + [P] card |
| ConditionalQA | 652 UK government policy pages (gov.uk) | Free-text scenario + question | Yes/no or span answers plus the conditions under which they hold; `H-crowd` (AMT), "NOT verified by legal professionals" | 652 documents; 3,427 questions (~5 per document) | No data licence stated (repo file is BSD-2 text; "research purpose only") · test via Codalab | [F] + [P] |
| RuleArena | American Airlines bag-fee policy; 2023 NBA CBA excerpts; US tax rules (company / league / IRS) | Generated from structured parameters (airline, tax); annotator-written text (NBA) | Total cost / tax (number), or allowed yes/no; `PROG-H` author-written scripts (airline, tax), `H-exp` annotators (NBA) | 3 rule documents, 95 rules; 816 problems (300/216/300) | MIT · all public | [F] + [API] |
| DeonticBench v2.0 | SARA statutes; airline policy; state housing statutes; INA/CFR/precedent excerpts for USCIS appeals | Free-text narrative + question; reference Prolog per case | Labels **inherited** from sources (SARA authors, RuleArena scripts, LSC researchers, real AAO decisions); reference Prolog is `LLM` with audit | 1,942 tasks: 100 + 276 + 300 + 759 + 507; hard subset 276 | CC BY 4.0 (data), MIT (code) · all public | [P] card + [F] |
| Housing Statute QA | State housing statutes scraped from Justia (state legislatures) | No case facts: a yes/no question about what the law of a state says | Yes/No; `H-exp` (legally trained researchers and students, LSC Eviction Laws Database) | 6,853 (question, jurisdiction) pairs with statute excerpts; 9,297 without | CC BY-SA 4.0 · public | [P] card + [F] |
| LegalBench rule-application / rule-conclusion tasks | One short legal rule per task (hearsay, personal jurisdiction, diversity jurisdiction, Abercrombie, UCC v. common law, Telemarketing Sales Rule, successor liability) (law / legal professionals) | Free-text fact pattern | Class label; `H-exp` hand-crafted by legal professionals; diversity tasks `SYN` (programmatic) | ~12 rule tasks; 50–306 cases each | CC BY 4.0 for these tasks · test public on HF | [F] + [P] |
| ContractNLI | 607 real NDAs (contracting parties) | 17 fixed hypotheses per contract (no fact scenario) | Entailed / contradicting / not mentioned + evidence spans; human annotators | 607 contracts × 17 hypotheses | CC BY 4.0 · public | [F] + [P] |
| Aethis "Confidently Wrong" benchmark | British Nationality Act 1981 requirements (2 domains, real); spacecraft statute and construction-insurance wording (synthetic); benefits (synthetic) | **Fully structured**: YAML inputs, bool/int/enum only, 4–14 fields | eligible / not_eligible; `H-exp` for immigration (an immigration solicitor), author-constructed for insurance | 4 rule texts (+1 supplementary); 225 scenarios (+30) | CC BY 4.0 (data), MIT (code) · public | [P] + [F] |
| TaxCalcBench (TY24, TY25) | Not supplied (US federal/state tax law; model must know or search) | Structured JSON inputs (TY24) / realistic PDFs (TY25) | Full tax return lines; hand-built by tax software analysts and verified by a deterministic tax engine (`H-exp` + `PROG-H`) | 51 cases (TY24); 50 cases (TY25) | MIT · public | [F] + [P] |
| PolicyBench (PolicyEngine) | Not supplied (US tax/benefit law) | Structured household facts | Dollar amounts / 0-1 flags from `policyengine-us` microsimulation (`PROG-H`, open-source rules engine) | Sampled households; size not read | Unlicense · needs HF token for the certified dataset | [P] |
| tau-bench / tau2-bench | 2–3 Markdown policy documents (retail, airline, telecom) written by the benchmark authors | Simulated user dialogue over a structured database | Annotated goal database state / actions; manual scenario writing and verification; telecom tasks programmatically composed | retail 115, airline 50, telecom 114 tasks | MIT · public | [F] + [API] |
| DynaBench test set (DynaGuard) | Human-written, domain-specific guardrail policies | Multi-turn user–agent dialogue (free text) | PASS/FAIL; handcrafted test set | 543 test examples (train: 61.5k synthetic) | MIT · public | [F] + [P] |
| ReimburseBench | Firm expense policies (PDF) | Expense application + receipt images + documents (multimodal) | Reimbursable flag, max legal amount, violation types | 151 workflows | Apache-2.0 · public | [P] + [API] |
| User-request policy compliance (VMware) | 9 organisational AI-use policies (authors) | Free-text user request | Which single policy is violated, or none; annotated | 9 policies; 225 requests | No licence file; "fair use in academic research" · public | [P] + [F] |
| CoSApien | 5 human-authored safety configs | Free-text prompt | Prompt type (allowed / disallowed / partially allowed) | 5 configs × 40 prompts = 200 | CDLA-Permissive-2.0 · public | [P] + [F] |
| TREC Clinical Trials 2021/2022 | ClinicalTrials.gov eligibility criteria (trial sponsors) | Free-text synthetic patient description | Trial-level: eligible / excluded / not relevant; NIST assessors | 2022: 50 topics; TrialGPT uses 183 patients, 75,000+ trial annotations | NIST public data · public | [P] NIST qrels page + [A] TrialGPT + [S] topic count |

**Tier B — matches the shape but access is restricted, unreleased, or unverified**

| Dataset | What it is | Why it is not directly usable | Verification |
|---|---|---|---|
| BeNYfits | 82 NYC benefit eligibility requirement texts, structured household features, gold from manually written Python checkers | No repository link found in the paper HTML or ACL Anthology page; release status unverified | [F] |
| COLIEE Tasks 3/4 | Japanese Civil Code articles + bar-exam statements, Y/N | Access by application to organisers; exact terms not read | [P] |
| n2c2 2018 Track 1 | Cohort-selection criteria on 288 patients | Data Use Agreement, no redistribution | [S] |
| Cornell SNAP scenarios | 770 expert-verified multiple-choice SNAP questions | HF dataset gated; 270 held out on request | [F] + [P] |
| Vals Public Benefits Bench | 459 SNAP scenarios with expert rubrics | No dataset download found on the page | [P] |
| AWS ARc "ConditionalQA-logic" | Augmented ConditionalQA dev set | Paper states the augmentation is non-public | [F] |
| InsClaimBench | 3,780 insurance claims in 375 families | No download link found; cases LLM-generated | [F] |
| AusClinBench | 142 Australian clinical-policy questions | 30 public items, on request | [A] |

**Tier C — synthetic, LLM-labelled, or not case decisions (note, do not rely on)**

| Dataset | Reason | Verification |
|---|---|---|
| RuleTaker / ProofWriter | Synthetically generated rules and facts | [A] |
| FOLIO | Human-written FOL for 487 stories (not policies); test set unreleased | [F] + [P] |
| PolicyGuardBench | ~60k pairs; policies synthesized from agent trajectories | [F] |
| OmniCompliance-100K | 12,985 real rules but 106,009 cases gathered by an LLM search agent | [F] + [P] |
| Poly-Guard / GuardSet-X, PrivaCI-Bench, GoldCoin | Policy-grounded but largely generated cases | [A] / secondary table |
| ST-WebAgentBench, SOPBench, GuardAgent, ShieldAgent-Bench | Agent environments scored by programmatic verifiers, not text decisions | [F] / [A] |
| CUAD, PrivacyQA, PolicyQA, PolicyLLM-PolicyBench, CL-bench | Extraction / QA / comprehension, no case decision | [F] LegalBench table / [A] |

Sources for the table rows are cited fact-by-fact in sections 2–9.

### Inferences
- The datasets split into two families that do not overlap: (a) many distinct rule texts with free-text cases and crowd gold (ShARC, ConditionalQA), and (b) structured or program-checked cases over very few rule texts (SARA, RuleArena, Aethis, TaxCalcBench). A calibration study across rule texts needs family (a); a clean test of the formalize-then-decide pipeline without an extraction step needs family (b).
- BeNYfits is the only dataset found that sits in both families (82 rule texts, structured households, human-written checker programs), which is why its unverified release status matters.

### Gaps
- LawBench and LexGLUE were not opened in this run; I cannot confirm from a primary source which of their tasks supply rule text with the case.
- The Kaggle "Jigsaw – Agile Community Rules Classification" data page was not reachable; only search snippets describe it.

---

## 2. What is the rule text, and who wrote it?

### Takeaway
Real, externally authored rule text exists for statutes (SARA, COLIEE, Housing QA, DeonticBench), government guidance pages (ShARC, ConditionalQA, BeNYfits), company and league policies (RuleArena), and contracts (ContractNLI). Agent benchmarks (tau-bench) and guardrail benchmarks mostly use policy text written by the benchmark authors themselves.

### Cited Findings
- SARA statutes are under `statutes/source/`, sections 1, 2, 63, 68, 151, 152, 3301, 3306 and 7703 of the US tax code; total about 4,366 words. [P] — [SARA archive](https://nlp.jhu.edu/law/sara/sara.tar.gz); [SARA page](https://nlp.jhu.edu/law/sara/)
- ShARC "is built up from of 948 distinct snippets of rule text", sourced from 264 pages on sites including gov.uk, irs.gov, usa.gov, uscis.gov, dmv.org, doh.wa.gov and humanservices.gov.au; domains include "grant descriptions, traffic laws and benefit programs". [F] — [Saeidi et al. 2018](https://arxiv.org/abs/1809.01494)
- ConditionalQA documents "describe public policies in the UK", crawled from the UK government website; 652 documents, average 1,358 tokens, maximum 9,230. [F] — [Sun et al. 2021](https://arxiv.org/abs/2110.06884)
- RuleArena collects "authentic rules currently implemented by companies or government agencies": the American Airlines bag and optional fees policy, the 2023 NBA Collective Bargaining Agreement plus an excerpt of the NBA Constitution and By-Laws, and taxation policies; 95 rules in total, with one table counted as one rule in the airline domain. [F] — [Zhou et al. 2024](https://arxiv.org/html/2412.08972)
- DeonticBench covers "U.S. federal taxes, airline baggage policies, U.S. immigration administration, and U.S. state housing law"; SARA and Airline use fixed statutes shared by all cases, whereas Housing and USCIS-AAO carry case-specific legal texts. [P] [F] — [DeonticBench card](https://huggingface.co/datasets/gydou/DeonticBench); [paper v2](https://arxiv.org/abs/2604.04443)
- Housing Statute QA scrapes statutes from Justia (about 1.7 million statute records) and takes questions from the Legal Services Corporation Eviction Laws Database; all content reflects the law as of 2021. [P] — [reglab/housing_qa](https://huggingface.co/datasets/reglab/housing_qa)
- LegalBench has 162 tasks "designed and hand-crafted by legal professionals"; the personal-jurisdiction task uses "a simplified version of the rule"; the Telemarketing Sales Rule task targets 16 C.F.R. § 310.3(a)(1) and (a)(2). [F] — [Guha et al. 2023](https://arxiv.org/abs/2308.11462)
- ContractNLI uses 607 non-disclosure agreements and 17 hypotheses that are "fixed throughout all the contracts including the test dataset". [P] [F] — [ContractNLI site](https://stanfordnlp.github.io/contract-nli/); [Koreeda & Manning 2021](https://arxiv.org/abs/2110.01799)
- BeNYfits sources "plain English eligibility requirements for 82 benefits opportunities from NYC Open Data", minimally edited to remove ambiguity, future expectations and dates; the authors note these are "plain English summaries rather than official documents" and that some omit details present in fuller sources. [F] — [BeNYfits paper, arXiv 2502.19610](https://arxiv.org/abs/2502.19610)
- The Aethis benchmark has five rule sources, each shipped as `source.md`: Life in the UK and English Language requirements (real, British Nationality Act 1981), spacecraft crew certification (synthetic), construction all-risks DE3/DE5 wording (synthetic), and benefits entitlement (synthetic, modelled on the Universal Credit Regulations 2013; out of the paper's scope). [P] — [dataset card](https://github.com/Aethis-ai/confidently-wrong-benchmark/blob/main/dataset/README.md)
- tau-bench gives the agent "Markdown domain policies" for retail and airline; tau2-bench adds a telecom policy created by the authors as stage 4 of domain construction. [F] — [tau-bench](https://arxiv.org/abs/2406.12045); [tau2-bench](https://arxiv.org/abs/2506.07982)
- DynaBench's evaluation set uses "domain-specific and human-written guardrails beyond the training set's scope"; the training set has 40K policies built from a rule bank. [F] — [Hoover et al. 2025](https://arxiv.org/abs/2509.02563)
- CoSApien's five safety configs were drafted with "two professional red teaming specialists". [F] — [Zhang et al. 2025](https://arxiv.org/abs/2410.08968)
- PolicyGuardBench derives its policies "from existing trajectories" through a policy-synthesis pipeline, so the policy text is generated, not collected. [F] — [PolicyGuardBench paper, arXiv 2510.03485](https://arxiv.org/abs/2510.03485)
- OmniCompliance-100K collects 12,985 rules from 74 regulations and policies (EU AI Act, GDPR, platform policies, and others). [F] — [Hu et al. 2026](https://arxiv.org/abs/2603.13933)
- TaxCalcBench and PolicyBench supply no rule text: PolicyBench describes itself as measuring "no-tool estimation" and "policy-parameter recall" and says it "should not be described as a pure reasoning benchmark". [P] — [PolicyBench benchmark card](https://github.com/PolicyEngine/policybench/blob/main/docs/benchmark_card.md)
- COLIEE Task 3/4 pairs contain Japanese Civil Code articles (`<t1>`) and a bar-exam statement (`<t2>`) in an NTCIR-derived XML format. [P] — [COLIEE 2025 corpus page](https://coliee.org/COLIEE2025/corpus/task3and4)

### Inferences
- For a claim about "policies written by humans", the strongest externally authored texts are statutes and government pages (SARA, ShARC, ConditionalQA, Housing QA, BeNYfits, COLIEE). Policies in tau-bench, DynaBench and CoSApien are human-written but by the benchmark authors, which a reviewer may view as less independent.
- LegalBench rule tasks do not ship the governing rule as a separate document; the rule is a short statement in the task description or prompt. A formalization method would be formalizing a few sentences per task.

### Gaps
- Whether SARA's statute text was edited from the official US Code text was not checked (the 2020 paper was not opened).
- The exact tax-domain rule source in RuleArena (which IRS forms/publications) was not read in detail.

---

## 3. What does a case look like: free text, structured facts, or both?

### Takeaway
Only SARA, the Aethis benchmark, BeNYfits, TaxCalcBench (TY24), PolicyBench and the generated parts of RuleArena give structured facts. ShARC, ConditionalQA, LegalBench, DeonticBench (as shipped), ContractNLI and the guardrail datasets give free text, which forces an error-prone fact-extraction step.

### Cited Findings
- Each SARA case file contains the natural-language text, the question, hand-written Prolog facts in an event-style schema (for example `marriage_(alice_and_bob). agent_(alice_and_bob,alice). start_(alice_and_bob,"2015-02-02").`) and a test query against the statute program. [P] — [SARA archive](https://nlp.jhu.edu/law/sara/sara.tar.gz)
- SARA v2 adds argument-identification, coreference, structure-extraction and argument-instantiation annotations; v3 adds span-level annotations on the cases. [P] — [SARA v2](https://nlp.jhu.edu/law/sara_v2/); [SARA v3](https://nlp.jhu.edu/law/sara_v3/)
- Aethis scenarios are YAML dictionaries of field values; "There are no free-text fields. Every scenario is fully determined by its inputs"; field types are bool, int and enum; 4 to 14 fields per domain. [P] — [dataset card](https://github.com/Aethis-ai/confidently-wrong-benchmark/blob/main/dataset/README.md)
- BeNYfits households are structured feature sets (age, income, dependents, and so on, up to 6 members); a natural-language profile is generated from them and an LLM-simulated user answers the agent's questions. [F] — [BeNYfits paper, arXiv 2502.19610](https://arxiv.org/abs/2502.19610)
- TaxCalcBench TY24 inputs "are formatted in a proprietary JSON" containing "all of the information needed to fully calculate the output return"; the TY25 edition uses realistic PDFs (W-2s, 1099s). [F] [P] — [paper](https://arxiv.org/abs/2507.16126); [README](https://github.com/column-tax/tax-calc-bench)
- RuleArena airline problems "are generated by randomly selecting passenger information (e.g., cabin class, itinerary, ticket price) and their checked baggage details"; NBA problems are curated by annotators. [F] — [Zhou et al. 2024](https://arxiv.org/html/2412.08972)
- A ShARC instance has `snippet`, `question`, `scenario` (free text), `history` and `evidence` lists of follow-up question/answer pairs, and `answer`. [P] — [UCLNLP/sharc card](https://huggingface.co/datasets/UCLNLP/sharc)
- ConditionalQA gives "a user's question, a description of the scenario that the question is asked, and a long document". [F] — [Sun et al. 2021](https://arxiv.org/abs/2110.06884)
- DeonticBench fields are strings: `text` (case narrative), `question`, `label`, `statutes`, `reference_prolog`; Housing has no narrative, only `state`, `question`, `statutes`. [P] — [DeonticBench card](https://huggingface.co/datasets/gydou/DeonticBench)
- Housing QA samples are (question, jurisdiction) pairs, for example "Is there a state/territory law regulating residential evictions?" [P] — [reglab/housing_qa](https://huggingface.co/datasets/reglab/housing_qa)
- tau-bench tasks run over JSON databases (retail: 500 users, 50 products, 1,000 orders; airline: 500 users, 300 flights, 2,000 reservations) with an LLM-simulated user. [F] — [tau-bench](https://arxiv.org/abs/2406.12045)
- TREC Clinical Trials qrels grade each (patient topic, trial) pair as 0 non-relevant, 1 excluded, 2 eligible. [P] — [NIST 2021 track data](https://trec.nist.gov/data/trials2021.html)

### Inferences
- ShARC's dialog history is a partial substitute for structured facts: each follow-up question corresponds to one condition of the rule and its answer is a boolean, so the dialog tree is close to a per-rule attribute schema written by annotators.
- DeonticBench's structured facts exist only inside the LLM-generated reference Prolog; using them as "gold facts" would import LLM-generated content into the evaluation.
- SARA's facts follow the authors' own predicate vocabulary; a method with a different schema must either map from that vocabulary or re-extract from text.

### Gaps
- BeNYfits feature schema and the size of the Representative Dataset were not captured.

---

## 4. What is the gold decision, who produced it, and how good is it?

### Takeaway
Expert or adjudicator gold: SARA, LegalBench hand-crafted tasks, Housing QA, COLIEE, USCIS-AAO labels in DeonticBench, Aethis immigration domains. Human-written-program gold: RuleArena airline/tax, BeNYfits, TaxCalcBench, PolicyBench. Crowd gold: ShARC, ConditionalQA, LegalBench insurance task. DeonticBench's reference Prolog is confirmed LLM-generated; its labels are not.

### Cited Findings
- **DeonticBench reference programs are LLM-generated**: "We use an LLM-to-Prolog pipeline that generates a statute module for each instance and validates it with SWI-Prolog"; "Although the labels are inherited from validated sources, LLM-generated reference Prolog programs require additional verification"; an LLM auditor (Qwen3-Coder-480B) flagged 215 of 2,054 first-round programs and 11 were rewritten by hand. [F] — [DeonticBench v2](https://arxiv.org/html/2604.04443v2)
- DeonticBench v2.0: "No gold label was changed in this audit"; inputs of 352 instances were amended and 112 cases removed (19 Housing, 93 USCIS-AAO). [P] — [DeonticBench card](https://huggingface.co/datasets/gydou/DeonticBench)
- DeonticBench USCIS-AAO narratives were produced by GPT-5-mini extraction and GPT-5.4 verification, followed by label-leakage experiments and human review; open-texture cases are flagged in a `class` field. [F] [P] — [paper](https://arxiv.org/html/2604.04443v2); [card](https://huggingface.co/datasets/gydou/DeonticBench)
- SARA has 276 binary cases (138 positive, 138 negative, two per targeted subsection) and 100 numeric tax cases; every case can be executed with `prolog cases/<name>.pl` against the hand-written statute program. [P] — [SARA archive](https://nlp.jhu.edu/law/sara/sara.tar.gz); [SARA page](https://nlp.jhu.edu/law/sara/)
- SARA 3.1 (released 27 October 2026) corrected a mistake in the Prolog facts of `tax_case_7` and a predicate loop; "None of these affect the natural language statutes and cases, only their Prolog representation". [P] — [SARA v3 page](https://nlp.jhu.edu/law/sara_v3/)
- ShARC: crowd annotation on Amazon Mechanical Turk; three-way agreement Fleiss κ 0.71 when constructing dialogs; three annotators reach 72.3% answer agreement on Yes / No / follow-up. [F] — [Saeidi et al. 2018](https://arxiv.org/abs/1809.01494)
- ConditionalQA: questions from AMT crowd workers; the repository states "Answers are NOT verified by legal professionals and should NOT be used for any legal purposes". [F] [P] — [paper](https://arxiv.org/abs/2110.06884); [README](https://github.com/haitian-sun/ConditionalQA)
- RuleArena: "We convert each regulation into a corresponding rule-based script, enabling the direct calculation of ground-truth answers"; for NBA, "we employ annotators familiar with NBA transaction rules". [F] — [Zhou et al. 2024](https://arxiv.org/html/2412.08972)
- BeNYfits: "we manually write an eligibility checker Python program for each opportunity based on its plain language requirements". [F] — [BeNYfits paper, arXiv 2502.19610](https://arxiv.org/abs/2502.19610)
- TaxCalcBench: the dataset has "been crafted by hand by a team of human Tax Software Analyst experts"; tests "were created by human experts and are verified by a deterministic tax engine"; data is fully synthetic. [F] — [Bock et al. 2025](https://arxiv.org/html/2507.16126)
- PolicyBench: "PolicyEngine outputs are benchmark reference outputs produced by microsimulation, and no administrative record stands behind them." [P] — [benchmark card](https://github.com/PolicyEngine/policybench/blob/main/docs/benchmark_card.md)
- Housing QA: the LSC database "was constructed by legally trained researchers and students, who manually answered questions about housing law for different jurisdictions". [F] — ["A Reasoning-Focused Legal Retrieval Benchmark", arXiv 2505.03970](https://arxiv.org/abs/2505.03970)
- LegalBench: Abercrombie samples were manually written from textbook-style exercises and "have a definite answer"; the Diversity tasks are constructed programmatically with random names, claims and amounts; Insurance Policy Interpretation labels come from crowd workers' (laypeople's) responses. [F] — [Guha et al. 2023](https://arxiv.org/abs/2308.11462)
- Aethis: immigration scenarios were authored by an immigration solicitor; construction-insurance scenarios "were authored by the primary author (a non-lawyer)" and "have not been independently validated"; "LLMs were not used to generate the ground-truth rules". [F] — [Simpson et al. 2026](https://arxiv.org/abs/2607.23386)
- tau-bench: "manual scenario generation and verification"; evaluation "compares the database state at the end of a conversation with the annotated goal state". [F] — [tau-bench](https://arxiv.org/abs/2406.12045)
- DynaBench: handcrafted test set of 543 examples; on the training set, Cohen's κ between dataset labels and human annotators is 0.85. [F] — [Hoover et al. 2025](https://arxiv.org/abs/2509.02563)
- InsClaimBench: an LLM "generates atomic scenarios from the extracted rules"; expert pairs agree at 91.5% / 91.3% (κ 0.82 / 0.81) on a sample. [F] — [InsClaimBench](https://arxiv.org/abs/2610.09671)
- OmniCompliance-100K: cases are "collected by our searching agent" (the repository configures an LLM API for it); 40,385 "permitted" and 65,624 "prohibited". [P] [F] — [repo](https://github.com/HKUST-KnowComp/OmniCompliance-100K); [paper](https://arxiv.org/abs/2603.13933)
- COLIEE 2025 Task 4: 73 scored test cases after one was removed for a Japanese-to-English mistranslation. [P] — [COLIEE 2025 Task 4 results](https://coliee.org/COLIEE2025/results/task4)

### Inferences
- A paper can state truthfully that DeonticBench labels are human or court gold while its Prolog programs are not; any use of `reference_prolog` as ground truth for formalization quality should be described as "LLM-generated, audited".
- For ShARC, 72.3% three-way answer agreement implies a label-noise floor that will be visible in any abstention or calibration analysis; ConditionalQA publishes no agreement figure that I found.
- Program-computed gold is exact only relative to the program: RuleArena, BeNYfits, TaxCalcBench and PolicyBench all inherit any misreading of the rule text by the program's authors.

### Gaps
- No inter-annotator agreement number was found for SARA, ConditionalQA, ContractNLI or LegalBench hand-crafted tasks in the pages read.
- Who annotated ContractNLI (lawyers or trained annotators) was not captured.
- How PolicyGuardBench violation labels were produced (LLM or human) was not read.

---

## 5. How large is each dataset, and how many distinct rule texts does it have?

### Takeaway
Distinct-rule-text counts are the binding constraint: ShARC 948, ConditionalQA 652, ContractNLI 607, BeNYfits 82, then a steep drop to 3–12 for everything with structured or program-checked cases.

### Cited Findings
- ShARC: 32,436 utterances, 948 trees, 6,637 scenarios, 264 sources; train 21,890 / dev 2,270 / test 8,276 utterances (628 / 69 / 251 trees). [F] — [Saeidi et al. 2018](https://arxiv.org/abs/1809.01494)
- ConditionalQA: 436 documents and 2,338 questions (train), 59 and 285 (dev), 136 and 804 (test); 1,751 yes/no and 1,527 extractive questions. [F] — [Sun et al. 2021](https://arxiv.org/abs/2110.06884)
- SARA: 376 cases, 256 train / 120 test; 138 distinct subsection targets with exactly two binary cases each; per section: §1 60, §3306 60, §63 42, §152 40, §2 32, §151 16, §68 14, §7703 10, §3301 2. [P] — [SARA archive](https://nlp.jhu.edu/law/sara/sara.tar.gz)
- RuleArena: airline 100/100/100, NBA 81/89/46, tax 100/100/100 across three difficulty levels. [F] — [Zhou et al. 2024](https://arxiv.org/html/2412.08972)
- DeonticBench v2.0 whole / hard: sara_numeric 100 / 35, sara_binary 276 / 30, airline 300 / 80, housing 759 / 70, uscis-aao 507 / 61; v1.0 had 6,232 tasks and scores are not comparable. [P] — [DeonticBench card](https://huggingface.co/datasets/gydou/DeonticBench)
- LegalBench row counts: abercrombie 100, hearsay 99, personal_jurisdiction 54, diversity_1–6 306 each, ucc_v_common_law 100, telemarketing_sales_rule 51, successor_liability 50. [P] — [nguha/legalbench](https://huggingface.co/datasets/nguha/legalbench)
- Housing QA: 6,853 questions with statute annotations; 9,297 in the auxiliary split. [P] — [reglab/housing_qa](https://huggingface.co/datasets/reglab/housing_qa)
- BeNYfits Diverse Dataset: 56 households and 305 user-opportunity pairs selected by trace coverage from 10,000 households (82,000 pairs); 53 of 82 programs depend on age. [F] — [BeNYfits paper, arXiv 2502.19610](https://arxiv.org/abs/2502.19610)
- Aethis: Life in the UK 56, English Language 43, Spacecraft 68, Construction 58 (74 on disk), Benefits 30. [P] — [dataset card](https://github.com/Aethis-ai/confidently-wrong-benchmark/blob/main/dataset/README.md)
- tau2-bench: retail 115, airline 50, telecom 114 tasks (2,285 in the full telecom set). [F] — [tau2-bench](https://arxiv.org/abs/2506.07982)
- TaxCalcBench TY24: 51 test cases. [F] — [Bock et al. 2025](https://arxiv.org/html/2507.16126)
- ST-WebAgentBench (current arXiv version): 375 tasks carrying 3,057 policy instances. [F] — [ST-WebAgentBench paper, arXiv 2410.06703](https://arxiv.org/abs/2410.06703)
- FOLIO: 1,430 conclusions over 487 premise sets; 1,001 / 203 / 226 split. [F] — [FOLIO paper, arXiv 2209.00840](https://arxiv.org/abs/2209.00840)

### Inferences
- Cases per rule text: ShARC about 7 scenarios (34 utterances) per snippet; ConditionalQA about 5 questions per document; SARA 2 per subsection; LegalBench 50–306 per rule; RuleArena 216–300 per rule document; Aethis 43–68 per rule text.
- If a "rule text" is defined as one SARA subsection, SARA offers 138 rule units with a positive and a negative case each; if defined as the document, it offers one.
- No dataset offers both more than 100 distinct rule texts and more than 20 gold cases per text with structured facts.

### Gaps
- PolicyBench household count, and the number of distinct statutes per Housing QA question, were not read.

---

## 6. How much of the reasoning is condition logic versus arithmetic, multi-hop or interpretation?

### Takeaway
Pure condition logic over attributes dominates in ShARC, the Aethis benchmark, BeNYfits, SARA binary cases and LegalBench rule tasks. Arithmetic dominates RuleArena airline/tax, SARA numeric, TaxCalcBench and PolicyBench. Open-ended interpretation dominates ConditionalQA spans, USCIS-AAO open-texture cases, insurance interpretation and guardrail policies.

### Cited Findings
- DeonticBench's authors describe each task as "closed-world rule application: the rules and facts are given, and the answer is a label. Such rules are largely conditions with exceptions, which map naturally onto Prolog clauses." [F] — [DeonticBench v2](https://arxiv.org/html/2604.04443v2)
- DeonticBench marks USCIS-AAO cases as `determinate` or `open_texture`; open-texture cases call "for a discretionary judgment, such as extreme hardship, national interest, or favorable discretion". [P] — [DeonticBench card](https://huggingface.co/datasets/gydou/DeonticBench)
- The Aethis benchmark isolates nested exceptions of the form "A is required UNLESS B applies, UNLESS C overrides B", with exception depth 1 to 5 across domains. [P] [F] — [dataset card](https://github.com/Aethis-ai/confidently-wrong-benchmark/blob/main/dataset/README.md); [paper](https://arxiv.org/abs/2607.23386)
- RuleArena tasks require "reasoning and computation"; baggage cost depends on cabin class, route, number of bags and bag size; LegalBench's diversity tasks require "both arithmetic and logical reasoning". [F] — [RuleArena](https://arxiv.org/html/2412.08972); [LegalBench](https://arxiv.org/abs/2308.11462)
- ShARC "requires both the interpretation of rules and the application of background knowledge"; the authors observe "promising results when no background knowledge is necessary". [F] — [Saeidi et al. 2018](https://arxiv.org/abs/1809.01494)
- ConditionalQA features "multi-hop questions that require compositional logical reasoning" and a mix of extractive, yes/no, multi-answer and not-answerable questions. [F] — [Sun et al. 2021](https://arxiv.org/abs/2110.06884)
- ContractNLI's difficulty comes partly from "negations by exceptions". [P] — [ContractNLI site](https://stanfordnlp.github.io/contract-nli/)
- BeNYfits checkers avoid Python `and`/`or` so that each qualification path has a unique execution trace, and cases are selected to cover every trace. [F] — [BeNYfits paper, arXiv 2502.19610](https://arxiv.org/abs/2502.19610)

### Inferences
- For a method that formalizes into and/or/not, thresholds and exceptions, the cleanest logic-only targets are SARA binary, ShARC, LegalBench (hearsay, personal jurisdiction, diversity, UCC v. common law, Telemarketing Sales Rule), Aethis, and BeNYfits if obtainable.
- ConditionalQA's yes/no subset (1,751 questions) is the part comparable to a decision task; the extractive half is not.
- Housing QA questions ask what the statute provides, not how it applies to a person, so they test rule reading rather than rule application to facts.

### Gaps
- No per-dataset quantitative breakdown of logic versus arithmetic versus world knowledge was found; the split above is qualitative.

---

## 7. Licence, exact download URL, and hidden test sets

### Takeaway
Clean, explicit licences: SARA (MIT-style), ShARC (CC BY-SA 3.0), RuleArena (MIT), DeonticBench (CC BY 4.0), Housing QA (CC BY-SA 4.0), LegalBench rule tasks (CC BY 4.0), ContractNLI (CC BY 4.0), Aethis (CC BY 4.0), tau-bench (MIT), TaxCalcBench (MIT). ConditionalQA has no explicit data licence and a leaderboard-held test set.

### Cited Findings
- SARA: download `https://nlp.jhu.edu/law/sara/sara.tar.gz`; latest `https://nlp.jhu.edu/law/sara_v3/sara_v3.1.tar.gz`. The v1 archive contains a LICENSE granting permission "to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Dataset" (Copyright 2020 Nils Holzenberger). The v3.1 archive contains a README but no LICENSE file. The GitHub code repo carries no licence. [P] [API] — [SARA](https://nlp.jhu.edu/law/sara/); [SARA v3](https://nlp.jhu.edu/law/sara_v3/); [code repo](https://github.com/SgfdDttt/sara)
- LegalBench lists the SARA tasks under MIT. [F] — [Guha et al. 2023](https://arxiv.org/abs/2308.11462)
- ShARC: `https://huggingface.co/datasets/UCLNLP/sharc`, licence `cc-by-sa-3.0`, not gated; the card lists train and validation splits; the project site says the test set was released publicly on 9 February 2024 and the leaderboard is closed. [P] [API] — [HF card](https://huggingface.co/datasets/UCLNLP/sharc); [ShARC site](https://sharc-data.github.io/)
- ConditionalQA: `https://github.com/haitian-sun/ConditionalQA` (folder `v1_0`); the file named `LISCENSE` is a BSD 2-Clause text with "Copyright (c) 2017, Bhuwan Dhingra"; GitHub reports no licence; the README says the dataset "should ONLY be used for NLP research purpose"; evaluation is local on `v1_0/dev.json` and test predictions go to a Codalab leaderboard. [P] [API] — [repo](https://github.com/haitian-sun/ConditionalQA)
- RuleArena: `https://github.com/SkyRiver-2000/RuleArena`, MIT. [API] — [repo](https://github.com/SkyRiver-2000/RuleArena)
- DeonticBench: `https://huggingface.co/datasets/gydou/DeonticBench`, `cc-by-4.0`, not gated; code `https://github.com/guangyaodou/DeonticBench`, MIT; v1.0 kept as a revision. [P] [API] — [card](https://huggingface.co/datasets/gydou/DeonticBench)
- Housing QA: `https://huggingface.co/datasets/reglab/housing_qa`, `cc-by-sa-4.0`, not gated. [P] [API] — [card](https://huggingface.co/datasets/reglab/housing_qa)
- LegalBench: `https://huggingface.co/datasets/nguha/legalbench`, card tag `cc-by-4.0` with the note "LegalBench tasks are subject to different licenses"; per the paper's licence table, CC BY 4.0 covers Abercrombie, Diversity, Hearsay, Insurance Policy Interpretation, International Citizenship Questions, Personal Jurisdiction, Successor Liability, Telemarketing Sales Rule, UCC v. Common Law and the Contract NLI tasks; Consumer Contracts QA is CC BY-NC 4.0; Privacy Policy QA and SARA tasks are MIT; Privacy Policy Entailment is CC BY-NC 3.0. [P] [F] — [card](https://huggingface.co/datasets/nguha/legalbench); [paper](https://arxiv.org/abs/2308.11462)
- ContractNLI: "Our dataset is released under CC BY 4.0"; download through a terms-acceptance button on the site. [P] — [ContractNLI](https://stanfordnlp.github.io/contract-nli/)
- Aethis: `https://github.com/Aethis-ai/confidently-wrong-benchmark`; code MIT, dataset and paper CC BY 4.0. [P] — [repo](https://github.com/Aethis-ai/confidently-wrong-benchmark)
- tau-bench and tau2-bench: MIT; the tau-bench README warns that "The tasks in this repo are not updated" and points to the newer repository. [API] [P] — [tau-bench](https://github.com/sierra-research/tau-bench); [tau2-bench](https://github.com/sierra-research/tau2-bench)
- TaxCalcBench: `https://github.com/column-tax/tax-calc-bench`, MIT. [API] [P] — [repo](https://github.com/column-tax/tax-calc-bench)
- PolicyBench: `https://github.com/PolicyEngine/policybench`, Unlicense; authenticated access to the certified US dataset uses a Hugging Face token. [API] [P] — [repo](https://github.com/PolicyEngine/policybench)
- DynaBench: `tomg-group-umd/DynaBench` on Hugging Face (card also at `montehoover/DynaBench`), MIT. [P] — [card](https://huggingface.co/datasets/montehoover/DynaBench)
- CoSApien: `https://huggingface.co/datasets/microsoft/CoSApien`, `cdla-permissive-2.0`. [P] — [card](https://huggingface.co/datasets/microsoft/CoSApien)
- ReimburseBench: `https://github.com/ikerzhan/ReimburseBench`, Apache-2.0. [API] [P] — [repo](https://github.com/ikerzhan/ReimburseBench)
- VMware user-request benchmark: `https://github.com/PedroCV/policy-compliance-requests-AI`, no licence detected; README says it is "primarily provided for fair use in academic research". [API] [P] — [repo](https://github.com/PedroCV/policy-compliance-requests-AI)
- PolicyGuardBench: `https://huggingface.co/datasets/Rakancorle1/PolicyGuardBench`, Apache-2.0. OmniCompliance-100K: `https://huggingface.co/datasets/hubin/OmniCompliance100K`, no licence tag. [API] — [PolicyGuardBench](https://huggingface.co/datasets/Rakancorle1/PolicyGuardBench); [OmniCompliance](https://huggingface.co/datasets/hubin/OmniCompliance100K)
- FOLIO: GitHub `Yale-LILY/FOLIO` is CC BY-SA 4.0 with train and validation files, and a leaderboard for the "unreleased test set"; the Hugging Face copy `yale-nlp/FOLIO` is tagged MIT and is gated. [API] [P] — [GitHub](https://github.com/Yale-LILY/FOLIO); [HF](https://huggingface.co/datasets/yale-nlp/FOLIO)
- COLIEE: the 2025 site has an "Application" page (closed) and a "Get Dataset" entry; data is obtained from the organisers, not by open download. [P] — [COLIEE 2025](https://coliee.org/COLIEE2025/overview)
- n2c2 2018: available to researchers under a Data Use Agreement through the DBMI Data Portal, redistribution prohibited. [S] — [n2c2 data sets](https://n2c2.dbmi.hms.harvard.edu/data-sets)
- Cornell SNAP scenarios: the Hugging Face dataset is access-restricted. [P] — [cornellbgl/SNAP_scenarios](https://huggingface.co/datasets/cornellbgl/SNAP_scenarios)
- Propel SNAP eval: 25 illustrative cases in a Google Sheet; the repository has no licence. [P] [API] — [propelinc/snap-eval](https://github.com/propelinc/snap-eval)

### Inferences
- ConditionalQA is the licence risk in the shortlist: a reviewer or an artefact checklist asking for the data licence has no clean answer. The underlying gov.uk pages are government content, but the annotations carry only a research-use disclaimer.
- CC BY-SA (ShARC, Housing QA, FOLIO) requires share-alike on derived data releases, which matters if formalizations of the rule texts are published as a new dataset.

### Gaps
- COLIEE's exact usage terms (memorandum text) were not read; the application page showed only that applications are closed.
- The Kaggle licence for Jigsaw Agile Community Rules was not verified.

---

## 8. Use at ML venues, and how often do current LLMs get these wrong?

### Takeaway
Error rates are high enough to study abstention on SARA numeric, Housing, tax and tau-style tasks, and on the DeonticBench hard subsets generally. They are low on the Aethis scenarios, COLIEE (top 90%) and airline baggage, and unknown for frontier models on ShARC and ConditionalQA.

### Cited Findings
- DeonticBench is listed as AAAI 2027 Main Technical Track; "the best hard-subset performance reaches only 74.4% accuracy on numerical tax reasoning and 72.6 macro-F1 on state housing law", while "the best models nearly solve the airline cases". [P] [F] — [card](https://huggingface.co/datasets/gydou/DeonticBench); [paper v2](https://arxiv.org/html/2604.04443v2)
- DeonticBench's authors note the abstention trade-off directly: Prolog solving produces abstentions (non-executable programs), direct answering "almost never abstains", and "These results motivate confidence-aware inference." [F] — [paper v2](https://arxiv.org/html/2604.04443v2)
- RuleArena (ACL 2025): o1-preview "can solve only about 50%∼60% of Level 1 problems"; for harder airline and tax problems, accuracy of non-reasoning models "rarely exceeds 10%". [F] — [Zhou et al. 2024](https://arxiv.org/html/2412.08972)
- SARA: introduced at NLLP 2020, extended at ACL 2021 and NLLP 2023; included in LegalBench (NeurIPS Datasets and Benchmarks). [P] [F] — [JHU law page](https://nlp.jhu.edu/law/); [LegalBench](https://arxiv.org/abs/2308.11462)
- GPT-4 was reported at 67% (186 of 276) on SARA binary questions in a 2023 tax-law analysis; the same search result set includes "Can GPT-3 Perform Statutory Reasoning?". Neither document was opened. [S] — [search result: par.nsf.gov record](https://par.nsf.gov//servlets/purl/10529300); [arXiv 2302.06100](https://arxiv.org/abs/2302.06100)
- tau-bench: gpt-4o succeeds on under 50% of tasks and pass^8 is below 25% in retail; repo table lists claude-3-5-sonnet-20241022 at 0.460 (airline) and 0.692 (retail). tau2-bench telecom: pass^1 of 34% (gpt-4.1), 42% (o4-mini), 49% (claude-3.7-sonnet). [F] [P] — [tau-bench](https://arxiv.org/abs/2406.12045); [tau2-bench](https://arxiv.org/abs/2506.07982)
- TaxCalcBench TY25 leaderboard (repository README, December 2026): best strict correct-return rate 89.80% with web search; Claude Fable 5.2 without web search 64.00%; the 2025 paper reported under a third of TY24 federal returns correct. [P] [F] — [README](https://github.com/column-tax/tax-calc-bench); [paper](https://arxiv.org/abs/2507.16126)
- Housing QA: GPT-4o-mini reaches 68.51%–71.71% with pseudo-passage or retrieved passages, a 23.53-point gain over no passage. [F] — ["A Reasoning-Focused Legal Retrieval Benchmark", arXiv 2505.03970](https://arxiv.org/abs/2505.03970)
- BeNYfits: GPT-4o with ReAct scores 35.7 F1; the authors' program-synthesis agent 56.2. [F] — [BeNYfits paper, arXiv 2502.19610](https://arxiv.org/abs/2502.19610)
- Aethis: frontier models reach 100% on the 43 English-language scenarios; Claude Opus 4.6 moved from 61/68 to 67/68 on spacecraft between March and April 2026; on 20 adversarial construction scenarios models score 90–100%. [F] [P] — [paper](https://arxiv.org/abs/2607.23386); [README](https://github.com/Aethis-ai/confidently-wrong-benchmark)
- The Aethis paper also reports a formalize-then-execute engine on nine LegalBench tasks (949 held-out cases) with margins of up to +41 points over frontier models on multi-prong rule-application tasks. [F] — [Simpson et al. 2026](https://arxiv.org/abs/2607.23386)
- AWS's Automated Reasoning checks paper evaluates on "ConditionalQA-logic", built by enriching the ConditionalQA dev set (391 labelled QAs over 59 documents), and states: "The evaluation uses a non-public augmentation of ConditionalQA." [F] — [ARc paper, arXiv 2511.09008v2](https://arxiv.org/abs/2511.09008)
- COLIEE 2025 Task 4: best run 0.9041 accuracy on 73 cases; baseline 0.5068. [P] — [results](https://coliee.org/COLIEE2025/results/task4)
- FOLIO test-set results table: GPT-4 chain-of-thought with self-consistency 69.5, Logic-LM 78.1. [F] — [FOLIO paper, arXiv 2209.00840](https://arxiv.org/abs/2209.00840)
- DynaBench: LlamaGuard3 reaches 13.1% F1 on the test set. [F] — [Hoover et al. 2025](https://arxiv.org/abs/2509.02563)
- PolicyGuardBench is listed as an ICML 2026 poster. [S] — [ICML 2026 listing](https://icml.cc/virtual/2026/poster/60652)

### Inferences
- Two independent groups (AWS on ConditionalQA, Aethis on LegalBench) already evaluate formalize-then-verify systems on these exact datasets, which gives a reviewer-recognisable precedent and baselines to compare against; the AWS augmentation cannot be reused because it is not public.
- Datasets where frontier models are near ceiling (Aethis, COLIEE Task 4, RuleArena airline) cannot support an abstention study on their own; SARA numeric, DeonticBench hard subsets, RuleArena tax/NBA and ShARC/ConditionalQA (accuracy unknown for 2026 models) are better candidates.

### Gaps
- No 2025–2026 frontier-model accuracy on ShARC or ConditionalQA was found; a search returned nothing for either.
- Whether the Aethis paper is peer-reviewed was not established; it is a vendor-authored arXiv preprint.

---

## 9. Known problems, including contamination

### Takeaway
Every strong candidate has at least one reviewer-visible weakness: contamination and a single rule corpus (SARA), crowd noise and artificial dialogs (ShARC), no legal verification and no licence (ConditionalQA), LLM-generated programs and narratives (DeonticBench), drifting inputs (DeonticBench v1→v2, TaxCalcBench).

### Cited Findings
- LegalBench acknowledges "It is thus possible that some LegalBench tasks leaked into pretraining data" and classifies tasks by prior public availability. [F] — [Guha et al. 2023](https://arxiv.org/abs/2308.11462)
- DeonticBench v1 and v2 scores "are not comparable"; v2 amended 352 inputs, removed 112 cases, and removed "leaked findings" from USCIS-AAO narratives. [P] — [card](https://huggingface.co/datasets/gydou/DeonticBench)
- ConditionalQA's authors criticise ShARC: "the conversation history is generated by annotators with the original rule text in hand, making the conversation artificial", and its context "is usually short". [F] — [Sun et al. 2021](https://arxiv.org/abs/2110.06884)
- Housing QA: "Not all states are represented", "Not all statutes included in the `statutes` field are necessary for answering the question", and all content is accurate only as of 2021. [P] — [card](https://huggingface.co/datasets/reglab/housing_qa)
- SARA's Prolog facts contained at least one error that survived until October 2026 (`tax_case_7`). [P] — [SARA v3 page](https://nlp.jhu.edu/law/sara_v3/)
- TaxCalcBench records 167 web-search runs scored incorrect because the model searched for the test case itself, and the repository "has drifted since the original" paper. [P] — [README](https://github.com/column-tax/tax-calc-bench)
- PolicyBench federal references use the section 1 rate schedule, not the IRS Tax Table, so a correct table-based answer can miss the $1 tolerance. [P] — [benchmark card](https://github.com/PolicyEngine/policybench/blob/main/docs/benchmark_card.md)
- Aethis scenarios are "Adversarial toward LLM reasoning... not to be representative of typical case distributions", and accuracy cells shifted between model snapshots with no version change. [P] — [dataset card](https://github.com/Aethis-ai/confidently-wrong-benchmark/blob/main/dataset/README.md)
- ARc's reported ConditionalQA dev count (391 labelled QAs over 59 documents) differs from the original paper's 285 dev questions over 59 documents. [F] — [ARc](https://arxiv.org/abs/2511.09008); contrasted with [ConditionalQA](https://arxiv.org/abs/2110.06884)
- A search summary of DeonticBench reported 44.4% (SARA numeric) and 46.6 macro-F1 (Housing) as best hard-subset results; the v2 paper reports 74.4% and 72.6. The lower figures appear to belong to v1. [S] versus [F] — [arXiv listing](https://arxiv.org/abs/2604.04443); [v2 HTML](https://arxiv.org/html/2604.04443v2)

### Inferences
- Contamination is likely for SARA (public since 2020), ShARC (2018), ConditionalQA dev (2021), LegalBench (2023) and RuleArena (2024). None of these sources publishes a contamination measurement; the public-test datasets cannot rule it out.
- For a formalize-then-decide method, contamination affects the LLM baseline more than the symbolic executor, but it also affects the formalization step if the model has seen the Prolog (SARA) or reference programs (DeonticBench).
- Version pinning is mandatory: SARA (v1/v2/v3/v3.1), DeonticBench (v1.0/v2.0), tau-bench (deprecated repo vs tau2), TaxCalcBench (paper commit vs current).

### Gaps
- No published contamination or memorization study was found for SARA, ShARC or ConditionalQA.

---

## 10. Ranked shortlist of the five best datasets, with the main obstacle for each

### Takeaway
Ranked for a solo researcher who needs reviewer-acceptable gold without annotators: (1) SARA v3.1, (2) ShARC, (3) DeonticBench v2.0, (4) ConditionalQA yes/no subset, (5) LegalBench rule-application tasks. A defensible study combines one structured-facts dataset (SARA) with one many-rule-texts dataset (ShARC) and reports DeonticBench hard subsets for comparability with 2026 work.

### Cited Findings
1. **SARA v3.1** — expert-written cases, hand-written Prolog facts and an executable hand-written statute program; MIT-style licence; 276 binary + 100 numeric cases; current as of October 2026. **Main obstacle**: one statute corpus (9 sections, 138 subsection targets with only two cases each), so cross-rule calibration needs subsection-level units; public since 2020, so contamination is likely. [P] — [SARA](https://nlp.jhu.edu/law/sara/); [SARA v3.1](https://nlp.jhu.edu/law/sara_v3/)
2. **ShARC** — 948 distinct real government rule snippets, about 7 scenarios per snippet, Yes/No/Irrelevant labels, CC BY-SA 3.0, test set public since February 2024. **Main obstacle**: crowd gold with 72.3% three-way answer agreement (κ 0.71) and free-text scenarios that need fact extraction; share-alike licence. [F] [P] — [paper](https://arxiv.org/abs/1809.01494); [HF card](https://huggingface.co/datasets/UCLNLP/sharc)
3. **DeonticBench v2.0** — 1,942 tasks over tax, airline, housing and immigration with labels inherited from human, program and adjudicator sources; CC BY 4.0; AAAI 2027; hard subsets where the best models reach 74.4% (tax) and 72.6 macro-F1 (housing). **Main obstacle**: reference Prolog and USCIS narratives are LLM-generated and audited, cases are free text, and SARA plus Airline share two fixed rule corpora; state the version. [P] [F] — [card](https://huggingface.co/datasets/gydou/DeonticBench); [paper](https://arxiv.org/html/2604.04443v2)
4. **ConditionalQA (yes/no subset, 1,751 questions)** — 652 real UK policy pages with human answers and explicit conditions; the dataset AWS chose to evaluate Automated Reasoning checks. **Main obstacle**: no explicit data licence, test answers held on Codalab (only 285 dev questions over 59 documents are locally scorable), answers "NOT verified by legal professionals", free-text scenarios. [F] [P] — [paper](https://arxiv.org/abs/2110.06884); [repo](https://github.com/haitian-sun/ConditionalQA)
5. **LegalBench rule-application / rule-conclusion tasks** — hand-crafted by legal professionals, CC BY 4.0, NeurIPS Datasets and Benchmarks, test public, already used to evaluate a formalize-then-execute engine on 949 cases. **Main obstacle**: one short rule per task (about a dozen rule texts in total), free-text fact patterns, the diversity tasks are programmatically generated, and leakage is acknowledged by the authors. [F] [P] — [paper](https://arxiv.org/abs/2308.11462); [HF card](https://huggingface.co/datasets/nguha/legalbench)

Near misses, with the reason each was not ranked:
- **RuleArena** — MIT, ACL 2025, program and annotator gold, generated from structured parameters; only three rule documents and mostly arithmetic; its airline domain is already inside DeonticBench. [F] — [paper](https://arxiv.org/html/2412.08972)
- **Aethis "Confidently Wrong"** — the only fully structured, CC BY 4.0 dataset with rule text and expected outcomes; four to five rule texts, half synthetic, adversarially sampled, vendor-authored, frontier models near ceiling. [P] — [repo](https://github.com/Aethis-ai/confidently-wrong-benchmark)
- **BeNYfits** — best structural fit (82 rule texts, structured households, human-written checkers); no download location verified. [F] — [paper](https://arxiv.org/abs/2502.19610)
- **Housing Statute QA** — 6,853 expert-answered questions, CC BY-SA 4.0; tests reading of the statute, not application to case facts. [P] — [card](https://huggingface.co/datasets/reglab/housing_qa)

### Inferences
- The ranking weights gold credibility and licence first, then number of distinct rule texts, then structured facts. If the paper's central claim is calibration across rule texts, ShARC and ConditionalQA move ahead of SARA; if the claim is correctness of formalization without an extraction confound, SARA and the Aethis benchmark move ahead.
- SARA's subsection-level design (one positive and one negative case per subsection) gives 138 small rule units, which may serve as "distinct rule texts" for calibration if each subsection is formalized separately; two cases per unit is too few for per-rule calibration but adequate for pooled calibration.
- BeNYfits is worth one email to its authors: if released, it would outrank everything except SARA on structure.

### Gaps
Things looked for and not found:
- **An open benchmark released by AWS for Bedrock Automated Reasoning checks.** The paper's data-availability statement says its ConditionalQA augmentation is non-public.
- **A dataset named "BenefitsBench".** Found instead: BeNYfits (release unverified), Vals Public Benefits Bench (no download found), Cornell SNAP scenarios (gated), Propel's 25-case sheet (no licence), PolicyBench (no rule text).
- **An open Medicaid eligibility dataset with rule text and labelled cases.** None found.
- **Datasets named "LegalRuleBench", "RegBench", "ComplianceBench" or "TaxBench".** No dataset under these names surfaced. "PolicyBench" resolves to two unrelated projects (PolicyEngine's tax-benefit benchmark and an ACL 2026 Findings policy-comprehension benchmark), neither a rule-text-plus-case-decision set. "RuleBench" (arXiv 2407.08440) and "RULER" (AAAI 2026) exist but were read at abstract level only and appear to be constructed or auto-generated rule-following tests.
- **An open HR-policy compliance dataset.** None found. For expenses, only ReimburseBench (151 multimodal workflows).
- **An open prior-authorization or coverage-policy dataset with patient cases and approve/deny gold.** Found only partial matches at abstract or snippet level: a health-insurance appeals outcome benchmark (arXiv 2508.03718), a Korean anticancer reimbursement benchmark (74 regimens, 222 cases), and AusClinBench (30 public items).
- **A visa or immigration dataset with structured applicants and gold decisions beyond Aethis.** Found at abstract level: a French immigration benchmark with 52 synthetic profiles, ImmigrationReason (12,375 AAO decisions with LLM-extracted structure), and DeonticBench's USCIS-AAO split.
- **A content-moderation dataset with written policy text and human-labelled items under a clear licence.** The Jigsaw Agile Community Rules competition (Reddit rule plus comment plus violation label) is described only in search snippets; its data page and licence were not verified. DynaBench's 543-example test set and CoSApien's 200 prompts are the verified small alternatives.
- **"CoSafe" and a standalone "GuardBench" policy-compliance dataset.** Not located in this run.
- **Inter-annotator agreement for SARA, ConditionalQA and ContractNLI**, and **2026 frontier-model accuracy on ShARC and ConditionalQA.** Not found.
- **Primary-source confirmation for LawBench and LexGLUE task structure, GuardAgent (EICU-AC, Mind2Web-SC), ShieldAgent-Bench, SOPBench, Poly-Guard and PrivaCI-Bench.** These were read at abstract level only; none appeared to offer real rule text with human-labelled case decisions.
