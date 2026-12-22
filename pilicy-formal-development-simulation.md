# Policy management, formal verification and simulation

**Engineering plan · 22 December 2026 · reviewed against [`aad5ae7`](https://github.com/rrahimi-uci/policy-logic-forge/tree/aad5ae7406907a0ed1583c93e77945b4e24d8586)**

## Recommendation

Build a workbench around one question a policy owner can answer before approving a change. **Which cases change, why, and what evidence supports each answer?** Keep the existing extraction pipeline. Give its knowledge graph a review and version history. Compile the reviewed decisions once into a typed intermediate representation (IR), then generate Catala for execution and solver queries for verification from that same IR. Keep the Python evaluator as a separate reference implementation.

Start with one small, complete policy. An analyst changes a training award threshold from ten sessions to eight. The workbench should show two newly qualifying cases in a 52-case test domain, explain the effect on badges, show why a hold still overrides an award, and refuse to publish a version that loses the hold. The analyst can then replay the old version with the original inputs. That demonstration exercises the whole product without relying on private documents.

**Decision for the first milestone.** Proceed with an offline CLI, immutable files and a local report. Defer a hosted service, a graph database and automated operational decisions. Today even the successful fixture comparisons cannot tell a user whether a policy is in force for a particular case. Resolve that distinction before building a UI around the answers.

| Reader | Start here |
| --- | --- |
| Policy owner | [Worked policy](#1-a-policy-change-from-text-to-cases) · [Review and publication](#4-manage-a-policy-through-its-lifetime) · [Simulation](#7-run-and-explain-simulations) |
| Engineer | [Repository findings](#2-what-the-repository-does-today) · [Architecture](#3-architecture-and-ownership-of-meaning) · [Catala](#5-compile-reviewed-decisions-to-catala) |
| Verifier or release reviewer | [Proof obligations](#6-verify-the-policy-and-check-the-translation) · [Delivery gates](#8-delivery-plan-and-stop-conditions) · [Reproduction](#9-reproduce-the-review) |

## 1. A policy change from text to cases

### The source and its interpretation

Use this **invented** policy as a public fixture. Keep each clause, its independently written expected outcomes and the approved graph in version control. In a real policy the source remains authoritative, and a person must confirm how each clause was formalized.

| Clause | Workshop policy A | Reviewed interpretation |
| --- | --- | --- |
| §1 | The North workshop counts completed sessions in a twelve-session course. | Select North and the applicable course version. Accept integer counts from 0 through 12. |
| §2 | Active members with at least ten completed sessions receive 100 points. Everyone else receives zero. | Both the threshold and the fallback are explicit. |
| §3 | A hold overrides the award and sets points to zero. | A hold supplies an alternate value. Preserve its reason even when the member would already receive zero. |
| §4 | Issue a badge exactly when points are positive. | Read the computed points. The caller cannot supply a badge or points. |

B replaces “ten” with “eight” in §2. For a side-by-side experiment, hold the site, course, case facts and interpretation of §§1, 3 and 4 fixed. Explicitly select A and B as hypothetical alternatives. Effective-date selection is a separate test.

**Graph view.** §2 defines the award and its fallback, §3 overrides the award, and §4 consumes its output. Each statement points back to one or more immutable source spans. A click on the badge should follow `badge ← §4 ← points ← §2 or §3` and show the exact values used.

For example, this is the proposed graph fragment for one version. The IDs after `@` identify the revision. `award` owns the single output `points` even though it has multiple contributing rules.

```text
award@A      -- supported_by --> clause-2@A
award@A      -- reads --------> member.active, course.completed_sessions
hold-rule@A  -- supported_by --> clause-3@A
hold-rule@A  -- reads --------> member.hold
hold-rule@A  -- overrides ----> award@A
award@A      -- writes -------> award.points
badge@A      -- supported_by --> clause-4@A
badge@A      -- reads --------> award.points
badge@A      -- writes -------> award.badge
```

**Executable view.** For threshold `t`, normalize to these five disjoint rule branches within their respective decisions. The repeated zero has distinct explanations.

| Rule | Guard on complete, in-scope facts | Assignment |
| --- | --- | --- |
| H | hold | points = 0 |
| E | no hold AND active AND sessions ≥ t | points = 100 |
| D | no hold AND (inactive OR sessions < t) | points = 0 |
| B1 | points > 0 | badge = true |
| B0 | points = 0 | badge = false |

The domain of reachable points is {0, 100}. Prove that fact before using it to establish that B0 and B1 cover every reachable case. Validate all required inputs before evaluation. Missing membership data must never select the fallback.

### What changed

For each of the 13 possible session counts there are two membership states and two hold states. With North and the course fixed, **52** complete inputs cover this model. These counts describe a test space, with no inference about actual attendance.

| Active | Hold | Sessions | A · points, badge | B · points, badge | Why |
| --- | --- | ---: | --- | --- | --- |
| Yes | No | 7 | 0, false | 0, false | Below both thresholds |
| Yes | No | 8 | 0, false | 100, true | First changed input |
| Yes | No | 9 | 0, false | 100, true | Last changed input |
| Yes | No | 10 | 100, true | 100, true | Both inclusive thresholds met |
| Yes | Yes | 10 | 0, false | 0, false | §3 overrides §2 |
| No | No | 9 | 0, false | 0, false | Membership requirement remains |

**Measured in an isolated review exercise.** I constructed the five v2 rules by hand for each version. [`compile_and_prove`](utils/lexec_compile.py) lowered 5/5 and marked both tables `unknown` in each version. The current lowerer represents numbers as reals. A temporary loop called [`evaluate_rule_for_diff`](utils/regdelta_engine.py) on the points rules, passed the winning points to the badge rules and checked exactly one match at each step. All 104 evaluations agreed with the expected formula. A separate, hand-written Z3 model also agreed on all 104 point values and established that the changed region is exactly **active AND no hold AND 8 ≤ sessions < 10**. Awards rose from 3/52 to 5/52. [Reproduction details](#9-reproduce-the-review) distinguish these checks from product capabilities.

The loop supplied the scheduling logic. No text extractor, Catala compiler or automatic IR-to-solver translation ran in that exercise. The first end-to-end milestone must remove those manual shortcuts and retain the same answers.

## 2. What the repository does today

### Follow the actual execution paths

| Path reviewed | What to reuse | Consequence for the new engine |
| --- | --- | --- |
| [Orchestration](cli/extract.py), [v2 contract](utils/rule_contract.py), [citations](utils/citations.py) | Agents 01–06 organize sources, extract entities and rules, validate, merge and optimize a graph. | Preserve raw and optimized revisions plus merge history. A clause inventory is needed to catch text that never produced a rule. |
| [Readiness](agents/agent_07_executable_readiness.py), [repair](agents/agent_08_readiness_remediator.py), [grounding](agents/agent_09_grounding_verifier.py) | Rechecks, claim evidence, readiness issues, [review routes](utils/semantic_routing.py). The orchestrator accepts particular review-only exits and continues. | A complete extraction run can contain unresolved claims. Preserve the flags through every projection and require a separate release decision. |
| [Relations](utils/rule_dependencies.py), [gating oracle](utils/rule_gating.py), [DAGs](utils/dag_builder.py) | Fact registry, directed dataflow, stronger gating evidence, potential conflicts, associations and graph partitioning. | Covering every graph rule says nothing about missing clauses. Condensing a cycle for display gives no evaluation order within it. A required value alone does not establish which producer supplied it. |
| [Agent 11](agents/agent_11_executable_model_generator.py), [model exporters](utils/executable_models.py) | Graph-based DMN, BPMN, CMMN and vocabulary artifacts plus a separate LExec compilation report and proof records. | `_lower_and_prove` catches compilation exceptions so exports can continue. DMN rows are built directly from flat predicates. Keep these files as review views. Never obtain the simulation program from them. |
| [LExec](utils/lexec_ir.py), [schema](plan/lexec-ir-v1.schema.json), [semantics](docs/ir-semantics-v1.md) | Whole-rule lowering or typed refusal, evidence spans, ignored-field ledger, three-valued formulas, defeaters and assignment effects. | A refusal disappears from the executable rule list. Review flags are ledger entries. Alternate exception effects are refused. Grouping by output signature and hit policy can miss writers sharing only one output. |
| [Bounded queries](utils/smt.py), [reference evaluator](utils/feel.py) | Query identities, witnesses, diagnostics and a single-table evaluator. | Finite enumeration has a default 10,000-assignment budget. The evaluator requires a selected table and trusts its stored proof status. It cannot resolve runtime jurisdiction, parties, effective dates or version metadata. |
| [Business model](utils/information_model.py), [LinkML](utils/linkml_schema.py), [report](agents/agent_13_business_knowledge_report.py) | Generated vocabulary, catalogs, validations and self-contained reports. | Agent 12 runs after compilation. Promote a reviewed subset to versioned input for the next build. Keep newly inferred types as proposals. |
| [Comparison CLI](cli/compare_policies.py), [alignment](utils/rule_alignment.py), [diff](utils/semantic_diff.py), [impact](utils/impact_propagation.py) | Exact IDs, unique citation candidates, structural changes, potential downstream impact and optional semantic review suggestions. | The CLI supplies no scenarios. [RegDelta](utils/regdelta_engine.py) can replay individual rules against selected snapshots. It bypasses contextual metadata by design and does not execute the entire dependency graph. |

### Current measurements on committed fixtures

I ran both sides of each [Tier 1 fixture](fixtures/regdelta) at the reviewed commit. Old and new had the same counts within each row. The last column uses the first scenario's inputs against **each table** in the old graph, one explicit table ID at a time.

| Fixture | Lowered / source rules | Refused | Lowered with review flag | Table proof records | Reference table results |
| --- | ---: | ---: | ---: | --- | --- |
| [Mortgage](fixtures/regdelta/mortgage_tier1) | 47/65 | 18 | 17/47 | 46 singleton UNIQUE proved, 1 COLLECT unknown | 46 unknown, 1 refused |
| [Mobile privacy](fixtures/regdelta/mobile_tier1) | 18/88 | 70 | 1/18 | 16 singleton UNIQUE proved, 1 two-rule UNIQUE refused | 16 unknown, 1 refused |

- Every lowered rule in both old fixtures carried contextual metadata. Across the two fixtures **0/64 tables returned a decision** on this probe. A singleton has no pair to test for overlap. Its proof does not establish coverage, source fidelity or applicability.
- Of the 47 lowered mortgage rules, 15 had failed grounding. All 18 lowered mobile rules lacked a grounding status. These counts can overlap review flags. Ten of 18 mortgage refusals were symbol conflicts. Unsupported scope accounted for 49/70 mobile refusals. Resolving context and vocabulary has immediate value.
- [Fixture replay tests](tests/test_regdelta_tier1_fixtures.py) passed 16 mortgage expectations across 9 cases and 7 mobile expectations across 7 cases. Each suite yielded two rule-change witnesses. Some mortgage expectations check downstream review status. This is a different question from returning an in-force decision.
- The [stored mortgage summary](results/aggregates/regdelta/mortgage_tier1.json) records 45 lowered and 20 refused. I replayed historical lowerers on unchanged input. [`333b3be`](https://github.com/rrahimi-uci/policy-logic-forge/commit/333b3be2c106f07616314b87ec4a75b813fe91e5) classified `applicability_scope_legacy` as audit metadata. Two previous `UNCLASSIFIED_FIELD` refusals then lowered. Preserve old results with their compiler revision.
- The [Tier 2 script](scripts/compare_tier2_extraction.py) recovered 3/3 edited values by citation. One citation has three candidate rules. Value presence does not establish a unique rule mapping or equivalent behavior.
- [The property runner](proofs/check_properties.py) ran five checks. Three concern business types. Two compare the finite evaluator and search over 212 formulas and 48 assignments, sharing the formula evaluator. The sixth property described in [the README](proofs/README.md) is outside that runner.

### Failures to reproduce before building on this code

These are small, local probes of the current implementation. Each should become a regression test. They are more important to the first release than raising the number of rules that compile.

| Priority | Reproduced observation | Required behavior |
| --- | --- | --- |
| Blocker | In [`prove_table`](utils/smt.py), two ANY rules have guard `x == x` for Boolean x. One writes `y = x`, the other `y = false`. The first overlap at false agrees, so the proof says `proved`. At true, [`evaluate_ir`](utils/feel.py) returns `ANY_OUTPUT_CONFLICT`. | Search directly for **any differing outputs under overlap**. Quarantine ANY until the test returns the conflicting witness. |
| Blocker | On [the compiler test rule](tests/test_lexec_compile.py), setting failed grounding and review required, then including a second refused rule, still yielded a match at 81. Adding a defeating exception changed a match to no match without changing the table query hash. | Require complete evidence for the decision and bind verification to its entire meaning. A copied status string is insufficient. |
| Blocker | Replacing a Boolean assignment with a real literal 123 passed both schema and runtime validation and returned 123. | Type-check operators, references, assignments, units, domains and outputs independently of structural validation. |
| High | A second rule copied `pmi_required` via an outcome `variable_reference`. The lowered effect read the symbol while [`rule_reads`](utils/rule_dependencies.py) missed it and `derive_dataflow` returned no edge. | Reconcile all typed reads and writes, including effect operands, with graph edges before scheduling or invalidating evidence. |
| High | A threshold edit from 80 to 78 with a renamed ID and a unique shared citation aligned and classified as changed. Replay at 79 returned an empty `rule_results` map because it looked up one ID on both sides. | Resolve each side through the approved mapping. Return an explicit status for every requested target, even if only one side compiled. |

## 3. Architecture and ownership of meaning

```mermaid
flowchart TD
    S["Sources and clause inventory"] --> X["Agents 01–09 · extract and check evidence"]
    V["Reviewed vocabulary and scope"] --> X
    X --> R["Review interpretations and record edits"]
    R --> G["Freeze graph and vocabulary revision"]
    G --> P["Agents 10–13 · existing review artifacts"]
    G --> L["Compile typed LExec decisions"]
    L --> E["Python reference evaluator"]
    L --> C["Catala and source map"]
    L --> F["Formal checks and witnesses"]
    E --> T["Compare executions on cases and witnesses"]
    C --> T
    F --> T
    T --> Q{"Evidence complete and owner approved?"}
    Q -->|No| H["Return findings to the editor"]
    Q -->|Yes| B["Publish immutable bundle"]
    B --> U["Select version · simulate · explain · replay"]
    classDef human fill:#fff3d6,stroke:#986800,color:#382800
    classDef formal fill:#e9f3ff,stroke:#356594,color:#102a43
    classDef release fill:#e6f6ec,stroke:#237a47,color:#10472b
    class R,Q,H human
    class L,E,C,F,T formal
    class B,U release
```

Three artifacts answer different questions. **Source and review records** explain why a reading was selected. **The graph** records which concepts, clauses, actors, facts, rules and versions are related. **The typed decision module** specifies how to compute results. Catala and the solver are sibling consumers. A direct text-to-Catala generator would give reviewers a second reading to reconcile. Independent generation can still help find disagreements during review.

### Graph and vocabulary contract

Extend the current JSON graph using a separately versioned envelope. Keep the existing v2 reader. A stable logical ID survives edits, a revision ID identifies one immutable version, and a source ID identifies the exact document bytes. A source section number, generated variable name or positional `table_1` is an alias.

| Record | Required information and links |
| --- | --- |
| Policy, revision, source, clause | Owner, authority, scope, dates, parent, document digest, extraction run, page or section, offset convention, exact span and excerpt digest. Keep separate byte and normalized-text coordinates with a reversible map where possible. |
| Concept, entity, fact | Qualified `fact_id`, aliases, subject binding, role, type, allowed values, unit, scale, missingness, evidence and dictionary revision. Distinguish two people's ages even if the local name is identical. |
| Rule, predicate, effect, decision | `supported_by`, `reads`, `writes`, `in_scope`, `defeats`, `overrides`, explicit fallback, decision owner and required outputs. Keep predicate trees and precedence, with source evidence on each edge. |
| Relation, interpretation, finding | Source and target revisions, kind, derivation, proof or review reference, reviewer, rationale and disposition. Associations and possible conflicts are useful for review only. |
| Case, run, verification result | Pinned bundle, case reference, trace, expected and observed result, witness and obligation IDs. Store case payloads separately from the shared policy graph. |

1. **Account for every clause.** Index the source before extraction, including definitions, tables, cross-references, exceptions and amendments. Map each clause to one or more candidate rules, a reviewed exclusion with reason, or an unresolved item. Preserve many-to-many links through splitting and deduplication. A missing page, ambiguous cross-reference or synthetic span blocks the affected scope.
2. **Resolve identities before lowering.** Extend [`build_fact_registry`](utils/rule_dependencies.py) and load a reviewed LinkML profile for each domain. Resolve names to stable IDs and subject keys. Reject collisions such as `foo-bar` and `foo_bar`, incompatible units and order-dependent type selection. Require an explicit conversion for percentage points versus ratios. Keep extraction suggestions separate from approved vocabulary.
3. **Rebuild dependencies from typed expressions.** Include scope predicates, guards, exceptions, referenced outputs and defaults. Check that every derived fact has one decision producing it. Group all competing writers, even across different output signatures. Reject cycles, self-reads without defined input state, missing producers and unresolved precedence. Recompute after every material edit.
4. **Close the target before certification.** Starting at the requested outputs, collect upstream decisions, all alternative writers, applicable overrides, definitions and referenced clauses. Include refusals from the pre-lowering graph. If unclassified material could affect the target, block it. An independent target can proceed only with a reviewed boundary and evidence of separation. For the first release require the entire small policy to close.

Keep graph snapshots as canonical JSON plus rebuildable indexes. The first queries should answer “Which clauses write this fact?”, “Which cases used this exception?” and “Which decisions need rechecking after this amendment?” Add a database projection when measured lookup or concurrent editing needs justify it. The release must remain replayable from files alone.

## 4. Manage a policy through its lifetime

### Author, review, verify and publish

| State | Actor and action | Exit evidence |
| --- | --- | --- |
| Draft | Author imports a document, registers its authority, dates and intended decisions, or forks a published revision. | Immutable source manifest, parent version and clause inventory. |
| In review | Analyst inspects source, graph and proposed rules side by side. Resolve terms, add missed rules, split or merge candidates, edit predicates, attach examples and challenge exceptions. | Every clause accounted for, alternative readings dispositioned, named reviewer and evidence for each material interpretation. |
| Verified candidate | Compiler validates the closed module, produces Catala and runs obligations, regressions and version comparisons. | Complete evidence package. A failed or inconclusive required check returns the candidate to review. |
| Approved | Policy owner reviews the source diff, changed cases, unchanged guarantees, residual limitations and reviewer decisions. | Approval names the exact candidate digest, decision scope and effective interval. The author cannot approve their own change in the proposed workflow. |
| Published | Release manager records activation in the registry. Select by scope and effective dates. | Atomic catalog update, immutable bundle and reproducible example run. A future-dated version can be published before it applies. |
| Superseded, retired or withdrawn | Owner records replacement or withdrawal, reason and time. | Historical records remain replayable. Withdrawn versions are excluded from normal selection. |

**Editing is explicit.** Record each correction as an event with actor, time, parent digest, stable target ID, old and new value, rationale, source references and affected cases. Reject stale edits against a changed parent. Never clear evidence failures by editing `requires_review`. Re-run affected contract, grounding and dependency checks. The [claim classifier](utils/claim_admission.py) can help identify decision-critical evidence. Add a specific Catala consumer contract and test it before using it for admission.

An ambiguous “after ten sessions” can produce readings `> 10` and `>= 10`. Generate the distinguishing case of an active member with ten sessions and no hold. Show both outcomes beside the source. Let the owner choose a reading with justification, request amended text or leave the decision unresolved. Keep both readings and the distinguishing case. [The research plan](research-plan.md) explores statistical selection among readings. That work can suggest review cases independently of the release gate.

**Time and authority are inputs.** Record both legal or business validity (`valid_from` inclusive, `valid_to` exclusive) and registry time (`recorded_at`, supersession and withdrawal events). Store the policy's calendar and time zone. Translate an inclusive source end date once, with an explicit test. A request supplies `as_of` and optionally `known_at` to distinguish a retrospective correction from what was known then. Match issuer, covered subject, role, jurisdiction or site, effective interval and applicable amendments. Separate an issuer or document title from geography. Resolve competing layers only through reviewed precedence. Missing context returns `unknown`, no applicable version returns `out_of_scope`, and unresolved competing versions return `conflict`. Never choose by latest file timestamp.

**Rollback.** Append a withdrawal and a new activation event for a previously approved bundle only if its validity still permits use. Otherwise suspend that scope and route to review. Retain the withdrawn bundle for authorized historical replay. Identify affected runs by bundle ID and queue full replays with a correction report. Never rewrite past traces.

### Persist the evidence

Use a local directory outside tracked sources for real documents, bundles and runs. Keep synthetic examples under a future `fixtures/policy_simulation/` directory. A proposed layout follows.

```text
policies/<policy-id>/
  events.jsonl                         review, approval and publication history
  revisions/<revision-id>/             sources, clause index, graph, dictionary, patches
  bundles/<bundle-digest>/
    manifest.json                      parents, file hashes, semantics and tool versions
    decision.json                      typed IR, decision interfaces and dependency order
    policy.catala_en                   generated program
    source-map.json                    clause ↔ fact ↔ rule ↔ IR node ↔ program location
    checks/                            queries, assumptions, results, witnesses, replay
    cases/                             approved synthetic regressions and expected answers
runs/<run-id>/                         request digest, selected bundle, results and trace
```

Compute a semantic digest before checking, covering normalized decisions, context, domains, mapping, dependencies, defaults, exception order and the semantics version. Bind each query to that digest, property, solver build, options and budget. Compute the bundle digest over a canonical manifest of content hashes, including evidence and Catala toolchain identity. Exclude the digest itself and subsequent approvals to avoid circular hashes. Store approvals separately against that digest. Validate contents, authority and current publication state on load. Hashes detect drift. Only an authenticated approval record authorizes a release.

Publish from a fresh staging directory after all checks finish, with a single writer and atomic catalog replacement. Equal build inputs must reproduce the semantic digest and generated source. Keep run timestamps and other incidental metadata out of that identity. Changed source, dictionary, mappings, semantics, compiler or toolchain invalidates affected evidence and approval. Rebuild the full pilot on each change.

## 5. Compile reviewed decisions to Catala

### A small first language

Introduce a new version of the [LExec contract](plan/lexec-ir-v1.schema.json) alongside v1. Validate the JSON shape, references, static types, units, allowed literals, operator signatures, effect targets and decision dependencies. Give each decision declared inputs, outputs, totality, admissible domain and a result type. Refuse unknown or unsupported semantics with the source location and the next review action. Old runs remain readable as historical analyses.

| Construct | First release | Later, behind separate conformance tests |
| --- | --- | --- |
| Facts | Required Booleans, declared bounded integers and closed enumerations. Exact comparisons, finite membership, AND, OR and NOT. | Scaled decimals, money, percentages, calendars and duration arithmetic with explicit rounding and boundary rules. |
| Scope | Reviewed version and context selection plus typed scope guards. Distinguish missing, outside scope and false. | Multiple interacting authorities, subpopulations and temporal conditions within rules. |
| Decisions | Acyclic, deterministic assignments. Disjoint UNIQUE branches or a reviewed base and override chain reducible to disjoint branches. Explicit fallback for total outputs. | ANY after fixing its proof, multiple independent exceptions with proven conflict resolution, separately specified aggregation. |
| Missing data | Validate the full input contract. Missing required facts stop at `unknown` before Catala. Reject wrong types, non-integer counts and out-of-domain values. | Optional facts with explicit presence and null tags. Preserve three-valued truth tables and separate absence from an explicit null test. |
| Unsupported | Reject unbounded free text, arbitrary code, inferred priorities, circular dependencies, COLLECT, open-ended duties and workflows. | Model obligations, permissions, prohibitions, deadlines and violations only after defining actor, action, time and evidence of performance. |

A v1 exception **defeats** a rule. Preserve that by suppressing the branch. An override **provides a replacement result** and needs its own supported rule and explicit priority. Neither case authorizes inventing a fallback. In Catala, overlapping definitions require disambiguation, and a missing applicable definition can raise an error. Use the [Catala exception semantics](https://book.catala-lang.org/en/2-2-conditionals-exceptions.html) and [definition syntax](https://book.catala-lang.org/en/5-4-definitions-exceptions.html) as the target contract.

### A generated program a reviewer can read

For the workshop, resolve `course.completed_sessions` to the bounded integer input `sessions`. Encode §2 as a typed comparison of that fact with a count literal, joined with `member.active`. Both the emitted guard and the solver term refer to this comparison by ID. The closure of `badge` includes §3 via the override edge to §2, even though §4 never mentions a hold. This is why traversing only ordinary input dependencies would be insufficient.

Generate deterministic English Catala source from typed nodes. Give identifiers a stable, collision-checked mapping, escape all displayed source text and keep raw documents outside code blocks. Emit one public entry scope per decision family. Map each declaration, guard, default, override and returned fact to the graph and clause revisions. The example below sketches A after validating North, course, input presence and bounds. It is a proposed output, **pending a real compiler run**.

````text
# North workshop awards

```catala-metadata
declaration scope WorkshopAward:
  input active content boolean
  input sessions content integer
  input hold content boolean
  output points content integer
  output badge content boolean
```

## Section 2. Award and fallback

```catala
scope WorkshopAward:
  label base_award definition points equals
    if active and (sessions >= 10) then 100 else 0
```

## Section 3. Hold

```catala
scope WorkshopAward:
  exception base_award
  definition points under condition hold
  consequence equals 0
```

## Section 4. Badge

```catala
scope WorkshopAward:
  definition badge equals (points > 0)
```
````

Preserve the reviewed priority tree for readable emission and independently compute disjoint effective guards for checking. When no tree exists, emit validated disjoint definitions. For partial decisions encode explicit result variants such as `NoMatch` and `Decided(value)`, or refuse compilation until supported. A missing value, an error and a zero award must remain distinguishable. Do not let Catala's implicit false value for a `condition` erase an unknown fact.

### Toolchain acceptance test

Start with [Catala 1.3.0](https://github.com/CatalaLang/catala/releases/tag/1.3.0) as a candidate pin. Record the exact compiler, Clerk, runtime and image versions after passing the following experiment. Use [Clerk's commands](https://book.catala-lang.org/en/6-2-commands-workflow.html), [JSON interface](https://book.catala-lang.org/en/5-8-3-json-support.html) and [assertion tests](https://book.catala-lang.org/en/3-3-0-test-ci.html).

```sh
clerk typecheck policy.catala_en
clerk run policy.catala_en --scope=WorkshopAward --input case.json --output-format json
clerk test
```

For this test, `case.json` contains only `{"active":true,"sessions":9,"hold":false}`. Expect zero points and no badge in A. Generate public, input-free `#[test]` scopes with assertions for independently reviewed examples. Require a nonzero expected test count. Run all 52 cases on each version through the interpreter, capture typed results and compare with the reference. Confirm a deliberately wrong assertion fails. Test invalid inputs, missing definitions and conflicting branches. Capture line maps and diagnostics so errors lead back to clauses.

Use Clerk in an isolated, resource-limited worker with a fixed argument list, no model credentials or network, and only the generated files. Never execute source pasted into the policy text. Start with the interpreter. Consider generated Python for batches only if benchmarks justify it and [backend tests](https://book.catala-lang.org/en/3-3-0-test-ci.html) agree on every regression and witness. A missing tool, timeout or malformed response blocks the run. Never silently switch runtimes.

## 6. Verify the policy and check the translation

**What a result means.** Review establishes the interpretation for a named scope. Schema and type validation establish structural properties. Exhaustive enumeration establishes a property over the exact finite inputs enumerated. A solver establishes a result about its encoded formula under recorded assumptions. Agreement on sampled examples gives test evidence. None establishes that a model captured every intended meaning in prose. Catala's own [compiler formalization](https://github.com/CatalaLang/catala/blob/master/doc/formalization/README.md) covers a specific translation and does not cover this proposed graph-to-Catala emitter.

### Obligations per decision and revision

Retain the [existing query interface](docs/smt-query-protocol.md) and finite enumerator as a cross-check. Add a versioned adapter for Z3 first. Keep raw solver statuses separate from the verdict for a property. Use Booleans, finite enums and integer linear arithmetic initially. Extend to exact rationals only with a specified representation in all runtimes.

Let `D` describe legal, **complete** external inputs and selected context. Define derived facts by the upstream program, never as unconstrained user inputs. Let `Aᵢ` be a rule's in-scope true guard after defeaters, and `Wᵢ` its effective winning guard after reviewed precedence. Let `Oᵢ` be its typed output record. Include only rules competing for a common decision, then check shared output facts across decisions as well.

| Question | Query or check | Required interpretation |
| --- | --- | --- |
| Is the model usable? | Satisfy D, each supported scope and each required antecedent. | Require a witness. An empty domain makes negative checks vacuous. |
| Can the rule win? | Satisfy D ∧ Wᵢ. Separately check D ∧ Aᵢ. | A possible raw match with no win is shadowed. Require an explanation or repair for unreachable behavior. |
| Does a total decision have gaps? | Satisfy D ∧ ¬(W₁ ∨ … ∨ Wₙ). | A witness is an uncovered case. For an intentional partial decision test its explicit no-match region. |
| Can incompatible rules win together? | For UNIQUE, satisfy D ∧ Wᵢ ∧ Wⱼ, i ≠ j. For ANY, add Oᵢ ≠ Oⱼ. Include definedness, types and shared targets. | Any witness violates the declared policy. Check all pairs or an equivalent combined formula. One agreeing overlap proves nothing about the rest. |
| Is a stated invariant violated? | Satisfy D ∧ (hold ∧ points > 0), or D ∧ (badge ≠ (points > 0)). | Any witness blocks release. Obtain invariants independently from the owner. |
| Does a proposed exception work? | Satisfy the base and exceptional guards together, check the intended winner and produce a case where the base survives. | Detect an unreachable exception or a lost override. Never infer priority from file order. |
| What changed? | Under an approved input/output mapping, satisfy D ∧ (observable(A) ≠ observable(B)). Compare applicability, result status, definedness and typed values. | A witness falsifies equivalence. Also query for any difference outside the approved change region and any missing change inside it. |

For version comparisons, define D over the union of relevant contexts and handle applicability on each side. Report domains added or removed separately. Restrict any equivalence claim to the common mapped domain. A renamed, split or merged fact with no approved mapping makes the comparison inconclusive. A difference in rationale with identical outputs belongs in a separate explanation diff.

For future partial inputs encode presence and truth separately. For example, a conjunction is known false if any operand is known false, and known true only if all are known true. A negation preserves unknown. A missing input cannot become evidence for an else branch. Check unknown propagation separately from completeness on D.

### Trust and failure handling

- **Before a query**, record decision closure, domain, property, formula, source map, solver version and budget. Preserve the [current status vocabulary](docs/smt-query-protocol.md) at its existing boundary. A satisfiable violation is a counterexample. An unsatisfiable violation supports the property only for the admitted model. Reachability expects the opposite polarity.
- **After a query**, replay a concrete witness on the reference implementation and Catala where the program is executable. A conflict that prevents building a program must instead reproduce as a blocked build with diagnostic evidence. Preserve the smallest reproducible case and turn it into a regression. A non-replaying witness is an encoder or runtime discrepancy requiring investigation.
- **At release**, reject unresolved source or mapping issues, stale hashes, missing obligations, `unknown`, `timeout`, refusals, unexplained test differences and tool errors. A solver result on the IR alone cannot verify generated Catala. For the pilot, require exhaustive equality of observable outputs over the finite domain. For larger domains label sampled parity explicitly and keep them in preview until a stronger translation check is accepted.
- **Test the verifier.** Independently write boundary cases and a small reference truth table. Mutate ≥ to >, drop the hold, reverse priority, misbind a unit, omit an edge, inject a stale proof and remove a case result. Record which layer detects each defect, false alarms on equivalent rewrites and missed defects. Add a second solver or mechanized semantics only for a measured remaining gap.

## 7. Run and explain simulations

### The analyst's workflow

1. **Select a policy and mode.** An as-of run resolves a published bundle from context. A what-if run pins a candidate or applies a typed patch to a draft fork. A comparison pins both versions and the mapping. Historical replay loads the saved bundle and original input snapshot. Show the mode on every page and export.
2. **Prepare cases.** Derive a form and JSON Schema from the reviewed external facts. Accept a named example, synthetic cohort or authorized local file. Generate boundary neighbors, each exception on and off, missing and invalid values, different scopes, date boundaries and reachable rule combinations. Include solver witnesses. Store origin and independently reviewed expectations separately from inputs.
3. **Evaluate.** Check admission, scope and inputs. Order decisions by typed fact dependencies, evaluate each once, then bind its outputs into a fresh case environment. Stop an affected path on unknown or conflict, with no tentative output sent downstream. Isolate cases and keep processing other valid cases. During the pilot run both runtimes and suppress a disputed answer.
4. **Explain.** Show input facts, conditions evaluated, rules that won or were defeated, facts written and consumed, and cited clauses. A deterministic trace explains why a rule did or did not fire. Link generated locations through the source map. If a trace is reconstructed by the reference evaluator, label it and check the resulting values against Catala.
5. **Compare and save.** Re-evaluate both complete programs on the same case IDs. Show changed outputs, newly applicable cases, lost coverage, changed reasons and unresolved cases. Promote a reviewed case to the regression suite. A simulation may produce a report or draft patch only. No workflow action, award, notification or publication follows from a run.

### Proposed CLI and case contract

Add a new `cli/policy.py` alongside the [extraction CLI](cli/extract.py) and [comparison CLI](cli/compare_policies.py). Keep the application functions callable from Python. These commands describe the intended interface and are **not available today**.

```sh
python cli/policy.py import --policy workshop --source workshop.txt --domain workshop
python cli/policy.py review --revision A --decisions review-A.json
python cli/policy.py build --revision A --target WorkshopAward
python cli/policy.py verify --bundle A.json --suite workshop.jsonl
python cli/policy.py simulate --policy workshop --as-of 2027-02-01 --cases north.jsonl
python cli/policy.py compare --base A.json --candidate B.json --cases workshop.jsonl
python cli/policy.py replay --run run-042
```

The example assumes the proposed domain profile is installed, A and B are built manifests, and an approved bundle is active for the as-of call. Review imports signed or otherwise authenticated dispositions. Publication is a separate, authorized operation. The comparison can use a verified candidate in preview. Persist immutable digests after resolving human-friendly names.

```json
{
  "case_id": "north-09",
  "context": {"site": "North", "course": "workshop", "as_of": "2027-02-01"},
  "inputs": {"active": true, "sessions": 9, "hold": false},
  "targets": ["points", "badge"]
}
```

A shortened expected comparison for this case follows. The full record also carries both bundle digests, mapping revision, input digest, mode, run ID, toolchain, trace location and source references.

```json
{
  "case_id": "north-09",
  "mode": "preview_compare",
  "base": {"status": "decided", "outputs": {"points": 0, "badge": false}, "rules": ["D", "B0"]},
  "candidate": {"status": "decided", "outputs": {"points": 100, "badge": true}, "rules": ["E", "B1"]},
  "changed_targets": ["points", "badge"],
  "reason": "Nine sessions meet the new minimum of eight in Section 2. The 100 points trigger the badge under Section 4."
}
```

Use one terminal result per requested **case × target × version**. `decided` includes zero and false. `no_match` means an admitted partial decision made no assignment. `out_of_scope` means the policy does not apply. `unknown` lists missing facts or context. `invalid_input` identifies contract violations. `review_required`, `conflict`, `unsupported` and `engine_error` include actionable diagnostics. Only `decided` carries a decision value. Preserve rule-level `defeated` in the trace. A run with any missing row fails reconciliation. An inconclusive comparison never increments the unchanged count.

### Use cases and acceptance examples

| User question | Experiment | Expected result |
| --- | --- | --- |
| Which version applies? | In a synthetic catalog, A ends and B starts on 1 February 2027. Run North at nine sessions on 31 January and 1 February. Repeat at another site, with a missing site and with overlapping active revisions. | A then B, outside scope, unknown, and conflict respectively. Historical replay still resolves the originally recorded version. |
| What single fact changes this answer? | Under B take seven sessions, active, no hold. Search permitted changes while holding membership and site fixed. | Eight sessions is the nearest qualifying count. With a fixed hold no count qualifies. Return the constraint and search bounds. |
| Did a downstream decision change? | Compare all 52 workshop cases while changing §2 alone. | Two points changes and two badge changes on the **same two cases**. Count 2/52 changed cases, 50/52 unchanged, 0 unresolved. |
| Did a data error trigger a default? | Remove `hold`, send 13 sessions, supply `points`, or corrupt a bundle. | Unknown for missing hold, invalid input for the next two, and blocked execution for bad integrity. No badge value. |
| What does the mortgage edit affect? | Replay [R-120-004](fixtures/regdelta/mortgage_tier1/scenarios.json) at 79% with the supplied scope and no alternate enhancement. Check 78%, 80% and above 80% too. | Snapshot rule changes from no match to insurance required exactly on (78%, 80%] with other guards fixed. R-120-003 remains unresolved. No match alone says nothing about an exemption. |
| Does a second domain behave consistently? | Replay the [mobile cases](fixtures/regdelta/mobile_tier1/scenarios.json) at age 19 for marketing and age 13 without prior consent for collection. | Both target rules move from no match to match. Keep this as snapshot evidence until scope and missing grounding are resolved. |
| Can a reviewer challenge an interpretation? | Change “at least eight” to “more than eight”, or delete the hold override. | Produce the eight-session boundary case or a held qualifying member. Link the source and the violated expectation. Refuse an unapproved change. |

A cohort report totals submitted, valid, decided, outside-scope and unresolved cases by version. Show transitions with a denominator, distinct affected cases, per-target deltas and named reasons. Separate synthetic coverage, operational volume and any weighted estimates. Require explicit weights and population assumptions for forecasts. Preserve a full-replay baseline before optimizing with [impact propagation](utils/impact_propagation.py). Test a renamed rule, additions, deletions, one-sided refusals and a changed intermediate fact whose final output stays the same.

## 8. Delivery plan and stop conditions

Deliver in independently reviewable PRs. The paths below describe proposed changes. Each phase has a usable output and an exit test.

| Order | Work and integration points | Exit test |
| --- | --- | --- |
| 0 · Record the baseline | Add `tests/test_policy_safety.py` and replay probes beside [existing proof tests](tests/test_hit_policy_proofs.py). Fix ANY, query identity, type validation, outcome reads and renamed replay. Add a strict admission function outside the legacy exporter. | All five failures in §2 caught. A changed exception invalidates old evidence. Existing 23 fixture expectations remain green. |
| 1 · Manage a small policy | Add `utils/policy_registry.py`, versioned graph and review schemas, a Workshop domain profile, owner-written examples and an approved graph fixture. Reuse [scope helpers](utils/scope.py), LinkML and the evidence pipeline. | Import A, fork B, review the change, reject stale edits and reconstruct both revisions. Missing clauses and unknown identities block promotion. |
| 2 · Execute the reference | Extend LExec with typed decisions, context and explicit overrides. Add `utils/decision_runtime.py`, `cli/policy.py` and a separate case schema. Freeze semantics before adding backends. | Reproduce all 104 workshop outcomes, the 2/52 delta and every negative case in §7. Reject cycles, undeclared writers and user-supplied derived values. |
| 3 · Generate Catala | Add `utils/catala_emit.py`, `utils/catala_runner.py`, a toolchain lock, source maps and real Clerk integration tests. | Type-check and run both generated programs. Compare every output on 104 runs, check every winning clause link and detect deliberate emitter mutations. If parity fails, keep reference-only previews. |
| 4 · Verify and explain | Add `utils/verification.py` and a Z3 adapter behind the existing query boundary. Feed counterexamples into simulation. Extend RegDelta with explicit case input, reviewed alignment and whole-decision replay. | All required checks conclusive. Witnesses replay or reproduce a blocked build. Prove the exact change region in the encoded model. Independent tests catch every seeded material defect. |
| 5 · Publish and rehearse | Add publication, withdrawal, historical replay and a local HTML report using Agent 13 patterns. Connect a fresh text import through Agents 01–09 to the same review flow. | A reviewer can go from text to a trace, approve a digest, select across a date boundary, withdraw it and reproduce a past run. Report all differences between new extraction and the approved fixture. |
| 6 · Expand deliberately | Add one reviewed mortgage decision, then one mobile decision. Extend domain bindings and numeric semantics separately. Build a UI only after observing where reviewers spend time. | Each new target has complete provenance, a closed dependency graph, an independent case suite, a documented proof domain and an explicit limit on deployment. Otherwise retain snapshot analysis only. |

**Parallel work after phase 2.** Catala and solver adapters can use the same frozen interfaces. Keep their implementations separate so agreement tests can expose translation defects. A hand-authored Catala spike can start in phase 1 to test the toolchain before committing to an emitter.

**First release gate.** Run the [existing Python CI](.github/workflows/ci.yml) unchanged and add dedicated pinned solver and Catala jobs for the new path. Keep deterministic tests provider-free with recorded synthetic extraction inputs. For the separate live extraction exercise, compare the imported graph with the human-authored workshop fixture clause by clause. Count missed and spurious rules, wrong conditions, lost exceptions, missing evidence and reviewer corrections. Re-run the suite on both the raw and corrected versions and report their differences. Treat missing dependencies or skipped integration tests as incomplete evidence. No published decision should depend on model availability at runtime.

**Operating envelope.** Start with a single local editor and full rebuilds. Benchmark 1, 100 and 10,000 synthetic cases, recording cold build time, warm cases per second, p95 latency, peak memory, solver timeouts, failed mappings and review minutes per clause. Separate solver build cost from case execution. Only introduce a worker pool, persistent index or generated runtime after profiling. Pin one bundle per batch, stream cases in bounded chunks and resume by run, case and bundle digest. Cap solver and execution time per job. A timeout remains visible.

**Data handling.** Keep real sources, cohort files, generated code containing excerpts and raw traces in access-controlled storage outside Git. Use opaque case IDs and redacted reports. Restrict access by role, record exports and define retention and deletion for inputs and traces. If a case has been deleted, report replay as unavailable. Keep provider-assisted extraction opt-in for authorized material. Never send case data to the model for simulation or explanations.

This plan extends [the compiler feasibility report](reports/policy-to-code-compiler-feasibility.md) by moving the Catala experiment earlier and using one solver initially. It keeps the [RegDelta roadmap](plan/regdelta-product-plan.md) and [comparison design](plan-extend-join-formalization.md) for historical analysis. Preserve their existing command and artifact contracts. Removing the new entry point should leave extraction, exports and old comparisons usable.

## 9. Reproduce the review

Use the reviewed commit and the Python development dependencies. These commands exercise existing code with committed fixtures and no model calls.

```sh
python proofs/check_properties.py
python scripts/validate_mortgage_tier1_fixture.py
python scripts/compare_tier2_extraction.py
python -m pytest tests/test_regdelta_tier1_fixtures.py tests/test_hit_policy_proofs.py tests/test_feel.py
```

Run the following from the repository root to distinguish compilation, flags and table responses. Change `old_graph` to `new_graph` to check the other side.

```python
import json
from collections import Counter
from pathlib import Path
from utils.feel import evaluate_ir
from utils.lexec_compile import build_compilation_report, compile_and_prove

for root in sorted(Path("fixtures/regdelta").glob("*_tier1")):
    def read(name):
        return json.loads((root / (name + ".json")).read_text(encoding="utf-8"))

    graph = read("old_graph")
    ir = compile_and_prove(graph, document_id=root.name)
    flags = read("review_status")
    case = read("scenarios")["scenarios"][0]
    print(root.name, build_compilation_report(ir))
    print("flagged", sum(flags[r["id"]] for r in ir["rules"]))
    print(Counter(evaluate_ir(ir, case["inputs"], table_id=t["id"])["status"]
                  for t in ir["tables"]))
```

The isolated solver experiment used Z3 5.5.0 outside the project environment. The short reproduction below checks the central formula and all point values. It encodes the workshop example directly. A production adapter must obtain its expressions from the reviewed module and independently test that translation.

```python
from itertools import product
import z3 as z

active, hold = z.Bools("active hold")
sessions = z.Int("sessions")
domain = z.And(sessions >= 0, sessions <= 12)

def points(t):
    return z.If(hold, 0, z.If(z.And(active, sessions >= t), 100, 0))

changed = points(10) != points(8)
expected = z.And(active, z.Not(hold), sessions >= 8, sessions < 10)
solver = z.Solver()
solver.add(domain)
assert solver.check() == z.sat
assert solver.check(changed) == z.sat
assert solver.check(z.Xor(changed, expected)) == z.unsat

totals = []
for t in (10, 8):
    awards = 0
    for a, h, n in product([False, True], [False, True], range(13)):
        result = z.simplify(z.substitute(points(t), (active, z.BoolVal(a)),
                           (hold, z.BoolVal(h)), (sessions, z.IntVal(n))))
        assert result.as_long() == (100 if a and not h and n >= t else 0)
        awards += int(result.as_long() > 0)
    totals.append(awards)
assert totals == [3, 5]
```

**Review boundary.** The repository measurements use committed fixtures, code inspection, historical replay and small synthetic probes. The workshop loop and Z3 checks were temporary experiments. This document adds no engine, dependency, published policy or live service. The next engineering decision is whether the pilot passes its independent reference, Catala and verification gates on the same reviewed source.
