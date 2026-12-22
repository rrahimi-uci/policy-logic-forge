# Policy workbench: execution plan

**Execution plan · 22 December 2026 · code reviewed at [`aad5ae7`](https://github.com/rrahimi-uci/policy-logic-forge/tree/aad5ae7406907a0ed1583c93e77945b4e24d8586)**

What the workbench is, and how its parts fit, is in the [specification](reports/policy-workbench-specification.md). How it compares with existing products is in the [product review](reports/policy-workbench-product-review.md). What the MVP contains, and its work packages broken into tasks and days, is in the [MVP plan](reports/policy-workbench-mvp-plan.md). This document says in what order it is built, from which existing code, on what storage, as what kind of open-source project, and what proves each step is done.

## Summary

- **Goal.** An open-source workbench in which a subject matter expert uploads a policy, corrects a proposed model of it, sees where it is ambiguous or contradictory, tests and compares versions, and publishes one whose every answer traces to a clause.
- **Starting point.** A public repository under the MIT licence with 1,565 passing tests, an extraction pipeline and a typed intermediate representation worth keeping. Nobody outside can run it today: there is no installable package, no release, no sample document and no path that works without a paid model key. Five defects in the proof layer come before anything else.
- **Order.** Make the base safe and installable. Regenerate the mortgage pilot from a model file. Then the store and service, editing and review, comparison and approval. The MVP is release 0.4, at 16 to 23 weeks of one engineer. Release 1.0, with real data, teams and a decision API, is at 30 to 43 weeks.
- **Storage.** PostgreSQL is the system of record and the graph lives in ordinary tables. A probe answered every graph and set question in plain SQL. A graph extension is optional and read-only.
- **Open source.** A stranger runs it in ten minutes with no key. The formats are published and versioned. A conformance suite proves that any evaluator, emitter or solver agrees with the others.
- **Three rules carried from the specification.** One model, with every view generated from it. Evidence shown by kind, never as a single "verified" mark. Duties and procedures tracked as controls, not forced into code.

## Evidence the plan rests on

| Evidence | Result | Where |
| --- | --- | --- |
| Committed fixtures | 47 of 65 mortgage rules and 18 of 88 privacy rules compile. No compiled table decides the first scenario. Five defects reproduced | [Specification, section 2](reports/policy-workbench-specification.md#2-gap-analysis-of-the-repository) |
| Mortgage pilot (Z3 5.5.0, Catala 1.3.2) | 14 of 14 solver queries as expected. Catala agrees with the reference on 3,010 of 3,010 cases for each of two versions. Four seeded defects exposed | [`research/mi_pilot`](research/mi_pilot/README.md) |
| Set operations on two models | 22 of 22 solver queries as expected. A three-way merge with no record conflict undid a threshold change | [`research/mi_pilot`](research/mi_pilot/README.md) |
| Graph and set questions in SQL (PostgreSQL 19.0) | 24 of 24 figures equal the ones computed in plain Python. Everything downstream of one node in a 200,000-node graph in under 0.2 seconds | [`research/pg_graph_probe`](research/pg_graph_probe/README.md) |
| The same reachability question in Apache AGE 1.8.0 | Correct, and 22 seconds on a 48-node graph where recursive SQL took under a millisecond | [`research/pg_graph_probe`](research/pg_graph_probe/README.md) |
| SQL property graph syntax on PostgreSQL 19.0 | Rejected as a syntax error. The feature was in the beta and is not in the release | [`research/pg_graph_probe`](research/pg_graph_probe/README.md) |

The pilot and the probe are small experiments written by hand by one author. They show that the chain and the storage design can work. No emitter, editor or service exists yet.

## 1. Where the work starts

The repository holds about 15,500 lines of agents, 11,000 lines of shared modules and 1,565 passing tests. Most of it is reused. The dispositions below were read from module documentation and tests and are confirmed in P0.1. The capability-by-capability gap analysis, the fixture measurements and the five defects are in [section 2 of the specification](reports/policy-workbench-specification.md#2-gap-analysis-of-the-repository).

| Existing code | Disposition | Becomes |
| --- | --- | --- |
| [`utils/lexec_ir.py`](utils/lexec_ir.py), [`utils/lexec_compile.py`](utils/lexec_compile.py), the [IR schema](plan/lexec-ir-v1.schema.json) | Extend | IR v2 with decisions, priority, defaults and rounding |
| [`utils/feel.py`](utils/feel.py) | Extend | Reference evaluator with a full trace |
| [`utils/smt.py`](utils/smt.py) | Fix, then keep | A bounded cross-check beside the Z3 adapter |
| [`utils/rule_dependencies.py`](utils/rule_dependencies.py), `dag_builder`, `impact_propagation`, `rule_gating` | Fix, then reuse | Typed dependency derivation and structural reach |
| [`utils/regdelta_engine.py`](utils/regdelta_engine.py), `rule_alignment`, `semantic_diff` | Fix, then reuse | Record-level difference and the first alignment |
| `rule_contract`, `readiness`, `kg_readiness`, `citations`, `claim_admission`, `scope` | Reuse | Command validation, clause accounting, grounding checks |
| `linkml_schema`, `information_model` | Turn around | The vocabulary as an input instead of an output |
| Agents 01 to 09 | Wrap | Proposal generators behind one interface |
| Agents 10 to 13, `executable_models`, `semantic_artifacts` | Demote | Optional exporters for DMN, BPMN, CMMN, SBVR and the HTML report. Off the critical path |
| `llm_client`, `config`, `prompt_manager`, `adaptive_limiter` | Reuse behind an interface | Model-provider adapters |
| `domain-prompts/`, `prompts/` | Repackage | Domain packs |
| `tests/`, `fixtures/` | Keep | The regression base |
| `research/mi_pilot`, `research/pg_graph_probe` | Promote | The first conformance cases and the first store tests |
| `linkedin-article/` with its one test, `technical-report/`, `plan-extend.md`, `plan-extend-join-formalization.md` | Remove from this repository | Kept elsewhere if wanted. They are not part of the product. The README and the architecture document link to the technical report and need the links dropped |
| `research-plan.md` | Move under `research/` | Two research files refer to it |

## 2. Storage: PostgreSQL as the system of record

An open-source platform is deployed by other people and used by more than one of them from its first service release, so it needs transactions, a stale-parent check, an audit log and a job queue from the start. One database gives all four, and one `docker compose up` starts it.

The knowledge graph is stored as ordinary tables. This is the important design choice, and it follows from the first rule of the architecture: the model has one home.

| Table | Holds | Why this shape |
| --- | --- | --- |
| `record` | One immutable version of one record, keyed by content digest, with its kind, logical ID and a `jsonb` body | Identical content is stored once. A record never changes, so a digest is a permanent address |
| `membership` | Which record versions make up a revision: revision, logical ID, digest | A revision is a set. Difference, intersection and union of two revisions are the SQL operators `EXCEPT`, `INTERSECT` and `UNION` |
| `relation` | Typed edges of one revision: kind, source, target | The graph. Derived from typed reads and writes, never drawn by hand |
| `event` | Every command, decision, approval and publication, in order, each carrying the hash of the one before | The audit trail in [the specification](reports/policy-workbench-specification.md#12-governance-and-the-execution-api) |
| `publication` | Which bundle is in force for a policy over which interval | The key `(policy, valid WITHOUT OVERLAPS)` makes two bundles in force at once impossible |
| `evidence`, `job`, `case_run` | Check results bound to a semantic digest, background work, simulation runs | Results for a superseded digest are never joined to a newer draft |

**What was measured.** [`research/pg_graph_probe`](research/pg_graph_probe/README.md) loads the two committed fixtures into this schema on PostgreSQL 19.0 and compares each SQL answer with one computed in plain Python.

| Question | Result |
| --- | --- |
| Rules, facts, read and write edges, facts with two writers, facts read and never written, rule-to-rule dataflow dependencies, size of the transitive closure | Equal to the Python figures on both fixtures, 16 of 16 |
| Difference, intersection and union of the old and new revisions | Equal on both fixtures, 8 of 8. The difference names exactly the rules in each edit manifest: 3 for mortgage, 2 for mobile privacy |
| A cycle | Found by the `CYCLE` clause, and the query ended |
| A publication that overlaps one already in force | Refused by the key |
| An update to the event log | Refused. With the trigger switched off and one entry altered, the chain check reported the break |
| Everything downstream of one node, in a graph of 200,000 nodes and 597,000 edges | 182,137 nodes in 187 ms |
| Everything upstream of one node in the same graph | 194,199 nodes in 195 ms |
| Everything within three steps | Under 1 ms |

These are single runs in a container on a laptop. They show the order of magnitude and nothing finer. The fixtures hold 65 and 88 rules, so the product's own graphs are three orders of magnitude below the size tested.

One detail from the probe belongs in the design. The first comparison of the difference failed because PostgreSQL sorted rule IDs by its locale and Python sorted them by byte. Any ordering that feeds a digest or a published list must use `COLLATE "C"`.

**Where graph capability comes from.** Four options were compared.

| Option | Verdict | Evidence |
| --- | --- | --- |
| Recursive SQL over the `relation` table | **Use it.** It is the system of record's own query language and needs no extension | Every answer above. It runs on any PostgreSQL, including managed services |
| Apache AGE (openCypher in PostgreSQL) | **Optional, read-only.** Offer it as a projection rebuilt from the tables, for people who want to explore in Cypher. Never write to it from the product | AGE 1.8.0 on PostgreSQL 18.6 answered the reachability question correctly. It created four tables of its own for each graph, which is a second copy to keep in step. Its variable-length match walks every path: 46 reachable nodes took 5 ms at 12 layers, 75 ms at 16, 1.2 s at 20 and 22 s at 24, where the graph has 16.8 million paths. The recursive query stayed under 1 ms. Rule graphs are full of such diamonds, since many rules read the same facts. Release 1.8.0 supports PostgreSQL 18 only, so adopting it ties database upgrades to its schedule, and not every managed service offers it |
| SQL property graphs (SQL/PGQ, part of the SQL standard) | **Adopt when it ships.** It defines a graph as a view over existing tables, which is exactly this schema, so nothing migrates | It was in the PostgreSQL 19 beta and was removed before the release of 19 November 2026. On PostgreSQL 19.0 `CREATE PROPERTY GRAPH` is a syntax error. Secondary sources expect it no earlier than version 20 |
| A dedicated graph database | **No** | A second place for the truth to live, a second service to run, and nothing measured that needs it |

The cost of Cypher's path walking is how the language defines a variable-length match, and engines differ in whether they prune when only distinct end points are asked for. AGE 1.8.0 did not on this query. It is a reason to keep impact queries in SQL, and no reason to avoid AGE for browsing.

**What else PostgreSQL covers,** so that the first deployments run one service:

- **Concurrency.** A command names its parent digest. The service applies it in one transaction and rejects it if the head has moved.
- **Time.** `valid` is the interval a bundle is in force and `recorded` is when the registry learned of it. A request's `as_of` and `known_at` become two range tests.
- **Jobs.** A table claimed with `FOR UPDATE SKIP LOCKED`, and `LISTEN` and `NOTIFY` to wake workers and to push results to the browser.
- **Search.** Full-text search over clauses from the built-in text search. `pgvector` is an optional extension for suggesting which terms of two policies may be the same. It suggests, and a reviewer decides.
- **Isolation.** Row-level security per workspace when several organizations share one deployment, in phase 4.
- **Version.** PostgreSQL 18 is the minimum, because the temporal key arrived there. Test on 18 and 19.

**Files still matter.** A revision or a bundle exports as canonical JSON, one record per file, and imports from the same form. The export is what goes into Git for review, what an evidence bundle contains, and what phase 1 works on before any database exists. A build with equal inputs must reproduce the same bytes.

```text
<bundle-digest>/
  manifest.json                      parents, file hashes, semantics and tool versions
  records/                           clauses, facts, statements, decisions, controls, relations
  decision.json                      typed IR, contracts, dependency order
  policy.catala_en                   generated program
  source-map.json                    clause ↔ fact ↔ rule ↔ IR node ↔ program location
  checks/                            queries, domains, results, witnesses, replays
  cases/                             approved regression cases and expected answers
```

## 3. Target layout

One installable distribution with internal boundaries that a linter enforces. A package is split out only when someone outside needs it alone.

```text
src/plf/
  model/        records, digests, typed commands, set operations. No I/O
  ir/           IR v2, closure of a target, reference evaluator
  verify/       solver adapters, obligations, findings, witnesses
  catala/       emitter, sandboxed runner, parity harness
  extract/      the agents as proposal generators, model-provider adapters
  store/        PostgreSQL schema, migrations, event log, jobs
  server/       command API, simulation, execution API
  cli/
web/            the workbench, React and TypeScript
packs/          domain packs: vocabulary, prompts, example models
conformance/    cases every evaluator and emitter must pass
examples/       runnable projects on openly licensed text
deploy/         compose file and images
docs/           user guide and format specifications
research/       experiments, as today
tests/  fixtures/
```

## 4. Work packages

The plan assumes one engineer. Efforts are planning estimates, not measurements, and should be redone after phase 1, the first point where the cost of a language construct is known. Each work package ends in a test that can fail.

**Phase 0 · Safe and installable · 2 to 3 weeks**

| ID | Work | Done when |
| --- | --- | --- |
| P0.1 | The [five defects](reports/policy-workbench-specification.md#defects-to-fix-before-anything-is-built-on-this-layer) as regression tests, then the fixes. A strict admission function outside the legacy exporter | Each test fails before its fix and passes after. A changed exception invalidates old evidence. The existing suite still passes |
| P0.2 | `pyproject.toml`, the `src/plf` layout, a lock file with hashes, a `plf` command | A clean container installs the package and runs `plf --help`. CI runs lint, types and tests on the oldest and newest supported Python |
| P0.3 | The licence decision applied, with a notice file and a licence inventory generated from the lock file | No dependency has an unreviewed licence |
| P0.4 | An openly licensed demonstration text chosen and its reuse terms confirmed | The text can be committed. The Selling Guide pilot stays as documentation with short quotations |
| P0.5 | The files marked for removal are removed | The suite passes and no link points at a removed file |

**Phase 1 · A checked pilot from a model file · 4 to 6 weeks · release 0.1**

| ID | Work | Done when |
| --- | --- | --- |
| P1.1 | Model schema: clause, fact, statement, decision, control, relation, alignment, finding. Canonical serialization and digests | Two machines produce the same bytes and digests for the pilot |
| P1.2 | The pilot's vocabulary written by hand in LinkML. A binding check | A name that is not in the vocabulary is refused with its location |
| P1.3 | IR v2 and the closure of a target, with typed refusals | The pilot compiles. Each seeded malformed model is refused with a reason |
| P1.4 | Reference evaluator on IR v2 | It reproduces the pilot's Python reference on all 3,010 cases |
| P1.5 | Z3 adapter that generates obligations from the IR, with witness reduction | The pilot's 14 results come from the adapter with no hand-written query |
| P1.6 | Catala emitter, source map, and a runner in a container with no network | The emitted program replaces the hand-written one and agrees on all 6,020 runs. The four seeded defects are caught |
| P1.7 | Set operations on records, and difference on behaviour | The 22 results of `policy_ops.py` are regenerated from two model files |
| P1.8 | Conformance suite, first version | The same case files are run by the reference evaluator, the solver adapter and Catala, and all agree |
| P1.9 | `plf check`, `plf run`, `plf diff`, `plf emit` | The pilot is reproduced from the command line by following the README |

Phase 1 also takes one second decision from the demonstration text through the same chain. If it needs a construct the pilot did not, this is where its cost is learned.

**Phase 2a · Store, service and read-only views · 4 to 5 weeks · release 0.2**

| ID | Work | Done when |
| --- | --- | --- |
| P2.1 | A clickable prototype on the pilot's data, shown to five reviewers. Starts during phase 1 | The review, finding and approval screens have each been changed at least once by what was observed |
| P2.2 | PostgreSQL schema and migrations as in section 2. Import and export of the canonical bundle | Export, wipe, import gives identical digests. The probe's queries pass as tests against the real schema |
| P2.3 | Policy model service: typed commands, parent-digest check, event log, projections. The API is published as OpenAPI | A command against a stale parent is refused. The log's chain verifies |
| P2.4 | Clause inventory. Agents 01 to 09 wrapped as proposal generators. Provider adapters, including a local endpoint | Every clause of the demonstration text is mapped, excluded or unresolved. Extraction runs against a local model. Everything else runs with no model at all |
| P2.5 | Web application with the source, map and decision views, read-only, on the design tokens | Selecting a clause highlights its rules in all three views |
| P2.6 | One compose file: database, service, Catala runner, web application, demonstration project loaded | A person with Docker and no API key sees the pilot's decision and its findings within ten minutes of cloning |

**Phase 2b · Edit and review · 4 to 6 weeks · release 0.3**

| ID | Work | Done when |
| --- | --- | --- |
| P2.7 | Structured editing in the table and sentence views first, then the chart | Every gesture in [the specification](reports/policy-workbench-specification.md#a-flowchart-with-defined-meaning) produces exactly one command. Deleting all layout state loses nothing |
| P2.8 | Background jobs bound to digests. Findings with witnesses and dispositions. The review queue | An edit shows changed cases from the reference evaluator within about two seconds. A result for an older digest is never shown |
| P2.9 | Glossary workspace and name binding | Two names bound to one fact reconnect the rules that use them, and shared-fact coverage rises |
| P2.10 | Contracts, manual and generated cases, loading a case file in the contract's shape, traces on the chart | A generated boundary case exposes the seeded rounding defect in the interface |

**Phase 2c · Compare and approve · 2 to 3 weeks · release 0.4, the MVP**

| ID | Work | Done when |
| --- | --- | --- |
| P2.11 | Comparison of two revisions on records and on behaviour, with the alignment step | Moving 80 to 78 shows the exact region and the changed cases |
| P2.12 | Evidence report and approval page for a single user | A reviewer who has not seen the pilot takes the demonstration topics from upload to an approved candidate and settles every finding |
| P2.13 | User guide, format specifications, accessibility audit | The [quality bar](reports/policy-workbench-specification.md#quality-bar) is met and time per clause is recorded |

**Later phases**

| Phase | Work | Done when | Estimate |
| --- | --- | --- | --- |
| 3 · Real data · release 0.5 | Dataset profiling, mappings with checks and sign-off, replay of recorded decisions, cohorts, property tests, regression packs | A mapped file runs end to end with rejects explained. A deliberately mis-scaled column is caught before any result is shown | 4 to 6 weeks |
| 4 · Teams · release 0.6 | Sign-in through OpenID Connect, roles, comments and assignment, approvals bound to digests, publication registry, row-level security, forks | An author cannot approve their own change. A published bundle can be withdrawn and a past run replayed | 6 to 8 weeks |
| 5 · Serving · release 1.0 | Compiled Catala backend behind a parity gate, versioned endpoints, shadow mode, signed bundles, the formats frozen at 1.0 | Shadow and active versions run side by side on recorded requests with every difference explained. A tampered bundle is refused | 4 to 6 weeks |
| 6 · Widen | Dates, lookup tables, optional facts, aggregation. Alignment records and the four set operations across policies. Three-way merge checked by behaviour. Export to an existing rule engine. A second domain | Each construct ships with conformance cases in all three implementations | Open-ended |

## 5. Order and releases

```mermaid
flowchart LR
    P0["0 · Safe and<br/>installable"] --> P1["1 · Checked pilot<br/>0.1"]
    P1 --> P2A["2a · Store, service,<br/>read-only views<br/>0.2"]
    P1 -.-> PR["Prototype with<br/>five reviewers"]
    PR --> P2B
    P2A --> P2B["2b · Edit and review<br/>0.3"]
    P2B --> P2C["2c · Compare and approve<br/>0.4 · MVP"]
    P2C --> P3["3 · Real data<br/>0.5"]
    P2C --> P4["4 · Teams<br/>0.6"]
    P3 --> P5["5 · Serving<br/>1.0"]
    P4 --> P5
    P5 --> P6["6 · Widen"]
```

The MVP is 16 to 23 weeks of one engineer, planned at 22 in the [MVP plan](reports/policy-workbench-mvp-plan.md). Release 1.0 is 30 to 43 weeks. Phases 3 and 4 do not depend on each other and can be taken in either order, or together once there is a second contributor.

## 6. The first four weeks

1. Write the five defect tests and watch them fail.
2. Fix the three blockers in `smt.py` and `lexec_ir.py`, then the two high-priority defects.
3. Add `pyproject.toml`, move the code under `src/plf`, and get CI green on the new layout.
4. Settle the licence and the demonstration text, since both block the first release.
5. Write the model schema and express the pilot in it by hand, as the first model file.
6. Write the pilot's vocabulary in LinkML.
7. Start the clickable prototype, so that five sessions are done before phase 2b.
8. Begin IR v2 with the decision, priority and default constructs.

## 7. Decisions needed from the owner

| Decision | Recommendation | Why now |
| --- | --- | --- |
| Licence | Move from MIT to Apache-2.0 before the first outside contribution | It adds an explicit patent grant and matches Catala and Apache AGE. The history shows three author identities, and each must agree to the change |
| Contribution terms | A sign-off on each commit under the Developer Certificate of Origin | Lighter than a contributor agreement and enough for a permissive licence |
| Demonstration text | The FHA Single Family Housing Policy Handbook, or sections of the Code of Federal Regulations, once reuse terms are confirmed | The Selling Guide cannot be committed. A public example decides whether anyone can try the project |
| Database baseline | PostgreSQL 18 as the minimum, tested on 18 and 19 | The temporal key needs 18 |
| Graph extension | None required. Apache AGE as an optional read-only projection | Section 2 |
| Files to remove | The items in the last row of the table in section 1 | They are not part of the product and make the repository harder to read |

## 8. The open-source platform

### Where the repository stands

| Area | Today | Needed |
| --- | --- | --- |
| Licence and visibility | Public, MIT | The licence decision in section 7 |
| Community files | Contributing guide, code of conduct, security policy, code owners, issue and pull request templates | Discussions switched on, a public roadmap, a short process for changing a format |
| Installation | Two requirements files. No package, no container | P0.2 and P2.6 |
| First run | Needs the user's own documents and a paid model key. No sample document is committed | P0.4 and P2.6 |
| Releases | None. No tags in 449 commits | Versioned releases from 0.1, with a change log |
| CI | Tests and coverage on one Python version, configuration validation | A version matrix, lint and types, tests against PostgreSQL, web tests, a release workflow, dependency updates |
| Tests | 1,565 passing | Keep them. Add the conformance suite |
| Model providers | Two hosted providers. The default configuration names hosted models | An adapter interface, a local endpoint, and a path that needs no model |
| Dependencies | Lower bounds only | A lock file with hashes and a software bill of materials per release |

### What makes it a strong platform

| Commitment | What it means in practice | Arrives in |
| --- | --- | --- |
| **Runs in ten minutes with no key** | Compose file, demonstration project, no account anywhere | 0.2 |
| **The formats are the product** | The model, IR, bundle and command formats are published as schemas, versioned apart from the code, and frozen at 1.0. Anyone can write another editor, emitter or checker against them | 0.1 onward |
| **A conformance suite** | Case files with expected answers that every evaluator and emitter must pass. It is how a contributor proves a new target or solver is right, and how users know two implementations agree | 0.1 onward |
| **No model lock-in** | Extraction works with a hosted or a local model. Everything after extraction works with none | 0.2 |
| **No engine lock-in** | Catala is the reference runtime. Approved logic also exports to DMN today and to other engines through the exporter interface | 0.4 onward |
| **Every number can be rerun** | The measurements in this plan are scripts in the repository. Documentation that states a figure links the command that produced it | Now |
| **One service to operate** | PostgreSQL holds the model, the log, the jobs and the search index | 0.2 |

### Extension points

Each is a small Python interface discovered through package entry points, with a conformance test a plug-in must pass.

| Interface | Built in | Others could add |
| --- | --- | --- |
| Source reader | PDF, Word, spreadsheets, OCR | HTML, XML legal formats |
| Proposal generator | The existing agents | Another extraction method, a direct text-to-Catala generator as a second reading |
| Domain pack | Mortgage, privacy | Any domain: vocabulary, prompts, example models, mappings to that domain's data standards |
| Solver | Z3, the bounded enumerator | cvc5 |
| Target | Catala, DMN | Another rule engine, SQL, plain Python |
| Finding detector | The checks in [the specification](reports/policy-workbench-specification.md#8-policy-quality-findings) | Domain-specific checks |
| Data connector | CSV and spreadsheet files | Databases, loan-origination exports |
| Exporter | JSON bundle, LinkML | OWL, SHACL, JSON-LD, LegalRuleML |

### Security

- **Uploaded documents are untrusted input.** Text in a document can try to steer a model. Extraction output is a proposal that a person reviews, and no proposal can run a command.
- **Generated programs run in a container with no network,** as the pilot's runner does, with time and memory limits. Solver calls have a budget, and a timeout is a blocking result.
- **Releases are reproducible and signed,** built from the lock file, with the bill of materials attached.
- **Case data never leaves the deployment** and is never sent to a model.

## 9. Stop conditions and exclusions

**Stop and rethink** if, after phase 1, the emitted Catala cannot be made to agree with the reference on the pilot. Stop if, in phase 2, fewer than about a third of the clauses in the target policy family turn out to be computable decisions, because the product is then mostly a review and controls tool and should be designed as one. Stop if a reviewer needs more time to correct a proposal than to write the rule from the text.

**Not built before 1.0.** A dedicated graph database, a graph extension as the system of record, multi-tenant hosting, branch merging, real-time co-editing, a phone layout, a second solver, proofs in a proof assistant, a Helm chart, and automated operational decisions.

## 10. Reproduce the measurements

The first block uses the committed fixtures and nothing else. The pilot needs `z3-solver`, which is not a repository dependency, and Docker for the Catala step. The storage probe needs Docker and the public `postgres:19` and `apache/age` images.

```sh
# fixtures and the existing proof layer
python proofs/check_properties.py
python scripts/validate_mortgage_tier1_fixture.py
python research/fixture_counts.py

# mortgage pilot and set operations
pip install z3-solver
python research/mi_pilot/mi_pilot.py checks
python research/mi_pilot/policy_ops.py
docker build -t catala-pilot:1.3.2 research/mi_pilot
python research/mi_pilot/mi_pilot.py emit /tmp/mi_pilot
research/mi_pilot/run_catala.sh /tmp/mi_pilot
python research/mi_pilot/mi_pilot.py compare /tmp/mi_pilot

# storage probe
python research/pg_graph_probe/probe.py sql /tmp/pg_probe
research/pg_graph_probe/run.sh /tmp/pg_probe
python research/pg_graph_probe/probe.py check /tmp/pg_probe
```

Results recorded on 22 December 2026 are in [`research/mi_pilot/results`](research/mi_pilot/results) and [`research/pg_graph_probe/results`](research/pg_graph_probe/results): Z3 5.5.0, Python 3.14.4, Catala 1.3.2, PostgreSQL 19.0, and Apache AGE 1.8.0 on PostgreSQL 18.6.

This document adds no engine, editor, service or dependency. Everything described as what the product "should" or "will" do is a proposal. The first engineering question is whether phase 1 can regenerate the pilot from a model file with the same results.
