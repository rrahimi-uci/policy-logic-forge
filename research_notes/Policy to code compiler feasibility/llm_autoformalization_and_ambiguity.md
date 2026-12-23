# LLM autoformalization of natural-language policy into formal logic/code, and how to make that untrusted step reliable (state of the art through Dec 2026)

Reading notes for the report writer:

- Every number below is tagged with the model it was measured on and the date of the source. Model generations change quickly; treat numbers older than about 12 months as lower bounds on capability, not as current values.
- Evidence strength is marked. **[full text]** means I read the paper or documentation page. **[abstract]** means only the abstract or landing page was read. **[snippet]** means the claim comes from a search-result summary and was not verified in the primary text. Snippet-level numbers should be re-checked before they are quoted in a final report.
- Benchmarks on short synthetic logic puzzles (FOLIO, ProofWriter, AR-LSAT) are kept separate from results on real statutes, contracts and policies. They are not interchangeable.

---

## 1. Closest existing products and systems

### Takeaway
The closest shipping product is Amazon Bedrock Guardrails "Automated Reasoning checks" (ARc): it turns a policy document into typed variables plus quantifier-free SMT-LIB rules, reports conflicts and unused variables, links each rule to source statements, and gives subject-matter experts solver-generated scenarios to approve or reject. Its headline "99%" is a soundness figure reached at about 16% recall on one author-built benchmark, and it verifies chatbot answers against the policy model rather than compiling the policy to executable code. Nobody found in this search ships a domain-agnostic document-to-verified-code compiler with formal version equivalence; that position appears open.

### Cited Findings

**Amazon Bedrock Automated Reasoning checks (ARc): what it builds**

