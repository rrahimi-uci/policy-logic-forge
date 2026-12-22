# Policy workbench: MVP product plan and development plan

**MVP plan · 22 December 2026**

This document fixes two things: what the MVP (release 0.4) contains, and the task-level plan to build it. The reasons behind the design are in the [specification](policy-workbench-specification.md). The storage design, the open-source commitments and the phases after the MVP are in the [execution plan](../pilicy-formal-development-simulation.md). The market comparison is in the [product review](policy-workbench-product-review.md).

Every effort and date below is a planning estimate, not a measurement. The estimates are redone at the checkpoint in week 9.

## The plan on one page

The schedule assumes one engineer working full time from Monday 4 January 2027, with no allowance for holidays. At half time the dates double.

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
    P2.1 Prototype and five sessions            :p21, after p1x, 4d
    P2.2 to P2.3 PostgreSQL store and model service :p22, after p21, 9d
    P2.4 Clause inventory and proposals         :p24, after p22, 5d
    P2.5 to P2.6 Read-only web app, quickstart  :p25, after p24, 7d
    Release 0.2                                 :milestone, m2, 2027-04-09, 0d
    section 2b · Edit and review
    P2.7 Structured editing                     :p27, after p25, 10d
    P2.8 Jobs, findings, review queue           :p28, after p27, 6d
    P2.9 Glossary and name binding              :p29, after p28, 3d
    P2.10 Contracts and cases                   :p210, after p29, 6d
    Release 0.3                                 :milestone, m3, 2027-05-14, 0d
    section 2c · Compare and approve
    P2.11 Compare two revisions                 :p211, after p210, 5d
    P2.12 Evidence and approval page            :p212, after p211, 4d
    P2.13 Guide, formats, audit, hardening      :p213, after p212, 6d
    Release 0.4 · MVP                           :milestone, m4, 2027-06-04, 0d
```

| Release | Planned | Weeks | What a person can do with it |
| --- | --- | --- | --- |
| 0.1 | 5 March 2027 | 1 to 9 | Install the package and, from the command line, check a model file, run cases on it, compare two versions and emit Catala |
| 0.2 | 9 April 2027 | 10 to 14 | Start everything with one command and no model key, and read a policy as source, map and decision, with its findings |
| 0.3 | 14 May 2027 | 15 to 19 | Upload a policy, review proposals, edit the decision, settle findings, write and generate cases |
| 0.4 · MVP | 4 June 2027 | 20 to 22 | Compare two revisions, read the evidence on one page, approve a candidate and export it as a bundle |

The planned total is 22 weeks. The range in the execution plan is 16 to 23.

## Part 1 · Product plan

## 1. The MVP in one paragraph

A subject matter expert uploads a policy document. The workbench splits it into clauses, proposes a model of it, and shows that model as a policy map and as an editable flowchart, table and sentence for each decision. The expert corrects the model with the clause always beside it, sees where the policy is ambiguous, contradictory or incomplete, tests it on hand-written and generated cases, changes a rule and sees exactly which cases change, and approves a version. The approved version exports as a bundle that holds the model, the generated Catala program and the evidence. It runs on one machine for one user, with PostgreSQL as the only service to operate.

## 2. Who it is for

| User | What they need from the MVP |
| --- | --- |
| **Subject matter expert** (primary) | To confirm or correct a proposed reading of a policy quickly, without reading code, and to see consequences before committing |
| **Policy engineer** (works beside the expert) | To own the vocabulary and contracts, read the generated Catala and the solver results, and reproduce any result from the command line |
| **Approver** | One page that says what changed, what it affects, and what is still open. In the MVP this is the same local user under a recorded name |
| **Open-source evaluator** | To see a real decision and its findings within ten minutes of cloning, with no account and no key |

Expect the first users to work in pairs, an expert and a policy engineer. The editor removes syntax. It does not remove the need to think in typed facts, priority and defaults.

## 3. What the user does

```mermaid
flowchart LR
    U["1 · Upload<br/>policy text"] --> Q["2 · Review<br/>accept, edit, reject"]
    Q --> E["3 · Edit<br/>chart, table, sentence"]
    E --> F["4 · Settle findings<br/>ambiguity, contradiction, gap"]
    F --> T["5 · Test<br/>contract, cases, traces"]
    T --> C["6 · Compare<br/>two revisions"]
    C --> A["7 · Approve<br/>evidence on one page"]
    A --> X["8 · Export<br/>bundle with Catala"]
    F -.-> E
    T -.-> E
    C -.-> E
