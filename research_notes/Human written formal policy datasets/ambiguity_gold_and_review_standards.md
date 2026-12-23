# Ambiguity benchmarks with gold reading sets, and what ICML/NeurIPS/ICLR reviewers accept as evidence for conformal / selective methods on structured outputs

Research date: 2026-12-20.

**How each fact was obtained (tags used throughout):**

- **[P]** read on the primary page (project page, repository, licence file, official conference page, arXiv listing page).
- **[FT]** read in the paper's full text (arXiv HTML, through a fetch tool that answers questions about the page; pages longer than about 100k characters were cut off there unless a second read is noted).
- **[ABS]** abstract only.
- **[OR]** read in an OpenReview review, meta-review or author response. Text was pulled from the OpenReview API for 28 forums; quotes are verbatim. I read every meta-review in full, and the reviews through a keyword filter on the weakness and question fields (dataset, synthetic, real-world, annotation, exchangeability, calibration, baseline, model count, licence), not end to end.
- **[ORI]** OpenReview index record only (title and venue line from OpenReview search).
- **[SN]** search snippet only; the page itself was not opened.

Rating scales differ by venue and year (ICLR and NeurIPS 2024 use 1-10; NeurIPS 2025, ICML 2025/2026 and ICLR 2027 use shorter scales), so raw scores are not comparable across rows.

---

## A1. Which open benchmarks pair ambiguous natural-language inputs with several gold formal readings, and who wrote the inputs and the readings?

### Takeaway

Only one sizeable benchmark has human-written ambiguous inputs *and* human-written alternative readings that each come with an executable form: AMBROSIA (text-to-SQL, 1,277 ambiguous questions, 2,965 interpretations). Every other multi-reading formal benchmark found is template-generated (AmP/LAmP), rule- and LLM-generated (AmbiQT, SQUAB, CLARITY), or small and author-annotated from LLM drafts (ARCS); no policy, legal, requirements or temporal-logic corpus with human-written reading sets was found.

### Cited Findings

**Summary table.** "Readings" means the alternative interpretations attached to one ambiguous input.

| Benchmark (venue) | Inputs written by | Readings written by | Every reading executable / logical? | Size | Ambiguity types | Target | Tag |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **AMBROSIA** (NeurIPS 2024 D&B, spotlight) | Humans (Prolific annotators), starting from templates for scope and attachment | Natural-language interpretations: humans. SQL: templates for scope and attachment; 10 expert annotators for vagueness | Yes, one SQL per interpretation, executed to check distinct non-empty results | 1,277 ambiguous questions; 2,965 interpretations; 846 databases; 16 domains; 2 readings (scope, attachment) or 2-3 (vague) | Scope 501, attachment 362, vagueness 414 | SQL | FT |
| **AmbiQT** (EMNLP 2023) | Spider questions (human), unchanged | Rules plus ChatGPT synonyms applied to schema and gold SQL | Yes, 2 SQL per question | 3,046 (C 1,240; T 1,417; J 288; P 101) | Column synonyms, table synonyms, join, precomputed aggregates (schema-level) | SQL | FT, P |
| **AmP / LAmP** (ICLR 2024) | Templates | Templates | Yes, 2 logical forms per input | 200 test items per type used in zero-shot (1,000); total not stated in text read | PP attachment, quantifier scope, inverse scope, pronoun coreference, conjunction | First-order logic, Lisp | FT, P |
| **ARCS** (arXiv Oct 2026, no venue) | gpt-4.1 candidates, selected by authors | Authors, revising LLM drafts | Yes, "all valid ambiguity points, interpretations, and SQL queries" | 311 or 331 tasks (paper inconsistent), 101 unique questions, 413 unique SQL, 6 real databases | "Unconstrained" | SQL | FT |
| **BIRD-Interact** (ICLR 2026 oral) | Human annotators inject ambiguity into BIRD-style tasks | One ground-truth SQL per sub-task (not a set of readings) | One gold SQL plus test cases | 600 (Full), 300 (Lite; README says 270); 3.89 / 5.16 ambiguities per task | Intent-level, implementation-level, knowledge, environment | SQL (PostgreSQL) | FT, P |
| **nl2spec expert set** (CAV 2023) | 5 experts | Experts, one formula per instance | One LTL formula each | 36 instances, at least 9 ambiguous | Operator precedence, semantic | LTL | FT |
| **SQUAB** (EMNLP 2025) | Automatic generator (SQL plus LLM) | Automatic | Yes (generated) | Generator, not fixed | Column, scope, attachment, unanswerable | SQL | SN |
| **CLARITY** (ACL 2026 Industry) | Automatic "constraint-driven pipeline" | Automatic | Not stated | Not stated | Ambiguity and unanswerability | SQL | ABS |
| **PRACTIQ** (NAACL 2025) | "Generated" conversations | Generated | Clarified SQL | Not stated | 4 ambiguous + 4 unanswerable categories | SQL | ABS |
| **Ambig-SWE** (ICLR 2026) | GPT-4o rewrites of SWE-bench Verified issues | n/a (one reference patch) | No reading sets | Not read | Underspecification | Code | SN |
| **HumanEvalComm** (TOSEM 2025) | Authors hand-edited HumanEval | n/a | No reading sets | 164 originals (762 variants per a secondary source) | Ambiguity, inconsistency, incompleteness | Code | SN |
| **AmbiEnt** (EMNLP 2023) | Linguist-annotated | Not formal | No | 1,645 | Mixed linguistic | NLI labels | ABS |
| **AmbigQA** (EMNLP 2020) | NQ-open questions | Natural-language question rewrites | No | 14,042 | Open-domain QA | none | ABS |
| **CLAMBER** (ACL 2024) | Taxonomy-based construction | Not formal | No | ~12K | Information needs | none | ABS |
| **AmbiK** (ACL 2025) | LLM-assisted, human-validated | Textual plans | No | 1,000 pairs | Preferences, common sense, safety | none | ABS |
| **AmbigNLG** (EMNLP 2024) | Annotated instructions | Not formal | No | 2,500 | Instruction ambiguity | none | ABS |
| **ReqEval** (NLP4RE 2020) | Real requirement sentences | Binary ambiguous / unambiguous labels | No | 200 sentences, 102 ambiguous, 5 annotators | Referential | none | SN |

**AMBROSIA details**

