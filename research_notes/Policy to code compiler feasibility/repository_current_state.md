# Repository current state vs. the policy-to-code compiler vision (policy-logic-forge)

Scope: repository-grounded gap analysis only (no web research). Repo root: the root of this repository, branch `main` at `c22dc45`. All sources below are repo-relative paths with line numbers.

Evidence labels used on every finding:

- **[read]** — I read the cited code/doc lines directly.
- **[run]** — I executed it (existing test/proof scripts, or a throwaway probe script kept outside the repo that only imports repo modules; nothing in the repo was modified).
- **[delegated]** — read by a read-only sub-investigator and reported with line numbers; items I re-read myself are marked **[delegated, spot-checked]**. Treat un-spot-checked delegated items as slightly lower confidence.

Not done: the LLM pipeline was not run, no LLM API was called, `config.json` and `.env` were not read.

---

## 1. Pipeline: what the 13 agents do, where ontology and data model enter, and how domain-specific it is

### Takeaway
The pipeline is an LLM extraction pipeline whose only input is policy text plus a `--domain` prompt-pack name; an ontology and a data model are **outputs** it derives (a ≤10-entity LLM catalog at stage 02, a LinkML model built bottom-up from rule variables at stage 12), never inputs, and nothing type-checks rule variables against either. Domain knowledge is hard-wired in code in several places, most importantly a five-name scope allowlist inside the IR lowering.

### Cited Findings

**Stage order and control**
- Stage order is 01→02→03→04→05→06→07→(08→07 recheck)→09→10→11→12→13, each stage a subprocess with `KG_DOMAIN`, `KG_BATCH_NAME`, `KG_SOURCE_DIR` set — `cli/extract.py:549-614`, `cli/extract.py:251-269` [delegated].
- `--domain` is required and restricted to a hard-coded list: `DOMAINS = ["nda_confidentiality", "privacy_policy", "mobile_app_privacy", "commercial_contracts", "deonticbench", "mortgage"]` — `cli/extract.py:69-72` [read].
- agent_04 is advisory and never blocks (`self.run_agent_04()  # advisory; never blocks`) — `cli/extract.py:557` [delegated]. Exit code 3 ("review") from 07/08/09/12 is tolerated; failures in 01, 02, 03, 05, 10, 11, 13 stop the run — `cli/extract.py:586-605` [delegated].
- Prompt lookup is `domain-prompts/{domain}/{name}.txt` then fallback `prompts/{name}.txt`; the rule contract prompt `prompts/rule_contract_v2.txt` cannot be overridden per domain — `utils/prompt_manager.py:77-81`, `utils/prompt_manager.py:108-123` [delegated].

**Per-stage summary** (all [delegated] unless marked)

| Stage | Function | Input → output | LLM vs deterministic |
|---|---|---|---|
| 01 Document Organizer | Chunk source documents | source dir → `agent_01-organized-documents/<doc>/<chunk>.txt`, `_metadata.json` | Mixed: deterministic chunkers for MD/CSV/Excel/DOCX; LLM TOC/structure pass for PDFs and TXT (`agents/agent_01_document_organizer.py:1097-1130`, `:1421`, `:2055-2059`) |
| 02 Entity Extractor | Small entity/relationship catalog | chunks → `agent_02-entities/entity_types_and_relationships.json` | LLM (`entity_extraction_compact`); samples 8 docs × 1200 chars, capped at 10 entities / 10 relationships (`agents/agent_02_entity_extractor.py:85-101`); then deterministic evidence validation (`:541-563`) |
| 03 Rules Extractor | Extract "v2" structured rules | entity catalog + chunks → `agent_03-rules/compliance_rules_with_entities.json` | LLM (`business_rules_extraction_compact` + appended `rule_contract_v2`, `agents/agent_03_rules_extractor.py:499-506`); then deterministic span verification, confidence scoring, `annotate_rule_contract`/`annotate_rule_readiness` (`:512-517`, `:891-921`, `:1463`) |
| 04 Rule Validator | Advisory checks | rules → `agent_04-validation/validation_report.json` | Deterministic only; nothing downstream reads the report |
| 05 Merger | Flatten rules + attach entity info | 02 + 03 outputs → `compliance_knowledge_graph.json` | Deterministic |
| 06 KG Optimizer | Dedup + derive relations | → `optimized_compliance_knowledge_graph.json` (`business_rules`, `fact_registry`, `dependency_details{dependencies, conflicts, associations, ...}`) | Mixed: within-batch dedup is LLM (`rule_deduplication`, `agents/agent_06_knowledge_graph_optimizer.py:453`); relations are deterministic + bounded-solver gating oracle (`:626-638` [read]) |
| 07 Executable Readiness | Evidence completion, conflict analysis, 4 invariants | graph updated in place; `kg_readiness_report.json/.md` | Mixed: LLM may overwrite `exceptions`, `exception_basis`, `applicability_scope`, `scope_basis`, etc. (`agents/agent_07_executable_readiness.py:2546`, `:2648`); LLM `entity_conflict_analysis` judges conflicts (`:334`); invariants deterministic (`:3054-3080` [read]) |
| 08 Readiness Remediator | LLM patches for review-required rules and conflict pairs | graph in place + `agent_08_remediation_report.json` | LLM (`readiness_rule_remediation`, `readiness_conflict_remediation`), then deterministic re-gating via agent_07 |
| 09 Grounding Verifier | Claim-level source check | graph + per-rule `grounding{status,...}`; `kg_grounding_report.json/.md` | Mixed: LLM `grounding_verification_batch` + deterministic quote/evidence checks |
| 10 DAG Generator | Partition dependency graph into DAGs | → `dependency_dags.json` | Deterministic (`utils/dag_builder.py`) |
| 11 Executable Model Generator | Emit DMN, BPMN, CMMN, SBVR profile, LExec IR | → `compliance_decisions.dmn`, `compliance_workflows.bpmn`, `compliance_reviews.cmmn`, `semantic_vocabulary_profile.json`, `lexec_ir.json`, `compilation_report.json`, `proof_records.json`, `executable_model_report.json` | Deterministic (`agents/agent_11_executable_model_generator.py:54-140` [read]) |
| 12 Business Information Model | Data model from rules | → `business_information_model.yaml` (LinkML), `.schema.json`, `.mmd`, `.puml`, catalog, validation | Mixed: deterministic skeleton; LLM only places otherwise-unplaceable attributes |
| 13 Business Knowledge Report | Static HTML report | → `business_knowledge_report.html` | Deterministic; does not read `lexec_ir.json`, `proof_records.json` or `compilation_report.json` |

**Ontology and data model are outputs, not inputs**
- No CLI flag, config key, or file read supplies an ontology, schema, glossary or data model; agent_02 reads only the organized chunks — `agents/agent_02_entity_extractor.py:734-741`; grep of `agents/ utils/ cli/ scripts/ config.example.json` for ontology/data_model/`--schema`/glossary found only a docstring word at `utils/rule_contract.py:130` [delegated].
- The closest thing to a supplied ontology is a per-domain "canonical entity types" list rendered into the prompt as a soft preference ("prefer these names when supported"), defined in `scripts/generate_benchmark_domain_prompts.py:60-80` and template `:820-830`; nothing enforces it [delegated].
- The stage-02 entity model is small and untyped: at most 10 entities, each with "exactly five short attribute names" that are plain strings — `prompts/entity_extraction_compact.txt:7-9,22` [delegated].
- The entity catalog constrains only **parties**: `responsible_party`/`counterparties` must be catalog entities with `concept_kind == "actor_role"` — `utils/rule_contract.py:590-619` [read].
- Rule variables are never checked against entity attributes or types. Each rule declares its own `variables` list; cross-rule identity relies on LLM naming discipline via an optional `fact_id` — `utils/rule_contract.py:349-369` [read]; `prompts/rule_contract_v2.txt:178-182` [delegated].
- Stage 12 builds the data model **from** the rule variables (types from variable `type`/`unit`/`allowed_values`; classes from `entity_types` + SBVR concepts) — `utils/information_model.py:833-895` [delegated]. It emits LinkML YAML, JSON Schema, Mermaid, PlantUML; SHACL/OWL are not emitted (only noted as available through LinkML generators, `utils/linkml_schema.py:14-17`) [delegated].
- Stage 12 runs **after** stage 11, so the IR compiler cannot use the data model; only agent_13 consumes stage-12 files — `cli/extract.py:595-597`, `agents/agent_13_business_knowledge_report.py:1147-1156` [delegated].
- Likely field-name mismatch: agent_02 emits `definition`/`attributes`, agent_05 reads `description`/`key_attributes` — `agents/agent_05_rules_with_entities_merger.py:200-203` [delegated; flagged by the sub-investigator as an inference, not executed].