```

| Step | What the user sees | What the system does behind it | Arrives in |
| --- | --- | --- | --- |
| 1 · Upload | The document split into clauses, each marked mapped, excluded or unresolved | Clause inventory with stable IDs. Extraction proposes records. Nothing is written to the model without acceptance | 0.3 (read-only in 0.2) |
| 2 · Review | A queue of cards, one question each, ordered by how much depends on them | Each acceptance is one typed command recorded with a name | 0.3 |
| 3 · Edit | The decision as a chart, a table or a sentence, with the clause beside it | One command per gesture, type-checked at once, against the parent digest | 0.3 |
| 4 · Findings | A card with two readings, one concrete case on which they differ, and the resolutions that apply | Solver obligations and static checks, with witnesses reduced and shown in the user's units | 0.3 (read-only in 0.2) |
| 5 · Test | The contract of a decision, a form to enter a case, generated cases, and the route of a case drawn on the chart | Reference evaluator and Catala run every case. A disagreement between them blocks approval | 0.3 |
| 6 · Compare | The exact region where two revisions differ and the cases that change | Record-level difference in SQL, behaviour difference from the solver | 0.4 |
| 7 · Approve | What the text changed, what the model changed, the cases affected, the open questions and who decided each | The release gate checks every condition and binds the approval to the bundle digest | 0.4 |
| 8 · Export | A folder that can be reviewed in Git and rebuilt byte for byte | Canonical bundle: model, IR, Catala, source map, checks, cases | 0.1 from the command line, 0.4 from the interface |

## 4. Scope

**In the MVP**

| Capability | What ships | Limit in the MVP |
| --- | --- | --- |
| Upload and clause inventory | PDF and Word. Every clause accounted for as mapped, excluded or unresolved | Extraction needs a model, hosted or local. Without one, a project starts from a model file or the demonstration project |
| Knowledge graph | The policy map: facts, decisions, controls and their dependencies, generated from the model and stored in PostgreSQL tables | The map is navigated and used for binding names. It is never drawn by hand |
| Editable flowchart | Chart, table and sentence views of one decision, edited through typed commands, one per gesture | No free drawing and no backward edges. Past about eight tests the table is the better view |
| Dependencies and impact | Edges derived from typed reads and writes. "What this changes" before every save | Within one policy |
| Versions | Immutable revisions addressed by digest, a history that reads as sentences, undo, comparison of any two | A single line of revisions. No branches, merge or publication registry |
| Contracts | One input and output contract per decision, generated from its closure, exported as JSON Schema | |
| Cases and synthetic data | Cases entered by hand, generated at boundaries, for coverage, as negatives and as properties. A case file already in the contract's shape can be loaded | No mapping of real datasets. No cohorts |
| Findings | Contradiction, overlap, gap, unreachable or redundant rule, conflicting exceptions, undefined fact, underspecification, ambiguity, uncovered text | Ambiguity detection is incomplete by nature. The product says so |
| Catala | A generated, read-only program with a source map back to clauses, run in a container with no network | Catala 1.3.2, interpreter only |
| Evidence that the translation is right | Solver-checked obligations on the model, and agreement between Catala and an independent reference evaluator on every case | This is solver checking and testing. It is not a proof that the emitter is correct, and the interface never shows a single "verified" mark |
| Simulation of a change | Two revisions run on the same cases, with the changed ones listed and traced | Cases only, no volume estimates |
| Set operations | Difference in the interface. Difference, intersection, union and contradiction of two model files from the command line | Two models of the same policy family. Different policies need the alignment workflow, which comes later |
| Approval and export | An evidence page, an approval recorded against a digest, a reproducible bundle | One local user. No separation of author and approver |

**Language the MVP can express.** Booleans, whole numbers and money, enumerations, comparison, arithmetic with stated rounding, a rule with exceptions in a priority order, and a default. Dates, lookup tables, optional facts and aggregation are not in the MVP. A clause that needs them is kept as unresolved or tracked as a control, never forced into code.

**Not in the MVP**

| Left out | Why | Arrives in |
| --- | --- | --- |
| Mapping real datasets onto a contract, profiling, replay of recorded decisions, cohorts | It needs its own checks and sign-off, and the MVP has to prove the core loop first | 0.5, the release straight after the MVP |
| Sign-in, roles, comments, approval by a second person, publication registry | One user is enough to prove the product. The event log and digests they depend on are already in place | 0.6 |
| A decision API, compiled Catala, shadow mode, signed bundles | Serving needs the registry | 1.0 |
| Operations across different policies, three-way merge, dates and tables, a second domain | Each needs constructs or workflow beyond the pilot | After 1.0 |
| Real-time co-editing, a phone layout, a graph extension, a second solver | Nothing measured needs them | Not planned |

Real data is the largest thing left out. It is the first work after the MVP, and until then an expert can test on real cases by preparing a file in the contract's shape.

## 5. Screens

| Screen | Purpose | Release |
| --- | --- | --- |
| Projects | Open the demonstration project, start from a document or from a model file | 0.2 |
| Workspace | The one screen that carries the work: source on the left, canvas in the middle, inspector on the right, cases along the bottom. Layout and behaviour are in [the specification](policy-workbench-specification.md#the-workspace) | 0.2 read-only, 0.3 editable |
| Review queue | One card, one question, a key for accept, edit and reject | 0.3 |
| Findings | Cards with witness, readings, resolutions and a recorded disposition | 0.2 read-only, 0.3 with dispositions |
| Glossary | Every fact with its definition, type, unit and clauses. Bind two names to one fact | 0.3 |
| Cases | The contract, a form for a case, generated cases, results from both runtimes, the trace on the chart | 0.3 |
| Compare | Two revisions: what differs, on records and on behaviour, shown on the map and as cases | 0.4 |
| Evidence and approval | One page, readable in five minutes, with the gate's conditions and the approve action | 0.4 |
| History | Every command as a sentence, with undo | 0.3 |
| Drawer | Catala, IR and solver queries for those who want them. Closed by default | 0.2 |

The interface follows the seven principles, the visual language and the design tokens in [section 5 of the specification](policy-workbench-specification.md#5-visual-authoring-and-sme-workflows): the clause always in view, consequences before commitment, evidence shown as what it is, colour never used alone, light and dark themes.

## 6. The MVP is done when

1. A person with Docker and no model key clones the repository and sees the pilot's decision and its findings within ten minutes.
2. A reviewer who has not seen the pilot takes two decisions from the demonstration text from upload to an approved candidate without help, and settles every finding.
3. Every clause of the demonstration text is mapped, excluded with a reason, or listed as unresolved.
4. Every editing gesture produces exactly one command, and deleting all layout state loses no policy content.
5. After an edit, views redraw within 100 ms and the first changed cases appear within about 2 seconds. A result for an older digest is never shown.
6. Changing the pilot's threshold from 80 to 78 shows the exact region between the two values and the cases that change.
7. The generated Catala agrees with the reference evaluator on every conformance and regression case, and each of the four seeded translation defects is caught.
8. Approval is refused while any clause is unaccounted for, any blocking finding is open, any required check is missing, failed, unknown or timed out, or the two runtimes disagree.
9. Export, wipe and import of a bundle gives identical digests, and the event log's chain verifies.
10. The interface passes an automated WCAG 2.2 AA audit and a screen-reader pass, and a full review can be done from the keyboard.
11. The model, IR, bundle, command and case formats are published as versioned schemas, and the user guide covers the eight steps.

Items 2, 10 and 11 need a person's judgment. The rest are automated tests.

## 7. Measures and stop conditions

Recorded from the first sessions, with no target until there is a baseline: median time to confirm or correct a proposal per clause, share of clauses that become computable decisions, and findings opened per decision. The proposed targets with a number are a first finding resolved within 15 minutes by a new reviewer, and a System Usability Scale score of 80 or above across five sessions.

Stop and rethink in three cases. At the week 9 checkpoint, if the emitted Catala cannot be made to agree with the reference on the pilot. During phase 2, if fewer than about a third of the clauses in the demonstration text are computable decisions, because the product is then a review and controls tool and should be designed as one. In the sessions, if a reviewer needs more time to correct a proposal than to write the rule from the text.

## Part 2 · Development plan

## 8. Assumptions and stack

| Area | Choice |
| --- | --- |
| People | One engineer. Five outside reviewers for one hour each, recruited from week 4 |
| Core | Python 3.11 to 3.14, one distribution under `src/plf`, `uv` with a hashed lock file, `ruff`, `mypy`, an import-boundary linter |
| Checking | Z3 through `z3-solver`, Hypothesis, Catala 1.3.2 pinned in a container |
| Store | PostgreSQL 18 and 19, `psycopg` 3, plain SQL migrations and no ORM, because the schema relies on `WITHOUT OVERLAPS`, recursive queries and `COLLATE "C"` |
| Service | FastAPI and Pydantic. Server-sent events for job results, driven by `LISTEN` and `NOTIFY` |
| Web | React and TypeScript, React Flow, ELK layout, Radix primitives, Tailwind with one token set. Vitest and Playwright for tests |
| Delivery | One compose file: database, service, Catala runner, web application. Images built in CI |

Each row is argued in [section 13 of the specification](policy-workbench-specification.md#13-technology-choices-and-trade-offs). The tool names in the first and fourth rows are new here and are the owner's to change.

## 9. Work packages

Days are working days. "Where" is the target location in the layout of the execution plan. Each exit test is a test that can fail, and each work package is one pull request or a short series of them.

### Phase 0 · Safe and installable · weeks 1 to 3 · 15 days

| ID | Days | Tasks | Where | Exit test |
| --- | --- | --- | --- | --- |
| P0.1 | 7 | Write the [five defect probes](policy-workbench-specification.md#defects-to-fix-before-anything-is-built-on-this-layer) as failing tests. In `prove_table`, search for any differing outputs under overlap and quarantine the ANY hit policy. Bind every check to a digest of the decision's full meaning, including exceptions, grounding and refused siblings. Type-check operators, references, assignments, units and outputs. Reconcile `rule_reads` with compiled effects. Make replay resolve each side through the alignment and return a status per target. Add a strict admission function outside the legacy exporter | `utils/smt.py`, `utils/lexec_ir.py`, `utils/lexec_compile.py`, `utils/rule_dependencies.py`, `utils/regdelta_engine.py`, `tests/` | Each test fails before its fix and passes after. A changed exception invalidates old evidence. The existing 1,565 tests pass |
| P0.2 | 4 | `pyproject.toml` with extras for solver, server, extraction and development. Move code under `src/plf`. Lock file with hashes. A `plf` entry point. CI matrix on Python 3.11 and 3.14 with lint, types and tests | repository root, `.github/workflows/` | A clean container installs the package and runs `plf --help`. CI is green on both versions |
| P0.3 | 1 | Apply the licence decision. Notice file. Sign-off check in CI. Licence inventory generated from the lock file, tested against an allow list | repository root | No dependency has an unreviewed licence |
| P0.4 | 2 | Choose the demonstration text and two decisions in it that fit the MVP language. Record source, retrieval date and reuse terms beside it | `examples/` | The text is committed with its terms. If no public text has clear terms, an invented policy written for the project is used |
| P0.5 | 1 | Remove the files marked for removal, with the links that point at them. Move `research-plan.md` | repository root | The suite passes and no link points at a removed file |

### Phase 1 · A checked pilot from a model file · weeks 4 to 9 · 30 days · release 0.1

| ID | Days | Tasks | Where | Exit test |
| --- | --- | --- | --- | --- |
| P1.1 | 4 | JSON Schemas for clause, fact, statement, decision, control, relation, alignment and finding. Canonical serialization and SHA-256 digests for records and revisions. The editing commands as data, applied by a pure function to a revision. The pilot written as two model files, revisions A and B | `src/plf/model/`, `docs/formats/` | Linux and macOS runners produce the same bytes and digests for the pilot |
| P1.2 | 2 | The pilot's vocabulary in LinkML: each fact with type, unit, scale and allowed range. A binding check. The JSON Schema contract generated from it | `packs/mortgage/` | A name that is not in the vocabulary is refused with its location |
| P1.3 | 5 | IR v2 schema with decisions, a priority tree, defaults, rounding and definitions with parameters. Closure of one target. A type checker with typed refusals and locations. A set of seeded malformed models | `src/plf/ir/` | The pilot compiles. Each malformed model is refused with a reason |
| P1.4 | 2 | Reference evaluator on IR v2 with a full trace, sharing no code with the emitter or the solver adapter | `src/plf/ir/` | It reproduces the pilot's reference on all 3,010 cases of each revision |
| P1.5 | 4 | Obligation generator: total, no conflicting winners, every rule reachable, difference between two IRs. Z3 encoding with a budget, where a timeout is a blocking result. Witness reduction and replay on the evaluator | `src/plf/verify/` | The pilot's 14 results come from the adapter with no hand-written query |
| P1.6 | 5 | Emitter from the priority tree to Catala scopes, definitions and labelled exceptions. Source map. Runner image with no network and time and memory limits. Parity harness | `src/plf/catala/` | The emitted program replaces the hand-written one and agrees on all 6,020 runs. The four seeded defects are caught |
| P1.7 | 2 | Difference, intersection, union and three-way merge on records. Difference, common requirement, contradiction and the merge check on behaviour | `src/plf/model/`, `src/plf/verify/` | The 22 results of `policy_ops.py` are regenerated from two model files |
| P1.8 | 2 | Case file format with inputs, expected status and value, and origin. A runner that executes each case on the evaluator, the solver adapter and Catala. A CI job | `conformance/` | All three agree on every case |
| P1.9 | 1 | `plf check`, `plf run`, `plf diff`, `plf emit`. A README section that reproduces the pilot | `src/plf/cli/` | A person following the README reproduces the pilot from the command line |
| Checkpoint | 3 | Take a second decision from the demonstration text through the whole chain. Record every construct it needed and what each cost. Re-estimate phases 2a to 2c | `examples/` | A written go or no-go against the first stop condition, and revised estimates |

### Phase 2a · Store, service and read-only views · weeks 10 to 14 · 25 days · release 0.2

| ID | Days | Tasks | Where | Exit test |
| --- | --- | --- | --- | --- |
| P2.1 | 4 | Design tokens for light and dark. The workspace, the finding card and the approval page built in the real web stack on static pilot data, so that P2.5 reuses the components. A session script and questionnaire. Five sessions, held while P2.2 to P2.4 are built | `web/` | Each of the three screens has been changed at least once by what was observed. The changes are listed |
| P2.2 | 4 | Migrations for `record`, `membership`, `relation`, `event`, `publication`, `evidence`, `job` and `case_run`. Bundle export and import. The probe's queries as tests. CI against PostgreSQL 18 and 19 | `src/plf/store/` | Export, wipe, import gives identical digests. Every probe query passes against the real schema |
| P2.3 | 5 | Command endpoint that checks the parent digest and applies in one transaction. Hash-chained event append. Undo as an inverse command. Read endpoints for the source, map, chart and table projections. Published OpenAPI document. A command that verifies the log | `src/plf/server/` | A command against a stale parent is refused. The chain verifies |
| P2.4 | 5 | Clause splitter with stable IDs and three statuses. Agents 01 to 09 behind one proposal-generator interface, writing proposals and never the model. Provider adapters for a hosted model and an OpenAI-compatible local endpoint. A path with no model that imports a model file | `src/plf/extract/` | Every clause of the demonstration text has a status. Extraction runs against a local model. Everything else runs with none |
| P2.5 | 5 | Source view with clause status. Policy map and decision chart with automatic layout. Decision table. Shared selection across panes. Evidence marks. The drawer | `web/` | Selecting a clause highlights its rules in all three views |
| P2.6 | 2 | Compose file with the demonstration project loaded on first start. A scripted quickstart timed in CI. Images published by a release workflow | `deploy/` | Criterion 1 of section 6 |

### Phase 2b · Edit and review · weeks 15 to 19 · 25 days · release 0.3

| ID | Days | Tasks | Where | Exit test |
| --- | --- | --- | --- | --- |
| P2.7 | 10 | Editing in the table and sentence views first: literal, outcome, condition. Then the chart: exception, priority, split and merge. Immediate type, unit and range checks. The "what this changes" preview before save. History as sentences. Layout state stored apart from the model | `web/`, `src/plf/server/` | Every gesture in [the specification](policy-workbench-specification.md#a-flowchart-with-defined-meaning) produces exactly one command. Deleting all layout state loses nothing |
| P2.8 | 6 | Job table claimed with `SKIP LOCKED`. Workers for the evaluator, the solver and Catala, with results bound to a digest and stale ones discarded. The finding detectors of [section 8 of the specification](policy-workbench-specification.md#8-policy-quality-findings) that apply within one policy. Witnesses in the user's units. Dispositions with a name and a reason. The review queue with a key for each action | `src/plf/server/`, `src/plf/verify/`, `web/` | An edit shows changed cases within about 2 seconds. A result for an older digest is never shown |
| P2.9 | 3 | Glossary screen. A command that binds two names to one fact. A shared-fact coverage figure | `web/`, `src/plf/model/` | Binding two names reconnects the rules that use them, and coverage rises |
| P2.10 | 6 | Contract view and JSON Schema export. A case form built from the contract. Generated boundary, coverage, negative and property cases, each tagged with its origin and with an expected answer only once a person confirms it. Loading a case file in the contract's shape, with rejects explained. The route of a case drawn on the chart. A regression pack saved with the revision | `src/plf/verify/`, `src/plf/server/`, `web/` | A generated boundary case exposes the seeded rounding defect in the interface |

If P2.7 overruns, table and sentence editing ship in 0.3 and chart editing moves to 0.4. Review does not depend on the chart being editable.

### Phase 2c · Compare and approve · weeks 20 to 22 · 15 days · release 0.4

| ID | Days | Tasks | Where | Exit test |
| --- | --- | --- | --- | --- |
| P2.11 | 5 | Compare mode for two revisions. Record-level difference in SQL. Behaviour difference from the solver, with the region stated in the user's units. Five node states on the map. Both revisions run on the same cases on both runtimes | `web/`, `src/plf/server/` | Criterion 6 of section 6 |
| P2.12 | 4 | The gate's conditions evaluated and listed. The evidence page. An approval record bound to the bundle digest under a recorded name. Bundle export from the interface. The states draft, in review, candidate and approved | `src/plf/server/`, `web/` | Criteria 2 and 8 of section 6 |
| P2.13 | 6 | User guide for the eight steps. Format specifications. Automated accessibility audit and a screen-reader pass. Keyboard walkthrough. Timing tests for the quality bar. Change log, bill of materials, tag | `docs/`, `web/` | Criteria 10 and 11 of section 6. The [quality bar](policy-workbench-specification.md#quality-bar) is met and time per clause is recorded |

## 10. Dependencies between work packages

- **P0.1 blocks everything.** No evidence produced by the current proof layer can be trusted until the three blockers are fixed.
- **P0.3 and P0.4 block release 0.1,** not the engineering. Both wait on [owner decisions](../pilicy-formal-development-simulation.md#7-decisions-needed-from-the-owner).
- **P1.1 to P1.6 are a chain:** schema, vocabulary, IR, evaluator, solver adapter, emitter. P1.7 to P1.9 need all of them.
- **The checkpoint gates phase 2.** It is the first point where the cost of a language construct is known.
- **P2.1 gates P2.7.** The editor is not built until the prototype has been changed by five sessions. Recruiting starts in week 4 because it takes calendar time and no engineering time.
- **P2.3 gates all editing,** and P2.8 gates P2.10 and P2.11, which need background jobs.

## 11. Every release

A release is cut only when all of the following hold.

- CI is green on both Python versions and both PostgreSQL versions, and the conformance suite passes.
- The measurement scripts in `research/` still reproduce their recorded results.
- The formats that changed carry a new version, and the change log says what changed and how to migrate.
- A clean clone follows the README to the release's headline result.
- The release is tagged, built from the lock file, and carries a bill of materials.

## 12. Working method

- **One pull request per work package,** opened from its own branch, described with the repository's template, reviewed and merged by the owner. A large package is split into a short series.
- **Tests first where an exit test exists.** The failing test is the first commit of the pull request.
- **One milestone per release** and one issue per work package, so the remaining work is visible to outside readers.
- **A re-estimate at each release.** The plan's dates are replaced with what the last phase actually took.

## 13. Risks

| Risk | Sign | Response |
| --- | --- | --- |
| The emitted Catala cannot be made to agree with the reference | Parity failures in P1.6 that are not seeded defects | Stop at the week 9 checkpoint, as in section 7 |
| The demonstration text needs constructs outside the MVP language | The second decision cannot be expressed | Choose decisions that fit, record the missing constructs and their cost, and move them to the plan after 1.0 |
| The editor takes longer than ten days | P2.7 is not half done at day five | Ship table and sentence editing in 0.3 and the chart in 0.4 |
| Reviewers are hard to find | Fewer than three sessions booked by week 10 | Hold the sessions that exist, say so in the release notes, and keep the editor behind a preview flag until five are done |
| Extraction is weak on the demonstration text | Few proposals accepted unchanged | The product still works from a model file. Record acceptance rates and treat extraction as replaceable through its interface |
| The solver times out on a larger decision | Any `unknown` in the pilot or the second decision | A timeout blocks approval. Cross-check on the bounded enumerator, split the decision, and consider a second solver only with a measured case |
| The licence change cannot be agreed by all three author identities | No agreement by week 3 | Stay on MIT, add the sign-off, and release |
| Reuse terms of a public text stay unconfirmed | No clear terms by week 3 | Write an invented policy for the project |
| One maintainer | Any interruption moves every date | A usable release at the end of each phase, so that stopping at any release leaves something that works |

## 14. Before week 1, and the first week

**Decisions needed first:** the licence, the sign-off, the demonstration text, PostgreSQL 18 as the minimum, and the files to remove. The recommendations are in [section 7 of the execution plan](../pilicy-formal-development-simulation.md#7-decisions-needed-from-the-owner).

**The first five days**

1. Open the milestone and issues for phase 0.
2. Write the five defect tests and watch each one fail.
3. Fix the ANY-conflict defect in `prove_table`.
4. Fix the evidence-binding defect, so that a changed exception changes the query hash.
5. Fix the type-checking defect, and start on the two high-priority defects.

This document adds no code. Everything it says the product "does" describes release 0.4 as planned.