- General availability was announced on 6 Aug 2025. The announcement wording is "Automated Reasoning checks deliver up to 99% accuracy at detecting correct responses from LLMs" (vendor claim). [full text] — [AWS What's New, 6 Aug 2025](https://aws.amazon.com/about-aws/whats-new/2025/08/automated-reasoning-checks-amazon-bedrock-guardrails)
- A later update (21 Nov 2025) added natural-language test Q&A generation from the input document. [snippet] — [AWS What's New, Nov 2025](https://aws.amazon.com/about-aws/whats-new/2025/11/automated-reasoning-checks-include-natural-language)
- The paper behind the product is "A Neurosymbolic Approach to Natural Language Formalization and Verification", Sam Bayless and 27 co-authors (AWS, UCL, University of Toronto), arXiv:2511.09008, 12 Nov 2025. It describes two stages: a Policy Model Creator (PMC) that autoformalizes a policy document, optionally vetted by domain experts, and an Answer Verifier (AV) that translates question/answer text into premise-conclusion pairs and checks them with Z3. [full text] — [arXiv:2511.09008](https://arxiv.org/html/2511.09008v1)
- A policy model has three fields: datatypes, variables (each with a type and a natural-language description), and rules written in SMT-LIB. The logic fragment is quantifier-free with non-linear integer and real arithmetic, over Int, Real, Bool and enumerated datatypes. The authors justify leaving out quantifiers on the grounds that regulatory policies "lack complex quantification". [full text] — [arXiv:2511.09008](https://arxiv.org/html/2511.09008v1)
- Document processing in the PMC: the document is split into text spans, each span becomes a "policy unit", variables are unified across units by embedding clustering (cosine similarity), and failed formalizations go through a repair loop. [full text] — [arXiv:2511.09008](https://arxiv.org/html/2511.09008v1)
- Product documentation: rules use "a subset of SMT-LIB syntax" with operators `=>`, `and`, `or`, `not`, `=`, and the comparisons `>`, `<`, `>=`, `<=`. Variable types are BOOL, INT, NUMBER (decimal) and custom enum types. Raw strings and free-form text are unsupported, and the docs say password-style checks are "better handled by deterministic, rule-based code". [full text] — [AWS docs, concepts](https://docs.aws.amazon.com/bedrock/latest/userguide/automated-reasoning-checks-concepts.html)
- Rules are expected to be if-then implications. A bare assertion becomes an axiom and causes unexpected `IMPOSSIBLE` results, so the docs restrict bare assertions to boundary conditions such as `(>= accountBalance 0)`. [full text] — [AWS docs, concepts](https://docs.aws.amazon.com/bedrock/latest/userguide/automated-reasoning-checks-concepts.html)

**ARc: how it reports conflicts, grounding and ambiguity**

- A **quality report** flags unused variables, conflicting rules ("Conflicting rules cause your policy to return `IMPOSSIBLE` for all validation requests that involve the conflicting rules") and disjoint rule sets. Reviewers are also told to look for duplicate or near-duplicate variables and missing rules. [full text] — [AWS docs, create policy](https://docs.aws.amazon.com/bedrock/latest/userguide/create-automated-reasoning-policy.html)
- A **fidelity report** is generated automatically. It breaks the source into numbered "atomic statements", links each rule and variable to its grounding statements with a justification, and gives a coverage score and an accuracy score (each 0.0 to 1.0) plus a per-rule accuracy score. Document content is annotated with line numbers. AWS says it "is designed to help non-technical subject matter experts explore and validate a policy without needing to understand formal logic". [full text] — [AWS docs, concepts](https://docs.aws.amazon.com/bedrock/latest/userguide/automated-reasoning-checks-concepts.html)
- Rules or variables with no grounding statement are called out as possibly "inferred rather than directly extracted from the document", and statements with 0 rules and 0 variables show what the extraction missed. [full text] — [AWS docs, create policy](https://docs.aws.amazon.com/bedrock/latest/userguide/create-automated-reasoning-policy.html)
- Linting in the paper: unused variables are flagged, and the SMT solver detects contradictory rules. Rules are shown as SMT-LIB for experts and as "mechanically generated structured English" for non-experts; natural-language feedback triggers an LLM-based repair. [full text] — [arXiv:2511.09008](https://arxiv.org/html/2511.09008v1)
- Runtime result types: `VALID`, `INVALID`, `SATISFIABLE`, `IMPOSSIBLE`, `TRANSLATION_AMBIGUOUS`, `TOO_COMPLEX`, `NO_TRANSLATIONS`. A `TRANSLATION_AMBIGUOUS` finding carries up to 2 competing interpretations (`options`) and up to 2 `differenceScenarios` "that illustrate how the different interpretations differ in meaning, with variable assignments highlighting the practical impact of the ambiguity". [full text] — [AWS docs, concepts](https://docs.aws.amazon.com/bedrock/latest/userguide/automated-reasoning-checks-concepts.html)
- Redundant translation: "Automated Reasoning checks uses multiple LLMs to translate the input text then uses the semantic equivalence of the redundant translations to set a confidence score." A confidence of 1.0 means all translation models agreed; a user-set threshold decides when a finding is downgraded to `TRANSLATION_AMBIGUOUS`. [full text] — [AWS docs, concepts](https://docs.aws.amazon.com/bedrock/latest/userguide/automated-reasoning-checks-concepts.html)
- In the paper the AV uses k translations (3 in the worked example); the default ambiguity threshold is 3/3 agreement, with 2/3 and 1/3 also evaluated. [full text] — [arXiv:2511.09008](https://arxiv.org/html/2511.09008v1)

**ARc: human review and testing**

- **Generated scenarios** test the rules directly, without natural-language translation. They are "sorted to surface the most likely-to-be-wrong scenarios first". The reviewer gives a thumbs up (saved as a `SATISFIABLE` test) or a thumbs down with a plain-language annotation, from which the service "will attempt to deduce the necessary rule changes". Proposed changes are shown on a "Review policy changes" screen for acceptance. [full text] — [AWS docs, test policy](https://docs.aws.amazon.com/bedrock/latest/userguide/test-automated-reasoning-policy.html)
- **QnA tests** exercise the full pipeline (translation plus validation) with an input, an output and an expected result. The docs recommend scenarios first, then QnA tests. [full text] — [AWS docs, test policy](https://docs.aws.amazon.com/bedrock/latest/userguide/test-automated-reasoning-policy.html)
- The paper distinguishes manual tests (natural-language Q/A with expected findings, run through the AV) from automatic tests (SMT-generated cases with provably correct expected findings that do not need the AV). [full text] — [arXiv:2511.09008](https://arxiv.org/html/2511.09008v1)
- Policy updates: an `ITERATIVELY_REFINE_POLICY` workflow takes the current definition, the revised source document and optional feedback (example given: "Update the tenure threshold from 12 months to 6 months based on the new policy revision"). Policies have a mutable `DRAFT` and numbered immutable versions. [full text] — [AWS docs, create policy](https://docs.aws.amazon.com/bedrock/latest/userguide/create-automated-reasoning-policy.html); [AWS docs, concepts](https://docs.aws.amazon.com/bedrock/latest/userguide/automated-reasoning-checks-concepts.html)
- A vocabulary can be fixed up front: create a policy with a `policyDefinition` containing variables and types but no rules, then import the document so extraction "will use your predefined schema as a starting point". [full text] — [AWS docs, create policy](https://docs.aws.amazon.com/bedrock/latest/userguide/create-automated-reasoning-policy.html)

**ARc: measured accuracy**

- Benchmark: ConditionalQA-logic, 522 items (349 Valid, 173 not Valid), built by the authors from ConditionalQA by altering conditions and negating claims. Results (soundness / false-positive rate / recall, in %): ARc with 3 translations at threshold 3/3: 99.2 / 2.5 / 15.6. At threshold 2/3: 98.7 / 4.0 / 20.3. ARc without redundant translation: 98.6 / 4.2 / 31.7. LLM-as-judge 3-ensemble at 3/3: 98.3 / 5.0 / 29.0. Single Claude Sonnet 3.7 judge: 94.8 / 15.6 / 53.5. Logic-LM: 97.4 / 7.7 / 20.2. MiniCheck: 90.4 / 28.9 / 69.3. RefChecker: 84.4 / 47.2 / 87.6. [full text] — [arXiv:2511.09008](https://arxiv.org/html/2511.09008v1)
- Soundness is defined as 1 − (false positives / samples). The paper states: "Soundness of ARc heavily depends on the quality of the policy model that it uses for validation." The paper does not name the LLMs used inside ARc. [full text] — [arXiv:2511.09008](https://arxiv.org/html/2511.09008v1)
- Case study on a real airline refund policy: with human vetting of the policy model, soundness 100.0, FPR 0.0, recall 45.5; without vetting, soundness 96.8, FPR 8.7, recall 25.0. An ambiguous clause about refunds for delayed departures needed expert clarification. [full text] — [arXiv:2511.09008](https://arxiv.org/html/2511.09008v1)
- Scale: a 274-page document produced 600 datatypes, 1,968 variables and 1,467 rules. Latency is about 5 to 15 seconds per Q/A. [full text] — [arXiv:2511.09008](https://arxiv.org/html/2511.09008v1)

**ARc: limits**

- "Input documents are limited to 5 MB in size and 50,000 characters", with images and tables counting toward the limit; larger documents must be split and merged iteratively. A search summary attributed "up to 120K tokens (approximately 100 pages)" to an AWS blog post, which conflicts with the documentation figure and could not be verified. — [AWS docs, overview](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-automated-reasoning-checks.html); conflicting, unverified: [AWS ML blog](https://aws.amazon.com/blogs/machine-learning/policy-documents-to-reliable-logic-with-amazon-bedrock-automated-reasoning-checks/)
- English (US) only; no streaming; detect mode only (returns findings, does not block); no prompt-injection protection; non-linear arithmetic may time out or return `TOO_COMPLEX`; at most 2 build workflows per policy. [full text] — [AWS docs, overview](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-automated-reasoning-checks.html); [AWS docs, create policy](https://docs.aws.amazon.com/bedrock/latest/userguide/create-automated-reasoning-policy.html)
- The docs say documents "with nested conditions or contradictory statements may not extract cleanly into formal logic", and recommend removing boilerplate and "simplifying complex tables into plain text statements". [full text] — [AWS docs, overview](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-automated-reasoning-checks.html); [AWS docs, create policy](https://docs.aws.amazon.com/bedrock/latest/userguide/create-automated-reasoning-policy.html)
- For narrative or legal prose, AWS recommends a pre-processing pass in which a frontier LLM rewrites the document as numbered if-then rules, optionally as JSON with a per-rule confidence, a source reference, a rule type (explicit / implicit / sanity) and an `ambiguities` array, with the note "Always review the LLM's output against your original document". [full text] — [AWS docs, create policy](https://docs.aws.amazon.com/bedrock/latest/userguide/create-automated-reasoning-policy.html)
- Paper-stated limitations: scalability for large policies; difficult document types ("numerical tables, cross-references, implicit assumptions"); autoformalization errors on ambiguous pronouns and nested negations; the upfront cost of human vetting. [full text] — [arXiv:2511.09008](https://arxiv.org/html/2511.09008v1)

**Related AWS research**

- VERGE (Singh, Cassel, Weir, Feng, Bayless; AWS; arXiv:2601.20055, 27 Jan 2026) generates three candidate formalizations per claim and accepts them only if a majority are solver-equivalent. It routes mathematical, logical and temporal claims to SMT and commonsense or vague claims to an LLM-judge consensus. Routing accuracy was 94% on a 54-claim stress test. A model under 20B parameters reached only about 30% syntax validity; 120B+ models exceeded 90%. [full text] — [arXiv:2601.20055](https://arxiv.org/html/2601.20055v1)

**Other systems**

- **Imandra CodeLogician** (Lin et al., Imandra Inc., arXiv:2601.11840, rev. 6 Feb 2026) formalizes *source code*, not policy prose, into IML models for the ImandraX reasoner. A model must be "admissible to ImandraX, meaning that it is well-typed and free of missing definitions". Region decomposition splits behaviour into finitely many symbolic regions with input constraints, an invariant result and sample points, which a codegen tool turns into tests. The abstract reports that formal augmentation closes a 41 to 47 percentage-point gap in reasoning accuracy against LLM-only reasoning (vendor-authored paper). [full text, truncated] — [arXiv:2601.11840](https://arxiv.org/html/2601.11840v2)
- **Stanford CodeX computable contracts** (Kant, Nabi, Kant, Scharrer, Ma, Nabi; arXiv:2502.17638, 24 Feb 2025). LLMs encoded insurance policies into Prolog. On a simplified Chubb Hospital Cash Benefit policy, unguided encoding accuracy was 0.60 for GPT-4o, 0.89 for o1-preview, 0.73 for Claude 3.5 Sonnet and 0.41 for Llama-3.1-405B; with an expert-written guiding framework GPT-4o, o1 and o3-mini reached 1.00. On the harder Cardinal Care student health plan (guided; 2,020 test cases) accuracy on two coverages was 0.95 / 0.87 for o1, 0.58 / 0.72 for o3-mini, 0.72 / 0.47 for DeepSeek-R1 and 0.56 / 0.37 for GPT-4o. [full text] — [arXiv:2502.17638](https://arxiv.org/html/2502.17638v1)
- **Norm AI** (vendor description): former-attorney "legal engineers" use a proprietary platform to represent regulations as decision trees that LLM agents traverse; the trees are maintained by people as regulations change. No accuracy figures were found. [snippet] — [Norm AI, "What is Legal Engineering?"](https://www.norm.ai/post/legal-engineering-a-paradigm-shift-in-law); [Vanderbilt Law summary](https://law.vanderbilt.edu/converting-regulations-into-ai-agents/)
- **ISDA Digital Regulatory Reporting (DRR) on Regnosys Rosetta / Rune DSL**: the executable rules encode an industry-agreed interpretation reached in working groups. The FAQ says adoption does not relieve firms of their own duty to understand the regulation. In 2026 ISDA added AI agents, the first being a "tracer" that extracts reasoning from working-group minutes so firms can see how coding decisions map to requirements. [snippet] — [ISDA DRR FAQ](https://drr-docs.isda.org/docs/resources/faqs/); [ISDA AI traceability tool](https://www.isda.org/?p=1281736)
- **AutoCedar** (Vatsa, Shome, Zhou, Eiers; arXiv:2607.03656, Jul 2026, rev. Nov 2026): natural-language access requirements are first turned into small human-reviewed "intent atoms" that form a checkable target; the LLM then proposes Cedar policies and a verifier (Cedar CLI plus cvc5) returns broaden / narrow / restructure repair signals. It converges on all 221 CedarBench tasks. [abstract] — [arXiv:2607.03656](https://arxiv.org/abs/2607.03656)
- **Policy-as-code for agents** (Mondl, Maisel, Brock; arXiv:2606.26649, Jun 2026): agent prompts, tool descriptions and policy documents are autoformalized into Cedar with a generator-critic loop; on MedAgentBench the result covers more of the source specification than prior hand-coded enforcement. No numbers on the abstract page. [abstract] — [arXiv:2606.26649](https://arxiv.org/abs/2606.26649)
- **GuidelineForge** (Kumar, Torubarov; NeurIPS 2026 GenAI-for-Health workshop): converts a clinical guideline into CQL plus a three-valued checker. Every rule cites its source sentence, refusals are reported as measured outputs with six refusal reasons, and undefined predicates stay free variables instead of receiving defaults. Across 4,304 rule-record pairs where a default substitution applies, filling the gap with `false` wrongly certified 207 as compliant. [abstract] — [NeurIPS 2026 poster page](https://neurips.cc/virtual/2026/177622)
- **LLM-to-Catala pipelines**: see section 2.

### Inferences
- ARc's architecture is close to the proposed design in its front half (document → typed variables + SMT rules → solver linting → scenario review) and different in its back half: it checks natural-language answers against the model and never compiles the model to code, so it has no compiler-correctness story and no formal version-diff feature. `ITERATIVELY_REFINE_POLICY` is LLM-driven editing, not a formal equivalence check between versions.
- The "99%" figure and the recall figure are two ends of one trade-off. At the default 3/3 threshold ARc confirms about 16% of the answers that really are valid; the other 84% come back as something other than `VALID`. Redundant translation bought 0.6 points of soundness (98.6 → 99.2) at the cost of halving recall (31.7 → 15.6). An architect should expect the same shape: high precision on what is accepted, and a large "not confirmed" bucket.
- From the stated counts, 2.5% FPR on 173 non-valid items is about 4 false positives in 522 samples, which is how the 99.2% soundness figure arises. This is arithmetic on the paper's numbers, not a figure the paper states.
- ARc deliberately excludes quantifiers, strings, dates as a first-class type, and defeasible/exception semantics as language features. That matches the "narrow first formal scope" recommendation in the project context and suggests it is the commercially proven fragment.
- The systems that report the best results all put a human-reviewed artifact between text and code: ARc's vetted policy model, AutoCedar's reviewed intent atoms, CodeX's expert-written framework, DRR's working-group consensus. None claims an unreviewed text-to-code path is trustworthy.

### Gaps
- The preview date (Dec 2024) was given in the brief and not independently confirmed here.
- The document-size conflict (50,000 characters in the docs versus "120K tokens" in a blog) is unresolved; the AWS blog pages returned navigation only when fetched.
- The paper does not name the LLMs ARc uses internally, and AWS does not publish how the fidelity-report coverage and accuracy scores are computed (they appear to be LLM-judged; no calibration data was found).
- No reliable primary sources were found for Hadrius, Ascent, CUBE or "Leibniz"-style startups' regulation-to-rules accuracy. Treat their claims as unverified marketing.
- Harmonic/Aristotle and other mathematics autoformalization vendors were not researched in depth; nothing found suggests they offer policy or regulatory formalization.
- No published OpenAI or Anthropic guidance or case study specifically on policy-document-to-code formalization was found.
- Regnosys's own description of any LLM use inside Rosetta was not found; the AI role described comes from ISDA.

---

## 2. Academic results on natural-language-to-formal translation

### Takeaway
On short, self-contained rules with a supplied vocabulary, late-2025/2026 frontier models produce a formalization that survives an equivalence or outcome check roughly 45 to 90% of the time before repair, and 80 to 95% after solver-guided repair. On whole real provisions with no supplied schema, independent formalizations disagree with each other about half the time and match expert decision models on about half of test scenarios. Syntactic validity is now high and is a poor proxy for semantic correctness.

### Cited Findings

**Synthetic logic benchmarks (short puzzles; not policy text)**

- Logic-LM (Pan et al., EMNLP Findings 2023), GPT-4: 78.92% on FOLIO, 79.66% on ProofWriter, 43.04% on AR-LSAT, as reproduced in the Logic-LM++ comparison table (Logic-LM++: 84.80 / 79.66 / 46.32). The original paper reports an average 39.2% gain over standard prompting. [snippet] — [Logic-LM++ (arXiv:2407.02514)](https://arxiv.org/html/2407.02514v3); [Logic-LM (arXiv:2305.12295)](https://arxiv.org/pdf/2305.12295.pdf)
- LINC (Olausson et al., 2023): with GPT-4, LINC scores 26% higher than chain-of-thought on ProofWriter and about the same on FOLIO. The authors note that "any loss of information in the formalization procedure may lead the system astray". [snippet] — [arXiv:2310.15164](https://arxiv.org/pdf/2310.15164v1)
- Benchmark labels are themselves unreliable: a 2026 EMNLP audit reports about 42.5% of FOLIO and 42% of MALLS instances contain annotation errors (an arXiv version says about 39% and 36%); re-scoring against corrected labels moves model accuracy by +9 to +22 points. [snippet] — [EMNLP 2026 audit](https://aclanthology.org/2026.emnlp-main.576.pdf); [arXiv:2606.02837](https://arxiv.org/html/2606.02837)
- Target language matters: one study finds first-order logic outperforms logic-programming languages as the intermediate language. [snippet] — [arXiv:2502.17216](https://arxiv.org/html/2502.17216v2)
- VERGE on FOLIO with GPT-OSS-120B: 84.7% versus 32.0% for chain-of-thought; on ProofWriter a program-of-thought baseline (98.4%) beat VERGE (89.9%). [full text] — [arXiv:2601.20055](https://arxiv.org/html/2601.20055v1)
- "Grammars of Formal Uncertainty" (Ganguly et al., NeurIPS 2025): across five frontier LLMs, SMT-based autoformalization changed accuracy by +34.8% on logical tasks and −44.5% on factual ones. [snippet] — [arXiv:2505.20047](https://arxiv.org/abs/2505.20047)

**Real statutes and regulations**

- "Faithful Autoformalization via Roundtrip Verification and Repair" (Amrollahi, Lopez, Barrett; Stanford; arXiv:2604.25031, 2026). 150 Texas Transportation Code rules and 77 Texas Parks and Wildlife Code rules, formalized one rule at a time into many-sorted first-order logic (SMT-LIB) over a hand-drafted, LLM-extended schema of about 200 predicates. Share of rules whose formalization and re-formalization were solver-equivalent **with no repair**: Claude Opus 4.6: 44.7% (traffic), 62.3% (wildlife); GPT-5.2: 61.3%, 67.1%. **After diagnosis-guided repair** (max 3 iterations): 85.3% and 85.7% for Claude; 82.7% and 78.9% for GPT; 90.7% and 94.7% for GPT with Claude as diagnoser. [full text] — [arXiv:2604.25031](https://arxiv.org/html/2604.25031)
- Same paper, residual failures (26 rules) fell into four structural patterns: schema vocabulary gaps, compound conditions, exception clauses, and conditional thresholds. [full text] — [arXiv:2604.25031](https://arxiv.org/html/2604.25031)
- "By Their Fruits You Will Know Them" (Vernie, Grabmair; TU Munich; arXiv:2605.25186, v2 17 Sep 2026). Nine frontier LLMs (Claude Opus 4.6, GPT-5.4, Gemini 3.1 Pro, DeepSeek-V3.2, Qwen 3.5, Kimi K2.5, Mistral Large 3, MiniMax M2.7, GLM-5.1) each formalized ten EU provisions (GDPR Arts. 6, 9, 17, 22; UCTD Art. 3; UCPD Arts. 6–7; DMA Art. 3; AI Act Art. 5; Procurement Directive Art. 57; TFEU Art. 107) as and/or/nand/nor trees. Among 304 pairs with enough shared structure to compare, the equivalence rate "flattens near 50%"; "even at the highest-coverage end, 42% of pairs are logically equivalent". Per-model share of non-equivalent pairs ranged from 32% (Qwen 3.5) to 71% (Gemini 3.1 Pro), mean 49%. [full text] — [arXiv:2605.25186](https://arxiv.org/pdf/2605.25186)
- Same paper: "structural alignment does not predict behavioral divergence"; the rank correlation between structural coverage and number of disagreeing edge cases was ρ = +0.09. [full text] — [arXiv:2605.25186](https://arxiv.org/pdf/2605.25186)
- Graus (Univ. of Amsterdam; arXiv:2604.17153, Apr 2026; ICAIL 2026): 95 production decision models from the Dutch Environment and Planning Act paired with their legal text. LLM-generated models matched the gold standard on roughly 51 to 53% of test scenarios and were smaller and simpler than the gold models; supplying input/output specifications gave the largest improvement. [snippet] — [arXiv:2604.17153](https://arxiv.org/html/2604.17153)
- GDPR auto-formalization with agents (Nguyen, Fungwacharakorn, Wehnert, Zin, Kong, Xue, Araszkiewicz, Goebel, Satoh; arXiv:2604.14607, ICAIL 2026): automated formalization works best for norms with explicit trigger conditions, while absolute rights, narrowly scoped exceptions, omission-based duties and role-dependent constraints continue to need human verification. Vernie and Grabmair summarize it as "failures stem mostly from abstraction choices rather than logical errors". [abstract + snippet] — [arXiv:2604.14607](https://arxiv.org/abs/2604.14607); [arXiv:2605.25186](https://arxiv.org/pdf/2605.25186)
- SARA statutory tax reasoning (Jurayj, Holzenberger, Van Durme; arXiv:2508.21051v3, Feb 2026), 100 cases. When the model writes its own Prolog from plain-text statutes: o3: 75 correct / 15 incorrect / 10 abstain; GPT-5: 53 / 13 / 34; GPT-4.1: 39 / 31 / 30; DeepSeek-R1: 38 / 10 / 52. With hand-written gold Prolog statutes plus retrieved exemplars: GPT-5: 86 / 9 / 5; o3: 81 / 13 / 6. [full text] — [arXiv:2508.21051](https://arxiv.org/html/2508.21051v3)
- Catala generation from French tax law (Lorenzo, Pietromatera, Holzenberger; NLLP 2025). GPT-4.1 (gpt-4.1-2025-04-14) few-shot with BM25 retrieval: valid syntax 2.2% with 0 examples, 46.1% with 1, 88.8% with 16; CodeBLEU 52.2 with 16. Fine-tuned Qwen2.5-Coder-32B reached 93.3% valid syntax and CodeBLEU 61.2. The evaluation is similarity to reference code and syntactic validity; unit tests are listed as future work. Authors: "We do not claim that code generated by LLMs can be used as-is." [full text] — [NLLP 2025](https://aclanthology.org/2025.nllp-1.4.pdf)
- Same paper, qualitative errors: an exception clause ("sauf s'il s'agit…") "entirely missing in the generated output"; a hallucinated end date not present in the input; an introduced date check "not present in the input text". [full text] — [NLLP 2025](https://aclanthology.org/2025.nllp-1.4.pdf)
- German statutes to Catala (Ahmad, Komarov, Hillmann, Möller; AI for Law workshop at ICML 2026, PMLR v356): graph of 6,867 statutes, a multi-agent pipeline for reference linking and another for paragraph-scoped Catala generation, evaluated on the first part of the Corporate Income Tax Act (8 sections, 25 paragraphs) with 86 synthetic scenarios and a legal-expert review. Result numbers were not on the abstract page. [abstract] — [PMLR v356](https://proceedings.mlr.press/v356/ahmad26a.html)
- LexTemporis (Bae; arXiv:2611.24055, 18 Nov 2026): grades executable legal rules against records the rule author did not write (10,901 firm-years of disclosed Korean SME status, 2,000 TAXSIM-graded US returns, 7,845 German hospital decisions). The author's own hand-written rule agrees with the disclosures 83–86%, rising to 89–90% once one transitional provision is modelled. "Grading legal programs against the grader's own reading can overstate how well they work." A pre-registered comparison of retrieval conditions found none better across four LLMs. [full text, pp. 1–12] — [arXiv:2611.24055](https://arxiv.org/pdf/2611.24055)
- Same paper, on prior benchmarks: Catala generation work is graded against researcher-written references "not versions in force"; of 61 coded studies, 57 (93%) test a single jurisdiction. [full text] — [arXiv:2611.24055](https://arxiv.org/pdf/2611.24055)

**Contracts and insurance**

- Stanford CodeX numbers are in section 1. Error classes observed: exclusions treated as conjunctive rather than disjunctive (DeepSeek-R1); a claim date passed where an age was needed (GPT-4o); an exception applied to all women aged 40+ instead of the narrow case (o3-mini); reference to a nonexistent rule (o3-mini); a missed recency criterion (GPT-4o); unclosed-parenthesis syntax errors. [full text] — [arXiv:2502.17638](https://arxiv.org/html/2502.17638v1)

**Access-control policy languages**

- Vatsa, Hall, Eiers (arXiv:2510.20692, Oct 2025), AWS-style policies, Quacky benchmark (580 policies from 41 originals), equivalence checked by SMT: reasoning models produced policies equivalent to the specification 86.4–93.7% of the time (best: Grok 3 at 93.7%); non-reasoning models 15.4–45.8%. "The synthesized policies appear to be correct but contain subtle deviations from the given specification", for example `project-*` where `project-data/*` was specified. [full text] — [arXiv:2510.20692](https://arxiv.org/html/2510.20692v1)

**Temporal logic and program specifications**

- nl2spec (Cosler, Hahn, Mendoza, Schmitt, Trippel; CAV 2023): detects ambiguity by mapping sub-formulas back to the natural-language fragments they came from; users add, delete or edit sub-translations. [abstract] — [arXiv:2303.04864](https://arxiv.org/abs/2303.04864)
- Third-party comparison: nl2spec reached a 73.16% translation success rate versus 87.4% for ConformalNL2LTL (baselines were modified by those authors). VLTL-Bench reports near-perfect scores on existing "lifted" benchmarks but that systems "struggle with grounding the translation in a state space". [snippet] — [ConformalNL2LTL (arXiv:2504.21022)](https://arxiv.org/pdf/2504.21022); [VLTL-Bench (arXiv:2507.00877)](https://arxiv.org/html/2507.00877v2)
- SpecGen (arXiv:2401.08807): verifiable JML specifications for 279 of 385 Java programs, versus 247 for AutoSpec and 98 for Houdini. [snippet] — [arXiv:2401.08807](https://arxiv.org/html/2401.08807v3)
- Clover (Sun, Sheng, Padon, Barrett; 2023–24), GPT-4, 60 hand-written Dafny examples: the docstring/code/annotation consistency checker accepted up to 87% of correct instances and rejected 100% of incorrect ones. [snippet] — [arXiv:2310.17807](https://arxiv.org/abs/2310.17807)

**Mathematics autoformalization (for calibration of expectations only)**

- 31.8% of entries in existing Lean 4 ports of ProofNet contained formalization errors; best statement-autoformalization accuracy was up to 45.1% on undergraduate mathematics (2024). [snippet] — [arXiv:2406.07222](https://arxiv.org/abs/2406.07222)
- A 2025 position paper reports a state-of-the-art autoformalization model with 97% reported accuracy and 67% true accuracy when checked by a Lean expert. [snippet] — [arXiv:2507.04719](https://arxiv.org/pdf/2507.04719)

**Decision models, clinical guidelines, ontologies, privacy law**

- Text-to-DMN: a mutation-testing study against a Camunda engine reports out-of-the-box LLM generation failing in about 4.5% of cases from "semantic drift and structural hallucinations"; a separate pipeline study finds semantic extraction of decision requirements and rules "substantially more challenging" than decision identification. [snippet] — [CSIT journal](https://csitjournal.khmnu.edu.ua/index.php/csit/article/download/486/317/1583); [Research Square](https://www.researchsquare.com/article/rs-11349224)
- Clinical guidelines: MARACTUS (ICSE-SEIS 2026) reports 97.5% syntactic correctness and a 62.5% clinical success rate against human ground truth. [snippet] — [ICSE-SEIS 2026](https://re.public.polimi.it/retrieve/0806f212-e79f-4e7b-aff5-47aed2694f62/ICSE_SEIS_2026_camera_ready.pdf)
- Hand formalization of HIPAA and GLBA in PrivacyLFP (DeYoung, Garg, Jia, Kaynar, Datta; WPES 2010): covers transmission-related sections; 12 of 15 GLBA clauses and 47 of 84 HIPAA clauses can be enforced with little or no audit effort; remaining sections "are not stated in terms of operational requirements, and therefore cannot be formalized in our model". Fixed points were needed because the legislation is self-referential. [snippet] — [WPES 2010](https://www.mpi-sws.org/~dg/papers/wpes10-hipaa-glba.pdf)
- Ontology/SHACL generation: a 2026 benchmark (NL2SHACL-Bench) says no natural-language-to-SHACL benchmark existed before it; SHACL validation used as in-loop feedback left aggregate extraction F1 unchanged at 0.88 on a 499-pair family-ontology benchmark. [snippet] — [arXiv:2608.07530](https://arxiv.org/pdf/2608.07530); [CEUR Vol-4335](https://ceur-ws.org/Vol-4335/paper3.pdf)

### Inferences
- **Error classes that recur across independent studies**, with where each was observed: dropped or mis-scoped exceptions (Catala NLLP, roundtrip paper, CodeX, GDPR agents); and/or confusion, including cumulative-versus-alternative conditions (Vernie & Grabmair's UCTD case, CodeX exclusions); invented thresholds and dates (Catala NLLP); entity or argument misalignment (CodeX; ARc duplicate variables; roundtrip "schema vocabulary gaps"); over-generalized scope (access-control `project-*`); treating a default or procedural rule as a definition (Vernie & Grabmair); and wrong temporal layer (LexTemporis). Wrong quantifier scope is prominent in the FOL-puzzle literature but is largely designed out of policy systems by using quantifier-free fragments.
- **Structure matters more than length.** The best numbers come from isolated, self-contained rules with a fixed schema (roundtrip paper, VeriMed in section 3). The worst come from whole provisions without context or schema (about 50% pairwise equivalence). No study found measures accuracy as a clean function of document length; the evidence is indirect (ARc lists scalability, tables and cross-references as limits; Vernie & Grabmair and the roundtrip paper both name isolated-provision formalization as a limitation).
- **Supplying the interface is the biggest single lever** observed: input/output specifications (Graus), gold statutes (SARA: GPT-5 incorrect answers fall from 13 to 9 and abstentions from 34 to 5), an expert framework (CodeX: GPT-4o 0.60 → 1.00 on the simple policy), a typed schema (VeriMed). This directly supports the project's plan to feed a domain ontology and data model into the front end.
- **Syntactic validity has decoupled from correctness**: 97.5% versus 62.5% (MARACTUS), 88.8% valid Catala with missing exceptions, access-control policies that "appear to be correct". A compile-success gate alone is not evidence of faithfulness.
- Evaluations graded against the researchers' own reading overstate quality (LexTemporis; math autoformalization 97% reported versus 67% true; FOLIO label errors). Any internal accuracy number the team produces should be graded against keys written by someone other than the formalizer.

### Gaps
- SARA-era numbers for GPT-3/GPT-4 direct statutory reasoning (Blair-Stanek, Holzenberger, Van Durme 2023) and LegalBench figures were not retrieved; the search confirmed the papers exist but not the numbers.
- No retrieved study reports LLM generation of L4, Logical English or s(CASP) with quantitative accuracy.
- NL-to-SBVR extraction accuracy: no source found.
- DAPRECO / LegalRuleML GDPR encoding coverage: not retrieved.
- Req2LTL, Lemur, NL2LTL original numbers, LogicLLaMA numbers: not retrieved.
- Wu et al. 2022 and Draft-Sketch-Prove figures were not retrieved in this pass.
- Result numbers for Ahmad et al. (German Catala), the GDPR-agents paper and AutoCedar's pre-repair accuracy need the full PDFs.

---

## 3. Validation techniques for the untrusted NL-to-formal step

### Takeaway
The techniques with measured benefit are solver-checked agreement between independent formalizations, counterexample-guided repair, and supplying a fixed typed vocabulary. All of the agreement-based checks share one blind spot that their own authors state: an error made the same way every time is invisible. Span grounding, constrained decoding and model self-confidence are useful hygiene but have little or no direct evidence of catching semantic errors.

### Cited Findings

**(a) Grounding each rule to source spans**

- ARc's fidelity report links every rule and variable to numbered atomic source statements with justifications and line numbers, and surfaces ungrounded rules as possibly inferred. — [AWS docs, concepts](https://docs.aws.amazon.com/bedrock/latest/userguide/automated-reasoning-checks-concepts.html)
- GuidelineForge ties every generated rule to its source sentence and shows them side by side. — [NeurIPS 2026 poster page](https://neurips.cc/virtual/2026/177622)
- nl2spec maps each sub-formula back to the natural-language fragment it came from, which is what lets users fix a formalization piece by piece. — [arXiv:2303.04864](https://arxiv.org/abs/2303.04864)

**(b) Round-trip / back-translation**

- Roundtrip paper: formalize → back-translate → re-formalize, then check the two formalizations for equivalence in Z3. "Formal equivalence does not guarantee semantic fidelity, but it predicts it." In a 25-rule single-annotator check, formalizations that passed the equivalence check were judged unfaithful in 1 of 14 cases versus 3 of 11 for those that failed. About 16% of equivalent rules still drifted on an NLI check. The check "cannot detect errors that affect both stages in the same way". — [arXiv:2604.25031](https://arxiv.org/html/2604.25031)
- Same paper: an off-the-shelf NLI model (BART-large-MNLI) used as a semantic comparator produced artifacts, labelling faithful formalizations "Strengthened" because back-translations are wordier and reuse predicate names. — [arXiv:2604.25031](https://arxiv.org/html/2604.25031)
- Li et al. (NeurIPS 2024), mathematics, GPT-4: ranking candidates by symbolic equivalence (via Sledgehammer, Z3, CVC5) plus "semantic consistency" (re-informalize and compare with the original) improved autoformalization accuracy by up to 7.8% and 10.7% over baselines. [snippet] — [arXiv:2410.20936](https://arxiv.org/abs/2410.20936v1)
- VeriMed (below) reports 64/64 round-trip bidirectional equivalence on its requirement set. — [arXiv:2605.13817](https://arxiv.org/html/2605.13817v1)

**(c) N-version formalization with formal equivalence checking**

- "Neurosymbolic Auditing of Natural-Language Software Requirements" (VeriMed; Hall, Eiers; Stevens Institute; arXiv:2605.13817, 13 May 2026; claude-sonnet-4-6 with Z3). The formalizer is sampled N=5 times at temperature 1.0 and encodings are compared pairwise by bidirectional SMT equivalence. On 64 hemodialysis safety requirements, 12 (18.8%) were "ambiguity-sensitive"; solver witnesses from disagreeing pairs drove a clarification rewrite, after which pairwise agreement rose from 44.0% to 100% and 0/64 remained. On 144 PCA-pump requirements initial equivalence was 135/144 (93.75%), reaching 144/144 after one repair iteration. — [arXiv:2605.13817](https://arxiv.org/html/2605.13817v1)
- ARc redundant translation: 3 translations, findings only when solver-equivalent; effect on soundness / FPR / recall given in section 1 (98.6 / 4.2 / 31.7 without; 99.2 / 2.5 / 15.6 with at 3/3). — [arXiv:2511.09008](https://arxiv.org/html/2511.09008v1)
- VERGE: three candidate formalizations per claim, accepted only on majority solver-equivalence. — [arXiv:2601.20055](https://arxiv.org/html/2601.20055v1)
- Cross-model variant (Vernie & Grabmair): nine different LLMs, pairwise SAT analysis enumerating prime implicants of the disagreement function, verbalized as concrete scenarios; 148 representative edge cases across ten provisions. Stated limit: "The pipeline only surfaces what the formalizations disagree on, while errors they share stay invisible", with an example where two models made the same definitional error. — [arXiv:2605.25186](https://arxiv.org/pdf/2605.25186)
- SARA: accepting an answer only when two independent few-shot parses agree moved GPT-5 from 86 correct / 9 incorrect / 5 abstain to 84 / 6 / 10, and GPT-4.1 to 81 / 5 / 14. — [arXiv:2508.21051](https://arxiv.org/html/2508.21051v3)
- Clover's three-way consistency (docstring, code, formal annotation): up to 87% acceptance of correct, 100% rejection of incorrect, GPT-4, 60 Dafny examples. [snippet] — [arXiv:2310.17807](https://arxiv.org/abs/2310.17807)

**(d) Solver-in-the-loop repair**

- VeriMed, 65 scenario questions: final accuracy 55.4% (baseline), 58.5% (self-repair without solver), 80.0% (requirement feedback only), 98.5% (full counterexample-guided repair). "The counterexample, not solver feedback in general, is what drives repair." — [arXiv:2605.13817](https://arxiv.org/html/2605.13817v1)
- Roundtrip paper: diagnosis-guided scoped repair roughly doubled Claude's traffic-rule equivalence rate (44.7% → 85.3%); using a different model as diagnoser beat self-diagnosis for GPT (82.7% → 90.7% traffic; 78.9% → 94.7% wildlife). GPT assigned about 83–97% of its diagnoses to the first stage under one prompt protocol, a failure the authors call diagnosis collapse. — [arXiv:2604.25031](https://arxiv.org/html/2604.25031)
- ARc feedback to the answering LLM: valid answers rose from 10.8% to 43.9% after three revision iterations. — [arXiv:2511.09008](https://arxiv.org/html/2511.09008v1)
- Logic-LM and Logic-LM++ re-prompt with the symbolic reasoner's error message on syntax errors. [snippet] — [arXiv:2407.02514](https://arxiv.org/html/2407.02514v3)
- SpecGen adds a mutation-based phase when LLM output fails verification (279/385 verified). [snippet] — [arXiv:2401.08807](https://arxiv.org/html/2401.08807v3)
- LexTemporis caution: the properties driving its verify-and-repair loop "are the author's reading of the law, not an answer key". — [arXiv:2611.24055](https://arxiv.org/pdf/2611.24055)

**(e) Scenario and test generation for expert review**

- ARc generated scenarios, sorted most-likely-wrong first, with thumbs up/down and annotation (section 1). — [AWS docs, test policy](https://docs.aws.amazon.com/bedrock/latest/userguide/test-automated-reasoning-policy.html)
- VeriMed property audits (global consistency, vacuousness, violatability, redundancy) return unsat cores or concrete violating assignments; on mutated requirement sets 63/64 injected faults were detected (98.4%) although "every mutated specification remained globally satisfiable"; mutation detection at the formalization stage was 249/256 (97.3%). — [arXiv:2605.13817](https://arxiv.org/html/2605.13817v1)
- Imandra region decomposition: finite symbolic regions, each with constraints, an invariant outcome and sample points, converted to tests. — [arXiv:2601.11840](https://arxiv.org/html/2601.11840v2)
- Vernie & Grabmair cap verbalized edge cases at 25 per provision, selecting the case with the fewest fixed variables as representative of each disagreement signature. — [arXiv:2605.25186](https://arxiv.org/pdf/2605.25186)
- Ahmad et al.: generated Catala "supports executable forms, decision trees, and scenario simulations so legal experts can validate the formalization". [abstract] — [PMLR v356](https://proceedings.mlr.press/v356/ahmad26a.html)

**(f) Clarification-question generation**

- ARc: on `TRANSLATION_AMBIGUOUS` the application should "ask the user for clarification"; the finding supplies the competing interpretations and difference scenarios. — [AWS docs, concepts](https://docs.aws.amazon.com/bedrock/latest/userguide/automated-reasoning-checks-concepts.html)
- ClarifyGPT (2023): detects ambiguity through a code-consistency check, then generates targeted questions; GPT-4 Pass@1 on MBPP-sanitized rose from 70.96% to 80.80%. A later benchmark found the gain does not hold everywhere (Gemini 3.1 Pro: 53.35 with ClarifyGPT versus 56.10 direct). [snippet] — [arXiv:2310.10996](https://arxiv.org/abs/2310.10996v1); [arXiv:2610.01769](https://arxiv.org/pdf/2610.01769)
- VeriMed uses solver witnesses from disagreeing encodings to drive the clarification rewrite; it does not report the number of questions asked. — [arXiv:2605.13817](https://arxiv.org/html/2605.13817v1)

**(g) Type and ontology checking against a fixed vocabulary**

- ARc: duplicate or overlapping variables (example `tenureMonths` versus `monthsOfService`) and unused variables are named as causes of `TRANSLATION_AMBIGUOUS`; "Variable descriptions are the single most important factor in translation accuracy." — [AWS docs, concepts](https://docs.aws.amazon.com/bedrock/latest/userguide/automated-reasoning-checks-concepts.html)
- VeriMed formalizes into one model over "a shared typed schema of 85 variables and global domain constraints". — [arXiv:2605.13817](https://arxiv.org/html/2605.13817v1)
- Graus: input/output constraints derived from the decision model gave the largest improvement. [snippet] — [arXiv:2604.17153](https://arxiv.org/html/2604.17153)
- Roundtrip paper: "schema vocabulary gaps" is one of four residual failure patterns even with about 200 predicates. — [arXiv:2604.25031](https://arxiv.org/html/2604.25031)
- CodeLogician: models must be admitted (well-typed, no missing definitions) before any reasoning. — [arXiv:2601.11840](https://arxiv.org/html/2601.11840v2)

**(h) Constrained decoding / schema-constrained output**

- "Let Me Speak Freely?" (Tam et al., 2024): "we observe a significant decline in LLMs' reasoning abilities under format restrictions", with stricter constraints causing larger drops. [snippet] — [arXiv:2408.02442](https://arxiv.org/html/2408.02442v3)
- A 2026 preprint reports the degradation persists across JSON, XML, LaTeX and Markdown requirements and that decoupling reasoning from formatting (reason freely, then reformat) is what helps; another proposes switching to constrained generation only after free reasoning. [snippet] — [arXiv:2604.03616](https://arxiv.org/pdf/2604.03616); [arXiv:2601.07525](https://arxiv.org/html/2601.07525v1)
- Without constraints, syntax validity is already high for large models (>90% for 120B+ in VERGE) and low for small ones (about 30% under 20B). — [arXiv:2601.20055](https://arxiv.org/html/2601.20055v1)

**(i) Confidence, abstention and failing closed**

- "Grammars of Formal Uncertainty" (NeurIPS 2025): standard uncertainty measures such as token-probability entropy failed to identify SMT autoformalization errors; grammar-based (PCFG) signals were task-dependent (AUROC above 0.93 for grammar entropy on logic tasks); a fused score enabled selective verification that cut errors by 14–100% with minimal abstention. [snippet] — [arXiv:2505.20047](https://arxiv.org/abs/2505.20047)
- ARc's threshold shows the price of abstention: 3/3 agreement gives 99.2% soundness at 15.6% recall; 2/3 gives 98.7% at 20.3%. — [arXiv:2511.09008](https://arxiv.org/html/2511.09008v1)
- SARA: treating a failed or timed-out Prolog execution as an abstention gave, for o3, 15 wrong and 10 abstained out of 100, versus 24 wrong and 0 abstained for GPT-5 answering directly. — [arXiv:2508.21051](https://arxiv.org/html/2508.21051v3)
- GuidelineForge: substituting a default of `false` for an undefined predicate wrongly certified 207 of 4,304 rule-record pairs as compliant; its design keeps undefined predicates free and returns three-valued verdicts. — [NeurIPS 2026 poster page](https://neurips.cc/virtual/2026/177622)
- AWS's suggested pre-processing prompt asks the LLM to self-report `confidence: high/medium/low` per rule and to flag ambiguities; no evidence is given that these self-reports are calibrated. — [AWS docs, create policy](https://docs.aws.amazon.com/bedrock/latest/userguide/create-automated-reasoning-policy.html)

### Inferences
- **Ranking by evidence.** Strongest: counterexample-guided repair (55% → 98.5%; 45% → 85%) and solver-checked multi-sample agreement (18.8% of requirements flagged, resolved to zero; soundness gain in ARc). Moderate: fixed typed vocabulary and interface specifications (large gains but measured indirectly). Weak or absent: span grounding (universally adopted, but no study found measures how many semantic errors it catches), constrained decoding (guarantees well-formedness only; evidence suggests it can hurt reasoning if applied during the reasoning step), LLM self-reported confidence (no calibration evidence found; token-level uncertainty measured as ineffective).
- **Verbatim span verification proves provenance, not meaning.** It can show that a rule points at text that exists; it cannot show that the rule says what the text says. Every exception-dropping error in section 2 would pass a verbatim-span check. It should be presented as an anti-hallucination and audit feature, with semantic checks carried by (b), (c) and (e).
- **Common-mode error is the residual risk of (b) and (c).** Three sources independently state it. Mitigations that the evidence supports: use different models rather than resampling one (cross-model diagnosis beat self-diagnosis; nine-model comparison exposed splits that single-model sampling at temperature would likely miss), and grade against outcomes or records not written by the formalizer (LexTemporis). Mutation testing of the formal model (VeriMed 97–98% detection) is a cheap way to measure whether the review process would notice a wrong rule.
- **Design implication for constrained output:** let the model reason in free text, then emit the IR in a second schema-constrained step, and rely on the type checker rather than the decoder for vocabulary discipline.
- **Design implication for unknowns:** the GuidelineForge result is direct evidence for the project's existing three-valued / fail-closed stance: defaulting unknowns to false produced about 4.8% wrong "compliant" verdicts (207/4,304; my arithmetic).
- An equivalence-disagreement witness is the same artifact needed for policy-version diffing: a concrete input on which two formal models give different outcomes. One mechanism can serve ambiguity detection, N-version checking and version comparison.

### Gaps
- No study found isolates the error-catch rate of verbatim span verification.
- "FormalAlign" and "Consistent Autoformalization" were named in the brief; the search did not surface results for them, so no numbers are reported.
- MC/DC-style coverage criteria applied to policy formalizations for SME review: no source found. Region decomposition and prime-implicant enumeration are the nearest documented techniques.
- No measured comparison of grammar-constrained decoding versus unconstrained generation specifically for formal-logic or IR targets was found; the cited evidence is from general reasoning tasks.
- How ARc sorts scenarios "most likely-to-be-wrong first" is not documented.

---

## 4. Ambiguity detection specifically

### Takeaway
Asking an LLM directly whether text is ambiguous gives high recall and roughly coin-flip precision. The approach with usable precision is operational: formalize several times, let a solver find inputs where the formalizations disagree, and show the reviewer that concrete case. No published method cleanly separates genuine textual ambiguity from model error; in practice the separation is done by a human looking at the distinguishing scenario.

### Cited Findings

- Orchid benchmark ("Clarity Is Not Assumed", Yang et al.; arXiv:2604.21505, Apr 2026, rev. Sep 2026): 1,304 function-level tasks across lexical, syntactic, semantic and vagueness ambiguity. Ambiguity degrades all evaluated models, most for the strongest; LLMs "lack the capability to identify or resolve such ambiguity autonomously". [abstract] — [arXiv:2604.21505](https://arxiv.org/abs/2604.21505)
- From a search summary of the same paper: detection precision stayed near 50% across models, and Claude 3.5 had recall above 96% in most categories; models "tend to regard most requirements as ambiguous". [snippet] — [arXiv:2604.21505](https://arxiv.org/pdf/2604.21505)
- Context-aware detection on 246 JWST requirements paired with 246 deliberately ambiguous variants (DESIGN 2026): approaches that judge single requirements without project context have "high false-positive rates on well-written requirements"; adding project context is argued to reduce them. [snippet] — [Cambridge Core / Design Society](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/E3685BED3A8F7EC801E42CA699D392A7)
- Operational definition (VeriMed): "persistent disagreement signals that the natural-language requirement admits more than one plausible reading"; 12 of 64 real medical-device requirements (18.8%) were flagged this way, mean distinct encodings fell from 1.59 to 1.00 after clarification. The paper does not report precision or recall and does not separate ambiguity from model error. — [arXiv:2605.13817](https://arxiv.org/html/2605.13817v1)
- ARc reports ambiguity as translation disagreement with up to two alternative interpretations and difference scenarios; the docs attribute it most often to "overlapping variables, vague descriptions, or ambiguous input text", that is, to vocabulary problems as much as to the text. — [AWS docs, test policy](https://docs.aws.amazon.com/bedrock/latest/userguide/test-automated-reasoning-policy.html)
- Vernie & Grabmair show both kinds in one pipeline. Genuine ambiguity: on AI Act Art. 5 (biometric categorization and the law-enforcement carve-out), eight models split four to four, "an interpretive divide that is also visible in the legal commentary" (European Commission guidelines versus civil-society readings). Model error: on UCTD Art. 3, one model made two conditions jointly necessary where the directive makes the second a procedural burden-of-proof rule. Classifying which was which required legal analysis by the authors. — [arXiv:2605.25186](https://arxiv.org/pdf/2605.25186)
- Open texture as a separate category from structural ambiguity: detecting open-textured terms in the GDPR, gpt-3.5-turbo reached F1 0.84 versus 0.67 for llama-2-70b-chat, with low agreement between human annotators on what counts as open-textured; an earlier study with 26 participants reported inter-rater reliability of 0.7 (Cohen's kappa). [snippet] — [Univ. of Zurich ZORA](https://www.zora.uzh.ch/entities/publication/627a034d-4812-48f3-8fe7-07f3f8f7dc87); [Maastricht Univ.](https://cris.maastrichtuniversity.nl/en/publications/the-challenge-of-open-texture-in-law)
- CLAUSE benchmark (EACL 2026): 7,500+ perturbed real contracts with injected contradictions and ambiguity; the best model (Gemini 2.5) was below 14% at semantically matching legal citations. It measures injected flaws, not naturally occurring ambiguity. [snippet] — [arXiv:2511.00340](https://arxiv.org/html/2511.00340v2)
- nl2spec's approach is to expose the sub-translation for each fragment (for example, operator precedence made explicit with parentheses) so a human resolves it. — [arXiv:2303.04864](https://arxiv.org/abs/2303.04864)

### Inferences
- A practical triage that the evidence supports, though no paper validates it end to end:
  1. Disagreement that disappears when the schema or variable descriptions are tightened is a vocabulary problem (ARc's most common cause).
  2. Disagreement that persists within one model across samples but that a second model or a domain expert resolves decisively by pointing at the text is model error.
  3. Disagreement that persists across models and that experts themselves split on is textual ambiguity needing a policy owner's decision, which should be recorded as an explicit interpretation choice attached to the rule.
- Roughly one in five real requirements triggering a disagreement flag (18.8%) is a plausible planning number for reviewer workload on well-written engineering requirements; legal provisions with nested exceptions will be higher (about half of cross-model pairs disagreed).
- A direct "is this ambiguous?" LLM classifier should not gate anything by itself: at about 50% precision it will flood reviewers. It may be useful as a cheap recall-oriented pre-filter in front of the solver-based check.
- Open-textured terms ("reasonable", "justified substantial doubts") are a different thing from ambiguity: the text is clear that judgment is required. They should be routed to an explicit input predicate supplied by a human or upstream process, not resolved by the formalizer.

### Gaps
- AmbiK, AmbigNQ-style and AmbiFC benchmarks were named in the brief but not retrieved; no numbers are reported for them.
- No benchmark of naturally occurring ambiguity in regulatory or policy text with gold labels and LLM precision/recall was found. Existing sets use injected ambiguity.
- No published precision/recall for solver-disagreement-based ambiguity detection against human ambiguity labels was found.
- The Orchid precision/recall figures need verification in the paper's full text.

---

## 5. Human-in-the-loop design

### Takeaway
What is documented to work is showing reviewers concrete cases and source-aligned views, not logic: generated scenarios with accept/reject, statements-to-rules grounding tables, structured-English renderings, and law-beside-code layouts. Measured reviewer performance is sparse and sobering: in one Catala study 2 of 7 confident participants spotted a planted error, and a 2026 controlled experiment found LLM assistance made human requirement inspection worse.

### Cited Findings

- ARc's review loop for non-technical experts: source-document tab with atomic statements and the rules/variables each grounds; scenarios with thumbs up/down and free-text annotation; proposed rule changes shown for acceptance; rules rendered in "mechanically generated structured English". — [AWS docs, create policy](https://docs.aws.amazon.com/bedrock/latest/userguide/create-automated-reasoning-policy.html); [arXiv:2511.09008](https://arxiv.org/html/2511.09008v1)
- Measured effect of expert vetting in ARc's airline case study: soundness 96.8 → 100.0, FPR 8.7 → 0.0, recall 25.0 → 45.5. The paper lists "the upfront cost of human vetting" as a limitation without quantifying it. — [arXiv:2511.09008](https://arxiv.org/html/2511.09008v1)
- Catala's method is pair programming between a lawyer and a programmer with the code written directly beneath the legal text it implements; a Catala user study reported "2 out of 7 confident participants successfully spotting an error in the formalization". The family-benefits formalization exposed a discrepancy in an existing official/open implementation. [snippet] — [Catala (arXiv:2103.03198)](https://arxiv.org/abs/2103.03198v2); [interview with Merigoux and Huttner](https://observatoire-ia.pantheonsorbonne.fr/en/node/33980)
- Rules-as-code coding experiment (Witt, Huggins, Governatori, Buckley; ICAIL 2021 and Artificial Intelligence and Law 2023): legally trained participants encoding provisions of the Australian Copyright Act 1968 "made a range of divergent interpretive choices that necessitated legal evaluation, as distinct from and in addition to coding validation"; the authors conclude such projects need legal subject-matter, statutory-interpretation and programming expertise together. [snippet] — [AI and Law 2023](https://link.springer.com/10.1007/s10506-023-09350-1)
- LLM assistance can degrade review: a controlled crossover experiment with 34 participants inspecting requirements for smells found "LLM support negatively affects smell detection accuracy", with no significant effect on classification or task time, and a weaker learning effect when participants started with LLM support (Broccia, Frattini, Arora, ter Beek, Fantechi, Vogelsang, Ferrari; arXiv:2608.21298, Aug 2026). [abstract] — [arXiv:2608.21298](https://arxiv.org/abs/2608.21298)
- Scenario verbalization has its own fidelity risk: Vernie & Grabmair note the scenario text is LLM-generated and "may not faithfully encode the underlying prime implicant", and that "a reviewer's agreement with the outcome on a single scenario therefore is only weak evidence about the formalization as a whole". — [arXiv:2605.25186](https://arxiv.org/pdf/2605.25186)
- nl2spec: editing sub-translations is presented as easier than redrafting the whole formula; alternatives are offered in a drop-down. [snippet] — [nl2spec CAV 2023](https://arxiv.org/pdf/2303.04864)
- AutoCedar front-loads review onto small "intent atoms" (reviewable claims about vocabulary and behaviour) that pass mechanical validation and human intent review before any policy is synthesized. [abstract] — [arXiv:2607.03656](https://arxiv.org/abs/2607.03656)
- Graus recommends a human-assisted workflow in which experts define interface specifications and verify output, not autonomous generation. [snippet] — [arXiv:2604.17153](https://arxiv.org/html/2604.17153)
- ISDA's first DRR AI agent targets review traceability: explaining "when and why coding choices were made" from working-group minutes. [snippet] — [ISDA](https://www.isda.org/?p=1281736)

### Inferences
- The review unit that scales is the **decision on a concrete case** (accept/reject a scenario; pick between two readings given a distinguishing input), plus a **statement-to-rule table** for completeness. Asking domain experts to read the IR, even as controlled English, has no evidence of catching subtle errors and one small study suggesting it does not (2 of 7).
- Scenario text shown to reviewers should be rendered deterministically from the solver model (variable assignments in a fixed template), with any LLM-written narrative marked as secondary, to avoid a second untrusted translation inside the review step.
- Because LLM assistance measurably reduced inspection accuracy for novices, the review UI should not pre-fill the reviewer's judgment (for example, with an LLM's "looks correct" verdict). Present the evidence and require an independent decision.
- Reviewer attention should be spent where machine signals say risk is highest: rules where independent formalizations disagreed, rules with exceptions or thresholds (the residual-failure classes), ungrounded or inferred rules, and rules whose mutation would not be caught by any existing test.
- Interpretation choices made during review are an asset to keep (as ISDA is now doing retroactively): store who decided, on which distinguishing scenario, and why, attached to the IR node.
- Version diffs for reviewers can reuse the same mechanism: the solver enumerates inputs where old and new IR differ, grouped by root cause, capped to a reviewable number (Vernie & Grabmair explicitly suggest comparing "one statute before and after a legislative amendment").

### Gaps
- No study was found that measures domain-expert error-catch rates for decision-table views, controlled-natural-language paraphrase, or generated Q&A against each other.
- No published figure for review effort per rule or per page (hours, cost) in ARc, Catala or DRR was retrieved.
- The Catala "2 of 7" result is from a search snippet; the study design and source paper need to be confirmed.
- No evidence found on reviewer fatigue or on how many scenarios a reviewer can reliably judge.

---

## 6. Document ingestion for long regulatory documents

### Takeaway
Long documents are handled today by splitting into small units and unifying vocabulary afterwards, and every source that does this names cross-references, tables, definitions and temporal layering as the places it breaks. The largest measured effect is temporal: applying the wrong version or missing a transitional provision changes real outcomes by several points even when the main text is encoded correctly.

### Cited Findings

- ARc splits the document into spans, formalizes each as a policy unit, then unifies variables by embedding clustering. The product caps input at 5 MB / 50,000 characters and tells users to split larger documents, remove headers, tables of contents and appendices, and turn complex tables into plain statements. The paper lists "numerical tables, cross-references, implicit assumptions" as difficult. — [arXiv:2511.09008](https://arxiv.org/html/2511.09008v1); [AWS docs, create policy](https://docs.aws.amazon.com/bedrock/latest/userguide/create-automated-reasoning-policy.html)
- A 274-page document yielded 1,968 variables and 1,467 rules in ARc, and the docs warn that variable count "directly contributes to increases in validation latency" and that large policies may return `TOO_COMPLEX`. — [arXiv:2511.09008](https://arxiv.org/html/2511.09008v1); [AWS docs, overview](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-automated-reasoning-checks.html)
- Isolated-provision formalization is a stated limitation in two studies. The roundtrip paper formalizes each rule alone although statutes are heavily cross-referenced (paraphrase of its limitations section). Vernie & Grabmair write: "definitions in early articles (e.g. Art. 4 GDPR) propagate throughout, exceptions in one article modify another… Each article is treated as if it were self-contained". — [arXiv:2604.25031](https://arxiv.org/html/2604.25031); [arXiv:2605.25186](https://arxiv.org/pdf/2605.25186)
- Ahmad et al. build a hierarchy-preserving graph of 6,867 German statutes with change detection and run a dedicated multi-agent step to detect and resolve internal and external references **before** generating paragraph-scoped Catala. [abstract] — [PMLR v356](https://proceedings.mlr.press/v356/ahmad26a.html)
- LexTemporis: Korean SME status requires at least five provisions in four layers (statute, enforcement decree, annexes, addenda). Modelling one transitional addendum raised agreement with real disclosures from 83–86% to 89–90% (about 5.1 points in FY2015–2017). In the US comparison case, using the previous year's delegated amounts changes tax by 1% or more on 50% of returns. The consolidated text keeps expired addenda at its foot, so "whether a reader, or a retriever, treats an addendum as live on a given date is a question of reading its temporal scope, not of finding it". — [arXiv:2611.24055](https://arxiv.org/pdf/2611.24055)
- Same paper, citing others: static retrieval-augmented generation retrieved the correct version of French tax provisions 0% of the time in one benchmark (FiscalQA Pro), and LLMs "consolidate German statutes exactly in only half of single steps" (Prior et al. 2025). [reported second-hand] — [arXiv:2611.24055](https://arxiv.org/pdf/2611.24055)
- Prior et al. (NLLP 2025) evaluate LLM-based consolidation on 908 amendment-law pairs from 140 Federal Law Gazette documents across four major German codes. [snippet] — [NLLP 2025](https://aclanthology.org/2025.nllp-1.29)
- A Swiss pipeline combines deterministic preprocessing of Fedlex XML with LLM-based article assignment over 2,103 documents and 63,000+ citation items. [snippet] — [SwissText 2026](https://preview.aclanthology.org/ingest-swisstext/2026.swisstext-1.13.pdf)
- PrivacyLFP needed fixed-point operators because HIPAA/GLBA clauses are self-referential (for example GLBA §6802(c)). [snippet] — [arXiv:1102.2521](https://arxiv.org/pdf/1102.2521)
- Vocabulary drift across chunks shows up as duplicate variables that later cause ambiguous translations (ARc docs). — [AWS docs, create policy](https://docs.aws.amazon.com/bedrock/latest/userguide/create-automated-reasoning-policy.html)

### Inferences
- The evidence favours a **structure-first ingestion**: parse the document into its native hierarchy with stable identifiers, build an explicit reference graph (definitions, "subject to", "notwithstanding", external citations, effective dates) with deterministic parsing where a structured source exists and LLMs only for the semantically hard references, and only then formalize unit by unit with the referenced definitions and exceptions injected into context. Chunking by token count with post-hoc vocabulary clustering is the documented source of duplicate variables.
- A missed cross-reference typically produces a rule that is internally well-formed and passes round-trip and self-consistency checks, because every sample is missing the same context. This is a common-mode failure that the section 3 checks will not catch; it needs a structural completeness check (every reference in the source resolved to a node; every definition used by a rule linked to its defining span).
- Tables should be ingested as data (decision tables / parameter tables keyed by effective date), not as prose for an LLM to paraphrase; the dated-parameter result in LexTemporis shows why parameters need version keys.
- Each IR rule needs validity metadata (in-force interval, applicability interval, superseding instrument). Version-equivalence claims must be stated per evaluation date.
- A fixed domain ontology supplied up front removes the post-hoc unification step that ARc performs with embedding clustering.

### Gaps
- No study found measures formalization accuracy with versus without resolved cross-references on the same provisions.
- No quantitative comparison of chunking strategies for regulatory formalization was found.
- No evidence was retrieved on Akoma Ntoso or USLM being used as the ingestion format in an LLM formalization pipeline (the German and Swiss pipelines use national XML sources); this is plausible but unsourced.
- Accuracy of LLM cross-reference resolution itself (precision/recall) was not retrieved.

---

## 7. Honest ceiling: how much can be formalized automatically

### Takeaway
No source gives a general percentage of real policy text that can be faithfully formalized without human interpretation, and several explain why such a number is not well defined. The data points that exist cluster as follows: hand formalization of privacy law covered about 56–80% of clauses; unreviewed LLM formalization of real provisions is right about half the time by outcome; and systems that fail closed decline or leave unconfirmed a large share of inputs.

### Cited Findings

- Hand-built ceiling for operational enforcement: 47 of 84 HIPAA clauses (56%) and 12 of 15 GLBA clauses (80%) in PrivacyLFP; the rest "are not stated in terms of operational requirements, and therefore cannot be formalized in our model". [snippet] — [WPES 2010](https://www.mpi-sws.org/~dg/papers/wpes10-hipaa-glba.pdf)
- Even a correct hand-written rule explains 83–90% of real recorded decisions in the Korean SME case; where two readings of a contested addendum diverge, records favoured the author's reading in 130 of 189 firm-years "without settling the question". An evaluative standard ("justified substantial doubts") is listed as something where "the judgement cannot be encoded". — [arXiv:2611.24055](https://arxiv.org/pdf/2611.24055)
- Unreviewed LLM formalization: about 51–53% scenario agreement with production decision models (Graus); about 50% pairwise equivalence across frontier models on EU provisions (Vernie & Grabmair); 45–67% pass an equivalence self-check before repair on single state-code rules (roundtrip paper). — [arXiv:2604.17153](https://arxiv.org/html/2604.17153); [arXiv:2605.25186](https://arxiv.org/pdf/2605.25186); [arXiv:2604.25031](https://arxiv.org/html/2604.25031)
- Which norms automate well: those "with explicit trigger conditions"; which do not: "absolute rights, narrowly scoped exceptions, omission-based duties, and role-dependent constraints". [snippet] — [arXiv:2604.14607](https://arxiv.org/abs/2604.14607)
- Fail-closed coverage in practice: ARc confirms 15.6% of truly valid answers at its default threshold, 45.5% on a human-vetted airline policy; SARA parsing abstains on 10–52% of cases depending on model. — [arXiv:2511.09008](https://arxiv.org/html/2511.09008v1); [arXiv:2508.21051](https://arxiv.org/html/2508.21051v3)
- AWS's own guidance marks text such as "Eligible employees may apply for parental leave subject to manager approval" and "Refunds are handled on a case-by-case basis" as poor for extraction, and tells users to avoid "vague language, subjective criteria, or rules that depend on external context not present in the document". — [AWS docs, create policy](https://docs.aws.amazon.com/bedrock/latest/userguide/create-automated-reasoning-policy.html)
- Interpretation is unavoidable even for people: legally trained coders diverged on the same provisions (Witt et al.); "any formalization makes implicit interpretive choices whose consequences are hard to anticipate" (Vernie & Grabmair); Catala work surfaced interpretive "micro-choices" through legal analysis and interviews (as cited in LexTemporis). — [AI and Law 2023](https://link.springer.com/10.1007/s10506-023-09350-1); [arXiv:2605.25186](https://arxiv.org/pdf/2605.25186); [arXiv:2611.24055](https://arxiv.org/pdf/2611.24055)
- Policy direction: the OECD's 2026 law-as-code consultation proposes that "interpretive, discretionary, and evaluative elements remain visible as such, rather than being silently converted into deterministic rules". [snippet] — [OECD consultation, Jul 2026](https://www.oecd.org/en/events/public-consultations/2026/07/consultation-on-the-digital-provision-of-law-towards-a-shared-reference-framework-for-law-as-code.html)
- GuidelineForge argues coverage is the wrong headline metric because it "rises when a system fills gaps with defaults", and reports refusals as measured outputs. [abstract] — [NeurIPS 2026 poster page](https://neurips.cc/virtual/2026/177622)
- The project's own artifacts (from the supplied context, not independently verified): a mobile-privacy artifact with 2 compiled and 1,637 refused rules; a mortgage artifact with 1,532 compiled and 783 refused (about 66% compiled).

### Inferences
- A defensible planning statement: for operational, condition-outcome policy text with a supplied vocabulary, expect a first-pass draft that is correct for a majority of rules and reaches roughly 80–95% machine-checkable agreement after solver-guided repair, with the remainder needing a human; for text heavy in exceptions, cross-references, temporal transitions and evaluative standards, expect unreviewed output to be wrong about as often as right. These are syntheses of the studies above, not a figure any single source states.
- The share that can be compiled depends far more on document genre than on model quality. The project's two artifacts (about 0.1% versus about 66% compiled) bracket the range that the literature would predict for a privacy notice versus an eligibility-rules document.
- Refusal and "needs human input" rates should be first-class reported metrics alongside accuracy on accepted rules. Systems that report only accuracy on what they accepted (ARc's 99%) or only coverage are each telling half the story.
- Discretionary and open-textured elements should stay in the IR as explicit, named, human-supplied inputs. That keeps the compiled logic total and honest without pretending the judgment was automated.
- Model progress is real but uneven: reasoning-model generations moved access-control equivalence from about 15–46% to 86–94% and simple-contract encoding from 0.60 to 0.89 unguided. The roughly 50% cross-model agreement on EU provisions was measured on 2026 frontier models, so interpretive divergence is not disappearing with capability.

### Gaps
- No source gives a measured proportion of a general regulatory corpus that is formalizable without human interpretation; the search specifically looked for one.
- No published refusal-rate statistics from ARc, Norm AI, DRR or Catala deployments were found.
- GuidelineForge's actual refusal rate was not on the abstract page.
- The Catala "micro-choices" and Yermukhametova et al. (2026) open-texture arguments are reported second-hand via LexTemporis.

---

## 8. Wording the system's assurance claim

### Takeaway
Every credible system states its guarantee relative to a reviewed formal artifact and says plainly that the natural-language step is fallible. The wording that survives scrutiny has three parts: what is proved (properties of the IR and of the IR-to-code translation), what is evidence but not proof (faithfulness of the IR to the text, supported by named checks and human review), and what is out of scope (anything the vocabulary does not capture).

### Cited Findings

- AWS separates the two steps explicitly: translation "uses LLMs, it may *contain errors*", whereas validation "*is mathematically sound* — if the translation is correct, the validation result will be consistent". — [AWS docs, concepts](https://docs.aws.amazon.com/bedrock/latest/userguide/automated-reasoning-checks-concepts.html)
- AWS scopes the guarantee: "A `VALID` result guarantees validity only for the parts of the input captured through policy variables. Statements that fall outside the scope of your policy's variables are not validated", with the example that "I can submit my homework late because I have a fake doctor's note" might be deemed valid if no variable captures the note being fake. — [AWS docs, overview](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-automated-reasoning-checks.html)
- AWS marketing wording, for contrast: "up to 99% accuracy at detecting correct responses from LLMs" and "mathematically rigorous guarantees" (vendor claim). The paper's own framing is narrower: soundness is the "probability that content classified as valid is actually valid", and "Soundness of ARc heavily depends on the quality of the policy model that it uses for validation." — [AWS What's New, 6 Aug 2025](https://aws.amazon.com/about-aws/whats-new/2025/08/automated-reasoning-checks-amazon-bedrock-guardrails); [arXiv:2511.09008](https://arxiv.org/html/2511.09008v1)
- AWS on the fidelity report: it "measures how accurately the policy represents your source content", and users are told to "Review the extracted policy and fidelity report to ensure the policy captures your rules correctly", placing responsibility for the model on the customer. — [AWS docs, overview](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-automated-reasoning-checks.html)
- Cedar ("How We Built Cedar: A Verification-Guided Approach", Disselkoen et al., FSE Companion 2024, arXiv:2407.01688): mechanized proofs are about readable Lean models of Cedar's components; differential random testing is used "to show that the models match the production code, which is written in Rust". The abstract's claim is to "prove our model correct, and find and fix subtle implementation bugs". The proved object is the model; the link to production code is tested, not proved. [snippet] — [arXiv:2407.01688](https://arxiv.org/html/2407.01688v1)
- Catala-generation researchers: "We do not claim that code generated by LLMs can be used as-is." — [NLLP 2025](https://aclanthology.org/2025.nllp-1.4.pdf)
- Roundtrip paper: agreement "provides evidence of a faithful formalization"; "Formal equivalence does not guarantee semantic fidelity, but it predicts it." — [arXiv:2604.25031](https://arxiv.org/html/2604.25031)
- Vernie & Grabmair: the pipeline "is an audit aid for expert review, not a component of an automated legal system; a mis-formalization deployed without expert review could misassign rights or liability"; it "identifies where formalizations diverge, not which one is correct". — [arXiv:2605.25186](https://arxiv.org/pdf/2605.25186)
- VeriMed authors say results should not be used in safety-critical applications without independent expert review, and that the method "does not directly measure whether a formalization matches the intent of the requirement". — [arXiv:2605.13817](https://arxiv.org/html/2605.13817v1)
- ISDA DRR: adoption does not relieve firms of their own duty to understand the regulation. [snippet] — [ISDA DRR FAQ](https://drr-docs.isda.org/docs/resources/faqs/)
- The SARA authors prefer the symbolic path because auditors can check program execution, contrasting it with chain-of-thought explanations that "can be deeply misleading to human readers". — [arXiv:2508.21051](https://arxiv.org/html/2508.21051v3)
- One 2026 paper describes LLM-generated Cedar as "formally verified policies" where the generation uses a generator-critic loop; the abstract does not say what property is verified against what. [abstract] — [arXiv:2606.26649](https://arxiv.org/abs/2606.26649)

### Inferences
- Suggested claim structure, assembled from the patterns above (my wording, not a quotation):
  - **Proved:** "For every policy version, the generated code computes exactly the decisions defined by the reviewed IR, for all inputs in the supported fragment" (compiler correctness), and "the IR has been checked to be free of contradictions, unreachable rules and gaps over the declared input space" (IR properties), and "versions A and B of the IR are equivalent, or differ exactly on these input classes" (version comparison).
  - **Evidenced, not proved:** "The IR's faithfulness to the source document is supported by: source-span grounding for every rule; agreement of N independent formalizations checked by a solver; scenario review and sign-off by a named policy owner on date D; mutation score M of the scenario suite." State the measured residual-error estimate if one exists.
  - **Out of scope:** "Text that could not be expressed in the IR is listed as refused, with reasons. Terms requiring judgment are explicit inputs. No claim is made about content outside the declared vocabulary."
- Short forms that are consistent with how AWS and Cedar speak: "verified relative to the reviewed IR"; "the IR is the contract: the policy owner signs the IR, the compiler is proved against the IR". Forms to avoid: "formally verified policy", "provably compliant with the regulation", any single accuracy percentage without its recall or refusal rate.
- The AWS marketing-versus-paper gap is a useful cautionary example: "up to 99% accuracy" compresses a soundness metric at 15.6% recall on a self-built benchmark. A claim that states both numbers is more defensible and differentiating.
- Tie every certificate to the hash of the IR and to the identity and date of the human sign-off, so that "reviewed" is a checkable fact and not an adjective. (The supplied project context already proposes hash-bound certificates.)
- Where a link is tested and not proved (as Cedar's model-to-Rust link is), say "tested by differential testing on N inputs" in those words.

### Gaps
- Catala's own published wording about what its compiler guarantees was not retrieved here (another researcher covers Catala).
- AWS service terms or legal disclaimers for Automated Reasoning checks were not retrieved; only the user guide and announcement were read.
- No source was found that discusses regulatory or legal acceptance of "verified relative to a reviewed model" claims (for example, by auditors or supervisors).