**Domain hard-wiring in code** (as opposed to prompt folders)
- IR scope allowlist: `_SCOPE_DIMENSION_SYMBOLS = {"loan_types", "transaction_types", "occupancy_types", "user_categories", "information_types"}`; any other populated scope key raises `UNREPRESENTABLE_SCOPE` — `utils/lexec_ir.py:393-403`, `:435-441` [read]. Probe: `{"contract_types": ["NDA"]}` and `{"party_roles": ["Recipient"]}` → `REFUSED UNREPRESENTABLE_SCOPE`; `{"loan_types": ["FHA"]}` → lowered [run].
- On the committed mobile-app-privacy fixture this allowlist alone refuses 49 of 88 rules (see §2) [run].
- `DOMAINS` choices list — `cli/extract.py:69-72` [read]; `"mortgage"` fallback domain — `utils/prompt_manager.py:42,176` [delegated].
- Citation alignment regex `r"\b([A-Z][0-9]+(?:-[0-9]+)+(?:\.[0-9]+)*)\b"` — `utils/rule_alignment.py:20` [read].
- Type-inference name patterns include `_ltv|_cltv|_hcltv|_dti`; unit table includes `"loans": "Integer"` — `utils/information_model.py:79-100` [read].
- `LEGACY_ENTITY_NAMES` maps `MortgageBackedSecurity`, `MortgagePool`, etc. — `agents/agent_07_executable_readiness.py:403-410`; legacy `risk_level`/`audit_frequency` enums incl. `at_origination` — `agents/agent_04_rule_validator.py:346-352,426`; output filenames `mortgage_compliance.dmn`/`mortgage_workflow.bpmn` — `cli/generate_executable_models.py:21-23` [read for the last; others delegated].
- Modality inference keys on English substrings of `rule_type` (`"prohibit"`, `"restriction"`, `"forbidden"`) — `utils/lexec_ir.py:372-382` [read].

**Domain hard-wiring in shared prompts loaded for every domain** [delegated]
- `prompts/rule_contract_v2.txt:20-47,165-176,184` uses mortgage examples (`occupancy_type`, `ltv_ratio`, "A loan, property…").
- `prompts/grounding_verification_batch.txt:33` ("`FANNIE_MAE` for 'Fannie Mae'"); `prompts/information_model_synthesis.txt:21-22` ("A lender does not own a loan's ratio").
- There is no `domain-prompts/mortgage/`; `--domain mortgage` uses the generic prompts, several of which are mortgage-flavoured (`prompts/rule_deduplication.txt:1`).
- Five domain folders exist (`commercial_contracts`, `deonticbench`, `mobile_app_privacy`, `nda_confidentiality`, `privacy_policy`), 12 generated files each, produced by `scripts/generate_benchmark_domain_prompts.py`.

### Inferences
- Adding a new domain today needs code changes (the `DOMAINS` list and, to get any scoped rule into the IR, the scope allowlist), not just a prompt folder.
- The vision's "ontology + data model as inputs" inverts the current data flow: today symbols, types and domains are invented per rule by the LLM, then reconciled after the fact. The observed `SYMBOL_CONFLICT` refusals (§2) are the direct cost of having no shared symbol table up front.
- The citation regex shape looks like Fannie Mae Selling Guide section codes; I did not confirm that against a source document.

### Gaps
- I did not read all ~15k lines of agent code myself; the per-stage table rests mainly on the delegated read.
- Whether the agent_02→agent_05 field mismatch actually empties entity definitions in real runs was not executed.

---

## 2. The LExec IR: types, expressions, rules, scope, exceptions, effects, hit policies, unknowns, provenance, refusals, proof status

### Takeaway
LExec IR v1 is a small, fail-closed JSON IR for single-condition assignment rules: four reachable theories (bool, real, enum, string), comparison/boolean formulas with Kleene three-valued evaluation, exceptions as defeaters, assignment-only effects, and decision tables grouped by output signature. Its semantics exist only as an English document plus two Python evaluators; there is no mechanized semantics, no arithmetic, no dates, no rule precedence, and deontic modality is a label nothing evaluates.

### Cited Findings

**Shape and envelope**
- Version `lexec-ir/1.0`; envelope = `schema_version, document_unit, semantics, symbols, rules, tables, refusals, ignored_fields` — `utils/lexec_ir.py:25`, `:607-626` [read]; JSON Schema 2020-12 with `additionalProperties:false` throughout — `plan/lexec-ir-v1.schema.json` [read].
- `semantics` block is fixed at lowering: `null_model: kleene_three_valued`, `unknown_at_table_boundary: refuse`, `exception_reading: defeater_or` — `utils/lexec_ir.py:616-620` [read]. The schema allows alternatives (`no_match`, `explicit_unknown`; `unset`, `conjunctive`, `ignored`) that no evaluator implements.

**Type system**
- Declared theories: `{"bool","int","real","enum","string"}` — `utils/lexec_ir.py:27` [read].
- v2 `number` always lowers to `real`; both branches of `_theory` return `"real"`, so `int` is never produced by the compiler — `utils/lexec_ir.py:254-265` [read]; probe shows `('x', 'real', {'kind': 'interval', 'minimum': 0, 'maximum': 100, ...})` [run].
- Enums need non-empty `allowed_values`; strings need `free_text: true`; numeric domains are closed intervals from `allowed_range` or unbounded — `utils/lexec_ir.py:339-369` [read].
- `derived_expression` is always `None` — `utils/lexec_ir.py:413,521` [read].
- Cross-rule symbol merging is by identical `theory`/`domain`/`unit`; a mismatch refuses the later rule with `SYMBOL_CONFLICT`; differing `role` is merged to the strongest — `utils/lexec_ir.py:641-668` [read].

**Expression language**
- Formula ops: `and`, `or`, `not`, `eq`, `ne`, `lt`, `le`, `gt`, `ge`, `contains`, `in_binned_range`, `is_null`; operands are a symbol or a typed literal — schema `$defs.formula/operand/literal`; validator `utils/lexec_ir.py:723-745` [read].
- No arithmetic, no quantifiers, no aggregation, no date/duration operations, no function application in the IR grammar [read: schema].
- Source `in` over a list becomes an `or` of `eq` — `utils/lexec_ir.py:295-300` [read].

**Rule structure**
- Rule = `{id, scope{predicate, metadata}, condition, exceptions[], effects[], provenance[]}` — `utils/lexec_ir.py:561-568` [read].
- Scope: only the five allowlisted dimensions become a checkable `scope.predicate` (string-equality, OR within a dimension, AND across); jurisdictions, parties, authority, effective dates, document version are kept as `metadata` only — `utils/lexec_ir.py:418-471` [read].
- The reference evaluator returns `unknown` for any rule whose scope metadata is non-empty in jurisdictions/parties/effective dates/version — `utils/feel.py:109-122` [read]. So temporal validity and jurisdiction are recorded but never evaluated.
- Exceptions: each is a single atomic predicate (no nested logic); reading is "any true exception defeats the rule; unknown exception → unknown" — `utils/lexec_ir.py:551-559`, `utils/feel.py:143-151` [read]. Exceptions carry no alternate outcome: `exception_effects` is refused (`UNREPRESENTABLE_EXCEPTION_EFFECT`) — `utils/lexec_ir.py:487-492` [read].
- There is no rule-priority/precedence construct: `superseded_by` is refused (`UNREPRESENTABLE_VERSIONING`, `utils/lexec_ir.py:482-483`), and relation kind `override` is refused because "the rule contract has no rule-precedence field" — `utils/rule_dependencies.py:93-97` [read].
- Effects: `kind` is always `"assignment"` of a literal or symbol to a declared output; one effect per target — `utils/lexec_ir.py:525-550` [read].
- Modality (`obligation|permission|prohibition|definition|none`) is derived from `rule_type` substrings and the `mandatory` flag — `utils/lexec_ir.py:372-382` [read]. The semantics doc says this "is not a claim that prose deontic force was independently validated" — `docs/ir-semantics-v1.md:110-116` [read]. `grep -c modality` returns 0 for `utils/smt.py`, `utils/feel.py`, `utils/regdelta_engine.py`, `utils/semantic_diff.py` [run]: no evaluator, prover or diff uses it.

**Tables and hit policies**
- Rules are grouped into tables by `(sorted effect targets, hit policy)`; each table starts with `policy_proof: {status: "unknown", method: "unproved", ...}` — `utils/lexec_ir.py:670-692` [read].
- IR hit policies `UNIQUE, ANY, PRIORITY, COLLECT` (`utils/lexec_ir.py:29`); the source contract also allows `FIRST` (`utils/rule_contract.py:74`), which lowering refuses [read; run: `REFUSED UNSUPPORTED_HIT_POLICY`].
- `PRIORITY` proof is always `refused` ("priority order is not represented in LExec IR v1"); `COLLECT` is always `unknown`; the evaluator refuses `COLLECT` (`COLLECT_NOT_IMPLEMENTED`) — `utils/smt.py:899-902,936-937`, `utils/feel.py:241-242` [read, run].

**Unknown / three-valued semantics**
- Kleene and/or/not; comparisons with a missing or null operand are `unknown`; `is_null` is the only null test — `utils/feel.py:31-102`, duplicated in `utils/smt.py:309-390` [read].
- At the table boundary an unknown rule makes the table result `unknown` (UNIQUE/ANY) — `utils/feel.py:228-233` [read].

**Provenance**
- Every symbol, rule, effect, exception and refusal carries spans `{chunk_path, section_id, start_offset, end_offset, source_sha256}` — `utils/lexec_ir.py:200-221` [read].
- Offsets are excerpt-local (0..len(quote)) because v2 records word positions, not character offsets — `utils/lexec_ir.py:206-212`; `docs/ir-semantics-v1.md:16-24` [read].