- Counts: 1,277 ambiguous questions (scope 501, attachment 362, vague 414); 2,965 unambiguous interpretations (scope 1,002, attachment 724, vague 1,239); 846 multi-table databases averaging about 5 tables; 16 domains. The fetch tool also returned "4,242" as a total, which equals 1,277 + 2,965 [FT] — [AMBROSIA arXiv HTML v2](https://arxiv.org/html/2406.19073v2)
- Who wrote what: questions and interpretations were written by annotators recruited on Prolific (native English speakers with SQL or database experience); 20 annotators for the text-only tasks and 10 who wrote SQL, 30 in total; pay £9 per hour, total budget £1,600 [FT] — [AMBROSIA arXiv HTML v2](https://arxiv.org/html/2406.19073v2)
- SQL provenance: SQL for scope and attachment was generated automatically from templates; SQL for vagueness was written by the 10 expert annotators; queries were executed to confirm non-empty, distinct results [FT] — [AMBROSIA arXiv HTML v2](https://arxiv.org/html/2406.19073v2)
- Databases are not real: they were generated with the OpenChat-7B LLM; 881 of 1,883 concept predictions (47%) were kept after manual filtering [FT] — [AMBROSIA arXiv HTML v2](https://arxiv.org/html/2406.19073v2)
- No inter-annotator agreement figure is reported in the text read; about 10% of the data is reserved for few-shot use [FT] — [AMBROSIA arXiv HTML v2](https://arxiv.org/html/2406.19073v2)
- Venue: NeurIPS 2024 Datasets and Benchmarks Track, spotlight [P] — [arXiv listing](https://arxiv.org/abs/2406.19073); [NeurIPS proceedings](https://proceedings.neurips.cc/paper_files/paper/2024/hash/a4c942a8405cc910f0a833d28d2573cc-Abstract-Datasets_and_Benchmarks_Track.html)
- Reviewer scores 9, 7, 7, 7. One reviewer objected that "test data (or the benchmark) involves a significant participation of LLMs with pre-defined templates"; the authors answered that "although the collection process for scope and attachment ambiguities used templates, all questions and interpretations were written and verified by human annotators (the edit distance between templates and responses ranges from 9 to 12)" [OR] — [OpenReview forum IlFk5U9cEg](https://openreview.net/forum?id=IlFk5U9cEg)
- Another reviewer: "while the benchmark is large in size, it ultimately covers only a few types of ambiguity and patterns", and noted that the generated databases cannot be claimed to "cover all kinds of data, especially if we think about proprietary, enterprise data" [OR] — [OpenReview forum IlFk5U9cEg](https://openreview.net/forum?id=IlFk5U9cEg)
- A later paper describes AMBROSIA as having "human-written questions, manually or template-based SQL, and synthetic databases", and its databases as synthesized with 3-5 rows per table and at most one ambiguity point per question [FT] — [Disambiguate First, Parse Later](https://arxiv.org/html/2502.18448v2); [ARCS](https://arxiv.org/html/2610.09396)

**AmbiQT details**

- 3,046 examples in four categories (C 1,240; T 1,417; J 288; P 101), each with two SQL queries, built by modifying Spider [FT] — [AmbiQT on ar5iv](https://ar5iv.labs.arxiv.org/html/2310.13659)
- Construction: for C and T, ChatGPT proposes two synonyms per column or table and the gold SQL is rewritten once per synonym; J and P are rule-based schema edits; the paper text read mentions no human checking or writing of examples [FT] — [AmbiQT on ar5iv](https://ar5iv.labs.arxiv.org/html/2310.13659)
- The repository confirms ChatGPT-generated synonym files and `generate.py` scripts that start from the Spider files [P] — [AmbiQT repository](https://github.com/testzer0/AmbiQT)
- Venue: EMNLP 2023 main [P] — [arXiv listing](https://arxiv.org/abs/2310.13659)

**AmP / LAmP details**

- The paper calls the dataset AmP; the repository README calls it LAmP ("Linguistically Ambiguous Parsing") [FT, P] — [AmP arXiv HTML](https://arxiv.org/html/2306.00824v2); [repository](https://github.com/esteng/ambiguous_parsing)
- Synthetic and template-based: templates are filled with lexical items; each ambiguous input has two logical forms; targets are first-order logic and Lisp; five ambiguity types [FT, P] — [AmP arXiv HTML](https://arxiv.org/html/2306.00824v2); [repository](https://github.com/esteng/ambiguous_parsing)
- Human data is limited to a small judgment study: 20 development examples for each of four types, 3 annotators each (80 items; 38 with disagreement, 42 with full agreement) [FT] — [AmP arXiv HTML](https://arxiv.org/html/2306.00824v2)
- Venue: ICLR 2024 poster, scores 8, 6, 6, 8 [OR] — [OpenReview forum qL9gogRepu](https://openreview.net/forum?id=qL9gogRepu)
- The area chair wrote: "The argument the author provide on synthetic data is not convincing. The dataset can shed some light on the problem of ambiguity, but with no real language (and no account for conversational aspect), the implications of findings is limited." [OR] — [OpenReview forum qL9gogRepu](https://openreview.net/forum?id=qL9gogRepu)
- The authors' own answer to the synthetic-data question was: "Because of a lack of real-world data on ambiguity, we don't have quantitative results here." A reviewer added that "In more real-world semantic parsing tasks there can be dramatically more than just two possible semantic parses." [OR] — [OpenReview forum qL9gogRepu](https://openreview.net/forum?id=qL9gogRepu)

**Natural language to temporal logic**

- nl2spec: a user study with five "experts in the field" produced 36 hard NL-LTL instances, at least 9 with ambiguous natural language (operator precedence and semantic ambiguity); each instance appears to carry one expert formalization, not several readings; the text does not say the expert set is released separately from the code repository [FT] — [nl2spec arXiv HTML](https://arxiv.org/html/2303.04864)
- nl2spec is indexed as CAV 2023 [ORI] — [OpenReview record zZhRPHmrJj](https://openreview.net/forum?id=zZhRPHmrJj)
- A 2026 paper (LTLGuard) scores against nl2spec under two strategies, one counting only the single expert interpretation and one that "also accepts plausible alternative formalizations" [SN] — [LTLGuard](https://arxiv.org/pdf/2603.05728)
- VLTL-Bench (arXiv 2507.00877): three state spaces (Warehouse, Traffic Light, Search and Rescue), "thousands" of NL specifications with lifted and grounded LTL and traces, hosted on Kaggle; nothing in the snippet indicates ambiguity annotation or multiple readings [SN] — [VLTL-Bench](https://arxiv.org/abs/2507.00877v2)
- Lang2LTL (CoRL 2023): evaluated in 21 city-scale environments and on 52 robot commands; the abstract mentions no ambiguity annotation [ABS] — [Lang2LTL](https://arxiv.org/abs/2302.11649)
- NeuroSTAR (arXiv 2609.03161) audits earlier NL-LTL data, finds wording such as "first" that can be read two ways, and removes or edits about 48% of entries [SN] — [NeuroSTAR](https://arxiv.org/pdf/2609.03161)
- An NFM 2026 workshop paper has an LLM enumerate distinct LTL interpretations of a requirement along timing, scope and duration; it is a method, not a labelled dataset [SN] — [NFM 2026 workshop paper](https://nfm2026.github.io/workshop/Session%205_%20Paper%20Session/11_Ambiguity_Reduction_in_Natu.pdf)

**"Autoformalization for Ambiguous Inputs" (Shen, Liao, Vatsa, Eiers; arXiv 2611.00340)**

- It exists, is listed under cs.SE with no venue ("40 pages, including supplementary material; 7 figures") [P] — [arXiv listing 2611.00340](https://arxiv.org/abs/2611.00340)
- It introduces no new benchmark. It evaluates seven workflows on AMBROSIA (3,437 inputs in the main comparison), AmbiQT (2,741 or 3,046 inputs depending on workflow) and AmP (1,000 inputs, 200 per type). Its only stated release is "Code, model outputs, and per case scores are stored in the project repository", with no URL in the text read (both halves of the page were read) [FT] — [arXiv HTML 2611.00340](https://arxiv.org/html/2611.00340)
- On reuse it says only "Reuse of data and upstream code follows their source licenses"; it tests one generator family (DeepSeek) and lists that as a limitation [FT] — [arXiv HTML 2611.00340](https://arxiv.org/html/2611.00340)

**"Fixing FOLIO and MALLS" (EMNLP 2026)**

- Listed as arXiv 2606.02837 with an EMNLP 2026 main-conference version; a manual audit found roughly 39% of FOLIO validation entries and 36% of a MALLS test subset incorrectly annotated (arXiv v1; the EMNLP version reports 42.5% and 42%); human-verified annotations and code at github.com/dslab-uniud/Fixing-FOLIO-and-MALLS [SN] — [arXiv 2606.02837](https://arxiv.org/abs/2606.02837); [ACL Anthology PDF](https://aclanthology.org/2026.emnlp-main.576.pdf)
- A snippet from the EMNLP PDF says some statements "admit multiple, non-equivalent yet defensible interpretations" [SN] — [ACL Anthology PDF](https://aclanthology.org/2026.emnlp-main.576.pdf)

**Text-to-SQL variants with ambiguity annotation**

- BIRD-Interact: 600 tasks (Full) and 300 (Lite), averaging 3.89 and 5.16 ambiguities per task; Section 3.2 says 12 expert annotators were recruited while the ethics statement says "All annotation and task creation were carried out by the authors themselves"; each sub-task has a single ground-truth SQL judged by executable test cases [FT] — [BIRD-Interact arXiv HTML v3](https://arxiv.org/html/2510.05318v3)
- BIRD-Interact is an ICLR 2026 oral [ORI] — [OpenReview record nHrYBGujps](https://openreview.net/forum?id=nHrYBGujps)
- ARCS: 6 databases (five from BIRD, one from Spider 2.0), 101 unique questions, 413 unique SQL queries; gpt-4.1 generated candidate questions and first drafts of ambiguity points, interpretations and SQL, which the authors then selected and revised (about 2.5 hours per question, one annotator); no agreement statistic; best model reaches 51% end-to-end execution accuracy [FT, ABS] — [ARCS arXiv HTML](https://arxiv.org/html/2610.09396); [ARCS listing](https://arxiv.org/abs/2610.09396)
- PRACTIQ: four-turn "generated" conversations over four ambiguous and four unanswerable categories; indexed as NAACL 2025 long paper [ABS, ORI] — [PRACTIQ listing](https://arxiv.org/abs/2410.11076); [OpenReview record PCwqRXh3pL](https://openreview.net/forum?id=PCwqRXh3pL)
- SQUAB (EMNLP 2025 main): an automatic generator of ambiguous and unanswerable test sets that "reduces test generation costs by up to 99% compared to human-based solutions" [SN] — [SQUAB, ACL Anthology](https://aclanthology.org/2025.emnlp-main.906)
- CLARITY (ACL 2026 Industry): data produced automatically by a "constraint-driven pipeline" that converts executable SQL into ambiguous queries [ABS] — [CLARITY listing](https://arxiv.org/abs/2604.22313)
- Sphinteract (PVLDB 18(4)): a clarification framework evaluated on KaggleDBQA and BIRD; no released ambiguity-annotated BIRD variant was found [SN] — [Sphinteract, PVLDB](https://www.vldb.org/pvldb/vol18/p1145-zhao.pdf)
- AmbiSQL (arXiv 2508.15276): a demo system; its interface ships 40 ambiguous queries curated from BIRD and TAG; no benchmark of that name was found [SN] — [AmbiSQL](https://arxiv.org/abs/2508.15276v1)

**Code**

- Ambig-SWE (ICLR 2026): each underspecified issue is "a synthetic version generated using GPT-4o" from SWE-bench Verified; naturally underspecified issues were not used because they lack paired complete specifications [SN] — [Ambig-SWE arXiv HTML](https://arxiv.org/html/2502.13069v3); [ICLR 2026 page](https://iclr.cc/virtual/2026/poster/10009007)
- HumanEvalComm: built by hand-editing HumanEval problem descriptions for ambiguity, inconsistency and incompleteness; published in ACM TOSEM (January 2025) [SN] — [HumanEvalComm](https://arxiv.org/abs/2406.00215v2)
- ClarifyGPT: evaluated on MBPP-sanitized and MBPP-ET (and two more benchmarks not named in the abstract); the abstract does not describe multiple reference programs; indexed as Proc. ACM Softw. Eng. 2024 [ABS, ORI] — [ClarifyGPT listing](https://arxiv.org/abs/2310.10996); [OpenReview record ksi0mpiGhe](https://openreview.net/forum?id=ksi0mpiGhe)

**Non-formal ambiguity sets (for completeness)**

- AmbiEnt: 1,645 examples, "linguist-annotated", EMNLP 2023 [ABS] — [AmbiEnt listing](https://arxiv.org/abs/2304.14399)
- AmbigQA: 14,042 NQ-open questions; disambiguation is by natural-language question rewrites; EMNLP 2020 [ABS] — [AmbigQA listing](https://arxiv.org/abs/2004.10645)
- CLAMBER: about 12K items, ACL 2024 [ABS] — [CLAMBER listing](https://arxiv.org/abs/2405.12063)
- AmbiK: 1,000 ambiguous/unambiguous task pairs, "collected with the assistance of LLMs and is human-validated", ACL 2025 [ABS] — [AmbiK listing](https://arxiv.org/abs/2506.04089)
- AmbigNLG: 2,500 annotated instances, EMNLP 2024 [ABS] — [AmbigNLG listing](https://arxiv.org/abs/2402.17717)
- Scope Ambiguities in LLMs (TACL): "almost 1,000 unique scope-ambiguous sentences" annotated for human judgments; the abstract does not say the readings are formalized [ABS] — [Kamath et al. listing](https://arxiv.org/abs/2404.04332)

**Policy, legal, requirements**

- ReqEval: 200 requirement sentences labelled ambiguous or unambiguous by five annotators, 102 marked ambiguous; binary labels, not readings [SN] — [ReqEval task page](https://nlp4re.github.io/2020/reqeval.html)
- PURE is used as a source of requirement statements (a replication study sampled 200 from seven domains); no formal readings were mentioned [SN] — [Replication in RE](https://arxiv.org/pdf/2304.10265)
- Legal: a May 2026 paper compares several LLM-generated formalizations of ten EU provisions and has experts review SAT-derived disagreement cases; it is a method and analysis, not a released gold benchmark [SN] — [arXiv 2605.25186](https://arxiv.org/abs/2605.25186)
- "Safe Autoformalization" (arXiv 2611.31571, no venue): 20 expert-adjudicated cases on security-critical AWS properties; the abstract mentions no data release [ABS] — [arXiv 2611.31571](https://arxiv.org/abs/2611.31571)

### Inferences

- "Human-written gold reading sets" is defensible for AMBROSIA only with a precise wording: the ambiguous questions and the natural-language interpretations are human-written; the SQL is human-written for vagueness (414 questions) and template-generated for scope and attachment (863 questions); the databases are LLM-generated and tiny. A reviewer already raised the template point, and the benchmark's own authors answered it, so the wording above is the safe one.
- AmbiQT and AmP must be labelled as rule/LLM-generated and template-generated respectively. The ICLR 2024 area chair's remark on AmP shows that a synthetic-only ambiguity evaluation draws exactly the objection the researcher wants to avoid.
- AMBROSIA's gold interpretations are checked to return distinct non-empty results on the benchmark database. For a method that answers only when all readings agree, this gives a clean testable prediction: on ambiguous AMBROSIA items the correct behaviour is to withhold, on the paired unambiguous interpretations it is to answer.
- BIRD-Interact and nl2spec give human-written ambiguity but a single gold formal form; they can test "abstain or ask when ambiguous", not coverage of a reading set.
- The domain gap is real: none of the usable multi-reading benchmarks is policy text. The policy-like claim has to rest on a different kind of evidence (rule-text and case-decision data, covered in a sibling note) plus the ambiguity benchmarks as the calibrated-set evidence.

### Gaps

- The exact unit attached to "4,242" in the AMBROSIA paper (I only confirmed it equals 1,277 + 2,965) and the exact official evaluation split. Later papers cite different sizes: "about 1K ambiguous questions and 2K interpretations" ([Disambiguate First](https://arxiv.org/html/2502.18448v2)), 1,139 questions ([ARCS table](https://arxiv.org/html/2610.09396)), 3,437 inputs ([Shen et al.](https://arxiv.org/html/2611.00340)), and 131 ambiguous plus 309 unambiguous test items ([AIR](https://arxiv.org/abs/2610.24248)). None of these papers explained the difference in the text I read.
- Total size of the AmP/LAmP release: not stated in the paper text or README read.
- Whether "Fixing FOLIO and MALLS" releases alternative readings for ambiguous sentences or only corrected single annotations: only snippets were read.
- ARCS: no confirmed download URL or data licence; the paper is inconsistent on 311 versus 331 tasks.
- ASQA, TACO (CoRR 2026, "open-domain text-to-SQL with ambiguous and cross-database queries") and "Evaluating Ambiguous Questions in Semantic Parsing" (ICDEW 2024) were seen only as index records and not opened.
- Ambig-SWE, HumanEvalComm, SQUAB, VLTL-Bench, ReqEval and the legal paper were read only as search snippets.

---

## A2. What are the licences and exact access conditions, and may results be published without restriction?

### Takeaway

None of the three core benchmarks restricts publishing results. AMBROSIA is CC BY 4.0 but sits behind a password-protected download with a request not to re-upload it; AmbiQT is MIT; LAmP uses a BSD-style licence with an added clause forbidding redistribution of the data in text formats. All three conditions are met by shipping a download script instead of the data.

### Cited Findings

- AMBROSIA licence: the paper says the data, instructions and code are "publicly available under the CC BY 4.0 license", and the datasheet portion says the dataset is "distributed under CC BY 4.0", with no third-party IP restrictions and no tasks for which it should not be used [FT] — [AMBROSIA arXiv HTML v2](https://arxiv.org/html/2406.19073v2)
- The code repository README repeats: "AMBROSIA and all released software are distributed under CC BY 4.0." [P] — [saparina/ambrosia](https://github.com/saparina/ambrosia)
- AMBROSIA access: the project page serves the dataset through a password-protected link, prints the password on the page, and asks users: "do not upload our dataset to GitHub or Transformers Hub", so that it is not used to train LLMs [P] — [AMBROSIA project page](https://ambrosia-benchmark.github.io/)
- The password protection and the no-upload request do not appear in the paper text or datasheet read, nor in the repository README; they appear only on the project page [FT, P] — [AMBROSIA arXiv HTML v2](https://arxiv.org/html/2406.19073v2); [saparina/ambrosia](https://github.com/saparina/ambrosia)
- A NeurIPS reviewer judged that "the supplementary material file contains a good datasheet that I believe is sufficient for the requirements of the track" [OR] — [OpenReview forum IlFk5U9cEg](https://openreview.net/forum?id=IlFk5U9cEg)
- AmbiQT: MIT licence per the repository [P] — [AmbiQT repository](https://github.com/testzer0/AmbiQT)
- LAmP licence file: BSD-2-Clause-style terms plus a third clause: "Redistribution of the data is allowed only in a compressed format. Redistribution of the data in text formats is prohibited." The README adds: "Please do not re-upload the data in a machine-readable format (e.g. .txt, .json, etc.)". Neither restricts publishing results [P] — [LAmP LICENSE](https://raw.githubusercontent.com/esteng/ambiguous_parsing/main/LICENSE); [repository README](https://github.com/esteng/ambiguous_parsing)
- BIRD-Interact: code MIT, dataset CC BY-SA 4.0; public data on Hugging Face; ground truth is withheld: "we do not include GT solution sqls and test cases along with data", to be requested by e-mail with a subject tag and "sent automatically" [P] — [BIRD-Interact repository](https://github.com/bird-bench/BIRD-Interact)
- CLARITY's arXiv page carries CC BY-NC-SA 4.0 (the paper's licence; the data licence was not confirmed) [P] — [CLARITY listing](https://arxiv.org/abs/2604.22313)

### Inferences

- AMBROSIA's request is a courtesy request layered on a licence that legally permits redistribution. Honouring it costs nothing: cite the benchmark, state CC BY 4.0, and release code that downloads from the official page. This also satisfies the NeurIPS checklist item on existing assets (see B3).
- Publishing per-item model outputs that reproduce AMBROSIA questions or LAmP sentences in plain text would cut against the spirit of both requests. Releasing outputs keyed by item ID avoids this.
- BIRD-Interact's e-mail step is not a redistribution bar, but it means a reviewer cannot rerun the evaluation without contacting the maintainers; it is weaker as a headline reproducibility asset than a directly downloadable set.

### Gaps

- I did not download any dataset, so I did not inspect licence files inside the archives.
- No statement was found on whether AMBROSIA has since been mirrored on Hugging Face by third parties.
- Data licences for ARCS, SQUAB and PRACTIQ were not confirmed.

---

## A3. Which later papers (2024-2026) evaluated on these benchmarks, at which venues, and what are the best reported numbers?

### Takeaway

AMBROSIA and AmbiQT are now the standard pair for ambiguity in text-to-SQL, used together by at least three follow-up papers read here; finding every gold interpretation remains hard (full coverage 18.8% on AMBROSIA in the strongest peer-reviewed result read). Splits and metrics differ from paper to paper, so numbers are not directly comparable, and I found no accepted main-track ICML/NeurIPS/ICLR method paper that evaluates on them.

### Cited Findings

- Original AMBROSIA results: best zero-shot recall on ambiguous questions 30.7% (Llama3-70B, prompt) against 64.5% on unambiguous; best AllFound 1.9%; best precision on ambiguous 51.1% (GPT-4o); few-shot Llama3-70B reaches 32.4% recall and 3.7% AllFound [P, FT] — [AMBROSIA leaderboard](https://ambrosia-benchmark.github.io/); [AMBROSIA arXiv HTML v2](https://arxiv.org/html/2406.19073v2)
- Original AmbiQT results (execution match, top-5): LogicalBeam BothInTopK 28.0% (C), 42.6% (T), 59.4% (J), 24.8% (P); EitherInTopK up to 87.2% (J) [FT] — [AmbiQT on ar5iv](https://ar5iv.labs.arxiv.org/html/2310.13659)
- "Disambiguate First, Parse Later" (Saparina and Lapata, Findings of ACL 2025): on AMBROSIA single-interpretation coverage 84.4, full coverage 18.8, recall 51.9, precision 24.2; on AmbiQT their method gets full coverage 53.2 while end-to-end fine-tuning gets 63.2. It filters AmbiQT's roughly 3K test examples to about 1.8K with non-empty execution results, and re-splits AMBROSIA 80/10/10 for some experiments (131 ambiguous test items) [P, FT] — [arXiv listing 2502.18448](https://arxiv.org/abs/2502.18448); [arXiv HTML](https://arxiv.org/html/2502.18448v2)
- "Reasoning About Intent for Ambiguous Requests" (Saparina and Lapata, arXiv 2511.10453; code repository named intentRL) trains with reinforcement learning to output several interpretation-answer pairs and evaluates on text-to-SQL and conversational QA [SN] — [arXiv 2511.10453](https://arxiv.org/html/2511.10453v1)
- "Probing Ambiguity: Adversarial Intent Resolution" (arXiv 2610.24248, October 2026, no venue): AMBROSIA F1 0.679 against 0.618 for IntentRL, on a 440-item test split (131 ambiguous, 309 unambiguous); AmbiQT used as a cross-benchmark test [ABS, SN] — [arXiv 2610.24248](https://arxiv.org/abs/2610.24248)
- Shen et al. (arXiv 2611.00340, November 2026, no venue): the raw model leads the five SQL workflows with F1 53.35% on AMBROSIA and 60.85% on AmbiQT; on AmP, DRIFT gains 15.98 F1 points over the raw model at 2.03 times the token cost [P] — [arXiv listing 2611.00340](https://arxiv.org/abs/2611.00340)
- ARCS (2026) and CLARITY (ACL 2026 Industry) position themselves against AMBROSIA and AmbiQT rather than evaluate methods on them [FT, SN] — [ARCS](https://arxiv.org/html/2610.09396); [CLARITY](https://arxiv.org/abs/2604.22313)
- AmP's own results: most models score 0 on the metric for producing both readings in the top 5 in the zero-shot setting; models evaluated were Codegen (four sizes), Llama-13B, Vicuna-13B and gpt-3.5-turbo [FT] — [AmP arXiv HTML](https://arxiv.org/html/2306.00824v2)

### Inferences

- Because no accepted ICML/NeurIPS/ICLR method paper was found using AMBROSIA, a conformal reading-set paper evaluated on it would be early at those venues; AMBROSIA's own acceptance as a NeurIPS D&B spotlight is the main-venue precedent for the data.
- The low full-coverage numbers (1.9% to 18.8% on AMBROSIA) mean a set-valued method has headroom, and also that a coverage guarantee over "all gold readings" will force large sets or frequent abstention. Reporting both "contains at least one gold reading" and "contains all gold readings" is the convention these papers already follow (single versus full coverage; EitherInTopK versus BothInTopK).
- Any comparison with published numbers has to restate the split used; four different AMBROSIA subset sizes are in circulation.

### Gaps

- The venue of "Reasoning About Intent for Ambiguous Requests" was not confirmed.
- Soma-SQL (arXiv 2606.11424) reports results on six public benchmarks; whether AMBROSIA is one was not confirmed.
- No citation-graph search was run, so the list of follow-up papers is not exhaustive.

---

## B1. What evaluation data did accepted conformal, risk-control, selective or uncertainty papers for structured or generative outputs use?

### Takeaway

Accepted papers at ICLR, NeurIPS and ICML almost always evaluate on existing public benchmarks with existing labels (TriviaQA, Natural Questions, FActScore, MATH, MIMIC-CXR, Spider, APPS, HumanEval, MedLFQA), usually two to three datasets and one to five models; author-collected annotation is rare and small when present (50 inputs per dataset in Mohri and Hashimoto; 400 calibration scenarios in KnowNo). No accepted main-track paper on conformal or selective autoformalization, NL-to-LTL or semantic parsing over ambiguity was found.

### Cited Findings

| # | Paper | Venue (status) | Datasets | Sizes / calibration | Synthetic? | Author-collected human labels? | Models | Tag |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Conformal Language Modeling (Quach et al.) | ICLR 2024 poster | MIMIC-CXR, CNN/DM, TriviaQA | Split sizes in an appendix not read | No | No; automatic admission functions (CheXbert label match, ROUGE-L thresholds, exact match) | 3 (ViT+GPT2-small, T5-XL, LLaMA-13B) | FT, OR |
| 2 | Language Models with Conformal Factuality Guarantees (Mohri, Hashimoto) | ICML 2024 poster | FActScore, Natural Questions, MATH | "first 50 inputs from each dataset"; 1,000 random half splits | No | Yes, the authors labelled claims themselves | 1 (GPT-4) | FT, ORI |
| 3 | PAC Prediction Sets for LLMs of Code (Khakhar, Mell, Bastani) | ICML 2023 poster | Spider; APPS, HumanEval | "7,000 examples from Spider" | No | No | 2 (PICARD/T5, Codex) | FT, ORI |
| 4 | KnowNo (Ren et al.) | CoRL 2023 oral | Authors' parameterised scenario distributions (simulation and three hardware setups) | Calibration N = 400; 200 trials per method and setting in simulation; 50 hardware trials | Yes, author-designed scenarios | Yes, calibration scenarios were hand-labelled (about 4 hours; by whom is not stated in the text read) | PaLM-2L (plus GPT-3.5 and a tuned variant in one setting) | FT, OR |
| 5 | Semantic Uncertainty (Kuhn, Gal, Farquhar) | ICLR 2023 notable-top-25% | CoQA, TriviaQA | not read | No | Added in rebuttal: manual check of 200 answers per dataset | not read | OR |
| 6 | Conformal Risk Control (Angelopoulos et al.) | ICLR 2024 spotlight | Vision and NLP worked examples (SQuAD named in reviews) | not read | No | No | n/a | OR |
| 7 | LLM validity via enhanced conformal prediction (Cherian, Gibbs, Candès) | NeurIPS 2024 poster | Wikipedia biographies / FActScore; MedLFQA added in rebuttal | not read | Partly ("synthetic annotations") | No | not read | OR |
| 8 | Conformal Alignment (Gui, Jin, Ren) | NeurIPS 2024 poster | Question answering and radiology report generation (TriviaQA, CXR named in reviews) | not read | No | No | not read | OR |
| 9 | Selective Generation for Controllable LMs (Lee et al.) | NeurIPS 2024 spotlight | Natural Questions | not read | No | Human entailment labels (source not verified) | 2 (GPT-3.5, Alpaca-7B) | OR |
| 10 | Conformal Structured Prediction (Zhang et al.) | ICLR 2025 poster | MNIST digits, ImageNet, SQuAD; emotion prediction added in revision | not read | No | No | not read | OR |
| 11 | Conformal LM Reasoning with Coherent Factuality | ICLR 2025 poster | MATH, FELM | not read | No | Some human-annotated graphs compared with GPT-4o proxies | several incl. Llama | OR |
| 12 | Trust or Escalate (Jung et al.) | ICLR 2025 oral | Chatbot Arena subset and other preference sets | not read | No | No (existing human preferences) | several judges | OR |
| 13 | To Believe or Not to Believe Your LLM (Yadkori et al.) | NeurIPS 2024 poster | TriviaQA and a WordNet-derived multi-answer set | not read | Partly | No | Gemini Pro; Gemini Nano added in rebuttal | OR |
| 14 | Conformal Tail Risk Control | ICML 2025 poster | One toxicity dataset at submission; RealToxicityPrompts and more added | calibration n = 6,000 prompts, N = 40 samples | No | No; Detoxify model replaces human labels | 1 at submission; 4+ after rebuttal | OR |
| 15 | Conformal Linguistic Calibration | NeurIPS 2025 poster | QA sets (Natural Questions, FActScore named in reviews) | not read | No | Small manual check | not read | OR |
| 16 | Grammars of Formal Uncertainty | NeurIPS 2025 poster | Reasoning sets (StrategyQA, ProntoQA, ProofWriter, FOLIO named in reviews) | not read | Partly | No | 5 frontier LLMs | OR |
| 17 | Autoformalize ... Symbolic Equivalence and Semantic Consistency | NeurIPS 2024 poster | MATH, miniF2F | not read | No | No | "various LLMs" | OR |
| 18 | CoFact | ICLR 2026 poster | MedLFQA, WikiData, WildChat+ (new, real user prompts) | calibration ablations at about 240-2,550 samples | Simulated shifts plus one real shift | No | not read | OR |
| 19 | Towards Functional Correctness of Code Models with Selective Generation | ICML 2026 | APPS, HumanEval, MBPP, Mercury, with fuzzing-generated tests | not read | Tests are generated | No | not read | OR |
| 20 | Domain-Shift-Aware Conformal Prediction for LLMs | ICML 2026 | MMLU | not read | No | No | not read | OR |
| 21 | Inference-Time Conformal Reasoning | ICML 2026 | Reasoning sets with claim annotations (FActScore, MATH named) | not read | No | No | not read | OR |
| 22 | Geometry-Calibrated Conformal Abstention | NeurIPS 2026 poster | QA sets (Natural Questions, SimpleQuestions-Wikidata named) | 5:3:1:1 partition | No | No | not read | OR |

Sources for the table rows:

- Row 1: datasets, models, admission functions [FT] — [CLM arXiv HTML](https://arxiv.org/html/2306.10193); venue and reviews [OR] — [OpenReview forum pzUhfQ74c5](https://openreview.net/forum?id=pzUhfQ74c5). The authors said ROUGE thresholds were chosen "by manually inspecting a sample of random examples (~O(100))" [OR] — [same forum](https://openreview.net/forum?id=pzUhfQ74c5)
- Row 2: "select the first 50 inputs from each dataset"; the authors annotated GPT-4 generations "ourselves"; only GPT-4 used [FT] — [Mohri and Hashimoto arXiv HTML](https://arxiv.org/html/2402.10978). Venue ICML 2024 poster; reviews are not public on OpenReview (the forum returns only the paper record) [ORI] — [OpenReview forum uYISs2tpwP](https://openreview.net/forum?id=uYISs2tpwP)
- Row 3: Spider with PICARD, APPS and HumanEval with Codex, 7,000 Spider examples, (ε, δ)-PAC with δ = 0.01 [FT] — [PAC prediction sets arXiv HTML](https://arxiv.org/html/2302.08703). Venue ICML 2023 poster; no public reviews [ORI] — [OpenReview forum AnETbBowig](https://openreview.net/forum?id=AnETbBowig)
- Row 4: N = 400 calibration scenarios (labelling took about 4 hours multi-step, 1.5 hours single-step), trial counts, PaLM-2L, five baselines [FT] — [KnowNo arXiv HTML](https://arxiv.org/html/2307.01928); venue CoRL 2023 oral [OR] — [OpenReview forum 4ZK8ODNyFXx](https://openreview.net/forum?id=4ZK8ODNyFXx)
- Rows 5-22: venue lines and review content [OR] — [VD-AYtP0dve](https://openreview.net/forum?id=VD-AYtP0dve); [33XGfHLtZg](https://openreview.net/forum?id=33XGfHLtZg); [JD3NYpeQ3R](https://openreview.net/forum?id=JD3NYpeQ3R); [YzyCEJlV9Z](https://openreview.net/forum?id=YzyCEJlV9Z); [glfYOAzh2f](https://openreview.net/forum?id=glfYOAzh2f); [2ATD8a8P3C](https://openreview.net/forum?id=2ATD8a8P3C); [AJpUZd8Clb](https://openreview.net/forum?id=AJpUZd8Clb); [UHPnqSTBPO](https://openreview.net/forum?id=UHPnqSTBPO); [k6iyUfwdI9](https://openreview.net/forum?id=k6iyUfwdI9); [H8DkMvWnSQ](https://openreview.net/forum?id=H8DkMvWnSQ); [MWF1ZzYnxJ](https://openreview.net/forum?id=MWF1ZzYnxJ); [QfKpJ00t2L](https://openreview.net/forum?id=QfKpJ00t2L); [8ihVBYpMV4](https://openreview.net/forum?id=8ihVBYpMV4); [eiBp7rsc3K](https://openreview.net/forum?id=eiBp7rsc3K); [1CQZbl24wp](https://openreview.net/forum?id=1CQZbl24wp); [UbzajT84Nd](https://openreview.net/forum?id=UbzajT84Nd); [76iNFmvmBa](https://openreview.net/forum?id=76iNFmvmBa); [wAjaheyp6R](https://openreview.net/forum?id=wAjaheyp6R)

**Papers the brief asked about that are not accepted at a peer-reviewed venue, or not at the three target venues**

- ConformalNL2LTL (arXiv 2504.21022; v2 dated February 2026): the arXiv page states no venue; the OpenReview index has only a bare citation record with no venue. It assumes a unique ground-truth LTL formula per scenario in the main analysis and reports results under distribution shift where its guarantees do not hold [FT, ORI] — [ConformalNL2LTL arXiv HTML](https://arxiv.org/html/2504.21022v2); [OpenReview record VSHuYZIKK3](https://openreview.net/forum?id=VSHuYZIKK3)
- SCP-NL2TL (arXiv 2608.05439, revised December 2026): selective conformal translation to STL, LTL and SpaTiaL with conformal risk control; no venue listed [ABS] — [SCP-NL2TL listing](https://arxiv.org/abs/2608.05439)
- "Mitigating LLM Hallucinations via Conformal Abstention" (Yadkori et al., arXiv 2405.01563): TriviaQA and Temporal Sequences; no venue on arXiv; indexed only as CoRR [ABS, ORI] — [arXiv listing](https://arxiv.org/abs/2405.01563); [OpenReview record E7Cr9uNSNU](https://openreview.net/forum?id=E7Cr9uNSNU)
- RTS, "Reliable Text-to-SQL with Adaptive Abstention" (arXiv 2501.10858): conformal techniques on schema linking, evaluated on BIRD; indexed as Proc. ACM Manag. Data 2025 (SIGMOD), not an ML venue [ABS, ORI] — [RTS listing](https://arxiv.org/abs/2501.10858); [OpenReview record ad1ClSuHoi](https://openreview.net/forum?id=ad1ClSuHoi)
- "Know When to Abstain: Conformal Confidence Estimation for Text-to-SQL": an ICLR 2027 submission, **rejected** (decision released December 2026); main evaluation on Spider with BIRD, Spider 2.0-lite and BEAVER added in rebuttal [OR] — [OpenReview forum TFfOE0cToy](https://openreview.net/forum?id=TFfOE0cToy)
- TrustSQL (text-to-SQL reliability benchmark with abstention): ICLR 2025 submission, withdrawn after reviews scored 5, 5, 5, 1 [OR] — [OpenReview forum 7ZeoPg3eTA](https://openreview.net/forum?id=7ZeoPg3eTA)
- "Ensuring Functional Correctness of Large Code Models with Selective Generation": rejected at ICLR 2026, later accepted at ICML 2026 under a new title (row 19) [OR] — [ICLR 2026 forum 0pRvnSBNGx](https://openreview.net/forum?id=0pRvnSBNGx); [ICML 2026 forum 1CQZbl24wp](https://openreview.net/forum?id=1CQZbl24wp)

### Inferences

- The accepted norm is "public benchmarks, existing labels, two or three datasets, several models". A solo researcher with no annotators is not at a disadvantage on the annotation axis: most accepted papers collected none.
- The papers that did rely on author-made data (KnowNo's scenarios, Mohri and Hashimoto's 50-input annotations) were accepted, but the small-calibration-set weakness was later called out by a follow-up paper's authors (see B2), and KnowNo is a robotics venue.
- There is an open slot: no accepted conformal or selective paper on autoformalization, NL-to-LTL or ambiguity-aware semantic parsing was found at ICML/NeurIPS/ICLR. The closest (text-to-SQL conformal abstention) was rejected at ICLR 2027 for narrow evaluation and limited novelty, which is a direct warning.

### Gaps

- Dataset split sizes for most rows were not read (appendices were beyond the fetch cut-off or only reviews were read). The "Datasets" column for rows 5-22 comes from abstracts and from dataset names mentioned in reviews, so it may be incomplete.
- ICML 2023 and ICML 2024 reviews are not public, so rows 2 and 3 have no reviewer evidence.
- "Text-to-SQL Calibration: No Need to Ask - Just Rescale Model Probabilities" appears only as CoRR 2024 in the index; its venue was not established.
- Semantic-entropy work for code specifically: only ARR and ICLR 2027 submissions were found in the index, none confirmed accepted.

---

## B2. What did reviewers object to about evaluation data, and what evidence satisfied them?

### Takeaway

The recurring objections are, in order of frequency: too few datasets or a single domain, a single model, missing simple non-conformal baselines, exchangeability asserted but not tested, calibration labels that are costly or replaced by proxies, and synthetic data presented as if it were real. Papers were accepted when authors added a second real dataset, more models, a simple baseline and a shift or calibration-size experiment; the one closely related rejection (conformal text-to-SQL, ICLR 2027) failed because that evidence arrived only in the rebuttal.

### Cited Findings

**Synthetic or template data**

- AmP area chair: "The argument the author provide on synthetic data is not convincing ... with no real language ... the implications of findings is limited." The paper was still accepted as a poster because of "consensus that the paper makes an interesting attempt at a challenging problem" [OR] — [qL9gogRepu](https://openreview.net/forum?id=qL9gogRepu)
- AMBROSIA reviewer: "test data (or the benchmark) involves a significant participation of LLMs with pre-defined templates"; answered with the statement that all questions and interpretations were human-written and verified [OR] — [IlFk5U9cEg](https://openreview.net/forum?id=IlFk5U9cEg)
- Cherian et al. authors conceded: "we agree that the single real-data example given in the manuscript is in need of additional support", then added "a large second experiment on a more real-world dataset involving medical question-answering" [OR] — [JD3NYpeQ3R](https://openreview.net/forum?id=JD3NYpeQ3R)

**Too few datasets, single domain**

- Semantic Uncertainty: "The performance is shown only on two datasets"; the chair listed "evaluate the work on a wider range of tasks" as the reason for not scoring higher [OR] — [VD-AYtP0dve](https://openreview.net/forum?id=VD-AYtP0dve)
- Selective Generation: "Experiments are conducted only on Natural Question with two models (GPT-3.5 and Alpaca-7B)" [OR] — [glfYOAzh2f](https://openreview.net/forum?id=glfYOAzh2f)
- Conformal Structured Prediction: "The experiments are limited to specific domains (MNIST digits, ImageNet, and SQuAD)", "relatively controlled environments"; the authors "included a new experiment in the domain of emotion prediction" [OR] — [2ATD8a8P3C](https://openreview.net/forum?id=2ATD8a8P3C)
- Trust or Escalate (oral) still drew: "only validated on pairwise preference evaluation tasks" [OR] — [UHPnqSTBPO](https://openreview.net/forum?id=UHPnqSTBPO)
- CoFact: a reviewer asked for "additional domain-specific real-world applications, such as legal, financial, or healthcare contexts" [OR] — [eiBp7rsc3K](https://openreview.net/forum?id=eiBp7rsc3K)
- Know When to Abstain (rejected): "The main evaluation and comparisons with existing confidence estimation methods are conducted only on Spider"; "The main experiments are largely conducted on Spider, which is relatively simple compared to more realistic Text-to-SQL benchmarks" [OR] — [TFfOE0cToy](https://openreview.net/forum?id=TFfOE0cToy)
- TrustSQL (withdrawn): "The evaluation is limited to three simple domain-specific datasets"; benchmarks like Spider and BIRD have "broader domain coverage (e.g., > 10 domains)" [OR] — [7ZeoPg3eTA](https://openreview.net/forum?id=7ZeoPg3eTA)
- "Separating Ordering, Calibration, and Audit Evidence in Text-to-SQL Acceptance" (ICLR 2027, rejected): "All of claims and experiments are established on 2~3 small language models and very outdated benchmarks, e.g. wikisql." [OR] — [xetELCttF2](https://openreview.net/forum?id=xetELCttF2)

**Only one model, closed models**

- Conformal Tail Risk Control, area chair: "A primary concern in the original submission was the limited empirical validation, which relied on only one dataset and one model"; accepted after "a substantially expanded set of experimental results" with more models and RealToxicityPrompts [OR] — [H8DkMvWnSQ](https://openreview.net/forum?id=H8DkMvWnSQ)
- To Believe or Not: "it is unclear if results on Gemini will reproduce on different architectures, or smaller models"; authors added a 2B Gemini Nano run [OR] — [k6iyUfwdI9](https://openreview.net/forum?id=k6iyUfwdI9)
- Coherent Factuality: "If the authors can use open-source models, it will also greatly improve the reproducibility of this paper." [OR] — [AJpUZd8Clb](https://openreview.net/forum?id=AJpUZd8Clb)
- Know When to Abstain: one reviewer asked to "repeat the full baseline comparisons using other generators" because the single generator "may not adequately represent the capabilities of more recent and stronger Text-to-SQL models" [OR] — [TFfOE0cToy](https://openreview.net/forum?id=TFfOE0cToy)

**No comparison with simple baselines**

- Conformal Language Modeling (score 3 reviewer): the paper "would also benefit from some stronger yet simpler baselines that don't follow conformal prediction", for example "sampling N times and checking whether any of the samples is in the ground truth" [OR] — [pzUhfQ74c5](https://openreview.net/forum?id=pzUhfQ74c5)
- Conformal Risk Control: "No comparison against other baselines is provided"; authors added a comparison with RCPS/LTT [OR] — [33XGfHLtZg](https://openreview.net/forum?id=33XGfHLtZg)
- Cherian et al.: "are there any other baselines to compare against that are not conformal?", and an objection that the baseline was shown at 90% while the proposed method was shown at a lower level, which is "misleading" [OR] — [JD3NYpeQ3R](https://openreview.net/forum?id=JD3NYpeQ3R)
- Know When to Abstain: "A fairer and more informative comparison would train classifiers on the baseline features using the same labeled data and training protocol." [OR] — [TFfOE0cToy](https://openreview.net/forum?id=TFfOE0cToy)
- ICML 2026 selective code generation: no cost comparison against "simpler empirical baselines like majority voting or Pass@k sampling" [OR] — [1CQZbl24wp](https://openreview.net/forum?id=1CQZbl24wp)
- KnowNo authors "conducted additional experiments with an additional baseline 'No Help' which always executes the top option" [OR] — [4ZK8ODNyFXx](https://openreview.net/forum?id=4ZK8ODNyFXx)

**Exchangeability and distribution shift**

- KnowNo: "Since the calibration dataset was collected before the execution time, how is the exchangeability guaranteed?" [OR] — [4ZK8ODNyFXx](https://openreview.net/forum?id=4ZK8ODNyFXx)
- Selective Generation: "The theoretical analysis relies on the IID assumption, which won't hold on real world language datasets." [OR] — [glfYOAzh2f](https://openreview.net/forum?id=glfYOAzh2f)
- ICLR 2026 selective code generation (rejected): "The strong i.i.d. assumption is acknowledged but never tested empirically." [OR] — [0pRvnSBNGx](https://openreview.net/forum?id=0pRvnSBNGx)
- NeurIPS 2026 conformal abstention: "Guarantees (as with most CP works) only hold under exchangeability of calibration and test data, thus limiting the applicability to real world scenarios"; the area chair called this "a notable practical limitation" yet accepted the paper [OR] — [wAjaheyp6R](https://openreview.net/forum?id=wAjaheyp6R)
- ICML 2026 conformal reasoning: "Since conformal validity relies on exchangeability, it would help to see stress tests or guidance for recalibration frequency." [OR] — [76iNFmvmBa](https://openreview.net/forum?id=76iNFmvmBa)
- Know When to Abstain: "the risk-control guarantees fail to transfer under distribution shift" (Spider threshold applied to BIRD) [OR] — [TFfOE0cToy](https://openreview.net/forum?id=TFfOE0cToy)
- What satisfied reviewers: Conformal Risk Control "added a new experiment on covariate shift"; CoFact ran "simulated shifts (4 types) and real-world shifts (WildChat+)" and calibration-ratio ablations [OR] — [33XGfHLtZg](https://openreview.net/forum?id=33XGfHLtZg); [eiBp7rsc3K](https://openreview.net/forum?id=eiBp7rsc3K)

**Calibration set: size, cost and label source**

- Conformal Language Modeling, area chair: "The calibration procedure may require strong problem assumptions, in particular a calibration set where the admission functions are known." [OR] — [pzUhfQ74c5](https://openreview.net/forum?id=pzUhfQ74c5)
- KnowNo: "creating calibration datasets is a tedious and time-consuming task"; "the paper does not describe how to create such calibration datasets" [OR] — [4ZK8ODNyFXx](https://openreview.net/forum?id=4ZK8ODNyFXx)
- Cherian et al. reviewer: "The methodology assumes the existence of an annotated calibration set", and "How sensitive is the methodology's performance to variations in the size and composition of the calibration set?" [OR] — [JD3NYpeQ3R](https://openreview.net/forum?id=JD3NYpeQ3R)
- Cherian et al. authors on the earlier ICML paper: "Mohri and Hashimoto hand-label the correctness of each line of the response for 50 examples. Unfortunately, running our method with any complex conditional guarantee on a such a small calibration set would lead to highly variable..." [OR] — [JD3NYpeQ3R](https://openreview.net/forum?id=JD3NYpeQ3R)
- Conformal Tail Risk Control: calibration would need 240K human annotations; "The authors circumvent this in their experiments by replacing human annotations with the Detoxify model." [OR] — [H8DkMvWnSQ](https://openreview.net/forum?id=H8DkMvWnSQ)
- Coherent Factuality: reviewers asked for "results from experiments using a human annotated ideal graph other than GPT-4o"; the chair recorded that the paper "compares proxy and human-annotated graphs" [OR] — [AJpUZd8Clb](https://openreview.net/forum?id=AJpUZd8Clb)

**Label noise and annotation quality**

- ICML 2026 selective code generation: the authors "use the original HumanEval and MBPP datasets in their primary evaluation, despite said work finding 10% of ground truth implementations are incorrect or flawed"; they then added results on HumanEval+ [OR] — [1CQZbl24wp](https://openreview.net/forum?id=1CQZbl24wp)
- TrustSQL: "Quality metrics such as inter-annotator agreement, dataset statistics, or validation processes are essential to establish the reliability and usefulness of the proposed benchmark"; "Who are the annotators, and how are disagreements in annotation resolved?" [OR] — [7ZeoPg3eTA](https://openreview.net/forum?id=7ZeoPg3eTA)
- Semantic Uncertainty authors added a manual evaluation of "200 model answers per dataset" to validate the automatic correctness metric [OR] — [VD-AYtP0dve](https://openreview.net/forum?id=VD-AYtP0dve)

**Evidence arriving too late, and other process points**

- Know When to Abstain, area chair: "The guarantee is shown mainly on Spider, and the new results on harder benchmarks are mixed. Much of this evidence is new and not yet in the paper, so it would benefit from a fresh review. I recommend rejection." [OR] — [TFfOE0cToy](https://openreview.net/forum?id=TFfOE0cToy)
- NeurIPS 2026 conformal abstention, area chair: "there was a hallucinated citation ... The authors must address this in the camera ready version." [OR] — [wAjaheyp6R](https://openreview.net/forum?id=wAjaheyp6R)
- Several reviewers asked for wall-clock or cost analysis (NeurIPS 2026 abstention; ICML 2026 code; Trust or Escalate) [OR] — [wAjaheyp6R](https://openreview.net/forum?id=wAjaheyp6R); [1CQZbl24wp](https://openreview.net/forum?id=1CQZbl24wp); [UHPnqSTBPO](https://openreview.net/forum?id=UHPnqSTBPO)

### Inferences

- Accepted papers were not free of these objections; they were accepted when the authors could show the evidence, usually in a rebuttal. With a single related rejection for "evidence not yet in the paper", the safer plan is to have the second dataset, the extra models, the simple baseline and the shift experiment in the submitted PDF.
- Exchangeability is tolerated as a stated assumption (a 2026 NeurIPS chair accepted with it flagged) if it is tested: repeated random calibration/test splits, a calibration-size curve, and at least one deliberate shift (calibrate on one benchmark or ambiguity type, test on another) with honest reporting when coverage breaks.
- For this method the calibration label is "the gold reading set". Using a benchmark where humans wrote that set removes the "calibration labels are proxies" objection that hit Tail Risk Control and Coherent Factuality.
- Synthetic data is acceptable as a controlled diagnostic, clearly labelled, alongside a human-written benchmark; it is not acceptable as the only evidence.

### Gaps

- Reviews for BIRD-Interact (ICLR 2026 oral), Ambig-SWE (ICLR 2026), a withdrawn ICLR 2027 submission on ambiguity detection for interactive text-to-SQL, and a TMLR-rejected selective-prediction study for text-to-SQL were not read: OpenReview began requiring an interactive browser verification after the first two batches, and I did not attempt to pass it.
- I did not read every review in full; a criticism phrased without any of the filter keywords could have been missed.
- No meta-review text was available for the ICLR 2026 rejection of the selective code paper beyond the decision.

---

## B3. What do the ICML 2027, NeurIPS and ICLR 2027 calls and guidelines say about non-redistributable datasets, licences and datasheets, and closed API models?

### Takeaway

None of the official pages forbids evaluating on a dataset you may not redistribute; the binding rules are to respect and state the licence of existing assets (NeurIPS checklist), to make any *new* dataset reviewer-accessible with Croissant metadata (NeurIPS Evaluations and Datasets track), and to give "some path to reproducing or verifying the results" when closed models are used. ICML 2027 is the next open deadline (22 January 2027); ICLR 2027 has already closed and decided; NeurIPS 2027 pages are not yet posted.

### Cited Findings

**ICML 2027**

- Dates: abstract deadline 14 January 2027, full paper 22 January 2027 (AoE), first-stage rejections by 23 February 2027, final decisions 3 May 2027 [P] — [ICML 2027 Call for Papers](https://icml.cc/Conferences/2027/CallForPapers)
- Criteria: "All claims must be clearly stated and supported by reproducible experiments and/or sound theoretical analysis." Generative AI used in the methodology "must also be described in the paper with sufficient detail to understand and reproduce the work"; every submission needs an AI Disclosure Statement [P] — [ICML 2027 Call for Papers](https://icml.cc/Conferences/2027/CallForPapers); [ICML 2027 Author Instructions](https://icml.cc/Conferences/2027/AuthorInstructions)
- Code and data: "Authors are encouraged to submit code to foster reproducibility"; "Data submissions (provided that the authors have the right to do so) in anonymous repositories are welcome"; "Reproducibility of results and easy availability of code will be taken into account in the decision-making process." [P] — [ICML 2027 Author Instructions](https://icml.cc/Conferences/2027/AuthorInstructions)
- Reviewers of dataset or benchmark contributions are told to "check licensing, privacy, consent and bias" and that documentation should cover provenance, annotation process and intended use; also, "Authors should be rewarded rather than punished for being up front about the limitations of their work." [P] — [ICML 2027 Reviewer Instructions](https://icml.cc/Conferences/2027/ReviewerInstructions)
- The ICML pages read say nothing specific about closed or API-only models, synthetic data, or datasets that cannot be redistributed [P] — [ICML 2027 Reviewer Instructions](https://icml.cc/Conferences/2027/ReviewerInstructions); [ICML 2027 Author Instructions](https://icml.cc/Conferences/2027/AuthorInstructions)

**ICLR 2027**

- Dates: abstract 18 September 2026, paper 25 September 2026, reviews released 5 November 2026, final decisions 16 December 2026 [P] — [ICLR 2027 Call for Papers](https://iclr.cc/Conferences/2027/CallForPapers)
- Authors are "strongly encouraged to include a paragraph-long Reproducibility Statement"; an AI use statement is "Required"; an ethics statement is optional and may cover "dataset release practices"; the page does not mention dataset licences [P] — [ICLR 2027 Author Guidelines](https://iclr.cc/Conferences/2027/AuthorGuidelines)
- Reviews are public: "Official reviews are anonymous and publicly visible in OpenReview", and submissions and reviews, including rejected and withdrawn ones, are released [P] — [ICLR 2027 Author Guidelines](https://iclr.cc/Conferences/2027/AuthorGuidelines)
- Reviewers: "a lack of state-of-the-art results does not by itself constitute grounds for rejection"; authors need not compare with arXiv-only papers, and "the lack of such comparisons cannot be a basis for rejection"; requested "New experiments should not significantly change the content of the submission." Nothing on closed models or code availability [P] — [ICLR 2027 Reviewer Guidelines](https://iclr.cc/Conferences/2027/ReviewerGuidelines)

**NeurIPS (2026 pages; the 2027 call returned HTTP 404 on 2026-12-20)**

- 2026 deadlines were 4 May (abstract) and 6 May (paper); tracks are Main, Evaluations & Datasets, and Position Papers, with no switching between them [P] — [NeurIPS 2026 Call for Papers](https://neurips.cc/Conferences/2026/CallForPapers)
- Handbook: authors "are required to complete the paper checklist"; "authors must respect the terms of datasets that have defined licenses"; datasets taken down by their authors "should no longer be used, unless it is for the purposes of audit or critical assessment"; authors should "confirm with dataset creators that a dataset is still available for use" [P] — [NeurIPS 2026 Main Track Handbook](https://neurips.cc/Conferences/2026/MainTrackHandbook)
- Checklist item on existing assets: cite the creators, state the version, include a URL and name the licence; if unclear, "you are encouraged to reach out to the asset's creators" [P] — [NeurIPS Paper Checklist guide](https://neurips.cc/public/guides/PaperChecklist)
- Checklist on code and closed models: "Papers cannot be rejected simply for not including code, unless this is central to the contribution"; for closed-source models there should still be "some path to reproducing or verifying the results" [P] — [NeurIPS Paper Checklist guide](https://neurips.cc/public/guides/PaperChecklist)
- Checklist on statistics: report error bars, confidence intervals or significance tests for experiments supporting the main claims, and state how they were computed [P] — [NeurIPS Paper Checklist guide](https://neurips.cc/public/guides/PaperChecklist)
- Handbook on scoring: borderline reject cites "limited evaluation"; accept requires "good-to-excellent evaluation, resources, reproducibility"; meta-reviewers should flag "a critical baseline that is missing" and avoid "unreasonable requests for additional experiments" [P] — [NeurIPS 2026 Main Track Handbook](https://neurips.cc/Conferences/2026/MainTrackHandbook)
- Evaluations & Datasets track: datasets and code must be available to reviewers at submission without a personal request (non-compliance can mean desk rejection); "New datasets should remain available long-term"; Croissant with Responsible AI fields is mandatory; collections that include existing datasets "must also ensure that the underlying datasets are compliant with the same guidelines" [P] — [NeurIPS 2026 E&D Call](https://neurips.cc/Conferences/2026/CallForEvaluationsDatasets)
- E&D reviewer guidelines: a dataset "may require credentialized (gated) access when this is necessary for ethical or public-interest reasons"; "No code = reject unless a convincing justification is provided"; "Claims must be independently verifiable." The pages read do not address dataset licences or redistribution-restricted existing datasets directly [P] — [NeurIPS 2026 E&D Reviewer Guidelines](https://neurips.cc/Conferences/2026/EvaluationsDatasetsReviewerGuidelines)
- The 2026 E&D track received 3,757 valid submissions and accepted 970 [SN] — [NeurIPS blog, December 2026](https://blog.neurips.cc/2026/12/04/reflections-on-the-neurips-2026-evaluations-datasets-track/)

### Inferences

- A main-track method paper that evaluates on AMBROSIA, AmbiQT and AmP as existing assets complies by citing them, naming the licences (CC BY 4.0, MIT, BSD-style with the text-format clause) and releasing code that fetches the data from the official sources. No page read requires the author to redistribute evaluation data.
- If the researcher packaged a new "suite" and submitted to the NeurIPS Evaluations & Datasets track, the rule that underlying datasets must meet the same accessibility guidelines would collide with AMBROSIA's no-reupload request and LAmP's text-format clause. A main-track submission avoids that.
- BIRD-Interact's e-mail-gated ground truth is "gated access" that is not for an ethical or public-interest reason; as an existing asset in a main-track paper it is usable, but it is a weak anchor for reproducibility.
- With closed API models the written rules only ask for a path to verification. The reviews in B2 show the practical bar is higher: include at least one open-weight model and release cached model outputs.
- Timing: ICML 2027 (22 January 2027) is five weeks away; ICLR 2027 is closed; the next NeurIPS deadline should fall around May 2027 by analogy with 2026, which is my extrapolation, not a posted date.

### Gaps

- NeurIPS 2027 call, handbook and checklist are not yet published; 2026 pages were used as the most recent.
- The ICLR 2027 AI Policy for Authors page and the NeurIPS E&D FAQ (the likely place for licence detail) were not opened.
- No official page read states a position on LLM-generated or synthetic evaluation data as such.

---

## C1. Ranked shortlist of ambiguity benchmarks usable without annotators, with access obstacles

### Takeaway

Use AMBROSIA as the primary human-gold reading-set benchmark, AmbiQT and AmP as labelled secondary evidence (generated readings; a first-order-logic target), and BIRD-Interact plus the nl2spec expert set only for abstention-style side experiments. No shortlisted set is policy text.

### Cited Findings

1. **AMBROSIA** — human-written ambiguous questions and interpretations, executable SQL per reading, 1,277 ambiguous questions with paired unambiguous controls, CC BY 4.0, NeurIPS D&B spotlight. Obstacles: password-gated download and a no-reupload request; LLM-generated databases with few rows; template SQL for two of three ambiguity types; at most three readings; inconsistent splits across follow-up papers — [paper](https://arxiv.org/html/2406.19073v2); [project page](https://ambrosia-benchmark.github.io/); [ARCS comparison](https://arxiv.org/html/2610.09396)
2. **AmbiQT** — 3,046 items, two SQL each, MIT, direct download. Obstacle: readings are produced by rules and ChatGPT synonyms on Spider schemas, with no human verification mentioned; must be labelled as generated — [paper](https://ar5iv.labs.arxiv.org/html/2310.13659); [repository](https://github.com/testzer0/AmbiQT)
3. **AmP / LAmP** — the only set whose target is first-order logic, two readings per input, five classical ambiguity types, generation code included. Obstacles: fully template-generated (an ICLR area chair found the synthetic-data argument "not convincing"); licence forbids redistributing the data in text formats — [paper](https://arxiv.org/html/2306.00824v2); [LICENSE](https://raw.githubusercontent.com/esteng/ambiguous_parsing/main/LICENSE); [reviews](https://openreview.net/forum?id=qL9gogRepu)
4. **BIRD-Interact** — human-annotated ambiguities on realistic databases, 600 + 300 tasks, CC BY-SA 4.0, ICLR 2026 oral. Obstacles: one gold SQL per task rather than a set of readings; ground truth and test cases only by e-mail request; PostgreSQL and Docker setup — [paper](https://arxiv.org/html/2510.05318v3); [repository](https://github.com/bird-bench/BIRD-Interact)
5. **ARCS** — complete annotation of ambiguity points, interpretations and SQL on six real databases. Obstacles: arXiv only (October 2026); 101 unique questions; questions and first-draft annotations come from gpt-4.1 and were revised by the authors; no agreement statistic; download location and data licence unconfirmed — [paper](https://arxiv.org/html/2610.09396)
6. **nl2spec expert set** — 36 expert-written NL-LTL pairs, at least 9 ambiguous. Obstacles: one formula per item; too small for calibration; separate release of the set not confirmed — [paper](https://arxiv.org/html/2303.04864)
7. **Corrected FOLIO / MALLS annotations** — human-verified first-order-logic annotations, useful as unambiguous controls and for a label-noise check. Obstacle: read only as snippets; whether alternative readings are included is unknown — [arXiv 2606.02837](https://arxiv.org/abs/2606.02837)

Not usable for formal reading-set coverage (no formal readings): AmbiEnt, AmbigQA, CLAMBER, AmbiK, AmbigNLG, ReqEval — [AmbiEnt](https://arxiv.org/abs/2304.14399); [AmbigQA](https://arxiv.org/abs/2004.10645); [CLAMBER](https://arxiv.org/abs/2405.12063); [AmbiK](https://arxiv.org/abs/2506.04089); [AmbigNLG](https://arxiv.org/abs/2402.17717); [ReqEval](https://nlp4re.github.io/2020/reqeval.html)

### Inferences

- Calibration needs hundreds of labelled items. AMBROSIA (1,277 ambiguous plus 2,965 unambiguous) and AmbiQT (3,046) are large enough for repeated calibration/test splits; ARCS and nl2spec are not.
- AMBROSIA to AmbiQT (and scope/attachment to vagueness within AMBROSIA) gives a ready-made cross-benchmark shift experiment, which earlier follow-up papers already use as a generalization test.
- AmP is worth keeping despite being synthetic because its target is logic rather than SQL, which is closer to policy formalization; it should be framed as a controlled diagnostic.

### Gaps

- I did not download or run any of these benchmarks; practical obstacles (archive format, database engine versions, broken items) are untested. Shen et al. report excluding 977 invalid references in an expanded SQL evaluation, which suggests some cleaning is needed — [arXiv 2611.00340](https://arxiv.org/html/2611.00340)

---

## C2. What an evaluation suite must contain to avoid blocking reviewer comments

### Takeaway

Twelve concrete requirements follow from the reviews read; each is tied below to the review that raised it.

### Cited Findings

1. **One benchmark where humans wrote both the ambiguous inputs and the readings**, described precisely (which parts are human, template, LLM). Raised by the AmP area chair and the AMBROSIA template objection — [qL9gogRepu](https://openreview.net/forum?id=qL9gogRepu); [IlFk5U9cEg](https://openreview.net/forum?id=IlFk5U9cEg)
2. **At least three datasets across two or more domains or formalisms**, with any synthetic one labelled as a controlled diagnostic. Two datasets drew "only on two datasets"; one dataset drew rejection-level comments — [VD-AYtP0dve](https://openreview.net/forum?id=VD-AYtP0dve); [glfYOAzh2f](https://openreview.net/forum?id=glfYOAzh2f); [TFfOE0cToy](https://openreview.net/forum?id=TFfOE0cToy)
3. **A harder or more realistic benchmark in the submitted paper, not the rebuttal**, with honest reporting if the guarantee weakens there — [TFfOE0cToy](https://openreview.net/forum?id=TFfOE0cToy)
4. **Three or more models from different families, at least one open-weight**, with cached outputs released — [H8DkMvWnSQ](https://openreview.net/forum?id=H8DkMvWnSQ); [k6iyUfwdI9](https://openreview.net/forum?id=k6iyUfwdI9); [AJpUZd8Clb](https://openreview.net/forum?id=AJpUZd8Clb)
5. **Simple non-conformal baselines**: top-k or first-k sampling, majority vote or self-consistency, a fixed-threshold abstainer, and a learned baseline trained on the same labelled data, all compared at the same target level — [pzUhfQ74c5](https://openreview.net/forum?id=pzUhfQ74c5); [JD3NYpeQ3R](https://openreview.net/forum?id=JD3NYpeQ3R); [1CQZbl24wp](https://openreview.net/forum?id=1CQZbl24wp)
6. **A prior conformal or risk-control baseline** (for example Learn-then-Test or conformal risk control applied naively) — [33XGfHLtZg](https://openreview.net/forum?id=33XGfHLtZg); [YzyCEJlV9Z](https://openreview.net/forum?id=YzyCEJlV9Z)
7. **Exchangeability stated and tested**: many random calibration/test splits with empirical coverage, and at least one deliberate shift experiment — [4ZK8ODNyFXx](https://openreview.net/forum?id=4ZK8ODNyFXx); [0pRvnSBNGx](https://openreview.net/forum?id=0pRvnSBNGx); [wAjaheyp6R](https://openreview.net/forum?id=wAjaheyp6R)
8. **Calibration-set size ablation** and a statement of who produced the calibration labels and at what cost — [JD3NYpeQ3R](https://openreview.net/forum?id=JD3NYpeQ3R); [eiBp7rsc3K](https://openreview.net/forum?id=eiBp7rsc3K); [H8DkMvWnSQ](https://openreview.net/forum?id=H8DkMvWnSQ)
9. **Human-grounded correctness, or a validated proxy**: if equivalence or correctness is judged automatically (execution match, an LLM judge), report a manual check on a sample — [VD-AYtP0dve](https://openreview.net/forum?id=VD-AYtP0dve); [AJpUZd8Clb](https://openreview.net/forum?id=AJpUZd8Clb)
10. **Label-noise awareness**: use corrected benchmark versions where they exist, or report sensitivity to known annotation errors — [1CQZbl24wp](https://openreview.net/forum?id=1CQZbl24wp); [7ZeoPg3eTA](https://openreview.net/forum?id=7ZeoPg3eTA)
11. **Cost and latency accounting** against the simple baselines — [wAjaheyp6R](https://openreview.net/forum?id=wAjaheyp6R); [1CQZbl24wp](https://openreview.net/forum?id=1CQZbl24wp)
12. **Asset hygiene**: licence and version of every dataset named, error bars with their computation stated, an AI disclosure statement, anonymised code, and every reference checked — [NeurIPS checklist guide](https://neurips.cc/public/guides/PaperChecklist); [ICML 2027 Author Instructions](https://icml.cc/Conferences/2027/AuthorInstructions); [wAjaheyp6R](https://openreview.net/forum?id=wAjaheyp6R)

### Inferences

- Mapped to the shortlist: AMBROSIA covers items 1 and 3 (human gold, harder than schema-synonym ambiguity); AmbiQT and AmP cover item 2; calibrating on one and testing on another covers item 7; the AMBROSIA unambiguous interpretations serve as controls for the "answer only when all readings agree" behaviour.
- The residual risk no checklist item removes is domain mismatch: a reviewer can still say that SQL questions are not policies. The paper needs a separately sourced, human-written policy or rule-text evaluation for the "policy-like" claim, and should present the ambiguity benchmarks as evidence for the calibrated-set mechanism only.

### Gaps

- The checklist is drawn from 28 forums; it reflects those reviewers, not a rule. Rejection is still possible on novelty grounds, which was the other reason given in the ICLR 2027 text-to-SQL rejection ("the components and both guarantees are largely standard") — [TFfOE0cToy](https://openreview.net/forum?id=TFfOE0cToy)

---

## C3. Things looked for and not found

### Takeaway

No human-written, multi-reading formal benchmark exists for policy, legal, requirements or temporal-logic text in the sources searched, and no accepted ICML/NeurIPS/ICLR paper on conformal or selective autoformalization was found.

### Cited Findings

- No dataset with several human-validated formal readings per requirement or statute turned up in two targeted searches; the nearest items are method papers (the NFM 2026 workshop paper; the ten-EU-provision study) — [NFM 2026 workshop paper](https://nfm2026.github.io/workshop/Session%205_%20Paper%20Session/11_Ambiguity_Reduction_in_Natu.pdf); [arXiv 2605.25186](https://arxiv.org/abs/2605.25186)
- No NL-to-LTL set with multiple gold readings per instruction: nl2spec has one expert formula per item, and ConformalNL2LTL assumes a unique ground-truth formula — [nl2spec](https://arxiv.org/html/2303.04864); [ConformalNL2LTL](https://arxiv.org/html/2504.21022v2)
- No peer-reviewed venue for ConformalNL2LTL, SCP-NL2TL, "Mitigating LLM Hallucinations via Conformal Abstention", or Shen et al. 2611.00340 — [arXiv 2504.21022](https://arxiv.org/abs/2504.21022); [arXiv 2608.05439](https://arxiv.org/abs/2608.05439); [arXiv 2405.01563](https://arxiv.org/abs/2405.01563); [arXiv 2611.00340](https://arxiv.org/abs/2611.00340)
- No dataset released by Shen et al. — [arXiv HTML 2611.00340](https://arxiv.org/html/2611.00340)
- No benchmark named "AmbiSQL" or "AMBISQL" (it is a demo system) and no ambiguity-annotated BIRD variant released by Sphinteract — [AmbiSQL](https://arxiv.org/abs/2508.15276v1); [Sphinteract](https://www.vldb.org/pvldb/vol18/p1145-zhao.pdf)
- No code-generation ambiguity set with several reference programs per ambiguous prompt: Ambig-SWE and HumanEvalComm pair an underspecified prompt with a single original reference — [Ambig-SWE](https://arxiv.org/html/2502.13069v3); [HumanEvalComm](https://arxiv.org/abs/2406.00215v2)
- OpenReview index searches for "conformal autoformalization", "conformal semantic parsing" and "conformal prediction natural language to SQL" returned no accepted ICML/NeurIPS/ICLR paper; the only conformal text-to-SQL paper indexed at those venues is the rejected ICLR 2027 submission — [TFfOE0cToy](https://openreview.net/forum?id=TFfOE0cToy)
- No public reviews for the two ICML papers the brief named (2023, 2024) — [uYISs2tpwP](https://openreview.net/forum?id=uYISs2tpwP); [AnETbBowig](https://openreview.net/forum?id=AnETbBowig)
- No NeurIPS 2027 call for papers yet (HTTP 404 on 2026-12-20); the most recent NeurIPS pages are for 2026 — [NeurIPS 2026 Call for Papers](https://neurips.cc/Conferences/2026/CallForPapers)

### Inferences

- The absence of a policy-domain reading-set benchmark is itself a finding the paper can state, with the searches above as support, to pre-empt "why not evaluate on policy ambiguity data?".

### Gaps

- Searches were in English, web-indexed sources only; no citation-graph crawl, no Hugging Face or Zenodo dataset search, and no search of software-engineering venues beyond snippets. A human-written multi-reading corpus in a niche venue could exist and have been missed.
