# Policy workbench: final plan

**Final plan · 22 December 2026 · code reviewed at [`aad5ae7`](https://github.com/rrahimi-uci/policy-logic-forge/tree/aad5ae7406907a0ed1583c93e77945b4e24d8586)**

This is the one plan: what the MVP is, how it should feel to use, and the work that builds it. The design reasoning is in the [specification](reports/policy-workbench-specification.md) and the market comparison in the [product review](reports/policy-workbench-product-review.md). Efforts and dates are planning estimates, redone at the checkpoint in week 9.

## Summary

- **Product.** A subject matter expert uploads a policy, corrects a proposed model of it beside the source text, settles where it is ambiguous or contradictory, tests it, compares versions and approves one. The approved model generates the Catala program and the evidence.
- **Lean.** Five screens, one database, one command to start, no model key needed to try it. Anything that does not serve the review loop waits until after the MVP.
- **Experience.** A calm, fast, keyboard-first interface built on one design system, tested with five reviewers before the editor is written. Section 2 states it as commitments that can be checked.
- **Schedule.** Four releases in 22 weeks for one engineer: 0.1 command line, 0.2 read-only interface, 0.3 editing and review, 0.4 the MVP. The range is 16 to 23 weeks.
- **Three rules.** One model, with every view generated from it. Evidence shown by kind, never as a single "verified" mark. Duties and procedures tracked as controls, not forced into code.

## 1. The MVP

It runs on one machine for one user, with PostgreSQL as the only service to operate. The first users will work in pairs: an expert who knows the policy and a policy engineer who owns the vocabulary and contracts.

```mermaid
flowchart LR
    U["Upload<br/>policy text"] --> R["Review<br/>proposals and findings"]
    R --> E["Edit<br/>chart, table, sentence"]
    E --> T["Test<br/>contract, cases, traces"]
    T --> C["Compare<br/>two revisions"]
    C --> A["Approve<br/>evidence on one page"]
    A --> X["Export<br/>bundle with Catala"]
    T -.-> E
    C -.-> E
```

**Five screens**

| Screen | What the user does there | Release |
| --- | --- | --- |
| Home | Opens the demonstration project, or starts from a document or a model file. Watches an extraction run | 0.2 |
| Workspace | The one screen that carries the work. Source on the left, the decision as chart, table or map in the middle, the selected item on the right, cases along the bottom. History and generated code sit in drawers | 0.2 read-only, 0.3 editable |
| Review | One queue for proposals and findings. One card, one question, one key to answer | 0.3 |
| Compare | Two revisions in the workspace's own panes: what differs on records and on behaviour, on the map and as cases | 0.4 |
| Approve | One page, readable in five minutes: what changed, who is affected, the evidence by kind, what still blocks | 0.4 |

**In scope**

| Capability | What ships | Limit |
| --- | --- | --- |
| Upload and clause inventory | PDF and Word. Every clause mapped, excluded with a reason, or listed as unresolved. Every citation checked against the text | Extraction needs a model, hosted or local. Without one, start from a model file |
| Knowledge graph | The policy map, generated from what each rule reads and writes | Navigated, never drawn by hand |
| Editable decision | Chart, table and sentence views, edited through typed commands, one per gesture | No free drawing. Past about eight tests the table is the better view |
| Versions | Immutable revisions, history with revert, comparison of any two, a lock on approval | One line of revisions. No branches or merge |
| Contracts and cases | A contract per decision. Cases written by hand, generated at boundaries, or loaded from a file in the contract's shape | No mapping of real datasets |
| Findings | Contradiction, overlap, gap, unreachable or redundant rule, undefined fact, ambiguity, unverified citation, each with a concrete case and ordered by how much depends on it | Ambiguity detection is incomplete, and the product says so |
| Catala | Generated, read-only, mapped back to clauses, run in a container with no network | Catala 1.3.2, interpreter only |
| Evidence | Solver checks on the model, and agreement between Catala and an independent evaluator on every case | Solver checking and testing. Not a proof that the translator is correct |
| Set operations | Difference in the interface. Difference, intersection, union and contradiction of two model files from the command line, with "stricter than" stated only when the solver proves it | Two models of one policy family |

**Language.** Booleans, whole numbers and money, enumerations, comparison, arithmetic with stated rounding, a rule with ordered exceptions, and a default. A clause that needs more is kept as unresolved or tracked as a control.

**Not in the MVP.** Mapping real datasets (release 0.5, the first work afterwards). Sign-in, roles and a second approver (0.6). A decision API (1.0). Operations across different policies, dates and lookup tables, a question-answering assistant (after 1.0). A graph extension, a second solver, real-time co-editing and a phone layout are not planned.

**Done when**

1. A person with Docker and no model key sees the pilot's decision and its findings within ten minutes of cloning.
2. A reviewer new to the product takes two decisions from the demonstration text from upload to an approved revision without help.
3. Every clause is mapped, excluded or unresolved, and every citation either matches the source text or is flagged.
4. Every gesture produces exactly one command, and deleting all layout state loses no policy content.
5. Views redraw within 100 ms of an edit and the first changed cases appear within about 2 seconds. A result for an older revision is never shown.
6. Changing the pilot's threshold from 80 to 78 shows the exact region between them and the cases that change.
7. The generated Catala agrees with the reference evaluator on every case, and each of the four seeded translation defects is caught.
8. Approval is refused while a clause is unaccounted for, a blocking finding is open, a check is missing, failed, unknown or timed out, or the two runtimes disagree. An approved revision cannot be edited.
9. Export, wipe and import of a bundle gives identical digests, and the event log's chain verifies.
10. Every screen passes the experience gate in section 2.
11. The model, IR, bundle, command and case formats are published as versioned schemas, and the user guide covers the journey above.

## 2. The experience

The bar is the current generation of professional tools, the ones people choose to work in all day, and not the rule consoles this product competes with. Each commitment below is checked before a release.

| Commitment | What it means | Checked by |
| --- | --- | --- |
| One design system first | Tokens for colour, type, spacing, radius, elevation and motion. Light and dark from the same tokens. Components built once on accessible primitives and shown on a living style page | No colour, size or spacing value in a screen that is not a token |
| Typography with three voices | Policy text set as a document in a serif. Interface in one sans-serif. Monospace only for code. Tabular figures for money and counts | Design review |
| Colour only for meaning | Neutral surfaces. Four semantic colours: supported by a clause, confirmed by a reviewer, blocking, changed. Each paired with a shape and a word | Automated contrast audit, greyscale screenshot |
| Calm | One primary action per screen. The clause always beside the logic. Code, IR and solver output in a drawer | Design review |
| Fast | Optimistic edits, skeletons in place of spinners, results that stream in. Motion of 150 to 200 ms that keeps the reader's place, off when the system asks for reduced motion | Timing tests in CI |
| Keyboard first | A command palette, a key for every review action, a full review without a pointer | Scripted walkthrough |
| Every state designed | Loading, empty, error and locked states for each screen, with a next action in plain words | Experience gate |
| Accessible | WCAG 2.2 level AA. The table is the non-visual equivalent of the chart | Automated audit and a screen-reader pass |

**The experience gate.** A screen ships only with both themes, its four states, a keyboard path and a passing audit.

**Interaction patterns the build must include**

- A citation opens the source with the cited span highlighted, or says that the text does not match.
- History lists each field change as "from, to", and a revert is itself a new entry.
- Approval locks the revision: editing controls disappear and older revisions open read-only.
- A contradiction is one card: its type, the reasoning, the two rules side by side and one concrete case.
- Comparison opens with a proportional bar (only in the first, common, only in the second) before any detail.
- Selecting a node on the map fades everything outside its neighbourhood. Labels appear by zoom level, and a minimap keeps large maps navigable.
- An extraction run shows its steps with timers, cost and tokens, and a filterable log, and a reload re-attaches to it.

**Measured with people.** Five reviewer sessions on a clickable prototype before the editor is built. Targets: a first finding settled within 15 minutes without help, and a System Usability Scale score of 80 or above. Time to confirm or correct a proposal is recorded per clause from the first session. The principles, the workspace layout and the visual language are in [section 5 of the specification](reports/policy-workbench-specification.md#5-visual-authoring-and-sme-workflows).

## 3. Roadmap

One engineer, full time from Monday 4 January 2027, no allowance for holidays. At half time the dates double.

```mermaid
gantt
    title MVP roadmap · one engineer · 22 weeks planned
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    excludes weekends
    section 0 · Safe and installable
    P0.1 Five proof-layer defects fixed         :p01, 2027-01-04, 7d
    P0.2 Package, lock file, CI                 :p02, after p01, 4d
    P0.3 to P0.5 Licence, demo text, clean-up   :p03, after p02, 4d
    section 1 · Checked pilot
    P1.1 to P1.2 Model schema and vocabulary    :p11, after p03, 6d
    P1.3 to P1.4 IR v2 and reference evaluator  :p13, after p11, 7d
    P1.5 Solver adapter                         :p15, after p13, 4d
    P1.6 Catala emitter and runner              :p16, after p15, 5d
    P1.7 to P1.9 Set operations, conformance, CLI :p17, after p16, 5d
    Second decision and re-estimate             :p1x, after p17, 3d
    Release 0.1                                 :milestone, m1, 2027-03-05, 0d
    section 2a · Store, service, views
    P2.1 Design system, prototype, five sessions :p21, after p1x, 6d
    P2.2 to P2.3 PostgreSQL store and model service :p22, after p21, 9d
    P2.4 Clause inventory and proposals         :p24, after p22, 5d
    P2.5 to P2.6 Read-only interface, quickstart :p25, after p24, 6d
    Release 0.2                                 :milestone, m2, 2027-04-12, 0d
    section 2b · Edit and review
    P2.7 Structured editing                     :p27, after p25, 10d
    P2.8 Jobs, findings, review queue           :p28, after p27, 6d
    P2.9 Name binding                           :p29, after p28, 2d
    P2.10 Contracts and cases                   :p210, after p29, 6d
    Release 0.3                                 :milestone, m3, 2027-05-14, 0d
    section 2c · Compare and approve
    P2.11 Compare two revisions                 :p211, after p210, 5d
    P2.12 Evidence and approval                 :p212, after p211, 4d
    P2.13 Guide, formats, audit, hardening      :p213, after p212, 6d
    Release 0.4 · MVP                           :milestone, m4, 2027-06-04, 0d
```

| Release | Planned | What a person can do with it |
| --- | --- | --- |
| 0.1 | 5 March 2027 | From the command line: check a model file, run cases, compare two versions, emit Catala |
| 0.2 | 12 April 2027 | Start everything with one command and no model key. Read a policy as source, map and decision, with its findings |
| 0.3 | 14 May 2027 | Upload a policy, review proposals, edit the decision, settle findings, write and generate cases |
| 0.4 · MVP | 4 June 2027 | Compare two revisions, read the evidence on one page, approve, export a bundle |

## 4. Work packages

Days are working days. Each exit test can fail, and each package is one pull request or a short series, opened with its failing test first. A release is cut only when CI and the conformance suite pass, the measurement scripts still reproduce their results, changed formats carry a new version, and a clean clone follows the README to the release's headline result.

**Phase 0 · Safe and installable · 15 days**

| ID | Days | Work | Exit test |
| --- | --- | --- | --- |
| P0.1 | 7 | The [five defects](reports/policy-workbench-specification.md#defects-to-fix-before-anything-is-built-on-this-layer) as failing tests, then the fixes: conflicting outputs under overlap, checks bound to the decision's full meaning, type checking, reads reconciled with compiled effects, replay through the alignment. A strict admission function outside the legacy exporter | Each test fails before its fix and passes after. A changed exception invalidates old evidence. The existing 1,565 tests pass |
| P0.2 | 4 | `pyproject.toml` with extras, code under `src/plf`, a lock file with hashes, a `plf` command, CI on Python 3.11 and 3.14 with lint, types and tests | A clean container installs the package and runs `plf --help` |
| P0.3 | 1 | The licence decision applied, a notice file, a sign-off check, a licence inventory tested against an allow list | No dependency has an unreviewed licence |
| P0.4 | 2 | A demonstration text chosen, with two decisions that fit the MVP language and its reuse terms recorded beside it | The text is committed. If no public text has clear terms, an invented policy is used |
| P0.5 | 1 | The files marked for removal are removed, with the links that point at them | The suite passes and no link points at a removed file |

**Phase 1 · A checked pilot from a model file · 30 days · release 0.1**

| ID | Days | Work | Exit test |
| --- | --- | --- | --- |
| P1.1 | 4 | Schemas for clause, fact, statement, decision, control, relation, alignment and finding. Canonical serialization and digests. Editing commands as data, applied by a pure function. The pilot as two model files | Two operating systems produce the same bytes and digests |
| P1.2 | 2 | The pilot's vocabulary in LinkML with type, unit, scale and range per fact. A binding check | A name outside the vocabulary is refused with its location |
| P1.3 | 5 | IR v2: decisions, a priority tree, defaults, rounding, definitions with parameters. Closure of a target. Typed refusals | The pilot compiles. Each seeded malformed model is refused with a reason |
| P1.4 | 2 | Reference evaluator on IR v2 with a full trace, sharing no code with the emitter or the solver adapter | It reproduces the pilot's reference on all 3,010 cases of each revision |
| P1.5 | 4 | Obligations generated from the IR. Z3 encoding with a budget, where a timeout blocks. Witness reduction and replay | The pilot's 14 results come from the adapter with no hand-written query |
| P1.6 | 5 | Emitter from the priority tree to Catala. Source map. Runner image with no network and with limits. Parity harness | The emitted program agrees on all 6,020 runs. The four seeded defects are caught |
| P1.7 | 2 | The four set operations on records and on behaviour. "Stricter than" and "same as" stated only when the solver proves them | The 22 results of `policy_ops.py` are regenerated from two model files |
| P1.8 | 2 | Conformance suite: one case format run by the evaluator, the solver adapter and Catala | All three agree on every case |
| P1.9 | 1 | `plf check`, `plf run`, `plf diff`, `plf emit` | A person following the README reproduces the pilot |
| Checkpoint | 3 | A second decision from the demonstration text through the whole chain. Cost of each new construct recorded. Later phases re-estimated | A written go or no-go and revised estimates |

**Phase 2a · Store, service and read-only interface · 26 days · release 0.2**

| ID | Days | Work | Exit test |
| --- | --- | --- | --- |
| P2.1 | 6 | The design system: tokens, both themes, the component set and its style page. The workspace, a review card and the approval page built on it with static pilot data. Five sessions, held while P2.2 to P2.4 are built | Each of the three screens has been changed at least once by what was observed |
| P2.2 | 4 | Migrations for the tables in [the storage design](reports/policy-workbench-specification.md#storage). Bundle export and import. The probe's queries as tests on PostgreSQL 18 and 19 | Export, wipe, import gives identical digests |
| P2.3 | 5 | Command endpoint with a parent-digest check in one transaction. Hash-chained event log. Revert as a new event. Read endpoints for each view. Published OpenAPI | A command against a stale parent is refused. The chain verifies |
| P2.4 | 5 | Clause splitter with stable IDs. The existing agents behind one proposal interface. Each citation located in the text and scored, with a weak match raised as a finding. Model and prompt version recorded per run. Hosted and local model adapters, and a path with no model | Every clause has a status and every citation a score. Extraction runs against a local model. Everything else runs with none |
| P2.5 | 5 | Home with the run view. Workspace, read-only: source with highlighted citations, map with neighbourhood focus and a minimap, chart, table, shared selection, evidence marks, drawers | Selecting a clause highlights its rules in every view. The experience gate passes |
| P2.6 | 1 | One compose file with the demonstration project loaded. A scripted quickstart timed in CI | Criterion 1 |

**Phase 2b · Edit and review · 24 days · release 0.3**

| ID | Days | Work | Exit test |
| --- | --- | --- | --- |
| P2.7 | 10 | Editing in the table and sentence views, then the chart. Immediate type, unit and range checks. "What this changes" before save. History with revert. Layout stored apart from the model | Criterion 4 |
| P2.8 | 6 | Background jobs bound to a revision, stale results discarded. The finding detectors that apply within one policy, each with a type, a concrete case and an order by number of dependents. One review queue for proposals and findings | Criterion 5 |
| P2.9 | 2 | Binding two names to one fact from the map, with a shared-fact coverage figure | Binding reconnects the rules that use both names |
| P2.10 | 6 | Contract view and JSON Schema export. A case form. Generated boundary, coverage, negative and property cases, with an expected answer only once a person confirms it. Loading a case file in the contract's shape. The route of a case on the chart | A generated boundary case exposes the seeded rounding defect in the interface |

If P2.7 overruns, table and sentence editing ship in 0.3 and chart editing moves to 0.4.

**Phase 2c · Compare and approve · 15 days · release 0.4**

| ID | Days | Work | Exit test |
| --- | --- | --- | --- |
| P2.11 | 5 | Compare for two revisions: the proportional bar, record difference in SQL, behaviour difference from the solver in the user's units, node states on the map, both revisions run on the same cases | Criterion 6 |
| P2.12 | 4 | The gate's conditions evaluated and listed. The approval page. An approval bound to the bundle digest. The lock. Bundle export | Criteria 2 and 8 |
| P2.13 | 6 | User guide. Format specifications. Accessibility audit, keyboard walkthrough and timing tests. Change log, bill of materials, tag | Criteria 10 and 11 |

**Order.** P0.1 blocks everything. P0.3 and P0.4 block release 0.1, and both wait on the decisions in section 7. P1.1 to P1.6 are a chain. The checkpoint gates phase 2. P2.1 gates P2.7, so recruiting reviewers starts in week 4. P2.3 gates all editing, and P2.8 gates P2.10 and P2.11.

**After the MVP**

| Release | Work | Estimate |
| --- | --- | --- |
| 0.5 · Real data | Dataset profiling, mappings with checks and sign-off, replay of recorded decisions, cohorts, regression packs | 4 to 6 weeks |
| 0.6 · Teams | Sign-in, roles, comments, approval by a second person, publication registry, forks. A control register with owner, status and evidence | 6 to 8 weeks |
| 1.0 · Serving | Compiled Catala behind a parity gate, versioned endpoints, shadow mode, signed bundles, formats frozen. Typed tools for agents that read with citations and can only propose changes | 4 to 6 weeks |
| Later | Operations across different policies over a stored alignment that a reviewer can override, for more than two models at once. Change sets when a source document is reissued. Dates, lookup tables, aggregation. A second domain | Open-ended |

## 5. Foundations

**Evidence the plan rests on**

| Experiment | Result |
| --- | --- |
| [Committed fixtures](reports/policy-workbench-specification.md#2-gap-analysis-of-the-repository) | 47 of 65 mortgage rules and 18 of 88 privacy rules compile. Five defects reproduced |
| [Mortgage pilot](research/mi_pilot/README.md) | 14 of 14 solver queries as expected. Catala agrees with the reference on 3,010 of 3,010 cases for each of two versions. Four seeded defects exposed |
| [Set operations](research/mi_pilot/README.md) | 22 of 22 solver queries as expected. A merge with no record conflict undid a threshold change |
| [Storage probe](research/pg_graph_probe/README.md) | 24 of 24 graph and set figures in plain SQL equal the ones computed in Python |

These are small experiments written by hand by one author. No emitter, editor or service exists yet.

**Starting point.** Most of the existing code is reused. The dispositions were read from documentation and tests and are confirmed in P0.1.

| Existing code | Becomes |
| --- | --- |
| `utils/lexec_ir.py`, `utils/lexec_compile.py`, the IR schema | IR v2 |
| `utils/feel.py` | The reference evaluator |
| `utils/smt.py` | A bounded cross-check beside the Z3 adapter, once fixed |
| `rule_dependencies`, `dag_builder`, `impact_propagation`, `regdelta_engine`, `rule_alignment` | Dependency derivation, record difference and the first alignment, once fixed |
| `rule_contract`, `readiness`, `citations`, `claim_admission`, `scope` | Command validation, clause accounting, citation checks |
| `linkml_schema`, `information_model` | The vocabulary as an input instead of an output |
| Agents 01 to 09, `llm_client`, `prompt_manager`, the prompt folders | Proposal generators, model adapters and domain packs |
| Agents 10 to 13, `executable_models`, `semantic_artifacts` | Optional exporters, off the critical path |
| `linkedin-article/` with its test, `technical-report/`, the two `plan-extend` files | Removed. `research-plan.md` moves under `research/` |

**Storage.** PostgreSQL 18 or later is the system of record, and the graph is held in ordinary tables: immutable records addressed by digest, revisions as sets of them, typed relations, a hash-chained event log and a temporal key on publications. Recursive SQL answers every graph question the product asks. Apache AGE is an optional read-only view, and a dedicated graph database is not used. The design and the measurements are in [the specification](reports/policy-workbench-specification.md#storage).

**Layout**

```text
src/plf/   model · ir · verify · catala · extract · store · server · cli
web/       the interface and its design system
packs/     domain packs: vocabulary, prompts, example models
conformance/  examples/  deploy/  docs/  research/  tests/  fixtures/
```

**Stack.** Python with FastAPI, `psycopg` 3 and plain SQL migrations. Z3, Hypothesis and Catala 1.3.2 in a pinned container. React and TypeScript with React Flow, ELK layout, accessible primitives and Tailwind on one token set. `uv`, `ruff`, `mypy`, Vitest and Playwright. The reasoning is in [section 13 of the specification](reports/policy-workbench-specification.md#13-technology-choices-and-trade-offs).

## 6. Open source

The repository is public under MIT with 1,565 passing tests, and nobody outside can run it: no package, no release, no sample document and no path without a paid model key.

| Commitment | Arrives in |
| --- | --- |
| Runs in ten minutes with no key and no account | 0.2 |
| The model, IR, bundle, command and case formats are published as versioned schemas and frozen at 1.0 | 0.1 onward |
| A conformance suite proves that any evaluator, emitter or solver agrees with the others | 0.1 onward |
| Extraction works with a hosted or a local model. Everything after it works with none | 0.2 |
| Readers, proposal generators, domain packs, solvers, targets, finding detectors, data connectors and exporters are plug-ins with a conformance test each | 0.4 onward |
| Every figure in the documentation links the command that produced it | Now |
| Releases are built from the lock file, signed, and carry a bill of materials | 0.1 onward |

**Security.** Uploaded documents are untrusted input, and no proposal can run a command. Generated programs run in a container with no network and with time and memory limits. Case data never leaves the deployment and is never sent to a model.

## 7. Decisions needed from the owner

| Decision | Recommendation |
| --- | --- |
| Licence | Move from MIT to Apache-2.0 before the first outside contribution. The history shows three author identities and each must agree |
| Contribution terms | A sign-off on each commit under the Developer Certificate of Origin |
| Demonstration text | A public handbook or regulation once its reuse terms are confirmed. The Selling Guide cannot be committed |
| Database baseline | PostgreSQL 18 as the minimum, tested on 18 and 19 |
| Files to remove | The last row of the starting-point table |

## 8. Risks and stop conditions

| Risk | Sign | Response |
| --- | --- | --- |
| The emitted Catala cannot be made to agree with the reference | Parity failures in P1.6 that are not seeded defects | **Stop** at the week 9 checkpoint |
| Too little of the policy is computable | Fewer than about a third of the demonstration text's clauses become decisions | **Stop** and design a review and controls tool |
| Correcting a proposal is slower than writing the rule | Seen in the sessions | **Stop** and rethink extraction |
| The interface looks finished and is slow to work in | Review time per clause does not fall between sessions | Fix the queue and the keyboard path before adding screens |
| The editor takes longer than ten days | P2.7 is not half done at day five | Ship table and sentence editing in 0.3, the chart in 0.4 |
| Reviewers are hard to find | Fewer than three sessions booked by week 10 | Hold those, say so in the release notes, keep the editor behind a preview flag |
| The demonstration text needs constructs outside the MVP language | The second decision cannot be expressed | Choose decisions that fit and record the missing constructs with their cost |
| A solver query times out | Any `unknown` in the pilot or the second decision | It blocks approval. Split the decision. A second solver only with a measured case |
| Licence or reuse terms are not settled by week 3 | No agreement or no clear terms | Stay on MIT with the sign-off. Use an invented policy |
| One maintainer | Any interruption moves every date | A usable release at the end of each phase |

## 9. Reproduce the measurements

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

This document adds no code. Everything it says the product "does" describes the plan.