**Refusal and ignored-field ledgers**
- A rule is lowered whole or appears only in `refusals` with `requires_review: true` — `utils/lexec_ir.py:572-580,633-637` [read].
- Every source field must be classified as consumed (`CONSUMED_FIELDS`) or ignored-with-reason (`IGNORED_FIELD_REASONS`); an unclassified field refuses the rule (`UNCLASSIFIED_FIELD`) — `utils/lexec_ir.py:30-92,484-486` [read]. A code comment records that this once refused every rule in real runs ("mortgage lowered 0 of 613 and privacy 0 of 776") — `utils/lexec_ir.py:63-70` [read].
- Audit flags `requires_review`, `review_reason`, `grounding`, `contract_issues`, `readiness`, `confidence_score` are classified `AUDIT_STATUS_NOT_EXECUTABLE`, i.e. recorded in `ignored_fields` and otherwise dropped — `utils/lexec_ir.py:62-74` [read].

**Is there a written formal semantics?**
- Yes in prose only: `docs/ir-semantics-v1.md` (146 lines). It states the schema "defines shape; it does not, by itself, define evaluation or prove that a lowering preserved meaning" (`:3-6`) and that the implementation "does not establish corpus coverage, source truth, rule recall, table correctness, or backend equivalence" (`:142-146`) [read].
- No inference rules, no denotational/operational definition in a formal notation, no mechanization. `git ls-files` contains no `.lean`, `.v`, `.dfy`, `.thy`, `.smt2`, `.catala` or lakefile [run].

**Accepted upstream, refused at lowering** (source contract `utils/rule_contract.py:18-74` [read]; each row probed [run])

| v2 construct accepted by the rule contract | Lowering result |
|---|---|
| Variable types `date`, `date_time`, `time`, `duration`, `list` | `UNSUPPORTED_VARIABLE_TYPE` |
| Outcome `value_type: "feel_expression"` (arithmetic; validated by `utils/feel_expression.py`) | `UNSUPPORTED_VALUE_TYPE` |
| Hit policy `FIRST` | `UNSUPPORTED_HIT_POLICY` |
| `exception_effects` (alternate outcome when an exception applies) | `UNREPRESENTABLE_EXCEPTION_EFFECT` |
| `superseded_by` | `UNREPRESENTABLE_VERSIONING` |
| `scope_basis: "inferred"` / `"unresolved_after_source_review"` | `UNRESOLVED_SCOPE` |
| Any scope dimension outside the five-name allowlist | `UNREPRESENTABLE_SCOPE` |
| `in [..]` on number or boolean variables; `in [..]` on enum with `value_type: "list"` | `TYPE_MISMATCH` (see §9 vi) |
| `workflow_semantics` (ordered steps) | ignored as audit metadata (goes only to BPMN) |
| `test_vectors` | ignored (`NON_EXECUTABLE_METADATA`); never executed against the lowered IR |

- The reverse mismatch also exists: the IR supports `contains` and `is_null` (`utils/lexec_ir.py:291-293`), but the contract's `OPERATORS = {"==","!=",">",">=","<","<=","in","not_in"}` (`utils/rule_contract.py:42`) rejects them upstream [read].
- `utils/feel_expression.py` compiles a small arithmetic subset (numeric constants, declared numeric variables, `+ - * / % **`, `min/max/sum/abs/ceiling/floor`) by parsing with Python `ast`, and has a matching evaluator; it serves the DMN projection and test vectors only, not the IR — `utils/feel_expression.py:1-13,93-193` [read].

**Measured on committed fixtures with current code** [run; probe compiles each graph with `compile_and_prove`]

| Fixture graph | Source rules | Compiled | Refused | Refusal codes | Symbol theories |
|---|---|---|---|---|---|
| `fixtures/regdelta/mortgage_tier1/old_graph.json` | 65 | 47 | 18 | SYMBOL_CONFLICT 10, TYPE_MISMATCH 2, UNCLASSIFIED_FIELD 2, MISSING_PREDICATES 1, UNRESOLVED_SCOPE 1, UNSUPPORTED_VALUE_TYPE 1, UNSUPPORTED_VARIABLE_TYPE 1 | bool 182, enum 37, real 16, string 8 |
| `fixtures/regdelta/mobile_tier1/old_graph.json` | 88 | 18 | 70 | UNREPRESENTABLE_SCOPE 49, UNSUPPORTED_VARIABLE_TYPE 15, UNCLASSIFIED_FIELD 4, SYMBOL_CONFLICT 1, TYPE_MISMATCH 1 | bool 38, enum 17, string 7, real 4 |
| `fixtures/regdelta/mortgage_tier2_extraction/optimized_compliance_knowledge_graph.json` | 5 | 0 | 5 | UNSUPPORTED_OPERATOR 5 | — |

- The committed results file records 45 compiled / 20 refused for the mortgage fixture (`results/aggregates/regdelta/mortgage_tier1.json`, last committed 2026-08-28); current code gives 47 / 18 (`utils/lexec_ir.py` last changed 2026-09-01) [run]. The recorded number is stale by two rules; I did not trace which change moved them.
- Other reported compile rates: privacy ladder 2.5% raw → 28.3% normalised → 63.6% repaired; one statute (SARA) 0/9, then 3/9 after adding two scope names — `technical-report/report.tex:529-554`, `research/pilot/README.md:84-91` [delegated; report lines 541-560 spot-checked].

### Inferences
- The IR is a decision-table/propositional-comparison core. Catala-style prioritized defaults, deontic logic, temporal validity, arithmetic and cross-rule chaining are all outside it today, each by explicit refusal rather than by omission.
- Because the IR already fixes a null model, exception reading and a closed operator set, it is small enough to formalize in a proof assistant; the prose document reads like a specification draft for that.
- The `SYMBOL_CONFLICT` share on mortgage (10 of 18 refusals) and `UNREPRESENTABLE_SCOPE` share on mobile (49 of 70) suggest most current refusals are vocabulary problems a supplied ontology/data model would remove, not expressiveness limits. This is an inference from refusal codes on two fixtures only.

### Gaps
- The "1,532 compiled / 783 refused" and "2 / 1,637" figures quoted in the owner's pasted context do not appear in any committed document or result file (per the delegated doc sweep); `pipeline-output/` is gitignored and I did not inspect it.
- I did not measure refusal mixes on a full-size run, only the three committed fixtures.

---

## 3. Code generation / backends: what "IR to code" means today

### Takeaway
There is no IR-to-code backend. The DMN/BPMN/CMMN/SBVR artifacts are generated from the pre-IR extraction graph, not from the IR; the only consumer of the IR is a Python reference interpreter (`evaluate_ir`) that no pipeline stage or CLI calls. No check of any kind compares an emitted artifact with the IR.

### Cited Findings
- `build_graph_dmn(graph)` iterates `graph["business_rules"]` (v2 rules), not IR rules — `utils/executable_models.py:96-136` [read]. ARCHITECTURE states agents 01–10 and "most of agent_11 (the review-projection DMN/BPMN/CMMN/SBVR) never touch `lexec_ir.py`/`lexec_compile.py`/`smt.py`" — `ARCHITECTURE.md:102-107` [read].
- agent_11 calls the IR compile as a best-effort side output wrapped in `except Exception` that only warns; its docstring says a proof-verified `executable_decisions.dmn` "is deliberately not produced yet" because no emitter can represent `scope.predicate` — `agents/agent_11_executable_model_generator.py:24-51` [read]. `utils/lexec_compile.py:6-9` refers to a `utils.dmn_builder` module that does not exist in the repo [read; `ls` confirms].
- DMN emitter specifics — `utils/executable_models.py:104-135` [read], and probe output [run]:
  - One `<decision>` + one single-row decision table per source rule.
  - One input column per predicate; `condition_logic` is never read.
  - `exceptions`, `applicability_scope`, and `exception_effects` are never read.
  - `hitPolicy` comes from `rule.execution.dmn.hit_policy`, not `recommended_hit_policy` (`:116`).
  - Unsupported predicates become a literal `false` entry (`:132`).
  - Namespace is DMN 1.3 (`DMN_NS = "https://www.omg.org/spec/DMN/20191111/MODEL/"`, `:20`).
  - It emits constructs the IR refuses (date/time/duration literals, raw `feel_expression` text; `:35-53`), so the DMN covers a different and larger rule set than the IR.
- BPMN is emitted only for rules with source-explicit `workflow_semantics` and certified grounding; DAG order is deliberately discarded (`del dags`) — `utils/executable_models.py:139-189`, `utils/semantic_routing.py:19-74` [read].
- CMMN: one case with a single human task + milestone per rule routed to `case_management`/`human_review`; SBVR: a JSON vocabulary profile labelled `"conformance": "pipeline_profile_not_full_sbvr_exchange"` built from entity types and relationships, with no rules in it — `utils/semantic_artifacts.py:30-104` [read].
- Validation of emitted artifacts is structural only (XML parses, root tag, rule-ID coverage, sequence-flow endpoints); the function's docstring says "no engine is implied" — `utils/executable_models.py:192-214`, `utils/semantic_artifacts.py:107-120` [read]. `docs/executable-models.md:37` says "Structural validation does not certify source correctness or replace an independent DMN engine" [delegated].
- `evaluate_ir` (the "bounded reference evaluator") evaluates one table per call, requires an explicit `table_id` when the document has several, and has no cross-table chaining — `utils/feel.py:176-243` [read].
- `evaluate_ir` has no non-test caller: grep over `agents/ utils/ cli/ scripts/ research/ proofs/` finds it only in a docstring of `utils/regdelta_engine.py:11` [run]. RegDelta deliberately uses its own per-rule evaluator `evaluate_rule_for_diff` instead — `utils/regdelta_engine.py:11-23,47-86` [read].
- Planning docs put backend equivalence in the future: "corpus-wide freezing, solver proofs, and backend equivalence remain later work" — `plan/README.md:13-17` [read].
- ARCHITECTURE's DMN typing note is stale: it says every non-boolean type gets `typeRef="string"` (`ARCHITECTURE.md:1132-1138`), but the code maps `number`→`number`, `date`→`date`, etc. and types outputs the same way (`utils/executable_models.py:56-64,124,128`) [read].

