# Policy workbench: product review

**Product review · 22 December 2026 · reviews the product specified in [the workbench specification](policy-workbench-specification.md)**

This review asks four questions about the product as specified: what problem it solves, what it is like to use, how it compares with products that already exist, and where ontology languages belong in it. It also covers a requirement added during the review: difference, intersection, union and contradiction as operations on policy models.

## Verdict

1. **The problem is real, and the strongest fit is policy change.** The product answers "what does this new edition change for us, and on which cases?" better than anything found in this review. It answers "did we read the text correctly?" only partly, because that step rests on a person.
2. **Turning a document into rules is no longer a differentiator.** AWS, IBM, Oracle and Sapiens all shipped it between 2023 and 2026. The product has to be chosen for what happens after the draft exists.
3. **Four things were not found in any reviewed business-policy product:** evidence shown by kind for each claim, the exact region of cases a change affects, set operations across two policies, and an open target with a replayable evidence bundle. These are the product.
4. **The interface specification is strong on review and weak in four places:** the editing surface leans on flowcharts where the market has settled on tables and sentences, the vocabulary step has no screen, comparison is limited to two revisions of one policy, and there is no assistant.
5. **An ontology belongs in the product as the vocabulary and alignment layer.** It should not be the rule language and it should not validate case data in OWL. It becomes necessary, and not merely tidy, the moment two policies are compared or combined.
6. **Set operations on policy models are feasible and were run on the pilot.** They need two levels, records and behaviour, and the two can disagree: a three-way merge with no record conflict silently undid a threshold change.

The product today is a specification and a one-decision pilot. No editor, service or emitter exists. Every comparison below is between a plan and shipping products, and should be read that way.

**How this review was done.** Web searches on 22 December 2026, reading vendor documentation, vendor blogs, press coverage and papers. No product was used hands-on. Vendor claims are reported as claims. "Not found" means this review did not find it, not that the product lacks it. Cells marked † come from general knowledge of long-established products and were not re-checked.

## 1. The problem it solves

A regulated organization receives its rules as prose and runs them as software. Between the two sits a chain of people: someone reads the guide, someone writes a requirement, a developer configures a rule engine, a tester builds a spreadsheet of cases. Each hand-off is an interpretation, and none of them is recorded as one.

| Who | What goes wrong today | What the product changes |
| --- | --- | --- |
| Policy or credit SME | Cannot see how their reading became logic. Learns of a misreading from a failed audit or a returned loan | Reviews the model beside the clause, and sees a concrete case wherever two readings differ |
| Compliance officer | Cannot show which clause produced a decision, or that a change touched only what was intended | Every answer traces to a clause. Every change comes with the region of cases it affects |
| Rule developer | Receives ambiguous requirements and resolves them silently | Ambiguity is a finding with an owner. The developer stops being the interpreter |
| Tester | Writes cases by hand, mostly away from the boundaries where defects are | Boundary cases are generated at the scale where rounding matters |
| Approver | Approves a document they cannot check against the system | Approves a digest, with one page stating what changed and what was not checked |

The same problem has four parts, and the product does not solve them equally well.

| Part of the problem | How well the product addresses it | Why |
| --- | --- | --- |
| **Change.** A new edition arrives. What is different for us? | Strong | The solver gives the exact region of change. In the pilot, moving 80 to 78 changed insurance on precisely the loans with whole-percent LTV of 79 or 80 and the other guards true |
| **Consistency.** Do our rules contradict each other or leave cases uncovered? | Strong, within the computable part | Gaps, overlaps and dead rules are solver queries with witnesses |
| **Evidence.** Can we show an auditor why? | Strong | Clause links, pinned bundles, replayable runs |
| **Interpretation.** Did we read it correctly? | Partial | The clause is kept in view and three detectors look for ambiguity. A misreading shared by every formalization stays invisible |

Three things it does not solve should be said to a buyer early. It does not automate duties and procedures, which are most of some policies: 60 of the 105 effects that compile in the mortgage fixture are obligations. It does not fix upstream data quality. It does not replace the approval process, which it only records.

