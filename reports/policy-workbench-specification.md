# Policy workbench: product specification and engineering blueprint

**Product specification and engineering blueprint · 22 December 2026 · code reviewed at [`aad5ae7`](https://github.com/rrahimi-uci/policy-logic-forge/tree/aad5ae7406907a0ed1583c93e77945b4e24d8586)**

This document says what the workbench is and how its parts fit. The MVP, the experience commitments, the order of work and the open-source plan are in the [plan](../pilicy-formal-development-simulation.md). A comparison with existing products is in the [product review](policy-workbench-product-review.md).

## Verdict

The platform can be built. A subject matter expert (SME) can upload a policy, correct a proposed model of it on a canvas, see where it is ambiguous or contradictory, test it on real and generated cases, and publish a version whose every answer traces to a clause. Most of the parts have working precedent, and a one-decision mortgage pilot run for this report went through the whole chain, including a real Catala build.

Three assumptions in the product brief do not hold as written. The plan replaces each one.

1. **Graph, flowchart and Catala cannot be kept in sync. Generate them from one model instead.** Two editable representations drift, and reconciling them is a problem with no general solution. The workbench keeps a single versioned **policy model**. The knowledge graph, the flowchart, the decision table, the Catala program and the solver queries are all generated from it. An edit on any canvas is a typed command sent to the model, which validates it and redraws every view.
2. **"Formally verified" is three different claims.** A solver can check that the model is consistent, complete and changed only where intended. Nothing can prove that the model reads the text correctly, and that step rests on SME review. Whether the generated Catala computes what the model says is, in this plan, tested and structurally checked, with a route to a solver check later. The product must show which kind of evidence stands behind each claim and never a single "verified" mark.
3. **Only part of a policy is a computation.** Catala expresses decisions and calculations. It has no construct for a duty, a deadline or a procedure. In the committed mortgage fixture 60 of the 105 effects that compile are obligations, and 23 of 65 rules are typed as process or documentation rules. The workbench must keep those as tracked controls next to the computed decisions instead of forcing them into code.

The visual editor is part of the MVP, because it is the product. The order still matters: the five defects in [section 2](#2-gap-analysis-of-the-repository) come first, since a canvas that shows a green mark over today's proof layer would mislead its user.

### What was measured for this report

The pilot models one decision from the Fannie Mae Selling Guide: when primary mortgage insurance (PMI) is required. Everything is in [`research/mi_pilot`](../research/mi_pilot/README.md) and can be rerun.

| Step | Result |
| --- | --- |
| Solver checks on the hand-written model (Z3 5.5.0) | 14 of 14 queries returned the expected answer, including one ambiguity, one gap and the exact region changed by a threshold edit |
| Catala program (Catala 1.3.2, built from source in a container) | Type-checks and runs. It agrees with the Python reference on 3,010 of 3,010 cases for each of two versions, across four outputs |
| Four defects seeded into the Catala program | All four exposed. A rounding defect was exposed by 22 generated boundary cases and by none of the ten hand-named cases |
| A program with a missing default, and one with two unordered definitions | Both type-check. Both fail only when a case reaches them |
| Difference, intersection, union and contradiction of two models (Z3 5.5.0) | 22 of 22 queries returned the expected answer. A three-way merge with no record conflict undid a threshold change |

The model, the reference and the Catala program were written by hand by one author from one reading. Their agreement shows that the chain can be made consistent. It says nothing about whether the reading is right, and no emitter or editor exists yet.

### Feasibility by capability

| # | Capability in the brief | Verdict | The constraint that matters |
| --- | --- | --- | --- |
| 1 | Ingestion to a traceable knowledge graph | Feasible as a draft generator | Extraction output is a proposal. On the committed fixtures 47 of 65 mortgage rules and 18 of 88 privacy rules compile, and rules rarely share vocabulary |
| 2 | Editable graph and flowchart | Feasible as a structured editor | No free drawing. Every shape maps to a model construct. Flowcharts stop being readable beyond a handful of conditions, so a table view is required too |
| 3 | Dependencies, versions, impact | Feasible | Dependencies must be derived from typed reads and writes. Branch merging is the hard part and should come late |
| 4 | Rule contracts and data mapping | Feasible | Automatic mapping can only suggest. A wrong unit silently changes every result, so each binding needs a check and a sign-off |
| 5 | Ambiguity and contradiction analysis | Contradictions, gaps and dead rules: feasible. Ambiguity: detection only | No method certifies that a text is unambiguous. A misreading shared by every formalization is invisible |
| 6 | Catala compilation and formal verification | Compilation: feasible for computed decisions. Proof of the translation: not in the first releases | No mechanized semantics links this model to Catala. Catala's type checker does not catch gaps or conflicts |
| 7 | Simulation and testing | Feasible | Generated inputs carry no independent expected answer. Expected answers must come from SME examples, stated properties or recorded past decisions |
| 8 | Governance and execution API | Feasible, standard engineering | Automated operational use needs its own approval. Start as decision support |
| 9 | Difference, intersection, union and contradiction of policy models | Feasible once the two models share a vocabulary | The result depends on whether a rule is a definition or a duty. Records can merge cleanly while behaviour does not |

| Reader | Start here |
| --- | --- |
| Policy owner or SME | [Mortgage example](#1-one-mortgage-decision-through-the-whole-lifecycle) · [Visual authoring](#5-visual-authoring-and-sme-workflows) · [Interface and experience](#the-experience-the-interface-has-to-deliver) · [Findings](#8-policy-quality-findings) · [Simulation](#11-test-generation-and-simulation) |
| Engineer | [Gap analysis](#2-gap-analysis-of-the-repository) · [Architecture](#3-architecture) · [Policy model and IR](#4-the-policy-model-and-the-intermediate-representation) · [Catala](#9-compile-to-catala-and-execute) · [Technology](#13-technology-choices-and-trade-offs) |
| Verifier or release reviewer | [Verification](#10-verification-strategy-and-its-limits) · [Governance](#12-governance-and-the-execution-api) · [Failure modes](#14-failure-modes-and-what-to-do-about-them) |
| Planner, contributor or adopter | The [plan](../pilicy-formal-development-simulation.md) |

**Evidence words used throughout.** *Proved* means a machine-checked proof in a proof assistant. Nothing in this plan is proved, and a proof is considered only after release 1.0. *Solver-checked* means the answer to a satisfiability query over an encoding of the model, which holds for that encoding and its stated input domain. *Tested* means agreement on a stated set of cases. *Reviewed* means a named person accepted it.

## 1. One mortgage decision through the whole lifecycle

This section follows one decision from text to publication. Steps marked **ran** were executed for this report. The rest describe what the product will do. The reading of the Selling Guide below was written for this pilot and has not been reviewed by a mortgage specialist.

### Step 1. Upload and account for every clause

The source is the Selling Guide edition published on 2 September 2026, topics B7-1-01 (Provision of Mortgage Insurance) and B2-1.2-01 (Loan-to-Value Ratios). The loan-to-value (LTV) ratio is the loan balance divided by the property value. The PDF is held locally and is not in the repository.

Ingestion splits the text into clauses before any rule is extracted, and every clause must end up mapped to something or excluded with a reason.

| Clause | Text, shortened | Kind | Reading in the pilot |
| --- | --- | --- | --- |
| C1 | "Lenders must ensure that any mortgage insurance Fannie Mae requires for a mortgage loan is in place. Lenders must obtain and be able to produce evidence…" | Obligation | Not compiled. A control that becomes due when C2 requires insurance |
| C2 | "Unless the lender has provided another charter-compliant form of credit enhancement, the lender must obtain a primary mortgage insurance policy for a conventional first mortgage loan that has an LTV ratio greater than 80% at the time it is purchased for Fannie Mae's portfolio or securitized." | Decision with an exception | `pmi_required` |
| C3 | "(For this purpose, the LTV ratio is calculated based upon the unpaid principal balance of the mortgage loan at the time it is purchased or securitized by Fannie Mae.)" | Definition | The numerator is the unpaid principal balance (UPB) at acquisition |
| C4 | "For a purchase money loan, the value used in determining the LTV ratio is the lower of the sales price or the appraised value… For a refinance loan, the value used in originating the loan…" | Definition | `standard_value` |
| C5 | New York, properties other than co-ops: "Lenders must base their determination of when mortgage insurance is required solely on the appraised value of the property." | Exception by jurisdiction | Replaces the value basis: `mi_value` |
| C6 | New York: where insurance is not placed but the standard definition would have required it, deliver the loan with the absence reason "No MI Based On Original LTV" (Sort ID 429) | Decision | `mi_absence_reason_429` |
| C7 | B2-1.2-01: "The result of these calculations must be truncated (shortened) to two decimal places, then rounded up to the nearest whole percent." Examples: 94.01% becomes 95%, 80.001% becomes 80% | Definition | `ltv_whole_percent`, used twice |
| Excluded | Co-op rows of the New York table, coverage levels (B7-1-02), financed insurance premiums | Out of pilot scope | Cases return `unsupported` |

The committed fixture shows why the inventory comes first. Its rule for C2, [`R-120-004`](../fixtures/regdelta/mortgage_tier1/old_graph.json), cites the sentence up to "or securitized". The fixture has no rule for C3, C4, C5 or C7, so its `ltv_ratio_percent` input has no stated numerator, value basis or rounding.

### Step 2. Review the findings before editing anything

The workbench should open the review with the following list. Each item was confirmed by a solver query or by inspecting the fixture (**ran**), and each is a question for an SME, not a verdict.

| # | Finding | Kind | Evidence | What the SME decides |
| --- | --- | --- | --- | --- |
| 1 | "LTV ratio" names two quantities. B2-1.2-01 divides the *original loan amount*. C3 divides the *balance at acquisition* | Term with two definitions | The fixture has three differently named LTV inputs across its rules and binds none of them to a definition | Bind C2 to the C3 quantity, and name the two facts apart |
| 2 | C7's rounding may or may not apply to the C2 test | Ambiguity | Solver: the two readings differ. With a balance of $160,002 on a $200,000 value the ratio is 80.001%, which C7 delivers as 80. Rounded reading: no insurance. Unrounded reading: insurance required | Choose a reading. The pilot assumes the rounded one |
| 3 | A New York loan with no appraisal has no value basis. C4 lets a refinance be valued by an automated model, and C5 demands an appraised value | Gap | Solver: such a case is admitted by the input rules and has no definition | State the rule, or return `unknown` for those loans |
| 4 | C2 says when insurance is required and never says "otherwise it is not" | Missing default | A Catala program without the default type-checks and then stops with "no applicable rule" on the first loan at 78% | Confirm the default in writing. It then carries the SME's name, not the text's |
| 5 | The fixture rule both requires "no other credit enhancement" as a condition and lists "other credit enhancement" as an exception | Redundant, unreachable exception | Solver: the exception can never fire while the condition holds | Keep one. The pilot keeps the exception, which is how the sentence is written |
| 6 | "Charter-compliant form of credit enhancement" | Term that needs judgment | No rule in scope defines it | Treat it as an attested yes or no input with a required evidence note |
| 7 | The fixture links `R-120-004` to `R-120-003` (C1), but the first writes `primary_mortgage_insurance_policy_required` and the second reads `fannie_mae_required_insurance_or_loan_guaranty` | Asserted dependency with no shared fact | The fixture marks it `structurally_supported: false` | Confirm the link by binding both names to one fact |
| 8 | Co-op rules exist in the same table and are not modelled | Scope boundary | Clause inventory | Accept the exclusion for now, with its reason on record |

Finding 2 also shows a product requirement. The solver's own counterexample was a balance of 1,601 cents on a value of 2,001 cents. That is a correct witness and a useless one for a reviewer. Witnesses must be regenerated near realistic values before they are shown, which is how the $160,002 case was obtained.

### Step 3. Read and edit the model on two canvases

The **policy map** shows facts, decisions and their dependencies. The external facts on the left are the input contract. The map is derived from what each decision reads and writes, so it cannot disagree with the logic.

```mermaid
flowchart LR
    subgraph IN["External facts"]
        tx["loan.transaction_type"]
        sp["property.sales_price"]
        av["property.appraised_value"]
        ov["loan.origination_value"]
        ny["property.in_new_york"]
        upb["loan.upb_at_acquisition"]
        cf["loan.conventional_first"]
        ce["loan.other_credit_enhancement<br/>attested"]
    end
    sv["standard_value<br/>C4"]
    mv["mi_value<br/>C4, exception C5"]
    sl["standard_ltv_percent<br/>C3, C7"]
    ml["mi_ltv_percent<br/>C3, C7"]
    spmi["standard_pmi_required<br/>C2"]
    pmi["pmi_required<br/>C2"]
    r429["mi_absence_reason_429<br/>C6"]
    ctl[/"Control: insurance in place,<br/>evidence held · C1"/]
    tx --> sv
    sp --> sv
    av --> sv
    ov --> sv
    sv --> mv
    av --> mv
    ny --> mv
    upb --> sl
    sv --> sl
    upb --> ml
    mv --> ml
    sl --> spmi
    ml --> pmi
    cf --> spmi
    cf --> pmi
    ce --> spmi
    ce --> pmi
    pmi --> r429
    spmi --> r429
    ny --> r429
    pmi -.-> ctl
    classDef fact fill:#eef2f7,stroke:#51606f,color:#1c2630
    classDef decision fill:#e9f3ff,stroke:#356594,color:#102a43
    classDef control fill:#fff3d6,stroke:#986800,color:#382800
    class tx,sp,av,ov,ny,upb,cf,ce fact
    class sv,mv,sl,ml,spmi,pmi,r429 decision
    class ctl control
```

Opening `pmi_required` shows its **decision flowchart**. The chart is drawn from the rule and its exception: exceptions are tested first, then the general rule, then the default.

```mermaid
flowchart TD
    start(["pmi_required"]) --> enh{"Another charter-compliant<br/>credit enhancement?"}
    enh -- "yes" --> no1["Not required<br/>C2, exception"]
    enh -- "no" --> conv{"Conventional<br/>first mortgage?"}
    conv -- "no" --> no2["Not required<br/>default, confirmed in review"]
    conv -- "yes" --> ltv{"mi_ltv_percent > 80?"}
    ltv -- "yes" --> yes["Required<br/>C2"]
    ltv -- "no" --> no3["Not required<br/>default, confirmed in review"]
    classDef text fill:#e6f6ec,stroke:#237a47,color:#10472b
    classDef human fill:#fff3d6,stroke:#986800,color:#382800
    class yes,no1 text
    class no2,no3 human
```

The SME edits by acting on shapes. Clicking the `80` and typing `78` sends the command "set the literal of predicate `ltv` in rule `pmi_rule` to 78" against a named parent revision. Dragging a new branch onto the first diamond adds an exception. The colours matter: green outcomes are supported by a clause, amber ones exist because a reviewer confirmed them.

### Step 4. Fix the contract and map real data onto it

Each decision has a typed contract generated from the model and completed by the SME. A proposed form for the pilot, shortened:

```json
{
  "decision": "mortgage_insurance.pmi_required",
  "inputs": {
    "loan.upb_at_acquisition":       {"type": "money", "unit": "USD", "min": "0.01", "required": true},
    "loan.transaction_type":         {"type": "enum", "values": ["purchase", "refinance"], "required": true},
    "property.in_new_york":          {"type": "boolean", "required": true},
    "property.sales_price":          {"type": "money", "unit": "USD", "required_when": "purchase"},
    "property.appraised_value":      {"type": "money", "unit": "USD", "required_when": "purchase or in_new_york"},
    "loan.origination_value":        {"type": "money", "unit": "USD", "required_when": "refinance"},
    "loan.conventional_first":       {"type": "boolean", "required": true},
    "loan.other_credit_enhancement": {"type": "boolean", "required": true, "source": "attested"}
  },
  "outputs": {
    "pmi_required":          {"type": "boolean", "total": true},
    "mi_ltv_percent":        {"type": "integer", "unit": "percent", "rounding": "C7"},
    "mi_absence_reason_429": {"type": "boolean", "total": true}
  },
  "on_missing_required_input": "unknown, listing the missing facts",
  "out_of_scope": ["co-op share loans"]
}
```

A lender's loan file will not look like this. The mapping below uses invented column names to show the cases that matter.

| Contract fact | Source column | Transformation | Check that would catch a mistake |
| --- | --- | --- | --- |
| `loan.upb_at_acquisition` | `curr_upb` | Decimal dollars to money | Not negative, not above the original amount |
| `loan.transaction_type` | `loan_purpose` | `P` to purchase, `R` and `C` to refinance | Every value in the file is covered by the map |
| `property.in_new_york` | `prop_state` | Equals `NY` | Values are valid state codes |
| `loan.conventional_first` | `loan_type`, `lien_pos` | `CONV` and 1 | Reported share of true values, for the SME to sanity-check |
| `loan.other_credit_enhancement` | none | Unmapped | Every case returns `unknown` until someone attests it. No default is invented |
| comparison only | `ltv` | None | The file's own LTV is compared with the computed `mi_ltv_percent` |

The last row is the most useful one. A computed fact is never taken from the caller. If the file stores `0.79` where the model computes 80, the difference exposes a ratio stored as a fraction, a different value basis or a different rounding rule before any result is trusted.

### Step 5. Compile to Catala and check the translation (ran)

The Catala program for version A is [`mortgage_insurance.catala_en`](../research/mi_pilot/mortgage_insurance.catala_en). The part for C2 reads:

````text
## B7-1-01 General Requirements: primary mortgage insurance

```catala
scope MortgageInsurance:
  label pmi_rule definition pmi_required equals
    conventional_first and mi_ltv_percent > 80

  exception pmi_rule
  definition pmi_required under condition other_credit_enhancement
  consequence equals false
```
````

Three checks were run against it.

| Check | What ran | Result |
| --- | --- | --- |
| Structure | `clerk exceptions` prints the exception tree of a variable as JSON. `clerk json-schema` prints the scope's input schema | Tree for `pmi_required`: one base rule with one exception on `other_credit_enhancement`, as in the model. The eight required inputs equal the contract's |
| Behaviour | 3,010 cases through the interpreter for versions A and B, compared with the Python reference on four outputs | 6,020 of 6,020 runs agree |
| Sensitivity | Four defects seeded into the program: `>` changed to `>=`, the New York exception removed, the credit-enhancement exception removed, truncation replaced by rounding to nearest | Exposed by 509, 764, 109 and 22 cases. The ten named cases expose the first three and miss the fourth |

Two more facts about Catala came out of the run and shape the design. A definition with no default and two definitions with no stated order both pass the type checker and fail only at run time, so gaps and conflicts must be found by the solver before any code is emitted. And Catala reports a conflict even when the two definitions give the same value, so a table that allows agreeing overlaps has no direct Catala form.

### Step 6. Simulate a change (ran on the reference and on Catala)

Version B lowers the threshold from 80 to 78. This is the hypothetical edit already in [the fixture's edit manifest](../fixtures/regdelta/mortgage_tier1/edit_manifest.json), not a real announcement. All cases start from a conventional first mortgage, a purchase outside New York, no other credit enhancement, and a price and appraisal of $200,000.

| Case | What differs | LTV for the test | A · 80 | B · 78 | Note |
| --- | --- | ---: | --- | --- | --- |
| MI-01 | Balance $156,000 | 78 | No | No | Exactly 78.00% |
| MI-02 | Balance $156,020 | 79 | No | **Yes** | 78.01% rounds up |
| MI-03 | Balance $160,000 | 80 | No | **Yes** | Last changed value |
| MI-04 | Balance $160,002 | 80 | No | **Yes** | 80.001% truncates to 80. The unrounded reading says yes under A |
| MI-05 | Balance $160,020 | 81 | Yes | Yes | Above both |
| MI-06 | MI-05 with another credit enhancement | 81 | No | No | Exception wins |
| MI-07 | MI-05, not a conventional first mortgage | 81 | No | No | |
| MI-08 | Balance $162,000, appraisal $210,000 | 81 | Yes | Yes | Lower of price and appraisal |
| MI-09 | MI-08 in New York | 78 | No, reason 429 | No, reason 429 | Appraisal basis gives 78. The standard basis gives 81 |
| MI-10 | New York, balance $158,000, appraisal $210,000 | 76 | No | No, **reason 429** | Insurance unchanged. The delivery code changes |
| MI-11 | New York refinance, no appraisal | n/a | `unknown` | `unknown` | Finding 3 |
| MI-12 | Co-op share loan | n/a | `unsupported` | `unsupported` | Outside pilot scope |

Three levels of impact analysis answer three different questions, and the product should show all three.

- **Structural.** Following the map from the edited rule reaches `pmi_required`, `standard_pmi_required` and `mi_absence_reason_429`. This is instant and over-approximate.
- **Solver-checked.** `pmi_required` changes exactly where the other guards hold and the whole-percent LTV is 79 or 80, which is a ratio from 78.01% up to but not including 80.01%. The edit never removes insurance. It can change the absence reason while insurance stays the same, which is case MI-10.
- **Tested.** On the 3,010-case suite, insurance changed on 560 cases and only the absence reason on 86 more. These counts describe a suite built to crowd the boundaries. They say nothing about a loan portfolio. A portfolio estimate needs the lender's mapped file from step 4.

### Step 7. Approve and publish

The approver sees the clause diff, the changed region, the changed cases, the open findings and who decided each one. While any of the eight findings lacks a recorded decision, publication is refused. Once they are settled, the approval names the exact digest of the candidate, and the bundle (model, contract, Catala source, checks and cases) becomes immutable.

## 2. Gap analysis of the repository

### Capability by capability

| Capability | What exists | What is missing |
| --- | --- | --- |
| Ingestion and graph | [Thirteen agents](../ARCHITECTURE.md) extract entities and rules, validate, merge, check grounding and emit a JSON graph with source spans and per-claim evidence. PDF, Word and spreadsheet readers and OCR are in place | A clause inventory, so text that produced no rule is visible. Page-level locations. Amendment handling. Stable IDs across runs. A supplied vocabulary: the mortgage fixture uses 338 variable names in 65 rules and only 15 names appear in more than one rule |
| Visual authoring | Static HTML reports and DMN, BPMN and CMMN exports for viewing | Everything interactive. There is no server, no web application and no edit path back into the graph |
| Dependencies and versions | Dataflow derivation, a gating oracle, DAG partitioning, rule alignment and structural diff between two graphs | Version history, review records and approvals. Run on the mortgage fixture, the current derivation finds no dataflow dependency: 150 facts are written, 181 are read and 4 are both. The fixture itself declares 71 dependencies, 67 of them flagged as having no shared variable. No cycle, orphan or reachability report for the user |
| Contracts and data | Every rule lists typed variables with roles and some units. A LinkML business model is generated after compilation | A contract per decision with domains, missing-data behaviour and cross-field rules. Any dataset upload, mapping or validation |
| Quality analysis | Readiness and grounding checks, potential-conflict hints, a bounded enumerator, and [a solver probe](../research/agreement_smoke/README.md) that found 6 mortgage rules and 1 privacy rule that can never definitely fire | A real solver in the product path. Findings with witnesses and dispositions. Ambiguity detection outside a research script |
| Catala and verification | A typed IR (LExec) with whole-rule refusal, a Python reference evaluator for one table, proof records | Any Catala output. Decisions that span rules. Every committed "proved" table has a single rule, so nothing was compared |
| Simulation and testing | Replay of single rules against two snapshots (RegDelta), hand-written scenarios, and 76 extraction-written test vectors in the mortgage fixture | Whole-decision execution, case generation, property tests, cohort runs, traces a user can read. The test vectors are written by the extractor, so they are not independent |
| Governance and API | Nothing | Lifecycle, roles, audit trail, publication registry, execution service |

### Measurements on the committed fixtures

Rerun at the current commit. Both sides of each [Tier 1 fixture](../fixtures/regdelta) give the same counts.

| Fixture | Compiled / rules | Refused | Compiled with a review flag | Tables | Tables that returned a decision on the first scenario |
| --- | ---: | ---: | ---: | --- | ---: |
| [Mortgage](../fixtures/regdelta/mortgage_tier1) | 47 / 65 | 18 | 17 | 47, all single-rule. 46 "proved", 1 unknown | 0 |
| [Mobile privacy](../fixtures/regdelta/mobile_tier1) | 18 / 88 | 70 | 1 | 17, 16 single-rule. 16 "proved", 1 refused | 0 |

- **No table returns a decision.** Across both fixtures 0 of 64 tables decide the probe case, because every compiled rule carries context (jurisdiction, parties, dates) that the evaluator cannot resolve. A product built on this layer today could not tell a user whether a policy applies to a case.
- **"Proved" is vacuous here.** A one-rule table has no pair to compare. The proof says nothing about coverage, about the source, or about applicability.
- **Refusals are mostly about vocabulary and scope.** Ten of the 18 mortgage refusals are symbol conflicts. Forty-nine of the 70 privacy refusals are scope the IR cannot represent.
- **Much of the content is not a computation.** The mortgage rules are typed as 13 process, 10 documentation, 9 compliance, 13 eligibility, 8 constraint, 4 calculation and 8 other. Among compiled mortgage effects 60 of 105 are obligations.
- **Tests that pass today.** The 20 tests in the fixture replay, hit-policy and evaluator suites pass. [The property runner](../proofs/check_properties.py) passes its five checks. The mortgage fixture validator and the Tier 2 comparison script both succeed.

### Defects to fix before anything is built on this layer

Each is a small reproduced probe of the current code and should become a regression test. They come before any new feature.

| Priority | Reproduced observation | Required behaviour |
| --- | --- | --- |
| Blocker | In [`prove_table`](../utils/smt.py), two ANY rules with guard `x == x` write `y = x` and `y = false`. The first overlap agrees, so the proof says `proved`. At `x = true` [`evaluate_ir`](../utils/feel.py) returns `ANY_OUTPUT_CONFLICT` | Search for any differing outputs under overlap. Quarantine ANY until the conflicting witness is returned |
| Blocker | On [the compiler test rule](../tests/test_lexec_compile.py), failed grounding plus a refused sibling rule still yields a match. Adding a defeating exception changes the result without changing the table's query hash | Bind every check to the full meaning of the decision. A copied status string is not evidence |
| Blocker | Replacing a Boolean assignment with the number 123 passes schema and runtime validation and returns 123 | Type-check operators, references, assignments, units and outputs separately from the JSON shape |
| High | A rule that copies a value through an outcome `variable_reference` is read by the compiled effect and missed by [`rule_reads`](../utils/rule_dependencies.py), so no edge is derived | Reconcile all typed reads and writes with graph edges before ordering or invalidating anything |
| High | A threshold edit with a renamed rule ID aligns correctly, and replay then returns an empty result because it looks up one ID on both sides | Resolve each side through the approved mapping and return a status for every requested target |

## 3. Architecture

### One model, many projections

The approved policy model is the single source of truth. The policy model service is its only writer, and nothing else is edited.

```mermaid
flowchart TD
    DOC["Policy documents<br/>and amendments"] --> ING["Ingestion<br/>clause inventory · agents 01–09"]
    VOC["Supplied vocabulary<br/>and data model"] --> ING
    ING -->|"proposals, never direct writes"| PM
    subgraph CORE["Policy model service"]
        PM[("Policy model<br/>event log + immutable revisions")]
    end
    subgraph VIEWS["Generated views"]
        V1["Source and clause view"]
        V2["Policy map"]
        V3["Decision flowchart and table"]
        V4["Findings, contracts, cases"]
    end
    PM --> VIEWS
    VIEWS -->|"typed edit commands"| PM
    PM --> CMP["Compiler<br/>typed IR for one closed target"]
    CMP --> REF["Python reference evaluator"]
    CMP --> EMIT["Catala emitter + source map"]
    CMP --> SMT["Solver adapter · Z3"]
    CMP --> GEN["Case generator"]
    EMIT --> RUN["Catala runner<br/>pinned, sandboxed"]
    DATA["Datasets"] --> MAP["Reviewed mapping"] --> SIM
    GEN --> SIM["Simulation service"]
    REF --> SIM
    RUN --> SIM
    SMT --> EV[("Evidence store<br/>bound to model digest")]
    SIM --> EV
    EV --> GATE{"Release gate"}
    GATE -->|"blocked"| VIEWS
    GATE -->|"approved"| REG[("Bundle registry")]
    REG --> API["Versioned execution API"]
    classDef human fill:#fff3d6,stroke:#986800,color:#382800
    classDef formal fill:#e9f3ff,stroke:#356594,color:#102a43
    classDef release fill:#e6f6ec,stroke:#237a47,color:#10472b
    class V1,V2,V3,V4,GATE human
    class CMP,REF,EMIT,SMT,GEN,RUN,SIM formal
    class REG,API release
```

Three rules keep the principle honest.

- **Views hold no meaning.** A view may store layout, such as where a node sits on the canvas, keyed by stable IDs. Layout is excluded from the model's digest. Deleting all view state loses no policy content.
- **Generated artifacts are read-only.** Nobody edits the Catala file, the IR or a solver query. A change is made in the model and everything is regenerated. A build with equal inputs must reproduce the same bytes.
- **Machines propose, people dispose.** Extraction, mapping suggestions and suggested fixes arrive as proposals attached to the model. Only an accepted command changes it. Re-running extraction on an amended document produces a diff against the approved model and can never overwrite a reviewer's edit.

### Components and their contracts

| Component | Responsibility | Consumes | Produces | Must never |
| --- | --- | --- | --- | --- |
| Ingestion | Split sources into clauses, run the existing agents, attach proposals | Document bytes, vocabulary | Clause inventory, proposed records with evidence spans | Write to an approved revision |
| Policy model service | Validate and apply edit commands, keep the event log, cut revisions, answer graph queries | Commands with a parent digest | New revision, invalidated-evidence list, projections | Accept an edit against a stale parent |
| Compiler | Close a target over its dependencies, type-check, normalize to the IR | One revision, one target | IR with a semantic digest, or typed refusals with locations | Drop a refusal silently or invent a default |
| Reference evaluator | Execute the IR directly, with a full trace | IR, case | Result per target, trace | Share code with the emitter or the solver adapter |
| Catala emitter and runner | Print Catala from the IR, run it in a pinned sandbox | IR | Source, source map, typed results, diagnostics | Fall back to another runtime on error |
| Solver adapter | Encode obligations, run them, minimise and replay witnesses | IR, domain, properties | Verdict per obligation, witnesses | Report a result without its domain and budget |
| Case generator | Build boundary, coverage, negative and property cases | IR, contract, witnesses | Cases tagged with their origin | Attach an expected answer it computed itself |
| Mapping service | Suggest, validate and apply dataset mappings | Dataset profile, contract | Reviewed mapping, admitted cases, rejects with reasons | Send row data to a language model |
| Simulation service | Run cases on both runtimes, compare versions, explain | Bundle or candidate, cases | Results, traces, comparison report | Trigger any real-world action |
| Release gate and registry | Check the evidence package, record approval, publish, withdraw | Evidence, approvals | Immutable bundle, activation events | Publish with a blocking finding open |
| Execution API | Serve published bundles by version or date | Requests | Decisions with bundle digest and trace reference | Serve a draft, or answer when context is missing |

Each boundary is a versioned JSON schema. The reference evaluator, the emitter and the solver adapter are three separate implementations of the same IR semantics on purpose: their agreement is the main defence against a translation defect.

### What happens on one edit

```mermaid
sequenceDiagram
    actor SME
    participant UI as Editor
    participant PM as Policy model service
    participant C as Compiler
    participant Z as Solver adapter
    participant K as Catala runner
    participant S as Simulation service
    SME->>UI: change 80 to 78 on the LTV diamond
    UI->>PM: set_literal(rule pmi_rule, predicate ltv, 78, parent = digest A)
    PM->>PM: type-check, reject if parent is stale, append event
    PM-->>UI: draft revision B, redrawn views, 3 decisions marked stale
    PM->>C: build closure of the affected targets
    C-->>PM: IR and semantic digest, or refusals
    par solver
        C->>Z: obligations for B, difference query against A
        Z-->>PM: findings, changed region, witnesses
    and translation
        C->>K: emit, type-check, compare structure
        K-->>PM: program, source map, diagnostics
    end
    PM->>S: run regression, generated and witness cases on A and B
    S-->>UI: changed cases with traces, runtime agreement
    UI-->>SME: impact, findings, what still blocks approval
    SME->>UI: submit for approval
```

Structural feedback (redrawn views, stale markers) is synchronous. Solver, Catala and simulation work runs as background jobs whose results are bound to the draft's digest. If the SME edits again before they finish, the results are discarded as stale and never shown against the newer draft.

### Storage

An open-source platform is deployed by other people and used by more than one of them from its first service release, so it needs transactions, a stale-parent check, an audit log and a job queue from the start. One database gives all four, and one `docker compose up` starts it.

The knowledge graph is stored as ordinary tables. This is the important design choice, and it follows from the first rule of the architecture: the model has one home.

| Table | Holds | Why this shape |
| --- | --- | --- |
| `record` | One immutable version of one record, keyed by content digest, with its kind, logical ID and a `jsonb` body | Identical content is stored once. A record never changes, so a digest is a permanent address |
| `membership` | Which record versions make up a revision: revision, logical ID, digest | A revision is a set. Difference, intersection and union of two revisions are the SQL operators `EXCEPT`, `INTERSECT` and `UNION` |
| `relation` | Typed edges of one revision: kind, source, target | The graph. Derived from typed reads and writes, never drawn by hand |
| `event` | Every command, decision, approval and publication, in order, each carrying the hash of the one before | The audit trail in [section 12](#12-governance-and-the-execution-api) |
| `publication` | Which bundle is in force for a policy over which interval | The key `(policy, valid WITHOUT OVERLAPS)` makes two bundles in force at once impossible |
| `evidence`, `job`, `case_run` | Check results bound to a semantic digest, background work, simulation runs | Results for a superseded digest are never joined to a newer draft |

**What was measured.** [`research/pg_graph_probe`](../research/pg_graph_probe/README.md) loads the two committed fixtures into this schema on PostgreSQL 19.0 and compares each SQL answer with one computed in plain Python.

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
- **Isolation.** Row-level security per workspace when several organizations share one deployment, from release 0.6.
- **Version.** PostgreSQL 18 is the minimum, because the temporal key arrived there. Test on 18 and 19.

**Files still matter.** A revision or a bundle exports as canonical JSON, one record per file, and imports from the same form. The export is what goes into Git for review, what an evidence bundle contains, and what release 0.1 works on before any database exists. A build with equal inputs must reproduce the same bytes.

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

Compute a **semantic digest** over the normalized decisions, context, domains, dependencies, defaults, exception order and the semantics version. Bind every check to it. Compute the **bundle digest** over a manifest of content hashes that includes the evidence and the toolchain identity, and store approvals separately against that digest so the hash is not circular. Hashes detect drift. Only an authenticated approval record authorizes a release.

## 4. The policy model and the intermediate representation

### Records in the model

A stable logical ID survives edits. A revision ID names one immutable version of a record. A section number, a generated variable name or a positional `table_1` is only an alias.

| Record | Required content |
| --- | --- |
| Policy, source, clause | Owner, authority, scope, dates, document digest, page, section, exact span, excerpt digest. Byte and normalized-text offsets with a map between them |
| Fact | Qualified ID, aliases, subject binding, type, unit, scale, allowed values, whether it is external, derived or attested, evidence. Two people's ages stay two facts even if the local name matches |
| Statement | One of: decision rule, definition, obligation, prohibition, permission, procedure. Its clauses, the facts it reads and writes, condition tree, effect. Only decision rules and definitions compile |
| Decision | The single owner of an output fact: its base rule, exceptions with explicit priority, default, totality, contract |
| Control | An obligation or procedure kept for tracking: who must do what, by when, with what evidence, and which decision triggers it |
| Relation | Source and target revisions, kind (`reads`, `writes`, `overrides`, `defeats`, `defines`, `triggers`, `cites`), whether derived or proposed |
| Alignment | Pairs of facts from two models or from a model and an external standard, each with a relation (same, broader, narrower, converted by a stated function), the reviewer, and the digests of both sides |
| Interpretation | The alternative readings of a clause, the distinguishing case, the chosen reading, who chose it and why |
| Finding | Kind, severity, witness, clauses, suggested resolutions, disposition, reviewer |
| Contract, mapping | As in [section 7](#7-rule-contracts-and-data-mapping) |
| Case, run, check | Origin, inputs, expected answer and who supplied it, pinned bundle, trace, obligation IDs. Case payloads live apart from the policy graph |

Four rules make the model checkable.

1. **Account for every clause.** Index the source before extraction. Map each clause to candidate statements, to a reviewed exclusion with a reason, or to an unresolved item. A missing page, an ambiguous cross-reference or a synthetic span blocks the affected scope.
2. **Resolve identities before compiling.** Bind every name to a fact ID through a reviewed vocabulary for the domain. Reject collisions such as `foo-bar` and `foo_bar`, incompatible units and types chosen by processing order. Require an explicit conversion between percentage points and ratios. This is the step the fixtures show to be weakest.
3. **Derive dependencies from typed expressions.** Include scope tests, guards, exceptions, referenced outputs and defaults. Group every writer of a fact. Reject cycles, missing producers and unresolved priority. Recompute after every edit.
4. **Close the target before certifying it.** From the requested outputs collect every upstream decision, competing writer, override and definition, including statements the compiler refused. If unclassified material could affect the target, block it.

### The IR

The intermediate representation (IR) is the compiled form of one closed target. It is a new version of the existing [LExec contract](../plan/lexec-ir-v1.schema.json) and is derived, never edited. Its job is to give the reference evaluator, the Catala emitter and the solver adapter one precise thing to agree on.

| Construct | First release | Later, each behind its own conformance tests |
| --- | --- | --- |
| Facts | Booleans, closed enumerations, bounded integers, money as integer cents. Comparisons, set membership, `and`, `or`, `not`, `min`, `max` | Dates and durations, scaled decimals, lookup tables |
| Arithmetic | Linear integer arithmetic. A ratio compared with a constant, compiled by cross-multiplication. Named rounding functions such as `ltv_whole_percent` | A ratio used as a value in further arithmetic, with bounded inputs |
| Scope | Reviewed selection by version and context. Typed scope guards. Missing, out of scope and false are three different things | Several interacting authorities, conditions on time inside rules |
| Decisions | One owner per output. A base rule, exceptions with explicit priority, an explicit default for total outputs. Reusable definitions as functions | Agreeing overlaps (ANY) once the proof defect is fixed, aggregation over lists |
| Missing data | The full input contract is validated first. A missing required fact stops at `unknown` | Optional facts with presence flags, three-valued evaluation that needs only the facts on the path taken |
| Not compiled | Free text, arbitrary code, inferred priority, cycles, collections, duties and procedures | Obligations and deadlines, once actor, action, time and proof of performance are modelled |

The ratio row comes from the pilot. An LTV test divides one input by another, which is nonlinear and outside the fragment where a solver always answers. Writing "whole-percent LTV above 80" as `10000 × balance ≥ 8001 × value` keeps every query linear. The pilot confirmed that form against the division form on 200,000 random comparisons. Each such rewrite is a small proof obligation of the compiler and needs its own test.

## 5. Visual authoring and SME workflows

### Three views, one model

| View | Shows | The SME does here |
| --- | --- | --- |
| Source | The document with each clause coloured by status: mapped, excluded, unresolved | Selects text and links it to a statement, or excludes it with a reason |
| Policy map | Facts, decisions and controls with their dependencies | Navigates, sees what a change reaches, binds two names to one fact |
| Decision | One decision as a flowchart, a decision table or an exception tree | Edits conditions, outcomes, exceptions and priority |

Selecting anything in one view highlights it in the other two. A diamond leads to its clause, and a clause leads to every rule that cites it.

### A flowchart with defined meaning

Policies are written as a general rule with exceptions, and Catala keeps that shape. A flowchart imposes an order of questions that the text does not have. The workbench resolves this by drawing each chart from the decision's priority tree: the most specific exception is asked first, then the rule, then the default. The chart is therefore a rendering, and two SMEs looking at the same model always see the same chart.

The editor is structured. A user cannot draw an arbitrary shape or a backward edge. Each gesture is one command:

| Gesture | Command | Immediate check |
| --- | --- | --- |
| Type a new value in a diamond | `set_literal` | Type, unit and allowed range of the fact |
| Drop a condition onto an edge | `add_condition` | The fact exists or is created as a proposal that needs a definition |
| Drag a branch out of a diamond | `add_exception` | It needs an outcome and at least one clause, or a reviewer's justification |
| Reorder two exceptions | `set_priority` | Only offered where the two can both apply |
| Change an outcome box | `set_outcome` | The output's type. Every other writer of that fact is shown |
| Split or merge rules | `split_rule`, `merge_rules` | Clause links are carried over and shown for confirmation |

Nested conditions are a condition tree. A diamond can hold a compound test such as "purchase and price below appraisal" and expand on click. A reusable rule is a definition with parameters, shown as its own node and referenced wherever it is used: `ltv_whole_percent` appears twice in the pilot. A cross-policy reference imports another policy's published decision by digest, and a new version of that policy marks the importer as needing re-verification.

### The experience the interface has to deliver

The parts above say what can be edited. This part says what the product should be like to use, which is what an SME will judge it on. Seven principles follow from the work the user is actually doing: reading a legal text and deciding whether a model of it is right.

| Principle | What the user sees |
| --- | --- |
| The clause is always in view | Any screen that shows logic shows the text it came from beside it. Selecting a shape scrolls the document to its clause and back |
| One decision at a time | Review is a queue. Each proposal or finding is one card with one question, answered by accept, edit or reject, with a key for each |
| Consequences before commitment | Every edit shows what it changes before it is saved: decisions reached, cases that flip, findings opened or closed |
| Evidence is shown as what it is | Four marks used everywhere, each with its own shape, colour and word: reviewed, solver-checked, tested, not checked. Each opens to who, when, over what and how many |
| Nothing is lost | A draft saves on every command. Every action can be undone, and the history reads as a list of sentences |
| The user's language | "$160,002" and "Section B7-1-01", never cents or internal IDs. Explanations are sentences built from the trace |
| Calm by default | Catala, the IR and solver queries sit in a drawer for those who want them. The default screen shows the policy and nothing else |

### Five screens

The interface is kept small on purpose. Every screen a reviewer has to learn is a cost, so a feature gets a panel or a drawer in an existing screen before it gets a screen of its own.

| Screen | Holds |
| --- | --- |
| Home | Projects, the demonstration project, and the live view of an extraction run |
| Workspace | Source, map, chart and table, the inspector and the cases. The glossary is a panel of the map. History, Catala, the IR and solver queries are drawers |
| Review | One queue for proposals and findings |
| Compare | Two models in the workspace's own panes |
| Approve | The evidence on one page and the approval |

The look and feel is stated as commitments with a check for each in [the plan](../pilicy-formal-development-simulation.md#2-the-experience): one design system built before any screen, both themes, designed loading, empty, error and locked states, and a gate every screen passes before it ships.

### The workspace

One screen carries the work. The document is on the left, the canvas in the middle, the selected item on the right, and cases along the bottom. The sketch below uses the pilot's content. The marks ●, ◆ and ▲ stand for reviewed, solver-checked and tested.

```text
┌───────────────────────────────────────────────────────────────────────────────────────────────────┐
│ Mortgage insurance · Draft B from A · WHAT IF       6 of 7 clauses · 3 findings open   [ Submit ] │
├───────────────────────────┬────────────────────────────────────────┬──────────────────────────────┤
│ SOURCE                    │ DECISION  pmi_required  Map·Chart·Table│ INSPECTOR                    │
│                           │                                        │                              │
│ B7-1-01 General           │   ◇ Other credit enhancement?          │ LTV test                     │
│ Requirements              │       yes: Not required                │ Clause C2 ● reviewed         │
│                           │   ◇ Conventional first mortgage?       │                              │
│ ▌Unless the lender has    │       no: Not required                 │ mi_ltv_percent > [ 78 ]      │
│ ▌provided another…        │   ◇ LTV above 78?   (changed)          │ was 80 in revision A         │
│ ▌LTV ratio greater        │       yes: Required                    │                              │
│ ▌than 80%…                │       no: Not required                 │ WHAT THIS CHANGES            │
│                           │                                        │ 3 decisions reached          │
│ ░ (For this purpose, the  │                                        │ Insurance newly required     │
│ ░ LTV ratio is…) not      │                                        │ where LTV is 79 or 80        │
│ ░ mapped yet              │                                        │ ◆ solver-checked             │
├───────────────────────────┴────────────────────────────────────────┴──────────────────────────────┤
│ CASES    Revision A · 80    Revision B · 78    4 of 12 changed        ▲ both runtimes agree       │
│ MI-03    Balance $160,000   LTV 80       No       Yes                 click to trace on chart     │
│ MI-10    New York, $158,000 LTV 76       No       No, reason 429      downstream only             │
└───────────────────────────────────────────────────────────────────────────────────────────────────┘
```

- **The top bar always answers three questions:** which policy and revision, which mode, and what still blocks submission.
- **Selection is shared.** Choosing a clause, a shape, a finding or a case highlights the related items in every pane.
- **The path lights up.** Clicking a case draws its route through the chart, with the value at each test. In a comparison the two versions' routes are drawn in two colours, so the reviewer sees where they part.
- **A citation can be checked in one click.** It opens the source at the cited span, highlighted. If the stored excerpt no longer matches the text, the interface says so instead of scrolling to the nearest guess.
- **The map keeps its reader oriented.** Selecting a node fades everything outside its neighbourhood, labels appear by zoom level, and a minimap shows where the view sits.
- **The canvas lays itself out.** Users never drag wires. The map reads left to right and a decision top to bottom. When the model changes, shapes move with a short animation so the reader keeps their place. Zooming out collapses detail to decision names.

### Six moments that decide how it feels

1. **First upload.** The document appears split into clauses within seconds, and proposals stream in section by section. The run shows its steps with timers, cost and a filterable log, and a reload re-attaches to it. The screen is never empty and never shows a spinner alone.
2. **The review queue.** Proposals arrive ordered by how much depends on them. Each card shows the clause, the proposed rule in a sentence, and its evidence marks. Accepting several at once is offered only where independent formalizations agree and no numeric boundary is involved, and each acceptance is still recorded by name.
3. **An edit.** Typing 78 over 80 changes the shape at once and marks it as changed. The reference evaluator gives a first list of changed cases within about two seconds. The solver's exact region and the Catala confirmation follow in the background and replace the provisional marks when they arrive.
4. **A finding.** The card shows the two readings side by side, one concrete case on which they differ with the differing outcome highlighted, and buttons for the resolutions that apply. Choosing one asks for a reason in a sentence and closes the card.
5. **A status that is not an answer.** `unknown`, `unsupported` and the other statuses each have a plain sentence and a next action: "This loan has no appraised value, and New York loans need one. Add the value or exclude the loan."
6. **Approval.** The approver gets one page: what the text changed, what the model changed, the region of cases affected, the open questions and who decided each one. It should be readable in five minutes. Approving locks the revision: editing controls disappear, and older revisions open read-only.

### Comparing two models

Compare uses the workspace's own panes, and it takes any two models: two revisions, two branches or two different policies. It has three steps.

1. **Align.** Matched terms are listed with unmatched ones beside them, and a coverage figure says how much of each model the comparison can speak for. Two revisions of one policy align by ID with nothing to review.
2. **Read the result.** It opens with one proportional bar: only in the first, common, only in the second. Below it are four questions, each a tab: what differs, what both require, what holds if both are in force, and where they cannot both be satisfied. Every row opens a concrete case in the user's units.
3. **See it on the map.** Each node takes one of five states: only in the first, only in the second, in both and the same, in both and different, in conflict.

A combination can be saved as a new draft and goes through review like any other. It is never an approved model on its own. The operations behind this mode are defined in [section 6](#operations-on-policy-models).

### Visual language

- **Colour carries meaning and nothing else.** Surfaces are neutral. Green marks an outcome supported by a clause, amber one that exists because a reviewer confirmed it, red a blocking finding, blue a change in this draft, and a grey hatch anything stale and being recomputed. The diagrams in this report already follow the first two.
- **Never colour alone.** Every state also has a shape or a word, so the interface works for colour-blind users and in print.
- **Typography separates voices.** The policy text is set like a document. Interface text uses one sans-serif family. Monospace appears only in the drawer that shows code. Money and counts use tabular figures so columns align.
- **Motion explains a change and nothing else.** Transitions last 150 to 200 ms, keep the reader's place, and are off when the system asks for reduced motion.
- **Light and dark themes** come from one set of design tokens, which also hold spacing, type sizes, radius, elevation, motion and the semantic colours. No screen uses a value that is not a token.

### Quality bar

These are proposed targets, to be tuned in the first sessions with users.

| Measure | Target | Checked by |
| --- | --- | --- |
| Response to an edit | Views redraw within 100 ms | Automated timing on the pilot |
| First changed cases after an edit | Within 2 seconds from the reference evaluator, full confirmation in the background with visible progress | Automated timing |
| Canvas | Smooth panning and zooming with 200 shapes on screen. Larger maps collapse into groups | Frame-rate test |
| Keyboard | Every review action has a key. A full review can be done without a pointer | Scripted walkthrough |
| Accessibility | WCAG 2.2 level AA. The table view is the non-visual equivalent of the chart | Automated audit and a screen-reader pass |
| Learnability | A reviewer new to the product resolves a first finding within 15 minutes without help | Five observed sessions |
| Usability score | System Usability Scale of 80 or above across those sessions. 68 is the commonly cited average | Questionnaire after each session |
| Review speed | Median time to confirm or correct a proposal, recorded per clause | Product telemetry, no target until measured |
| Recovery | No action without undo, no dialog without a way out. History lists each field change as "from, to", and a revert is a new entry | Design review |
| States | Every screen has designed loading, empty, error and locked states, in both themes | The experience gate in the plan |

### Design before build

Build the design system first: tokens, both themes and the component set on a living style page. Then build the workspace, a review card and the approval page on it as a clickable prototype with the pilot's real data, and put it in front of five reviewers before writing the editor. Change it, then build. This is the one step in the plan that needs people outside the project, and it is cheaper than discovering after phase 2 that review is slow.

### Where the visual approach stops

- **Charts do not scale.** A decision with many independent conditions draws as a chart with many paths. The same decision is always available as a table, and the editor should suggest splitting a decision into named sub-decisions when a chart grows past roughly eight diamonds. That number is a starting guess to tune with users.
- **"No programming" is only partly true.** The editor removes syntax. It does not remove the need to think in typed facts, priority and defaults. Expect the first users to work in pairs: an SME who knows the policy and a policy engineer who owns the vocabulary and contracts. Catala's own method pairs a lawyer with a programmer for the same reason.
- **Review, not authoring, is where the time goes.** Extraction will propose most of the structure. The product succeeds if confirming or correcting a proposal takes seconds and the reviewer always sees the clause beside it.

## 6. Dependencies, versions and impact

**Dependencies** are computed from the model, so they cannot be wrong in the way an asserted link can. The policy map reports:

| Report | How it is found |
| --- | --- |
| Upstream and downstream of a node | Graph traversal over `reads` and `writes` |
| Circular dependency | Strongly connected components. Blocks compilation of the cycle |
| Orphaned rule | No path to any declared output and no control it triggers |
| Unreachable rule or branch | Solver: no admitted case makes it win |
| Missing producer, competing writers | A fact that is read and never written, or written by two decisions |
| Proposed link with no shared fact | An extraction-asserted dependency that typed reads and writes do not support |

**Versioning** works at two levels. Every record has revisions, and a policy revision is the set of record revisions it contains. Comparing two policy revisions lists changed records, then changed behaviour.

- **Edits are events.** Each records the actor, time, parent digest, target, old and new value, reason and clauses. A stale parent is rejected. An evidence failure is never cleared by editing a flag.
- **Forks before merges.** A fork is a new line from a published revision and is cheap. A merge is not: two branches that each add an exception to the same rule merge cleanly as text and conflict in meaning. The first releases offer forks and comparison. Three-way merge by record ID comes later, with every merged target re-verified from scratch and the merge checked by behaviour as described below.
- **Time and authority are inputs.** Record the validity interval (`valid_from` inclusive, `valid_to` exclusive) and the registry time separately. A request supplies `as_of` and optionally `known_at`. Missing context returns `unknown`, no applicable version returns `out_of_scope`, and unresolved competing versions return `conflict`. The newest file is never chosen by default.
- **Rollback is an event.** Withdraw the current bundle and activate a previous approved one if its validity still allows it. Past runs are never rewritten. Runs made on the withdrawn bundle are listed for replay.

**Impact analysis** has the three levels shown in the mortgage example: structural reach, the solver-checked region of change, and counts on cases. They must be labelled separately in the interface, because the first over-approximates, the second is exact only for the encoded model, and the third depends entirely on which cases were run.

### Operations on policy models

Four operations take two models and return something a person can review. They apply to two revisions of one policy, two branches, or two different policies such as an investor rule and a lender's overlay.

| Operation | On records | On behaviour | Returns |
| --- | --- | --- | --- |
| `difference(A, B)` | Records only in A, only in B, and changed, by logical ID and content digest | The admitted cases the two treat differently, as a formula with a witness, or a statement that none exists | A change set and a region |
| `intersection(A, B)` | Records in both with the same digest | For decisions, the region where both give the same answer. For duties, the requirement both impose | A common core, read-only |
| `union(A, B, combining rule)` | Every record of both. The same ID with different content is listed for a choice | A case must satisfy both. Where they collide, the combining rule decides or a contradiction is raised | A draft model and findings |
| `contradiction(A, B)` | A fact with two definitions. An output with two owners | The cases for which no outcome satisfies both, with a witness | Findings |

Eight rules keep the results meaningful.

1. **Align first.** The operations run over an alignment record that pairs the facts of the two models. A decision that reads an unaligned fact is left out of the behavioural result and listed, and every result states its coverage. In the pilot, two models that both say "LTV" on different value bases decide differently on New York loans and nowhere else. A union by name would have hidden that. An alignment is a stored, versioned record. A model may suggest pairs, a reviewer confirms or overrides each one, and an operation pins the version it used, so a later re-match never changes a past result.
2. **Two levels, always labelled.** The record level says what was edited. The behaviour level says what it does. Neither replaces the other.
3. **The kind of statement selects the meaning.** Decision rules and definitions are compared as functions: the same inputs must give the same output. Obligations, prohibitions and permissions are compared as constraints on a case. The pilot shows how much this matters. Read as definitions, revisions A and B contradict each other on every case where they differ. Read as duties, they never do, and B simply demands more.
4. **Say which way the operation runs.** Putting two sets of rules together narrows the set of cases that comply, and keeping only shared rules widens it. The interface asks the question in words, "what holds if both are in force", and never shows a bare set symbol.
5. **Combining rules are chosen and recorded.** The default is to stop on a contradiction. The alternatives are that a named authority prevails, that the later effective date prevails, or, for duties with an order between them, that the stricter one prevails. None is inferred. Each choice shows its consequences before it is saved: in the pilot, letting an invented rule prevail over revision B left exactly the behaviour of revision A.
6. **Results are derived.** Each carries the digests of both inputs and of the alignment, and is stale when any of them changes. A union becomes a draft and goes through review.
7. **Relations between rules are proved, not guessed.** A comparison may say that one rule is the same as another, stricter than it, or a refinement of it. Each label is stated only when the solver proves the implication over the aligned facts, and is otherwise shown as a suggestion. In the pilot, "B is stricter than A" is the proved statement that B implies A.
8. **A merge is checked by behaviour.** A three-way merge is a union relative to a common ancestor. After it, the cases the merge changes from the base must be the cases either branch changed. If not, the merge raises a finding with a witness.

**Measured on the pilot.** [`research/mi_pilot/policy_ops.py`](../research/mi_pilot/policy_ops.py) holds revisions A and B as seven records each, compiles the insurance decision from the records, and asks the solver 22 questions. All returned the expected answer. Policy C, "no insurance at or below 80", is invented for the test.

| Question | Result |
| --- | --- |
| Cases A and B decide differently | Exactly 78 < LTV ≤ 80 with the other guards true |
| Read as definitions: one answer that satisfies both inside that region | None exists |
| Read as duties: a loan that cannot comply with both | None exists. B implies A |
| A loan that cannot comply with both B and C | Found, and only inside the region B added |
| Merge of a branch that moves 80 to 78 with a branch that adds "at or below 80, not required" | No record conflict. The merged decision equals the base, so the threshold change is gone |

The full list is in [the pilot's README](../research/mi_pilot/README.md). The merge row is the case for rule 8. The second branch adds a restatement that changes nothing by itself and touches a different record. Merged, it overrides the new threshold on exactly the loans the first branch meant to catch.

The contradiction rows give a cheap routine for rule changes. While each policy constrains one case at a time, and the previous revision had no contradiction with the policies it is combined with, a new revision can only introduce one inside its difference from the previous revision. Only that region needs testing.

**Limits.**

- A behavioural intersection is a region, and a region does not come back as readable rules. The product shows it with cases. Writing it as sentences is rule synthesis, which this plan does not attempt.
- The operations take two models. Questions over more, such as "required by at least two of these three", are later work and reduce to the same queries.
- Equivalence is stated for complete inputs. Two models equal on every complete case can still differ when a fact is missing.
- On the vocabulary, a term absent from one policy is not denied by it. Differences of vocabulary are reported at the record level only.
- Prior work and what other products offer are covered in the [product review](policy-workbench-product-review.md#prior-work).

## 7. Rule contracts and data mapping

A **contract** belongs to a decision and is generated from the closed target, then completed by the SME.

| Part | Content |
| --- | --- |
| Inputs | Fact ID, type, unit, scale, allowed values or range, required, conditionally required, or optional |
| Cross-field rules | For example: a purchase has a sales price |
| Outputs | Type, unit, whether the decision is total, the statuses it can return |
| Missing-data behaviour | Per input. The default is `unknown` with the missing facts listed |
| Attested inputs | Facts that a person supplies with evidence because no rule computes them |
| Scope | What the decision does not cover |

A single rule can be tested alone, with its upstream facts supplied by hand. That mode is labelled as a rule test, because in a full run a computed fact is never accepted from the caller.

The contract is also the input domain for every solver query. An SME who marks a witness as impossible ("a loan cannot be both a purchase and have no price") is adding a cross-field rule, which is reviewed and versioned like any other edit.

A **mapping** binds one dataset layout to one contract version. It is a reviewed, versioned record written in a small declarative vocabulary: take a column, cast, convert a unit, map codes to an enumeration, compute simple arithmetic, or leave unmapped. Arbitrary code is not allowed, so that a mapping can be read, compared and checked.

| Stage | What happens | What it catches |
| --- | --- | --- |
| Profile | Types, ranges, null rates, distinct values per column | Computed locally. Only the profile and the column names may be sent to a language model |
| Suggest | Candidate bindings from names, types and profiles | Suggestions only. Each needs a named acceptance |
| Check | Type, unit, range and code coverage per binding. A ratio column whose values lie between 0 and 1.05 bound to a percent fact is flagged | Unit and scale errors, unmapped codes |
| Dry run | Rows admitted and rejected, with reasons and counts | Layout drift, missing fields |
| Cross-check | Computed facts compared with any equivalent column in the file | Different definitions, such as the LTV basis and rounding in the pilot |

Rows that fail the contract are reported and never repaired silently. A defaulted value is allowed only when the mapping says so explicitly, and the run report counts how many results depended on one.

## 8. Policy quality findings

Every finding has the same anatomy: a kind, a severity, the clauses involved, a concrete witness case, an explanation, a short list of structured resolutions, and a disposition recorded with a name. A contradiction also names what collides: a threshold, an outcome, a time limit or a scope. The queue orders findings by severity and then by how many decisions depend on the records involved. Publication is blocked while a blocking finding is open.

| Finding | How it is detected | Evidence | Typical resolutions offered |
| --- | --- | --- | --- |
| Contradiction | Two rules of one decision can both win with different outputs | Solver-checked, with a witness | Add a priority, narrow a condition, merge the rules |
| Overlap | Two rules of equal priority can both win with the same output | Solver-checked | Merge, or order them. Catala rejects this at run time even when the outputs agree |
| Gap or incomplete path | An admitted case that no rule or default covers | Solver-checked, with a witness | Add a rule, confirm a default, narrow the scope, add a domain rule |
| Unreachable or shadowed rule | No admitted case makes the rule win | Solver-checked | Delete, fix the priority, or correct the condition |
| Redundant rule or condition | Removing it leaves the decision equivalent | Solver-checked | Delete, or keep with a note that the text repeats itself |
| Conflicting exceptions | Two exceptions to one rule can both apply and no order is stated | Solver-checked, with a witness | State the order with a clause or a justification |
| Contradiction between policies | Two aligned models in force together leave some case with no outcome that satisfies both | Solver-checked, with a witness, over the aligned facts only | Choose a combining rule, narrow one side's scope, or record that the two never apply together |
| Merge that loses a change | A merged model changes different cases from the ones its branches changed | Solver-checked, with a witness | Reorder or remove the colliding statement, or accept the result by name |
| Undefined variable, unresolved dependency | A fact read and never written or supplied. A proposed link with no shared fact | Static check | Bind to an existing fact, add an input, add a definition |
| Underspecification | A numeric test with no unit, scale or rounding. A total output with no default. A term defined in two places | Static checks on the model and the vocabulary | Bind the definition, confirm the default |
| Ambiguity | See below | Disagreement with a witness, or a pattern match | Choose a reading, keep both as unresolved, request amended text |
| Uncovered text | A clause mapped to nothing | Clause inventory | Map it, exclude it with a reason |
| Unverified citation | The excerpt a record cites is located in the source text and scored. An exact match passes, and anything weaker is raised | Static check, with the score and the nearest span | Re-anchor to the right span, correct the excerpt, reject the proposal |

**Ambiguity needs three detectors, and none is complete.**

1. **Disagreement between independent formalizations.** Formalize the same clause several times, ask the solver whether the results are equivalent, and show the reviewer a case on which they differ. This repository's [own smoke test](../research/agreement_smoke/README.md) shows the limit: on 24 invented provisions, five independent runs split on only 2 of 8 planted ambiguities and agreed with each other on 5.
2. **Systematic variants.** For each formalization generate its near neighbours: a strict bound made inclusive, `and` and `or` regrouped, a negation moved. Keep the variants the solver finds different and show their distinguishing cases. In the same smoke test this raised the gold readings covered from 26 of 34 to 33 of 34. It is cheap and should run on every numeric boundary and every mixed `and`/`or`.
3. **Definition conflicts.** A term bound to two different definitions, or to none, is reported from the vocabulary. Finding 1 in the mortgage example is of this kind and no amount of sampling would have produced it.

What this cannot do must be stated in the product. It cannot show that a clause is unambiguous. It cannot tell a real ambiguity from a model's mistake, and [no published method does](policy-to-code-compiler-feasibility.md). Words such as "reasonable" are not ambiguous in this sense: the text plainly asks for judgment, and they become attested inputs.

**Witnesses decide whether findings are usable.** A raw solver model is often absurd. Each witness is regenerated close to the contract's typical values, reduced to the fewest non-default facts, replayed on both runtimes, and shown in the user's own units. A finding whose witness the SME marks impossible turns into a proposed domain rule. Without that loop, a model with a loose input domain buries its reviewer in impossible cases.

## 9. Compile to Catala and execute

### Is Catala the right target?

It is the right target for computed decisions and the wrong place to keep the truth.

| For | Against |
| --- | --- |
| Its base-rule-and-exception form matches how policies are drafted | No construct for duties, deadlines or procedures |
| The program is a readable document with the law's headings in it | Every scope input is required. The pilot passed zero for the value a branch does not use, which a real emitter must not do |
| It is an implementation this project did not write, which makes agreement with it meaningful | Gaps and conflicts are found at run time, not at compile time |
| `clerk exceptions` and `clerk json-schema` expose structure for checking | Agreeing overlaps are conflicts |
| Interpreter plus OCaml, C, Python and Java backends | A heavy toolchain. The pilot image built from source is 4.8 GB. Its solver mode is not used here: [an issue](https://github.com/CatalaLang/catala/issues/1213) open when the feasibility report was written has it reporting no errors on programs that fail |

If execution were the only need, running the IR directly would be simpler. Catala earns its place as an independent second implementation and as the artifact a lawyer can read. The plan therefore keeps the Python reference evaluator as well and treats disagreement between the two as a release blocker.

### From the model to a program

| Model construct | Catala form | Checked by |
| --- | --- | --- |
| Decision family | One scope per public entry point | `clerk json-schema` against the contract |
| External and attested facts | `input` | Same |
| Derived facts | `internal` or `output` | Type check |
| Base rule | Labelled `definition` | `clerk exceptions` against the priority tree |
| Exception or override | `exception <label>` with `under condition` | Same |
| Default of a total output | The unconditional base definition | Solver: no gap in the model before emission |
| Reusable definition | Top-level function, as `ltv_whole_percent` in the pilot | Conformance tests for the function |
| Clause | A heading above the code block. Catala reports headings in errors and in the exception tree, which gives a source map | Every winning rule links to a clause |
| Disjoint alternatives | Conditional definitions, emitted only after the solver shows they cannot overlap | Solver before emission |
| Missing or invalid input | Stopped by contract validation before Catala runs | Negative cases |

The emitter prints deterministically from typed nodes. It gives identifiers a stable, collision-checked mapping, escapes all source text, and refuses anything the first-release language does not cover, naming the node and the next review action. A partial decision is emitted with explicit result variants or refused. A missing value, an error and a zero must stay distinguishable.

### Running it

Pin Catala 1.3.2, the version that ran here, by image digest. Use Clerk's [commands](https://book.catala-lang.org/en/6-2-commands-workflow.html), [JSON interface](https://book.catala-lang.org/en/5-8-3-json-support.html) and [test support](https://book.catala-lang.org/en/3-3-0-test-ci.html).

```sh
clerk typecheck policy.catala_en
clerk json-schema policy.catala_en --scope=MortgageInsurance
clerk exceptions policy.catala_en -s MortgageInsurance -v pmi_required --output-format=json
clerk run policy.catala_en --scope=MortgageInsurance --input case.json --output-format json
```

- **Sandbox.** Run in a container with no network, no model credentials, fixed arguments, a time and memory limit, and only generated files. The pilot's runner already uses `--network none`.
- **Fail closed.** A missing tool, a timeout or malformed output blocks the run. The pilot's first run in a clean container failed every case because the standard library had not been set up, and the comparison reported 0 of 3,010 in agreement. That is the required behaviour.
- **Throughput.** One interpreter process per case took about 16 ms in the pilot (18,060 runs in five minutes, one machine, one observation). That is enough for interactive simulation and test suites. The execution API should use a compiled backend, admitted only after it matches the interpreter on every regression case and witness for the bundle.

## 10. Verification strategy and its limits

### What each kind of evidence can carry

| Claim | Strongest evidence in this plan | Why it is not stronger | What remains trusted |
| --- | --- | --- | --- |
| The model says what the text says | Reviewed, helped by clause accounting, disagreement detection and independently written examples | A proof relates two formal objects, and the text is not one | The reviewer |
| The model is consistent, complete and free of dead rules on its input domain | Solver-checked | The result is about the encoding | The encoder, the solver, the input domain |
| Two versions differ exactly on a stated region | Solver-checked | Same | Same, plus the mapping between versions |
| A stated property always holds, such as "a larger balance never removes insurance" | Solver-checked | Same | Same. The property itself is reviewed |
| The Catala program computes what the model says | Structure compared, then tested: exhaustive where the domain is finite, otherwise boundary, coverage, witness and random cases on both runtimes | No mechanized semantics connects this IR to Catala. Catala's [own formalization](https://github.com/CatalaLang/catala/blob/master/doc/formalization/README.md) covers one compiler pass, not this emitter | The emitter, Catala, the case set |
| Production runs what was tested | Bundle and toolchain digests checked on load | | The registry and its access control |

The brief asks for formal verification of "semantic equivalence between the approved decision graph and generated Catala code". That exact claim is not available at the start. For a decision whose inputs are finite, running every input through both is a complete check relative to the interpreter. For anything with money or dates the claim is "tested on these cases, and structurally identical". The product should say so in those words.

A stronger check is possible later and belongs after release 1.0 in the plan: read the emitted Catala back into the IR with an independently written reader, and ask the solver whether the two IRs are equivalent on all inputs. That is translation validation. It would catch emitter defects for all inputs, and it would still rest on this project's understanding of Catala's semantics, which is why the differential runs against the real interpreter stay.

### Obligations for every decision and revision

Let `D` be the admitted, complete inputs from the contract. Derived facts are defined by the upstream program and are never free variables. Let `Aᵢ` be the guard of rule *i* after its defeaters and `Wᵢ` its winning guard after priority. Let `Oᵢ` be its output.

| Question | Query | Reading of the answer |
| --- | --- | --- |
| Is the model usable at all? | `D`, each scope and each antecedent are satisfiable | A witness is required. An empty domain makes every other check pass vacuously |
| Can the rule win? | `D ∧ Wᵢ`, and separately `D ∧ Aᵢ` | Applies but never wins: shadowed. Never applies: dead |
| Does a total decision have gaps? | `D ∧ ¬(W₁ ∨ … ∨ Wₙ)` | A witness is an uncovered case |
| Can two rules win together? | `D ∧ Wᵢ ∧ Wⱼ`, and with `Oᵢ ≠ Oⱼ` | Any witness is a conflict for the Catala target. Check every pair. One agreeing overlap proves nothing about the others |
| Does a stated invariant fail? | `D ∧ ¬invariant` | A witness blocks release. Invariants come from the owner, not from the model |
| Does an exception work? | Base and exception both apply, the exception wins, and a case exists where the base survives | Finds an unreachable exception or a lost override |
| What changed between A and B? | `D ∧ (observable(A) ≠ observable(B))`, then the same outside the approved region, then "unchanged" inside it | A witness outside the region is an unintended change. Compare applicability and status as well as values |

Start with Booleans, enumerations and linear integer arithmetic, where the solver always terminates with an answer. Keep the raw solver status apart from the verdict on a property. `unknown` and `timeout` are verdicts and they block.

### Keeping the checker honest

- **Replay every witness** on the reference evaluator and on Catala. A witness that does not replay is a defect in the encoder or a runtime, and it stops the build.
- **"No counterexample" cannot be replayed.** Test the checker by seeding defects it must find: a strict bound loosened, an exception dropped, priority reversed, a unit misbound, an edge omitted, a stale proof injected. Record which layer catches each one. The pilot did this for the translation and found that hand-named cases alone miss a rounding defect.
- **Count what was actually checked.** Report how many obligations ran, on how many rule pairs, over what domain. A decision with one rule and "0 conflicts" must read as "nothing to compare".
- **Bind evidence to meaning.** Every result carries the semantic digest, solver build, options and time limit. Any change to the model, vocabulary, mapping, compiler or toolchain invalidates the evidence it touches.
- **Add a second solver or a mechanized semantics only for a measured gap**, as [the feasibility report](policy-to-code-compiler-feasibility.md) recommends for the research track.

## 11. Test generation and simulation

### Where cases come from

| Source | What it produces | Carries an expected answer? |
| --- | --- | --- |
| SME examples | Named cases written from the text before seeing any output | Yes, and it is the only fully independent one |
| Recorded decisions | Past real cases with the decision actually taken, through a mapping | Yes. A mismatch is a data error, an undocumented exception or a model error, and each is worth knowing |
| Solver, for coverage | One case per winning rule. For every condition, a pair of cases that differ only in it and flip the outcome | No |
| Solver, for boundaries | For every numeric test: the value on the boundary and one unit either side, at the scale where rounding happens | No |
| Findings and version differences | The witness of each finding. Cases inside and just outside a changed region | No |
| Contract, negative | Each required input missing, wrong type, out of range, inconsistent with another | Yes, by construction: `unknown` or `invalid_input` |
| Property-based | Random cases from the contract, checked against stated properties | The property is the expectation |
| Adversarial | Extreme magnitudes, unseen codes, values that sit on rounding edges | No |
| Cohort | A synthetic population drawn from stated distributions or fitted to a real file's profile | No. Used only for volume estimates, always shown with its assumptions |

Every case keeps its origin. The distinction in the last column is the centre of the design: **two programs generated from one model agreeing on a generated input is evidence about the translation and none about the policy.** Evidence about the policy comes only from the rows that say yes.

Properties are where an SME adds the most with the least effort. They are single sentences the workbench can check on every case and, where the fragment allows, for all cases:

- Same inputs, same answer.
- Monotonic: "a larger balance never removes insurance." Solver-checked in the pilot.
- Irrelevance: changing a fact the decision does not read never changes its answer.
- Invariant: "another credit enhancement and required insurance never occur together." Solver-checked in the pilot.
- Version relation: "moving 80 to 78 never removes insurance." Solver-checked in the pilot.

### Running a simulation

1. **Choose a mode.** *As of* a date resolves a published bundle from context. *What if* pins a draft. *Compare* pins two versions and their mapping. *Replay* loads a saved bundle and its original inputs. The mode is shown on every screen and export.
2. **Choose a level.** One rule with stubbed inputs, one decision with its dependencies, or the whole policy.
3. **Evaluate.** Validate against the contract. Order decisions by dependency, evaluate each once, and pass outputs forward. Stop an affected path on `unknown` or `conflict` and send nothing tentative downstream. One failing case never stops the batch. While both runtimes are in use, a disputed answer is suppressed.
4. **Explain.** Show the input facts, each condition with its value, the rules that won and lost, intermediate results such as the LTV before and after rounding, and the clause behind each step. The trace is deterministic. No language model writes an explanation from case data.
5. **Compare and keep.** Show changed outputs, newly covered and newly uncovered cases, changed reasons and unresolved cases. A reviewed case can be promoted to the regression suite.

Each requested combination of case, target and version gets exactly one terminal status. Only `decided` carries a value.

| Status | Meaning |
| --- | --- |
| `decided` | A value, including zero and false |
| `no_match` | A decision that is allowed to be partial made no assignment |
| `out_of_scope` | The policy does not apply |
| `unknown` | Required facts or context are missing, and they are listed |
| `invalid_input` | The contract was violated |
| `conflict`, `unsupported`, `review_required`, `engine_error` | With a diagnostic the user can act on |

A run with a missing row fails. An inconclusive comparison is never counted as unchanged. A simulation produces a report or a draft edit and nothing else: no notice, no award and no publication follows from a run.

A cohort report gives totals by status and version, transitions with their denominator, and per-target differences with named reasons. Counts from generated suites, from a real file and from weighted estimates are kept in separate tables. A forecast needs explicit weights and population assumptions.

## 12. Governance and the execution API

```mermaid
stateDiagram-v2
    [*] --> Draft: import or fork
    Draft --> InReview: submit
    InReview --> Draft: changes requested
    InReview --> Candidate: every clause accounted for, findings dispositioned
    Candidate --> InReview: a required check fails or is inconclusive
    Candidate --> Approved: owner approves this digest
    Approved --> Published: release manager activates
    Published --> Superseded: a later version takes effect
    Published --> Withdrawn: owner withdraws
    Superseded --> [*]
    Withdrawn --> [*]
```

| Role | May | May not |
| --- | --- | --- |
| Author | Import, edit, run simulations, submit | Approve their own change |
| Reviewer (SME) | Disposition findings, choose readings, accept mappings | Publish |
| Approver (policy owner) | Approve a candidate digest and its effective interval | Edit the candidate |
| Release manager | Activate, withdraw, roll back | Change content |
| Auditor | Read everything, replay any run | Change anything |
| API client | Request decisions from published bundles | See drafts |

**Publication is refused** while any of these is true: a clause is unaccounted for, a blocking finding is open, a required obligation is missing, failed, `unknown` or timed out, the two runtimes disagree on any case, a regression case fails, a hash is stale, or the approval names a different digest.

**Audit.** Every command, disposition, approval, publication, export and API call is an event with actor and time. The log is append-only and each entry carries the hash of the previous one.

**Execution API.** Published bundles are served through a small versioned interface.

| Call | Behaviour |
| --- | --- |
| `POST /v1/policies/{policy}/decisions/{decision}:evaluate` with `as_of` and context | Resolves the bundle in force. Returns statuses, values, the bundle digest and a trace reference |
| The same with `bundle` | Evaluates exactly that bundle, for replay and audit |
| `GET /v1/policies/{policy}/bundles/{digest}/contract` | The JSON schema of inputs and outputs |
| `POST …:explain` | The trace for a previous response |

The API never guesses. Missing context returns `unknown`, and a bundle that fails its integrity check is not served. Before a new version takes effect it should run in shadow next to the current one on live requests, with differences reported and no effect on answers. The first deployments should be decision support, with a person taking the decision. Automated use in lending or any other regulated setting is a separate approval with its own legal review, and this plan does not grant it.

**Controls and agents, after the MVP.** Controls gain a register with an owner, a status and a link to evidence, and export for audit. Agents get typed read tools whose answers carry the clause citations and the bundle digest. An agent can propose a command. It cannot apply one.

**Data handling.** Real sources, datasets, traces and generated code that contains excerpts stay in access-controlled storage outside Git. Use opaque case IDs and redacted reports. Define retention for inputs and traces, and report a replay as unavailable when its case has been deleted. Model-assisted extraction is opt-in per document. Case data is never sent to a language model.

## 13. Technology choices and trade-offs

| Concern | Recommendation | Alternatives considered | Why |
| --- | --- | --- | --- |
| Model store | PostgreSQL 18 or later as the system of record: content-addressed record versions, revision membership, a typed relation table, an event log and a temporal key on publications. Canonical JSON bundles for export, review in Git and reproducible evidence | JSON files with a SQLite index. A dedicated graph database. Apache AGE as the store | Other people deploy an open-source platform and several of them edit at once, which needs transactions, a stale-parent check, an audit log and a job queue from the first service release. The probe answered every graph and set question in plain SQL. A second store, or an extension holding its own copy, is a second place for the truth to live |
| Graph queries | Recursive SQL over the relation table. An optional read-only Apache AGE projection for exploring in Cypher. SQL property graphs when PostgreSQL ships them | Cypher for impact queries | Measured in [the storage design](#storage): the recursive query stayed under a millisecond where the path-walking query took 22 seconds |
| Service | Python with FastAPI and Pydantic | A separate service in another language | The compiler, evaluator and agents are Python. One language keeps the solo-maintainer cost down |
| Canvas | React and TypeScript, React Flow for both canvases, ELK for automatic layout, a grid for decision tables | bpmn.io's DMN editor. Blockly. Cytoscape.js | The DMN editor is mature and would tie the model to DMN and FEEL, which have no base-rule-and-exception form. The existing DMN exports stay as views. Blockly guarantees well-formed input and is not a flowchart. Cytoscape draws large graphs well and edits poorly |
| Interface components | Accessible unstyled primitives such as Radix UI, styled with Tailwind CSS and one set of design tokens | A full kit such as Material UI or Ant Design | A full kit is faster to start, makes the product look like every other tool built on it, and its styling fights a custom canvas. Primitives give correct keyboard and screen-reader behaviour and leave the look to the tokens |
| Schemas | JSON Schema for the model, IR and contracts. LinkML for the vocabulary, as today | A custom type system | Already in use here. Contracts must reach API clients as JSON Schema anyway |
| Vocabulary and ontology | One reviewed vocabulary per domain, authored in LinkML and supplied before extraction. Generate the JSON Schema contracts from it. Export OWL 2 in the EL or RL profile, SHACL and JSON-LD on request. Carry mappings to MISMO and ULDD fields and unit identifiers from QUDT | OWL with rules as the rule language. A triple store as the system of record. Adopting FIBO whole | An ontology is the right tool for terms and the wrong one for case data and decision logic: it assumes a missing value may exist, and rules over an expressive ontology are undecidable in general. LinkML is already here and generates all three formats. The reasoning is in the [product review](policy-workbench-product-review.md#5-the-place-of-ontology-languages) |
| Solver | Z3 through its Python package | cvc5. The existing bounded enumerator. Catala's solver mode | Z3 answered every pilot query. Keep the enumerator as a cross-check on small domains. Add cvc5 only if a measured disagreement or timeout justifies it |
| Execution | Catala interpreter for simulation. A compiled Catala backend for the API after a parity gate. The Python reference always | Run the IR only. A DMN engine | Discussed in section 9. DMN engines have no mechanized semantics and self-reported conformance |
| Case generation | Z3 for witnesses and boundaries. Hypothesis for property-based cases | A custom random generator | Hypothesis shrinks failing cases to small ones, which is what a reviewer needs |
| Cohorts | Stated distributions first. A tabular synthesizer fitted to a real profile later, after a licence check | Sampling real rows | Real rows carry personal data. A cohort is only needed for volume estimates |
| Mapping | A small declarative mapping record applied with pandas, which is already a dependency | SQL or dbt. A general transformation language | A mapping must be readable and checkable by a reviewer. General code is neither |
| Background work | A jobs table in PostgreSQL claimed with `SKIP LOCKED`, with `LISTEN` and `NOTIFY` to wake workers and the browser | A message broker. A workflow engine | One service to deploy. Nothing measured justifies more |
| Packaging and delivery | One Python distribution with optional extras and a `src` layout, a lock file with hashes, container images, and one compose file that starts the database, the service, the Catala runner and the web application | Several distributions from the start. Kubernetes manifests first | One maintainer. Split a package out when someone outside needs it alone. Add a Helm chart when someone asks to run it on a cluster |
| Identity | OpenID Connect against any provider, from release 0.6. A single local user before that | Building accounts and passwords | Every adopting organization already has a provider |
| Extraction | The existing agents, plus several independent formalizations per clause for disagreement | A single direct text-to-Catala generator | A direct generator gives reviewers a second reading to reconcile and hides the model. It remains useful as one more independent formalization |

## 14. Failure modes and what to do about them

| # | Failure | Why it is likely | Mitigation |
| --- | --- | --- | --- |
| 1 | A reviewer approves a wrong reading, and every check passes | Every downstream check is relative to the model | Examples written before outputs are seen. Replay of recorded decisions. A second reviewer for decision-critical clauses. Variant-based ambiguity checks on every boundary |
| 2 | A "verified" label is read as "correct" | It is the natural reading | Show the kind of evidence per claim. Show what was counted. Never one green mark |
| 3 | Vocabulary stays fragmented, so the graph is disconnected and checks are vacuous | 338 names for 65 rules today, and no derivable dependency between them | Make binding names to a supplied vocabulary the first review step. Report shared-fact coverage as a health number |
| 4 | Findings drown the reviewer in impossible cases | A loose input domain admits them | Realistic witnesses. "Impossible" becomes a proposed domain rule. Rank by severity and by clause |
| 5 | A unit or basis error in a mapping shifts every result | Files store ratios, cents and codes differently | Profile checks, required sign-off per binding, cross-check of computed facts against the file's own |
| 6 | The emitter and a runtime disagree on numbers | Rounding and division differ between languages. The pilot's seeded rounding defect was invisible to hand-named cases | Money as integer cents. Named rounding functions with conformance tests. Generated boundary cases at the rounding scale |
| 7 | A solver query times out or leaves the decidable fragment | Ratios and products of inputs | Restrict the first language. Linearize ratio tests. Treat `unknown` as blocking and say which construct caused it |
| 8 | Re-extraction overwrites human work | Extraction is not deterministic | Proposals only, diffed against the approved model. Each run records its model and prompt version, so a changed proposal can be traced to a changed text or to changed tooling |
| 9 | Charts become unreadable | Real decisions have many conditions | Table view, sub-decisions, a size warning |
| 10 | Stale evidence is shown against a newer model | Background jobs finish late | Bind results to digests and discard mismatches |
| 11 | A suite count is read as portfolio impact | Both are "number of cases changed" | Separate tables, origin labels, denominators always shown |
| 12 | Too little of a real policy is computable | 18 of 88 privacy rules compile today | Measure the computable share of the target policy family in the first phase and position the product accordingly. Controls keep value even where decisions do not compile |
| 13 | One maintainer cannot keep three implementations of the semantics aligned | Reference, emitter and solver adapter must stay independent | Keep the first language small. Generate conformance cases from one specification. Add constructs one at a time |
| 14 | The interface looks finished and is slow to work in | Polish is easier to judge than review speed | A tested prototype before the build. Keyboard-first review. Time per clause measured in every session |
| 15 | Two policies are combined on terms that only look the same | Shared words with different definitions are common, and a union by name raises no error | Operations run only over a reviewed alignment. Results state coverage. Definition conflicts are findings |
| 16 | A merge passes because no record conflicts | Changes to different records can cancel each other. The pilot's merge did | Check every merge by behaviour against both branches |
| 17 | A graph extension becomes a second copy of the model | It is the obvious way to add "graph capability", and AGE stores each graph in its own tables | Tables are the record. Any graph view is rebuilt from them and is read-only |
| 18 | The project is open and nobody can run it | Today a newcomer needs their own documents and a paid model key, and there is no package or release | A compose quickstart on an openly licensed example, with no key needed, is an exit test of the first service release |
| 19 | The formats change under early adopters | A young project changes its schemas often | Version the model, IR, bundle and command formats separately from the code. Publish a conformance suite. Migrate old bundles in CI |
| 20 | Coverage reads as complete while a requirement was never split out as a clause | Coverage is counted against what the splitter found | Split on document structure and show any text that falls between clauses. Flagging likely requirements inside excluded text is a later aid, and is itself a model's judgment |