### Inferences
- "Compiler" currently describes the lowering step (v2 graph → IR), not code generation. For the vision, every backend (DMN, Python, SQL, a rules engine) would be new work that must take the IR as its sole input.
- Because the existing DMN path and the IR path are independent projections of the same graph with different coverage and different semantics, they cannot be made "equivalent" by adding a checker; the DMN emitter would need to be rebuilt on top of the IR.

### Gaps
- I did not run any emitted DMN through a DMN engine (none is installed or referenced), so engine-level behaviour of the emitted FEEL is unverified here.

---

## 4. Formal checking today: `utils/smt.py`, the query protocol, and `proofs/`

### Takeaway
The "solver" is a hand-written, dependency-free brute-force enumerator over finite domains with a 10,000-assignment cap; no Z3 or other SMT solver, and no Lean/Coq/Dafny code, exists in the repo. Because every numeric variable lowers to a continuous `real`, the enumerator cannot decide any query that mentions a number, and on the committed fixtures every "proved" table is a single-rule table that is proved vacuously.

### Cited Findings

**What `utils/smt.py` is**
- Module docstring: "deliberately does *not* pretend to be a complete SMT solver. It enumerates complete finite domains (booleans, enums, and small closed integer intervals)" — `utils/smt.py:1-10`; `MAX_ASSIGNMENTS = 10_000` (`:25`) [read].
- No solver dependency: `requirements.txt` and `requirements-dev.txt` list no z3/pysmt/cvc5; `import z3` fails in the project venv; grep for `import z3|from z3|pysmt|cvc5` over all Python dirs returns nothing [read, run].
- Candidate values per symbol — `utils/smt.py:274-306` [read]:
  - bool → `[None, False, True]` (complete)
  - enum → `[None, *values]` (complete)
  - int → `[None, min..max]` only when closed and width ≤ 16 (complete); otherwise no candidates
  - real → no candidates: "real interval is continuous and not exhaustively enumerable"
  - string → `[None, "", "x", *literals in formula]` (incomplete: can find `sat`, never `unsat`)
- A formula referencing a symbol with no candidates returns `unknown` before any search (`:424-426`). Probe: `ltv > 80 ∧ ltv < 50` over `[0,100]` → `{'status': 'unknown', 'explored': 0, 'reason': 'real interval is continuous and not exhaustively enumerable'}` [run].
- `unsat` is returned only after a complete enumeration (`:442-444`); over-budget searches return `timeout` (`:434-435`); malformed or type-incompatible queries return `unknown` (`:401-418`) [read].
- Null is always a candidate, so results are with respect to Kleene semantics including missing inputs [read].

**Queries exposed** — `utils/smt.py:458-833`, `docs/smt-query-protocol.md` [read]
- `query_satisfiable`, `query_witness`, `query_counterexample` (all thin wrappers over `solve_formula`), `query_overlap` (conjunction of two conditions), `query_coverage` (every assignment satisfies some rule), `query_conflicts` (pairwise overlap with different effect values), `prove_table`.
- Every record has a deterministic `query_sha256` over the query, symbols and budget (`:447-455`).
- Callers in non-test code: only `prove_table` (via `compile_and_prove`, called by agent_11) and `query_overlap` (via `utils/rule_gating.py`, called by agent_06). `query_coverage`, `query_conflicts`, `query_counterexample`, `query_witness`, `query_satisfiable` have no non-test caller [run: grep].
- `query_coverage` can essentially never return `proved`: null is a candidate for every symbol and a Kleene-unknown disjunction blocks the proof. Probe: coverage of `{b==true, b==false}` over one boolean → `unknown` ("a rule disjunction evaluates to unknown") [run]. The protocol doc states this is intentional — `docs/smt-query-protocol.md:42-45` [read].

**`prove_table`** — `utils/smt.py:864-942` [read]
- UNIQUE → pairwise condition disjointness; ANY → equal outputs on overlap; PRIORITY → always `refused`; COLLECT → always `unknown`.
- Only `condition` is used; `scope.predicate` and `exceptions` are not part of the query (`:913-916`).
- A table with one rule has no pairs and is marked `proved` without any check (loop at `:913` does not execute; `:941`).
- On committed fixtures [run]: mortgage — 47 tables, all single-rule; 46 UNIQUE `proved`, 1 COLLECT `unknown`. Mobile — 17 tables; 16 single-rule `proved`, the one multi-rule UNIQUE table `refused`. No multi-rule table is proved on either fixture.
- Two disjoint numeric rules (`ltv > 80`, `ltv <= 80`) in one table → `unknown`, and `evaluate_ir` then refuses the table (`UNPROVED_TABLE_POLICY`) [run].

**Gating oracle** — `utils/rule_gating.py:43-108` [read]
- Promotes a `dataflow` relation to `gating` when `condition(target) ∧ s ≠ v` is `unsat`. ARCHITECTURE says "in practice that coverage is currently thin" because the symbols carrying the most dataflow refuse with `SYMBOL_CONFLICT` — `ARCHITECTURE.md:433-434` [read].

**`proofs/`** — `proofs/check_properties.py`, `proofs/_order.py`, `proofs/_prover.py`, `proofs/README.md` [read; run: output "ALL PROPERTIES HOLD"]

| # | Property | What it establishes | Limits |
|---|---|---|---|
| 1 | `refines` is a strict partial order on 15 business types (3,615 tuples) | A property of the stage-12 type lattice in `utils/information_model.py` | About the data-model type lattice, not the IR |
| 2 | `reconcile_types(S)` returns the unique least element or `None` (1,940 subsets up to size 4) | Type reconciliation is well-defined | Same |
| 3 | `Money` and `Percentage` are incomparable | No silent unit coercion between the two | One pair |
| 4 | Prover soundness on 212 formulas over 2 bools × 3-valued enum × int `[0,3]` | `sat` witnesses satisfy the formula; `unsat` agrees with brute force | Ground truth is computed with `utils.smt.evaluate_formula`, the same function the solver uses (`proofs/_prover.py:14,50-56`); the brute-force domain omits null; the signature uses an `int` symbol the compiler never emits |
| 5 | No `unknown` on that bounded signature; verdict agrees with brute force | Enumerator is a decision procedure for that signature | Same |
| 6 | DAG set is a partition (README only) | — | Listed in `proofs/README.md:20` as checked "on a real 832-rule run", but `check_properties.py` runs only `_order.py` and `_prover.py` (`:8`) and its output shows Theorems 1–5 only [run]; a related pytest exists (`tests/test_pipeline_end_to_end.py::test_the_dag_partition_covers_every_rule_exactly_once`) |

- `proofs/README.md:24-31`: the properties are "statements about the *implementation against its specification*, over bounded domains… they do not extend to unbounded reals, open intervals, or free text"; "None of them says anything about whether a rule is a **correct reading of the regulation**" [read].
- No property concerns lowering correctness (v2 → IR), evaluator-vs-semantics agreement, or IR-to-DMN translation [read].
- The technical report describes this accurately: "Bounded proof, not a solver… Soundness is what is claimed; completeness is explicitly not" — `technical-report/report.tex:378-390`; "Bounded formal verification, not general theorem proving" — `:652-679` [read].
- Both docs anticipate a replacement backend: "A future native SMT backend may replace the enumerator, but it must preserve the result schema and must not convert `unknown`, `timeout`, or an IR refusal into a pass" — `docs/smt-query-protocol.md:57-59` [read].

### Inferences
- The valuable asset here is the query protocol (query kinds, four-valued status, witness and hash contract, "unknown is never a pass"), not the engine. Swapping the enumerator for Z3 behind the same interface would immediately make numeric disjointness, overlap, conflict and equivalence queries decidable for linear real/integer arithmetic.
- The Kleene null model needs an explicit encoding in any SMT translation (for example a definedness flag per symbol); the current code gets it for free by enumerating `None`.
- The repo's README phrase "proof-checked LExec IR" (`README.md:299-301`, delegated) is stronger than what the code establishes on real data, where the proof step is vacuous for single-rule tables and `unknown` for numeric multi-rule tables.

### Gaps
- I did not measure proof statuses on a full pipeline run (only the two tier-1 fixtures), so the proportion of non-vacuous proofs on large corpora is unknown.

---

## 5. Contradiction detection today

### Takeaway
Formal contradiction detection exists only as an unused library query (`query_conflicts`) limited to finite boolean/enum domains and to "same output, different value"; what actually runs in the pipeline is a same-symbol candidate list judged by an LLM, a structural numeric-inconsistency warning, and UNIQUE-overlap refusal for tables. Obligation-vs-prohibition conflicts, unsatisfiable conditions, gaps, and subsumption are not detected.

### Cited Findings