**Why mortgage is a reasonable first market.** The Selling Guide is revised several times a year, lenders layer their own overlays on investor rules, and a wrong reading has a direct cost when a loan is returned. There is also a regulatory push toward explainable automation: Fannie Mae's Lender Letter LL-2026-04 set a governance framework for sellers and servicers that use AI or machine learning, effective 6 August 2026, including disclosure on request of what is used and with what safeguards. Search results indicate it has since been superseded by a supplement published on 21 October 2026, and neither text was read in full for this review ([Cooley summary](https://finsights.cooley.com/fannie-mae-issues-ai-ml-governance-framework-for-sellers-and-servicers/)). A product whose run-time decisions are deterministic and traced, with language models used only to draft, is easier to describe under such a framework than one where a model decides.

**What the repository shows about readiness.** On the committed fixtures 47 of 65 mortgage rules compile and the compiled tables decide none of the first scenario's outputs. The pilot proves the chain can be made consistent on one decision written by hand. The distance from here to a product is the whole of phases 0 to 2 of the [execution plan](../pilicy-formal-development-simulation.md).

## 2. The user experience

### What the specification gets right

- **The clause stays in view.** IBM added the same idea to Decision Intelligence in December 2025, with citations from each generated statement back to the source text ([IBM community post](https://community.ibm.com/community/user/blogs/uzair-jawaid/2026/01/09/di-series-providing-transparency-and-trust)). It is becoming an expectation.
- **Consequences before commitment.** Showing changed cases before an edit is saved is the product's best moment and no reviewed product advertises it in this form.
- **Evidence by kind.** Four marks in place of one "verified" badge. AWS's check results make a similar distinction for a single answer: valid, invalid, satisfiable, impossible, translation ambiguous ([AWS documentation](https://docs.aws.amazon.com/bedrock/latest/userguide/create-automated-reasoning-policy.html)).
- **Review as a queue,** keyboard first, with a prototype tested before the build.

### Where it is weak, and what to change

| # | Weakness | Evidence | Recommendation |
| --- | --- | --- | --- |
| 1 | **The flowchart is the headline editing surface** | Products with long SME use settled elsewhere: Oracle on sentences written in Word and Excel, Corticon on rulesheets, Sapiens on decision tables, IBM on natural-language rules and tables. Blawx, the open-source visual tool, uses blocks and is at prototype stage | Make the decision table and a structured sentence the primary editing surfaces. Keep the chart for two jobs it does best: showing the exception structure, and tracing one case |
| 2 | **The policy map has no defined job** | Whole-graph canvases impress in a demonstration and are little used in daily work | Give it three jobs only: navigate, show what a change reaches, and show the result of a comparison. Open it on the neighbourhood of the selected item, never on everything |
| 3 | **The vocabulary step has no screen** | The blueprint calls name binding the weakest step: 338 names across 65 rules, 15 shared. It appears in the interface as one verb on the map | Design a glossary workspace: every term with its definition, unit, source clause and uses, suggested merges, and a coverage number. This is where an SME meets the ontology, and they should never see that word |
| 4 | **Comparison stops at two revisions** | A lender's real question spans documents: investor rule against overlay, one investor against another, this edition's text against the last | Make Compare a mode that takes any two models. See [section 4](#4-operations-on-policy-models) |
| 5 | **No assistant** | IBM, Sapiens and Oracle all ship a conversational assistant for authoring. Buyers will ask | Add one that can only propose typed commands, shown with their consequences like any other edit. This keeps parity without giving a model write access |
| 6 | **Scale of a real document is not designed for** | The pilot has 7 clauses. A full seller guide is a very long document | Work in topic-sized projects. Import by section. Show clause accounting as the progress measure |
| 7 | **The pair has one seat** | The blueprint expects an SME and a policy engineer to work together, and gives them one user until phase 4 | Add comments, assignment and a link to any finding in the MVP. Real-time co-editing can still wait |
| 8 | **Refusals have no experience** | 18 of 65 mortgage rules and 70 of 88 privacy rules are refused by today's compiler | Each refusal needs a sentence and a next step, the same as the `unknown` status has |
| 9 | **Nothing for the reader who is not an author** | Auditors and operations staff need one decision explained, not a workbench | A shareable explanation page per decision run: the answer, the path, the clauses, the bundle |
| 10 | **Over-trust** | A green mark is read as "correct" | The approval page should carry a fixed section titled "What this does not cover", filled from the evidence records |

**A first-session target worth designing toward:** from upload of a single topic to the first finding with a concrete case on screen, in under ten minutes. That is the moment that shows a new user what the product is for, and it is a proposal to test, not a measured figure.

## 3. Comparison with existing products

### Closest products

| Product | Document to rules with AI | Where the SME edits | Consistency checks | Solver or formal reasoning | Tests and simulation | Runs production decisions |
| --- | --- | --- | --- | --- | --- | --- |
| **This product** (specified, pilot only) | Planned, as proposals | Table, chart, structured commands | Planned: gaps, overlaps, dead rules, with witnesses | Z3, run on the pilot | Planned: generated boundary cases, two runtimes compared | Planned, via Catala |
| **Amazon Bedrock Automated Reasoning checks** | Yes, from a document of up to about 100 pages | Console: rules, variables, natural-language refinement | Yes, on the generated policy | Yes, SMT | Yes, question and answer tests | No. It checks AI answers inside a guardrail |
| **IBM Decision Intelligence and ODM** | Yes. Document to data model, rule flow and natural-language rules, with citations | Natural-language rules, decision tables, rule flows | Table gap and overlap checks † | Not found | Yes † | Yes |
| **Oracle Intelligent Advisor** | Not found | Sentences in Word and Excel | Not found | Not found | Yes † | Yes |
| **Oracle Fusion AI Agent Studio, Policy Model** (release 26C) | Yes. Rules to deterministic code | Text entry and generated code | Not found | Not found | Yes: written, generated or uploaded cases | Yes, inside agent workflows |
| **Sapiens Decision** | Yes, vendor-reported | Decision model tables | Vendor describes validation. Details not found | Not found | Yes, vendor-reported | Yes, with mortgage deployments reported by the vendor |
| **Progress Corticon** | Not found | Rulesheets | Yes: conflict, completeness and loop checks | Not found | Yes † | Yes |
| **Norm Ai** | Yes, into a proprietary decision-tree language | Vendor's legal engineers and tools | Not found | Not found | Not found | Language-model agents evaluate the trees |
| **Red Hat Decision Manager** | Not found | Guided decision tables, DMN | Yes, live: conflicts, subsumption, missing columns | Not found | Yes † | Yes |
| **Catala** | No | Source text and code in one file, written by a lawyer and a programmer | Type checking. Gaps and conflicts appear at run time, as measured in the pilot | A solver mode exists, with an open correctness issue | Yes, test scopes | Yes, through compiled backends |
| **Blawx** | No | Blocks | Not found | Goal-directed answer set reasoning with explanations | Yes | Prototype |

Sources for each row are listed at [the end](#sources).

### Adjacent categories

| Category | Examples | Relation to this product |
| --- | --- | --- |
| Regulatory change management | Ascent, CUBE, Regology | They track rule changes and turn them into obligations and tasks. They stop before executable logic. A source of documents and a possible partner, not a substitute |
| Open rule engines | Drools, GoRules Zen, Camunda DMN | They execute rules someone else wrote. The repository already exports DMN. They are a place to send approved logic |
| Rules as code for public policy | OpenFisca, PolicyEngine | Programmer-written, built for tax and benefit simulation over populations. Strong on cohorts, no SME authoring |
| Authorization policy | Cedar, Open Policy Agent | A different meaning of "policy". Cedar's open-source analysis compares two policy sets with a solver, which is the closest shipped precedent for [section 4](#4-operations-on-policy-models) |
| Formal reasoning for code | Imandra | Decomposes a model into regions that become test cases. The same technique as the blueprint's boundary generation, aimed at engineers |
| Knowledge-graph platforms | Palantir Foundry Ontology, Stardog, RelationalAI | They hold the enterprise's objects and attach logic to them. A customer with one of these will want the vocabulary exported to it |

### What the comparison says

**Already standard, so not a reason to buy:** drafting rules from a document, a table editor, a test runner, version history, a decision API.

**Not found in any reviewed business-policy product:**

1. **Kinds of evidence per claim** across a whole policy lifecycle. AWS comes closest, for one checked answer.
2. **The exact region a change affects,** as opposed to a list of changed rules or a count of changed test cases.
3. **Set operations across two policies.** AWS published a post in November 2026 on comparing the meaning of two formal policies with an open-source engine, aimed at reviewing machine-drafted policies. This review could not confirm it as a product feature.
4. **An open target and a replayable evidence bundle.** Every enterprise product reviewed keeps its rules in its own format.
5. **Non-computable content as tracked controls** beside computed decisions, in one model.

**Where this product is behind, and will stay behind for some time:** it has no interface, no deployment record, no connectors, no enterprise administration, and one maintainer. Sapiens already sells to mortgage lenders. IBM and Oracle are already installed where the buyers are. Catala has a small community and few production users outside France.

**Three positioning consequences.**

- **Do not call it policy as code.** In the market that phrase means Open Policy Agent, Cedar and infrastructure rules. A buyer searching for it will not be the buyer this product wants. "Policy change assurance" or "decision policy workbench" says what it does.
- **Sell assurance, not an engine.** A lender that runs ODM, Sapiens or Drools will not replace it. The workbench can sit beside it: model the policy, check it, show what a change does, then export the approved logic. The repository's DMN export is the start of that path. Catala stays the reference runtime and does not have to be the customer's.
- **Lead with change.** The demonstration is two editions of one topic, the redline, the region, the cases that flip, and the approval page. It is the part of the product nobody else showed.

**The main threats.** AWS extending Automated Reasoning checks from guarding chatbot answers to serving decisions. An incumbent adding solver checks to an installed base. Buyers deciding that a language model reading decision trees is good enough, which is the bet Norm Ai is making with $87 million raised.

## 4. Operations on policy models

The requirement: treat difference, intersection, union and contradiction as operations on the knowledge graph. The blueprint already had one of the four for one case, the difference between two revisions. The general form is specified in [section 6 of the specification](policy-workbench-specification.md#operations-on-policy-models). This section gives the product view.

### What each operation is for

| Operation | The question a user asks | Typical use |
| --- | --- | --- |
| **Difference** | What does this one say that the other does not? | New edition against the current one. Our overlay against the investor rule |
| **Intersection** | What do both require? | The common core of two investors' rules. What survives in every jurisdiction |
| **Union** | What must hold if both are in force? | Investor rule plus overlay plus state rule on one loan |
| **Contradiction** | Where can both not be satisfied at once? | Before combining. After every change to either side |

### Five things that make them hard

1. **Nothing works before the two models share a vocabulary.** A union of two graphs that both say "LTV" and mean different value bases is wrong without any error. In the pilot the two bases give different answers on New York loans and on no others. Alignment has to be a reviewed record, and results have to state how much of each model was aligned.
2. **Each operation exists at two levels.** On records it is cheap and exact: same ID, same digest. On behaviour it is a solver question about cases. The first tells you what was edited, the second what it does. Users need both, labelled.
3. **The answer depends on how a rule is read.** "Insurance is required above 80" can be a definition of an output or a duty on the loan. Read as definitions, revisions A and B contradict each other on every case where they differ. Read as duties, they never contradict: B simply demands more. The model must record which reading applies, and it already distinguishes decision rules from obligations.
4. **Union and intersection swap when you move from rules to cases.** Putting two rule sets together narrows the set of cases that comply. Keeping only shared rules widens it. An interface that says "union" without saying of what will be misread, so the product should use the question forms in the table above.
5. **A contradiction is relative to a priority.** Two rules that collide stop colliding when one is given precedence. That choice belongs to a person, and it has consequences worth showing: in the pilot, letting the hypothetical rule take precedence over B left exactly the behaviour of A.

### What was measured

[`research/mi_pilot/policy_ops.py`](../research/mi_pilot/policy_ops.py) runs the four operations on the pilot's two revisions and on one invented rule, policy C: "no insurance at or below 80". C is hypothetical and comes from no guide or law. All 22 solver queries returned the expected answer.

| Operation | Result |
| --- | --- |
| Structural difference of A and B | 2 of 7 records changed, 5 identical |
| Semantic difference, definition reading | Non-empty, and exactly the region 78 < LTV ≤ 80 with the other guards true |
| Union, definition reading | No single answer satisfies both inside that region. The contradiction region equals the difference region |
| Union, obligation reading | Every admitted loan can comply with both. B implies A, so the union behaves as B |
| Intersection, obligation reading | Equivalent to A, the weaker of the two |
| Difference B minus A, obligation reading | Exactly: an uninsured loan in the region |
| Contradiction, A with C | None |
| Contradiction, B with C | Found, and located exactly in the B minus A region |
| B with C given priority | No contradiction, and equivalent to A with C |
| Three-way merge of two branches | No record conflict. The merged model behaves as the base: one branch's threshold change is gone |

The merge row deserves a sentence. One branch moved the threshold to 78. The other added a restatement, "at or below 80, not required", which changes nothing on its own. The two touch different records and merge cleanly. Together, the restatement overrides the new threshold on exactly the loans it was meant to catch. A check that compares what each branch changed with what the merge changed finds it.

The contradiction rows suggest a cheap routine: when a policy changes, compute its difference from the previous revision and test only that region against every policy it is combined with.

### Prior work

These operations are established for access-control policies and for ontologies. Margrave computed the full set of requests on which two versions of a policy disagree, in 2005. Bonatti, De Capitani di Vimercati and Samarati gave an algebra for composing policies in 2002. Cedar's open-source symbolic compiler exposes equivalence and implication checks between policy sets. For ontologies, the "logical difference" between two versions of a terminology is computable in polynomial time for the lightweight logic EL. Work on merging RDF graphs with version control reports the same trap the pilot showed: a three-way merge can succeed and still introduce a contradiction. None of the business-policy products in section 3 was found to offer these operations across two policy documents.

### In the interface

Compare becomes a mode. The user picks any two models: two revisions, two branches, or two policies. The first screen is the alignment, with unmatched terms listed and a coverage figure. The result has four tabs named by the questions above. Every row opens a concrete case. On the policy map the same result is an overlay with five states: only in one, only in the other, in both and the same, in both and different, in conflict. A union can be saved as a new draft, never as an approved model.

## 5. The place of ontology languages

### The short answer

An ontology language has six possible jobs in this product. It should do two of them, help with three as an export format, and stay out of one.

| Job | Use an ontology language? | What to use | Why |
| --- | --- | --- | --- |
| **Vocabulary:** terms, definitions, hierarchy, what excludes what | Yes | LinkML as the authored form, as today. Export OWL 2 in the EL or RL profile when a reasoner is wanted | This is what ontology languages are for. Checks on a vocabulary this size are fast |
| **Alignment** between two policies, and between a policy and an industry standard | Yes | Mapping records in the SKOS style: exact, broader, narrower, related. Targets such as MISMO and ULDD for data, FIBO for concepts | It is the precondition for every operation in section 4 |
| **Units and quantities** | As a reference | QUDT identifiers on each numeric fact | A percentage point mistaken for a ratio changes every result. One shared identifier scheme is cheaper than inventing one |
| **Validating case data** | No OWL. Shapes or schema | JSON Schema, generated from the same LinkML. SHACL core only if a customer holds data as RDF | Case data is closed-world: a missing field is an error. OWL is open-world and would infer around the gap |
| **Duties, permissions, prohibitions** | As an export | The model's own control records. LegalRuleML or ODRL as interchange where a customer asks | No mainstream engine runs them. ODRL's own community is still drafting its formal semantics |
| **Decision logic** | No | The model and IR, compiled to Catala and to solver queries | Rules over an expressive ontology are undecidable in general. Priorities and exceptions, the shape policy text has, are not what OWL expresses |

The committed [feasibility report](policy-to-code-compiler-feasibility.md) reached the same division from the literature: the ontology is a signature plus a few background axioms, not a reasoning engine.

### Why open world and closed world decide most of it

An OWL reasoner treats what it has not been told as unknown. Given a loan with no appraised value, it does not report an error. It assumes a value may exist. That is correct for a vocabulary, where new facts about a term can always arrive, and wrong for a loan file, where the absence is the finding. So the vocabulary can be an ontology, and the contract for a case must be a schema.

### Where the ontology earns its place

```mermaid
flowchart LR
    V["Vocabulary<br/>terms, units, hierarchy,<br/>exclusions"]
    M["Alignment records<br/>to other policies and<br/>to industry standards"]
    C["Contracts<br/>JSON Schema"]
    S["Solver<br/>background axioms"]
    X["Set operations<br/>difference, union,<br/>intersection, contradiction"]
    E["Exports<br/>OWL, SHACL, JSON-LD"]
    V --> C
    V --> S
    V --> M
    M --> X
    V --> E
```

- **In the solver.** Hierarchy and exclusion become background axioms, so the solver stops offering impossible cases such as a purchase that is also a refinance. The pilot gets this from one enumeration. A real vocabulary needs it stated once and reused.
- **In the contract.** Each input is a term with a type, a unit and allowed values, and the schema an API client receives is generated from it.
- **In the data mapping.** The pilot's last output is a delivery field. Fannie Mae's loan delivery specification names it `PrimaryMIAbsenceReasonType`, Sort ID 429, with the value `NoMIBasedOnOriginalLTV` ([ULDD questions and answers](https://singlefamily.fanniemae.com/delivering/uniform-mortgage-data-program/uniform-loan-delivery-dataset/faqs-uniform-loan-delivery-dataset)). A vocabulary term that carries that mapping connects a policy clause to a column in a real file.
- **In comparison.** Two policies can be subtracted or combined only over the terms they share. With one policy this layer is a convenience. With two it is a requirement.

### What changes in the plan

- **The vocabulary becomes an input.** Today the LinkML model is generated after compilation, so it describes whatever extraction produced. It should be supplied and reviewed first, and extraction should bind to it. The blueprint already makes this the first review step. The feasibility report cites the measured effect of supplying an interface to a model: 0.60 to 1.00 accuracy on one insurance policy.
- **Keep the upper layer small and fixed.** The record types of the model, clause, fact, statement, decision, control, relation, finding, are the schema of the knowledge graph. Users edit terms, never the schema.
- **Let the privacy fixture choose its own vocabulary.** 49 of its 70 refusals are scope the compiler cannot represent, and privacy policy is largely about what may and must be done with data. A deontic vocabulary such as ODRL with the Data Privacy Vocabulary may serve that domain's controls better than more Catala would. This is a hypothesis to test, not a finding.
- **Sequence it.** Terms with IDs, units and enumerations in the MVP. Mappings to delivery standards with real data in phase 3. OWL export, a reasoner at authoring time and alignment to FIBO only when cross-policy operations ship.

### What to avoid

- **OWL with SWRL rules as the rule language.** It loses decidability, has no notion of an exception that overrides a rule, and gives an SME nothing readable.
- **A triple store as the system of record.** The graph is small. A second store is a second place for the truth to live. JSON-LD context on the existing records gives RDF to anyone who wants it.
- **Showing the ontology to SMEs.** They should see a glossary.
- **Adopting FIBO whole.** Map the terms a policy uses. Import nothing else.

## 6. Recommendations

In order of effect on the product.

1. **Reposition around change assurance** and stop using "policy as code" as the name.
2. **Build the comparison mode into the MVP for two revisions, with the alignment screen,** and extend it to two policies afterwards. Add the set operations to the model service as specified in the blueprint.
3. **Make the table and the sentence the primary editors.** Keep the chart for structure and tracing.
4. **Design the glossary workspace** and make a supplied vocabulary the first step of a project.
5. **Plan the export path to an existing engine** as a product feature, not a convenience.
6. **Add an assistant that proposes typed commands,** after the command set is stable.
7. **Check merges by behaviour, never by records alone.** The pilot shows why.
8. **Keep ontology work to terms, units and mappings** until a second policy needs aligning.

## Sources

**Enterprise products.** [AWS: create an Automated Reasoning policy](https://docs.aws.amazon.com/bedrock/latest/userguide/create-automated-reasoning-policy.html) · [AWS: policy documents to reliable logic](https://aws.amazon.com/blogs/machine-learning/policy-documents-to-reliable-logic-with-amazon-bedrock-automated-reasoning-checks/) · [AWS: policy refinement](https://aws.amazon.com/blogs/machine-learning/automated-reasoning-policy-refinement-in-amazon-bedrock) · [AWS: semantic diffing of formal policies](https://aws.amazon.com/blogs/machine-learning/semantic-diffing-of-formal-policies-with-anti-unification/) (title and search summary only, the page body could not be retrieved) · [IBM Decision Intelligence](https://www.ibm.com/products/decision-intelligence) · [IBM: Decision Assistant](https://www.ibm.com/docs/en/SSZGQX/com.ibm.di.author/topics/con_assistant.html) · [IBM community: transparency and trust](https://community.ibm.com/community/user/blogs/uzair-jawaid/2026/01/09/di-series-providing-transparency-and-trust) · [Oracle: Policy Modeling](https://docs.oracle.com/en/cloud/saas/intelligent-advisor/using-policy-modeling/Content/Guides/Get_started_with_Policy_Modeling.htm) · [Oracle: Policy Model in workflow agents](https://blogs.oracle.com/fusioncoe/policy-model-in-workflow-agents) · [Oracle: when AI needs to play by the rules](https://blogs.oracle.com/fusioninsider/policy-models-when-ai-needs-to-play-by-the-rules) · [Sapiens: Decision Model.AI](https://sapiens.com/newsroom/sapiens-introduces-decision-model-ai-a-generative-ai-solution-to-enhance-automation-speeds-integrating-microsoft-azure-openai-service/) · [Sapiens Decision for mortgage](https://sapiensdecision.com/industry/mortgage) · [Sapiens Arrow Decision release](https://iireporter.com/sapiens-launches-arrow-decision-release/) · [Corticon: logical analysis](https://docs.progress.com/bundle/corticon-rule-modeling/page/Logical-analysis-and-optimization.html) · [Norm Ai: regulatory AI agents](https://www.norm.ai/resources/what-is-a-regulatory-ai-agent) · [Norm Ai funding](https://siliconangle.com/2025/03/11/ai-agent-powered-compliance-automation-startup-norm-ai-raises-48m/) · [Red Hat: decision table validation](https://docs.redhat.com/en/documentation/red_hat_decision_manager/7.7/html/designing_a_decision_service_using_guided_decision_tables/guided-decision-tables-validation-con) · [Trisotech DMN](https://www.trisotech.com/dmn/)

**Open source and research tools.** [Blawx](https://www.github.com/Lexpedite/blawx) · [Catala in the EU open-source catalogue](https://interoperable-europe.ec.europa.eu/eu-oss-catalogue/solutions/catala) · [OpenFisca](https://interoperable-europe.ec.europa.eu/collection/joinup/solution/openfisca) · [PolicyEngine](https://github.com/policyengine) · [Open rule engines in 2026](https://levelup.gitconnected.com/top-10-open-source-rule-engines-in-2026-what-actually-works-2b6a59a64366) · [Cedar Analysis](https://aws.amazon.com/blogs/opensource/introducing-cedar-analysis-open-source-tools-for-verifying-authorization-policies) · [Cedar symbolic compiler crate](https://docs.rs/cedar-policy-symcc) · [Imandra CodeLogician](https://arxiv.org/abs/2601.11840) · [Verifying DMN tables in dmn-js](https://ceur-ws.org/Vol-1789/bpm-demo-2016-paper11.pdf) · [Policy2Code demo day](https://digitalgovernmenthub.org/publications/policy2code-demo-day-recap/)

**Adjacent categories.** [Ascent](https://www.ascentregtech.com/our-difference/ascentai/) · [Regology on CUBE](https://regology.com/cube-vs-regology) (a competitor's own comparison) · [Palantir: the Ontology system](https://www.palantir.com/docs/foundry/architecture-center/ontology-system) · [RelationalAI reviews](https://www.gartner.com/reviews/product/relationalai/alternatives)

**Operations on policies and graphs.** [Margrave: verification and change-impact analysis](https://cs.brown.edu/~sk/Publications/Papers/Published/fkmt-verif-change-impact-xacml/) · [An algebra for composing access control policies](https://doi.org/10.1145/504909.504910) · [The logical difference for EL](https://www.doi.org/10.1613/JAIR.3552) · [Decentralized collaborative knowledge management using Git](https://arxiv.org/pdf/1805.03721) · [Shape-aware three-way merge for RDF](https://arxiv.org/pdf/2611.34870)

**Ontology and standards.** [ODRL Information Model 2.2](https://w3.org/TR/odrl-model/) · [Aligning DPV and ODRL, 2026 workshop](https://www.w3.org/2026/ODRLWS/PP/07-Estevez-Pandit-dpv-odrl.pdf) · [FIBO loans](https://www.github.com/edmcouncil/fibo/blob/master/LOAN) · [ULDD questions and answers](https://singlefamily.fanniemae.com/delivering/uniform-mortgage-data-program/uniform-loan-delivery-dataset/faqs-uniform-loan-delivery-dataset) · [OWL 2 profiles](https://www.w3.org/TR/owl2-profiles/)

**Mortgage context.** [Fannie Mae AI governance framework, Cooley](https://finsights.cooley.com/fannie-mae-issues-ai-ml-governance-framework-for-sellers-and-servicers/) · [Lender Letter LL-2026-04](https://singlefamily.fanniemae.com/media/document/pdf/lender-letter-ll-2026-04-governance-framework-use-artificial-intelligence-and-machine-learning)

**Review boundary.** No product was installed or used. Feature cells reflect public material on one day and will age. The measured rows in section 4 come from the pilot's hand-written model of one decision, and policy C in that section is invented.