| Kind of defect | Detected today? | Evidence |
|---|---|---|
| Overlapping rules with conflicting outputs | Partly. `query_conflicts` finds an overlap witness with different effect values, but has no non-test caller; `prove_table` refuses an overlapping UNIQUE table and an ANY table with unequal outputs. Finite bool/enum domains only | `utils/smt.py:732-833,913-932` [read]; probe: obligation `fee_waived:=true` vs prohibition `fee_waived:=false` on the same condition → `status: 'conflict'` with witness `{'is_veteran': True}` [run] |
| Conflict candidates in the pipeline | "Both rules assign the same symbol" with compatible bindings and possibly-overlapping scope; explicitly "the candidate surface only… a solver question this module does not answer" | `utils/rule_dependencies.py:522-560` [read] |
| Adjudication of candidates | LLM prompt `entity_conflict_analysis` returns `conflict` / `non_conflict` / `unresolved`; a `conflict` with a non-empty `resolution` string does not trigger review | `agents/agent_07_executable_readiness.py:334`, `:3022-3024` [read] |
| Conflict "resolution" | agent_08 asks an LLM to patch conflict pairs (variable renames, retyping outputs to lists and forcing `COLLECT`, hit-policy updates) | `agents/agent_08_readiness_remediator.py:549-623` [delegated] |
| Obligation vs prohibition (deontic conflict) | No. Modality is not read by solver, evaluator or diff. Probe: obligation `X:=true` and prohibition `X:=true` in an ANY table → table `proved`, `query_conflicts` → `proved` (no conflict) | grep count 0 [run]; probe [run] |
| Unsatisfiable (dead) rule conditions | No check is wired. `query_satisfiable` exists but is unused; numeric conditions return `unknown` anyway | `utils/smt.py:458-467` [read]; grep [run] |
| Cycles in rule dependencies | Yes, structurally: SCC condensation (Kosaraju) into "cycle group" nodes, `is_acyclic` flag | `utils/dag_builder.py:6-15,67,163-176,248-255` [read] |
| Gaps / incompleteness | No pipeline check. `query_coverage` exists, is unused, and cannot return `proved` because of null candidates | `utils/smt.py:538-729` [read]; probe [run] |
| Redundancy / subsumption | Only exact-logic duplicate fingerprints and LLM dedup in agent_06; no implication check | `agents/agent_06_knowledge_graph_optimizer.py:372-408,453` [delegated] |
| Numeric inconsistency | agent_04 warns when rules with identical predicates/logic assign different numeric values to the same fact and scopes may overlap (exact structural match) | `agents/agent_04_rule_validator.py:272-341` [delegated] |
| "Cross-rule contradiction detection" in agent_04 | Placeholder: the loop body is `pass  # (placeholder - would need semantic similarity)` and it always reports "No obvious contradictions detected" | `agents/agent_04_rule_validator.py:528-566` [read]; acknowledged at `ARCHITECTURE.md:395` [read] |
| Type contradictions across rules | Stage-12 `type_conflicts` (refinement vs genuine disagreement), reported, non-blocking | `utils/information_model.py:378-427` [delegated] |
| Cross-version contradictions | LLM label `CONTRADICTORY` with required evidence fields, review-only | `utils/semantic_rule_comparison.py:58-71` [read] |

- `utils/rule_uniqueness.py` only renames duplicate `rule_id`/`rule_name` values (`_v2`, "(Variant 2)"); it detects nothing semantic — `utils/rule_uniqueness.py:13-68` [read].
- Scope overlap used by the candidate generator is set-intersection on shared dimensions — `utils/scope.py:47-60` [read].
- Planned, not built: a witness-based `conflicting` relation distinct from `divergent`, and "No conflict recall claim without a labeled conflict cohort" — `plan-extend.md:44-53,805-809,1579` [delegated].

### Inferences
- The pipeline's conflict notion is "two rules write the same variable", which only makes sense once a shared vocabulary exists; with per-rule LLM-named variables, true contradictions between differently named outputs are invisible.
- Contradiction detection in the vision's sense needs three things absent today: a solver that handles numbers, a decision about what a deontic conflict means in the IR (modality is currently a comment), and a precedence/exception semantics so that intended overrides are not reported as contradictions.

### Gaps
- No labelled conflict cohort exists in the repo, so recall/precision of any current conflict signal is unmeasured (the plan says the same).

---

## 6. Ambiguity handling and human review today

### Takeaway
There is no first-class notion of ambiguity in the policy text. What exists is a generic `requires_review` flag, a 0–100 confidence score, readiness/grounding statuses and a review-route label; an early LLM "ambiguous" flag can be overwritten downstream, review status never blocks artifact generation or IR compilation, and human review is report-only with no way to feed a correction back.

### Cited Findings
- The only instruction about ambiguous text is in the extraction prompt: "If a value is absent or ambiguous, keep the rule but mark `requires_review: true`… `review_reason`" — `prompts/rule_contract_v2.txt:203-204` [delegated].
- Flags and who sets them:
  - `confidence_score` supplied by the LLM, weighted by agent_03; below threshold 70 sets `requires_review=True, review_reason='Low confidence score'` — `agents/agent_03_rules_extractor.py:891-908` [delegated].
  - Contract errors set `requires_review` — `utils/rule_contract.py:768-780` [read].
  - `readiness{checks, failed_sections, status, review_route}` over eight sections (typed logic, dependencies/conflicts/hit policy, versioning, scope, parties, exceptions, source fidelity, test vectors) — `utils/readiness.py:16-25,130-190` [read].
  - Final readiness: `result["requires_review"] = bool(failures)` — `utils/kg_readiness.py:434-445` [read].
  - `grounding.status` certified/failed from agent_09 — `agents/agent_09_grounding_verifier.py:1182-1190` [delegated].
- `mark_readiness` overwrites `requires_review` from the deterministic issue list alone (`utils/kg_readiness.py:444`), and the issue list agent_07 builds (`agents/agent_07_executable_readiness.py:3014-3030`) contains contract, final-readiness, conflict, referential and completion issues only — not an earlier LLM `requires_review`/`review_reason` [read]. So a rule flagged ambiguous by the extractor leaves agent_07 with `requires_review: false` if no deterministic issue remains (confirmed by reading; not executed).
- Review routing: `none` / `machine_repair` / `case_management` / `human_review`. `human_review` is chosen only for a finding with `human_review_required`, a grounding reason with >0 contradicted claims, or reason text containing "source conflict", "legal ambiguity" or "policy owner decision" — `utils/semantic_routing.py:87-150` [read]. The sub-investigator found no code or prompt that produces those three phrases [delegated].
- Review status does not gate outputs:
  - Every rule goes into the DMN with a `ctc:requiresReview` attribute — `utils/executable_models.py:111` [read].
  - The IR lowering ignores `requires_review`; on the mortgage fixture 17 of the 47 compiled rules have `requires_review: true` in the source graph [run].
  - BPMN is the exception: it excludes review-required or non-certified rules — `utils/semantic_routing.py:68-73` [read].
- Human review support is artifact-only: a CMMN file with one human task per routed rule, JSON/MD reports, and a static HTML report. No review UI, queue, approval/override file, or re-ingestion path exists (grep for flask/streamlit/fastapi/gradio/approved_by/overrides found nothing) [delegated]. The product plan says "No review UI exists… Scope, stack, and endpoints are undecided" — `plan/regdelta-product-plan.md:406-414` [delegated].
- agent_08 "remediation" is an LLM rewrite restricted by a field whitelist (may add variables and overwrite `exceptions`, `exception_basis`, `applicability_scope`, `scope_basis`, rename condition variables, change hit policy); "do not change condition/outcome" is only in the prompt; re-gating checks shape and evidence, not semantic equivalence; no human sign-off — `agents/agent_08_readiness_remediator.py:207-238,549-623,644-646` [delegated].
- Agents 07, 08 and 09 all use the same configured optimizer model (`agents/agent_07_executable_readiness.py:3152`, `agents/agent_08_readiness_remediator.py:714`, `agents/agent_09_grounding_verifier.py:1553`) [delegated].
- Other ambiguity-adjacent mechanisms:
  - Citation alignment refuses to match when a citation is not unique on both sides — `utils/rule_alignment.py:67-76` [read].
  - Stage 12 has a validation check named `ambiguity_flagged` for attributes with tied class votes or an LLM "unclear" verdict — `utils/information_model.py:793-799,964` [delegated].
  - The refusal ledger itself surfaces "cannot be represented without guessing" with a code and provenance — `utils/lexec_ir.py:572-580` [read].
- The research experiment on whether refusals predict hard cases failed: H1 not supported, H2 refuted; conclusion "Do not build the paper on refusal-as-difficulty-signal" — `research/refusal_signal/README.md:143-153`, `technical-report/report.tex:577-645` [delegated].
- `utils/claim_admission.py` and `utils/quality_budget.py` are not imported by any agent, util or CLI [delegated].

### Inferences
- The repo detects *incompleteness of its own extraction* (missing evidence, missing fields, unsupported constructs), not *ambiguity of the source policy* (two defensible readings). Nothing produces alternative formalizations of the same sentence or asks which one was intended.
- The pieces a review loop would need on the output side already exist (stable rule IDs, provenance spans, refusal codes, review routes); the missing half is an input channel for human decisions and a rule that review-required items cannot reach an executable artifact.
- Using one model for extraction, remediation and verification weakens the independence the "grounding verifier" is meant to provide; this is an inference from configuration, not a measured effect.

### Gaps
- The override of an LLM ambiguity flag by `mark_readiness` was confirmed by reading two code sites but not by running agent_07 (it requires the LLM pipeline).

---

## 7. Version comparison today (RegDelta)

### Takeaway
Version comparison is syntactic: rules are aligned by exact ID or a unique citation code, each aligned pair is compared by structural equality of IR JSON, and behavioural difference is shown only on hand-authored scenarios. No solver-backed equivalence check between two rules, rule sets or IR versions exists; a bounded one is specified in an unimplemented plan.

### Cited Findings
- Alignment (`utils/rule_alignment.py:41-81` [read]): stage 1 exact `rule_id`; stage 2 unique source-citation code on both sides; everything else is `added`/`removed`. The module docstring lists three further stages (section + output signature, predicate structure, constrained semantic similarity) as not implemented (`:3-8`). `ARCHITECTURE.md:1007-1012` still says "exact-ID only, today" (stale relative to the code and to `README.md:82-85`) [read].
- Change classification (`utils/semantic_diff.py:99-139` [read]): after stripping provenance, deep equality → `unchanged`; otherwise labelled by which of `scope/condition/exceptions/effects` differ. A single differing literal gives `threshold_or_constant_change` with a strengthening/weakening direction; anything else falls to `condition_change_other` or `multi_field_change`.
- It is not logical equivalence. Probe: `and(a,b)` vs `and(b,a)` → `condition_change_other`; `n > 5` vs `not(n <= 5)` → `condition_change_other` [run].
- Engine (`utils/regdelta_engine.py:131-220` [read]): lowers both graphs with `lower_graph` (no proving), aligns, classifies, propagates impact over the dependency DAG, and replays caller-supplied scenarios through `evaluate_rule_for_diff`; a differing result becomes a witness. No solver import; witnesses come only from the supplied scenarios.
- Impact propagation (`utils/impact_propagation.py:29-104` [read]): `Direct` = non-unchanged rules; `Potential` = downstream closure over DAG edges; review-required rules in `Potential` become `unresolved-review`; rules compiled on neither side become `refused-unsupported-construct`.
- Known defect acknowledged in the plan: a rule that compiles on one side and is refused on the other is reported as added/removed rather than unresolved — `plan-extend.md:240-267` [read first lines; rest delegated].
- LLM comparison (`utils/semantic_rule_comparison.py:13,104-151`; `cli/compare_policies.py:128-162` [read]): optional `--semantic` scores unmatched same-type pairs as `IDENTICAL/EQUIVALENT/CONTRADICTORY/UNRELATED` with a 0–100 score; always `review_required: True`, `"alignment_effect": "none; all candidates require review"`.
- Code docstrings cite `plan/proposal.md` (`utils/semantic_diff.py:3`, `utils/rule_alignment.py:1`, `utils/regdelta_engine.py:1`), which is not in the repo (`plan/` holds `README.md`, `lexec-ir-v1.schema.json`, `regdelta-product-plan.md`) [run: `ls`].
- Recorded results: mortgage tier 1 — 65-rule universe, 9 scenarios, 16/16 hand-labelled expectations matched, 2 witnesses, 3 unresolved-review; `claim_boundary` says it is not a corpus-level accuracy estimate — `results/aggregates/regdelta/mortgage_tier1.json` [run: read file]. Mobile tier 1: 88 universe, 18 compiled, 70 refused; mortgage tier 2: 3/3 hand edits recovered by citation alignment — `results/aggregates/regdelta/*.json` [delegated].
- Planned (`plan-extend.md`, status line 3: "implementation plan; proposed work is not implemented by this document"; `:1768-1770` "No implementation exists" [read]):
  - Bounded pairwise equivalence via `query_counterexample` on `or(and(L, not R), and(not L, R))`; "`unsat` is a bounded proof of condition equivalence within the declared finite domains" — `plan-extend.md:825-830` [read].
  - Symbol reconciliation as a blocking prerequisite: "`utils.smt` takes **one** `symbols` table; two independently extracted graphs do not share one" — `plan-extend.md:843-850` [read].
  - Evidence levels (`canonical`, `bounded_proof`, `differential_witness`, `structural`, `model_proposed`, `human_reviewed`), version and peer comparison modes, work packages WP0–WP7 — `plan-extend.md:35-53,507-540,1233-1497` [delegated].
  - `plan-extend-join-formalization.md` recasts the comparison buckets as joins and derives a conservation equation; it is set accounting over alignment results, "Does not itself implement anything" (`:286-300`) [delegated].
- Product-plan non-goals include "any claim of legal correctness beyond what a rule's own source evidence supports" — `plan/regdelta-product-plan.md:193-197` [delegated].

### Inferences
- A formal equivalence procedure needs, in order: a shared symbol table across versions (an input ontology/data model would provide it), a solver that handles numbers, and a policy-level (not just rule-pair) formulation — for example "for all inputs, both versions produce the same outputs" over whole tables, which also removes the dependence on rule alignment. The current design compares aligned rule pairs only.
- The planned bounded check inherits the enumerator's limits: on current IR it would return `unknown` for any rule mentioning a numeric variable (see §4).
- The existing taxonomy, impact propagation, witness format and "refused/unresolved is not a pass" discipline are reusable as the reporting layer on top of a solver-backed check.

### Gaps
- No experiment in the repo measures alignment or diff accuracy on independently re-extracted versions of a real document beyond the 5-rule tier-2 fixture.

---

## 8. What the documents claim, disclaim and plan

### Takeaway
The documentation is candid and broadly consistent with the code: it calls the system an LLM extraction pipeline with an additive, bounded "compiler layer", disclaims legal correctness, solver completeness, backend equivalence and cross-domain portability, and contains no mention of Z3, Lean, Catala, default logic or an input ontology. The six target capabilities are either explicitly deferred or absent from every plan.

### Cited Findings
- Term census over ARCHITECTURE, README, plan/*, plan-extend*, proofs/README, docs/*, report.tex, research READMEs, .github/*: zero hits for Z3, Lean, Coq, Isabelle, Dafny, Catala, "default logic", "defeasible"; "SMT" appears only as "SMT-shaped"; "ontology" appears only as a future recommendation (`ARCHITECTURE.md:1052`, `research/pilot/README.md:113`) [delegated; `ARCHITECTURE.md:1034-1053` spot-checked].
- **ARCHITECTURE.md**
  - Three parts: 13-agent pipeline, "compiler layer" doing "a fail-closed lowering to an intermediate representation with bounded proof search", RegDelta (`:19-26`) [delegated].
  - "The compiler layer is additive, not required" (`:102-107`) [read].
  - Scope allowlist limitation: "the compile rates measured on the mortgage and privacy corpora are partly a product of having tuned this allowlist to those two domains. Any cross-domain claim has to fix this first. The right shape is a declared scope ontology per domain pack, or an open string-symbol dimension" (`:1034-1053`) [read].
  - Projection fidelity table: DMN 1.3, BPMN 2.0, CMMN 1.1, SBVR "explicitly *not* a full OMG SBVR interchange document", LExec "internal, not a standards body format" (`:1065-1071`) [delegated].
  - Readiness score "does **not** mean the rule is guaranteed correct, and it does not authorize automation" (`:818-822`) [delegated].
- **README.md**: frames stages as Extract / "Prove" / Project (`:53-57`); "six properties… discharged by exhaustive enumeration" (`:113-117`, read); bundle includes "a compiled, proof-checked LExec IR document for rules the compiler can represent" (`:299-301`) [delegated]. "Prove" there refers to readiness invariants and grounding, not formal proof (inference by the sub-investigator).
- **plan/README.md:13-17**: "corpus-wide freezing, solver proofs, and backend equivalence remain later work" [read].
- **plan/regdelta-product-plan.md**: phases 1–2 "delivered"; review UI and product are future; correctness is defined as agreement with hand-labelled scenarios; no claim of logical equivalence (`:298-304,331-334,406-414,514-516`) [delegated].
- **plan-extend.md**: unimplemented comparison-service plan (see §7). It never mentions Lean, Z3, Catala, DMN backend equivalence or ontology input; its non-goals include "Supporting cross-domain graph comparison" and "Claiming legal correctness, regulatory completeness, or corpus-wide accuracy" (`:1613-1626`) [delegated].
- **docs/ir-semantics-v1.md**: see §2; "A downstream certification step must inspect this ledger before calling a rule executable" (`:26-33`) — no such step exists in code [read].
- **docs/feel-reference-evaluator.md**: `utils/feel.py` is "deliberately independent from the lowering implementation"; "its agreement with another implementation alone cannot establish compiler correctness" (`:3-5,18-22`) [delegated].
- **docs/executable-models.md**: emitters are "deliberately fail-closed"; SBVR is "not a claim of full SBVR interchange conformance" (`:14-37`) [delegated].
- **technical-report/report.tex**
  - Ordering principle: "decide as much as possible with code, prove what can be proved, ask a model only what genuinely requires judgment, and send a human only what survives all three" (abstract, `:72-103`) [delegated].
  - IR table lists "Effects: assignment only" and "Arithmetic: **none**" (`:358-373`) [delegated].
  - Arithmetic split on the statute pilot: 3/3 arithmetic-free rules compiled, 0/6 arithmetic-bearing (`:556-560`) [read].
  - Limitations table and closing statement: the system "does **not** establish a universal accuracy rate, complete concept recall, legal correctness, or automatic deployability" (`:652-684`) [read].
  - No future-work section; the only forward statement is "Any cross-domain claim must fix this first" (`:553`) [read].
- **research/pilot**: pre-registered decision rule for statute compile rate; result 0/9 raw and repaired, 3/9 after allowlist change; "adding bounded arithmetic to the IR remains the highest-value upgrade"; "should be a declared scope ontology per domain pack" (`research/pilot/README.md:42-46,84-91,111-114`) [delegated].
- **research/refusal_signal**: N=306 cases; refusal is not a usable difficulty signal; "the pipeline's refusals are *sound*… That is a **correctness** property… not a **difficulty** property" (`research/refusal_signal/README.md:143-153`) [delegated].
- **docs/full_e2e_validation_2026-08-27.md**: a run log (mortgage: 640 extracted rules, 631 after optimisation; agent 07: 69 ready / 562 review; after agent 08: 462 ready / 169 review); other domains partially run; no compile/refusal counts (`:36-46,54-122`) [delegated].
- **quality-baselines/mortgage-20260830.json**: 628 rules; 111 grounding-certified, 517 failed; 22,303 claims of which 20,703 supported, 174 contradicted, 1,426 insufficient [delegated].
- Documentation drift found while checking: ARCHITECTURE's "exact-ID only" alignment (`:1007`) and DMN `typeRef` note (`:1132-1138`) are behind the code; `proofs/README.md` counts six properties while the runner executes five; code cites a missing `plan/proposal.md`; `utils/lexec_compile.py:6` cites a missing `utils.dmn_builder` [read/run].

### Inferences
- The owner's documents already agree with the core of the pasted assessment: the certification boundary and backend equivalence are acknowledged as missing, and an ontology-driven scope vocabulary is the repo's own recommended fix.
- Nothing in the plans conflicts with adopting Z3, Lean or a default-logic core; the plans simply stop at a bounded, enumerator-based comparison service.

### Gaps
- The long documents (ARCHITECTURE.md 1,433 lines, plan-extend.md 1,782 lines) were read in full only by the sub-investigator; I re-read the passages quoted above.

---

## 9. Verification of the seven previously reported weaknesses

### Takeaway
All seven are confirmed, with two refinements: (i-b) a hand-edited `policy_proof.status: "proved"` is accepted without any certificate check, and (vi) numeric/boolean membership is wrongly *refused* rather than silently mis-lowered, while the neighbouring scalar-`in` and range lowerings are genuinely wrong.

### Cited Findings

| # | Reported weakness | Verdict | Evidence |
|---|---|---|---|
| i | `evaluate_ir` executes a table even when the IR has refused rules or review/failed-grounding flags | **Confirmed** | `evaluate_ir` checks only `validate_ir`, table selection and `proof.get("status") != "proved"`; it never reads `refusals` or `ignored_fields` — `utils/feel.py:176-200` [read]. Probe: IR with one compiled rule carrying `requires_review: true`, `grounding.status: "failed"`, an error-severity `contract_issues` entry, plus one refused rule → `evaluate_ir` returns `matched {'fee_waived': True}` with no diagnostics [run] |
| i-b | Proof status is trusted, not verified | **Confirmed (additional)** | Two identical overlapping UNIQUE rules: honest proof is `refused`; after setting `policy_proof.status = "proved"` by hand, `evaluate_ir` runs the table (`no_match` for a non-matching input; a matching input is caught only by the runtime `UNIQUE_OVERLAP` guard at `utils/feel.py:225-227`) [run]. `query_sha256` is never recomputed by the evaluator [read] |
| ii | DMN emitter flattens nested OR/any into independent columns and drops exceptions and scope | **Confirmed** | `utils/executable_models.py:118-135` builds one input column per predicate and never reads `condition_logic`, `exceptions` or `applicability_scope` [read]. Probe: rule `any[a==true, b==true]` with exception `exempt==true` and scope `loan_types:[FHA]` → DMN row has inputs `a: true`, `b: true` (conjunction), no exception, no scope column; the IR for the same rule is `or(...)`, 1 exception, scope predicate `loan_type == "FHA"`, and evaluates `matched` for `a=T, b=F` where the DMN row would not match [run] |
| iii | `_provenance()` substitutes synthetic provenance instead of refusing | **Confirmed** | `utils/lexec_ir.py:224-237`: with no references it fabricates `{"source_text": <canonical JSON>, "section_id": "synthetic-input"}`; a reference failing `_span` is replaced by `chunk_path: "<missing-source>"` [read]. Probe: a rule whose `source_reference.source_text` is empty is **lowered**, with rule and effect provenance `{'chunk_path': '<missing-source>', 'section_id': 'synthetic-input', ...}` and `source_sha256` equal to the SHA-256 of the empty string [run]. A rule with no `source_reference` at all is refused (`MISSING_PROVENANCE`, `utils/lexec_ir.py:478-479`). Per-field evidence silently falls back to the rule-level reference (`:184-197`) [read, run]. No committed fixture rule currently hits the synthetic path (0 synthetic spans on both tier-1 fixtures) [run] |
| iv | Hand-written `validate_ir` is weaker than the JSON Schema | **Confirmed** | Starting from a valid IR, each of these mutations yields 0 `validate_ir` errors, ≥1 schema error, and `evaluate_ir` still returns `matched`: extra property on a rule; rule without `scope`; rule without `exceptions`; rule without `provenance`; effect without `provenance`; symbol without `domain`; table without `output_signature`; `policy_proof` reduced to `{"status": "proved"}`; extra key in a formula; exception without `id`/`provenance`; bogus key in `scope.metadata`; refusal without `rule_id`/`construct`/`detail` [run, using `jsonschema` 4.26 from the venv]. `validate_ir` itself is at `utils/lexec_ir.py:748-881`; the schema is not loaded by any runtime code [read] |
| iv-b | Neither validator type-checks | **Confirmed (additional)** | `gt(bool_symbol, "x":string)` and assigning a string literal to a boolean output pass both `validate_ir` and the schema; the second still evaluates `matched` [run]. Type checking exists only inside the solver (`utils/smt.py:153-208`) and at lowering time |
| v | Identifier normalization merges distinct variables | **Confirmed** | `_safe_identifier` lowercases and maps every run of non `[a-z0-9_]` characters to `_` — `utils/lexec_ir.py:129-134` [read]. Probe: `foo-bar`, `foo_bar`, `Foo Bar`, `foo.bar`, `FOO-BAR` all → `foo_bar`; `été` → `t`. Two rules using `foo-bar` and `foo_bar` share one symbol with no refusal. One rule declaring both, with condition `foo-bar == true AND foo_bar == false`, lowers to `and(foo_bar == true, foo_bar == false)`, which the solver reports `unsat` although the source rule is satisfiable [run] |
| vi | Numeric/boolean `in [..]` is mis-lowered | **Confirmed as a defect; behaviour is refusal, not silent mis-lowering** | `utils/lexec_ir.py:295-296` rewrites each list member as `==` with `value_type` forced to `"enum"` or else `"string"`, so a number or boolean variable fails the type check at `:287-289`. Probe: `number in [1,2]` and `boolean in [true]` → `REFUSED TYPE_MISMATCH: Predicate value type 'string' does not match variable type 'number'`; `enum in [a,b]` with `value_type: "list"` is refused the same way; only enum-with-`value_type: enum` and string lists lower [run] |
| vi-b | Neighbouring membership lowerings are wrong | **Confirmed (additional)** | (1) Scalar `x in "abc"` lowers to `contains(x, "abc")`, which evaluates "`abc` is a substring of x": `x="b"` → False, `x="xxabcxx"` → True (`utils/lexec_ir.py:308-312`, `utils/feel.py:63-64`) [run]. (2) Range: the bound is stored as `_literal(_canonical(value), "string")`, i.e. JSON-encoded with embedded quotes (`"\"[1, 5]\""`), which the evaluator's range regex never matches, so `in_binned_range` produced by lowering always evaluates `unknown` (`utils/lexec_ir.py:301-304`, `utils/feel.py:70-81`) [run]. (3) `not_in` scalar on a string is refused, contradicting the semantics table (`docs/ir-semantics-v1.md:50`) [run]. (4) An enum list containing an out-of-domain member lowers without complaint [run]. No test mentions `in_binned_range` [run: grep] |
| vii | Proofs are bounded Python checks sharing the evaluator with the system under test | **Confirmed** | `proofs/_prover.py:14` imports `solve_formula, evaluate_formula` from `utils.smt`; `brute()` (`:50-56`) computes ground truth with that same `evaluate_formula`, which `solve_formula` also uses (`utils/smt.py:440`) [read]. So Theorems 4–5 check the search loop and candidate generation, not the meaning of formulas. Bounded: 212 formulas, 48 assignments [run]. `utils/feel.py` contains a second, textually near-identical copy of the Kleene evaluator (`utils/feel.py:31-102` vs `utils/smt.py:309-390`) rather than an independently derived one [read] |

### Inferences
- Items i, i-b and iv together mean there is no certification boundary: any JSON document that passes the weak hand validator and carries the string `"proved"` is executable. The fix is a runtime gate that validates against the schema, re-derives or verifies the proof bound to an IR hash, and refuses when refusals or review flags touch the table's rules.
- Item v is the same root cause as `SYMBOL_CONFLICT` and the plan's "symbol reconciliation" prerequisite: there is no canonical vocabulary. An input ontology/data model would replace name normalization with lookup.
- Item vi-b shows lowering has untested semantic paths; a mechanized semantics plus a differential test against an independent evaluator would have caught the range and scalar-`in` cases.

### Gaps
- I did not search real pipeline output for rules that exercise the range or scalar-`in` paths (the gitignored `pipeline-output/` was not inspected), so their real-world frequency is unknown.

---

## 10. Test suite

### Takeaway
The suite is large, fully offline and green: 1,565 tests in 64 test files passed in about 55 seconds, and the five runnable "machine-checked properties" hold. Coverage is strongest on pipeline plumbing and contracts; there are no tests of emitted-artifact semantics against the IR and none for the range lowering.

### Cited Findings
- Run: `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider` → exit code 0, 1,565 passes, 0 failures/skips, 54.9 s wall (22.1 s user) on Python 3.14.4 / pytest 9.1.1; one deprecation warning (PyPDF2) [run].
- Size: 64 `tests/test_*.py` files, 16,080 lines (including `conftest.py`), 930 `def test_` functions expanding to 1,565 collected cases [run].
- `proofs/check_properties.py` → "ALL PROPERTIES HOLD" (Theorems 1–5) [run].
- CI runs `scripts/validate_config.py` then `coverage run -m pytest -q` on Python 3.11 — `.github/workflows/ci.yml` [read]. Coverage is configured for `utils` only (`.coveragerc`) [read]; I did not run a coverage measurement.
- Tests need no API key: `tests/conftest.py` pins config to `config.example.json`; the end-to-end test uses deliberately invalid provider keys and `tmp_path` — `tests/conftest.py:14-20`, `tests/test_pipeline_end_to_end.py:105-112` [read].
- Compiler-related test files and case counts [run: collect-only]: `test_lexec_ir.py` 9, `test_lexec_compile.py` 3, `test_feel.py` 7, `test_feel_properties.py` 8, `test_feel_expression.py` 5, `test_hit_policy_proofs.py` 10, `test_smt_queries.py` 13, `test_rule_gating.py` 6, `test_rule_dependencies.py` 30, `test_regdelta_engine.py` 14, `test_regdelta_tier1_fixtures.py` 3, `test_semantic_rule_comparison.py` 6, `test_compare_policies.py` 6, `test_executable_models.py` 5.
- The slowest tests are the end-to-end tail-stage fixtures (~2 s each) — pytest `--durations` output [run].
- Not tested: no test references `in_binned_range`; no test compares DMN output with IR evaluation; `test_executable_models.py` checks structure and FEEL text of single predicates [run: grep; test names read].
- The semantics document refers to an "independent lowering oracle" (`docs/ir-semantics-v1.md:142`); grep for "oracle" in tests matches only the gating-oracle tests (`tests/test_rule_gating.py`, `tests/test_rule_dependencies.py`) [run].

### Inferences
- The test culture (property-style enumeration, fail-closed assertions, fixtures with hand labels) is a good base for differential testing of a new solver backend and for regression-testing a mechanized semantics against the Python evaluator.

### Gaps
- Line/branch coverage numbers were not measured.

---

## 11. Distance of each required capability, and what to keep vs. rewrite

### Takeaway
The repository is a sound *front end and audit spine* for the target compiler (extraction, provenance, fail-closed lowering, refusal ledger, query protocol, diff reporting) but none of the six formal capabilities is met today; capabilities 2 and 5 have no implementation at all, and capabilities 1, 3, 4 and 6 exist only in partial, non-formal form.

### Cited Findings

**Capability status** (each row summarises findings cited in the sections above)

| # | Required capability | Status today | Main evidence |
|---|---|---|---|
| 1 | IR formally well-defined and checked | Partial. Versioned JSON Schema + prose semantics + Python evaluator; no mechanized semantics; the runtime validator is weaker than the schema and does no type checking; table "proofs" are vacuous or `unknown` on real fixtures | §2, §4, §9 iv |
| 2 | IR-to-code translation formally checked | Absent. No backend consumes the IR; DMN is emitted from the pre-IR graph with different semantics; no equivalence check of any kind | §3, §9 ii; `plan/README.md:13-17` |
| 3 | Formal contradiction detection | Mostly absent. A finite-domain conflict query exists but is unused and cannot handle numbers; pipeline conflicts are LLM-judged; agent_04's check is a placeholder; modality is not evaluated | §5 |
| 4 | Ambiguity detection surfaced for review | Weak. Generic review flags and routes; no model of alternative readings; flags can be overwritten; review does not gate outputs; no feedback channel | §6 |
| 5 | Formal equivalence/difference of two policy versions | Absent. Diff is structural JSON equality on ID/citation-aligned pairs plus scenario replay; bounded equivalence is planned only | §7 |
| 6 | Domain-agnostic operation | Partial. Prompt packs per domain, but hard-coded domain list, five-name scope allowlist in the IR, mortgage examples in non-overridable prompts; ontology and data model are outputs, not inputs | §1; `ARCHITECTURE.md:1034-1053` |

**Components that are a sound foundation** (keep, harden)
- Fail-closed lowering discipline: whole-rule-or-refusal, stable refusal codes, the consumed/ignored field ledger — `utils/lexec_ir.py:30-92,474-637`.
- The IR envelope and JSON Schema as an exchange format (versioned, closed, provenance on every node) — `plan/lexec-ir-v1.schema.json`.
- Explicit three-valued semantics and the prose semantics document as the starting specification for mechanization — `docs/ir-semantics-v1.md`, `utils/feel.py:31-102`.
- The solver query protocol: query kinds, `sat/unsat/unknown/timeout`, witnesses, query hashes, "unknown never becomes a pass" — `utils/smt.py:447-535`, `docs/smt-query-protocol.md`.
- Deterministic relation derivation with per-kind acceptance conditions and the injected-oracle pattern — `utils/rule_dependencies.py`, `utils/rule_gating.py`.
- RegDelta reporting layer: change taxonomy, impact propagation, witness records, refused/unresolved statuses, hand-labelled fixtures — `utils/semantic_diff.py`, `utils/impact_propagation.py`, `utils/regdelta_engine.py`, `fixtures/regdelta/`.
- Provenance and grounding spine (field-level evidence, claim verification) and the readiness gates — `utils/rule_contract.py`, `utils/kg_readiness.py`, agent_09.
- LinkML information-model tooling, reusable for *validating a supplied* data model instead of only generating one — `utils/linkml_schema.py`, `utils/information_model.py`.
- The offline test suite and fixture discipline — `tests/`, `proofs/`.

**Components that need replacement or major rework**
- Solver engine: the brute-force enumerator (`utils/smt.py:274-444`) cannot decide numeric queries; replace behind the existing protocol.
- Proofs: `proofs/_prover.py` checks the enumerator against its own evaluator; no artifact proves lowering or backend correctness.
- Certification boundary: `evaluate_ir` trusts a status string and ignores refusals/review flags (`utils/feel.py:176-200`); `validate_ir` must be at least as strict as the schema and must type-check.
- All code generation: `utils/executable_models.py` and `utils/semantic_artifacts.py` project the v2 graph and change semantics; backends must be rebuilt on the IR.
- Symbol handling: per-rule LLM-declared variables, `_safe_identifier` normalization, post-hoc `SYMBOL_CONFLICT` (`utils/lexec_ir.py:129-134,641-668`); needs a declared vocabulary resolved at extraction time.
- Scope: the hard-coded allowlist (`utils/lexec_ir.py:393-403`).
- IR expressiveness for real policies: arithmetic, dates/durations, exception outcomes, rule precedence, cross-rule chaining, and an evaluated notion of modality are all refused or inert today (§2).
- Membership and range lowering (§9 vi, vi-b).
- Contradiction and ambiguity handling in agents 04/07/08 (placeholder or LLM-adjudicated, with LLM rewrites not gated by a human).
- Version alignment by ID/citation and structural diff as the *decision* procedure (keep as reporting).
- Domain plumbing: `DOMAINS` list, mortgage examples in `prompts/rule_contract_v2.txt`, mortgage-shaped citation regex and type-name patterns.

### Inferences
- The shortest credible path that reuses the most code: (a) make ontology + data model inputs and resolve every rule variable against them at stage 03/05, which removes most `SYMBOL_CONFLICT`/`UNREPRESENTABLE_SCOPE` refusals and gives two versions a shared symbol table; (b) put Z3 behind the existing query protocol, which turns table proofs, conflict, coverage and equivalence queries from `unknown` into decisions for linear arithmetic; (c) add the missing runtime certification gate; (d) only then formalize the (still small) IR semantics in a proof assistant and prove one backend against it.
- Extending the IR toward Catala-style prioritized defaults is where the design decision lies: the current `defeater_or` exception reading with no alternate outcome and no precedence cannot express "rule B overrides rule A", and the code refuses exactly those constructs today.
- Expect the proportion of real policy text that reaches a formally checked artifact to stay well below 100% for some time: on the one statute tried, every arithmetic-bearing rule was refused, and on mobile privacy 70 of 88 fixture rules are refused today. The refusal ledger is the mechanism that makes that honest.

### Gaps
- No estimate of effort is offered; the repo contains no data to ground one.
- Whether the owner intends DMN to remain a first-class target or become one backend among several is a design decision the repo does not settle (the docs treat DMN as a "review projection").
