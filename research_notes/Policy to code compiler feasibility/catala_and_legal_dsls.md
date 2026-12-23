# Catala and legal/policy DSLs ("rules as code") as prior art for a domain-agnostic policy-to-code compiler

Research date: 2026-12-20. Evidence labels used throughout:

- **[MC-PROOF]** machine-checked proof in a proof assistant
- **[SMT]** property discharged by an SMT/SAT solver or model checker
- **[TESTED]** validated by testing / test generation / comparison with a reference implementation
- **[CLAIMED]** stated by the authors or vendor, not independently checked here
- **[SNIPPET]** I only saw a search-result summary of the primary source, not the primary text itself (HAL and ACM DL blocked automated access). Treat as lower confidence.

---

## 1. Catala: what is its architecture, and what is the "default calculus"?

### Takeaway
Catala is a statically typed, non-Turing-complete, literate DSL whose compiler lowers statute-shaped code through a chain of IRs (surface → desugared → scope language → default calculus → lambda calculus → backends). Its one distinctive semantic idea is the *default term* `⟨exceptions | justification :- consequence⟩`: a base rule plus a statically declared tree of exceptions, where zero applicable rules yields an "empty" error and two applicable same-priority rules yields a "conflict" error instead of a silent choice.

### Cited Findings
- Catala is described by its repository as "a domain-specific language for deriving faithful-by-construction algorithms from legislative texts"; it is an Inria research project, Apache-2.0, ~2.5k GitHub stars. — [CatalaLang/catala README](https://github.com/CatalaLang/catala)
- Original paper: Denis Merigoux, Nicolas Chataing, Jonathan Protzenko, "Catala: A Programming Language for the Law", arXiv 2103.03198 (v1 4 Mar 2021, v2 2 Jul 2021), DOI 10.1145/3473582 (PACMPL / ICFP 2021). — [arXiv abstract](https://arxiv.org/abs/2103.03198)
- Compiler pipeline as stated in the paper: Catala source → surface → desugared → scope language → default calculus → λ-calculus, then an interpreter or a backend. — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- Desugaring expands `rule` into a definition with a default of false, labels exceptions, materializes definitions into a default tree, and reorders definitions by topological sort (so source order follows the statute, not the dataflow). — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- Scope language → default calculus removes scopes in favour of λ-abstractions and applications (a scope becomes a function; context variables act as parameters/locals). Sub-scope variables are referenced with unique instance identifiers and scope calls must not be recursive. — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- Default calculus → "enriched lambda calculus" with lists, options and exceptions. — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- Default term semantics `⟨e1,…,en | e_just :- e_cons⟩`: exactly one exception valid → that exception's value; no exception valid and justification true → consequence; no exception valid and justification false → empty error ∅; two or more exceptions valid → conflict error ⊛ which aborts ("we cannot determine the priority order between them, and abort program execution"). ∅ propagates only to the enclosing default, which can catch it. — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- Exception precedence is static: every definition/exception is labeled, each exception names what it overrides (exceptions to exceptions are supported), the pre-order is derived from the syntax tree rather than resolved at run time, and cycles are rejected. — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- The language is deliberately not Turing-complete: no general recursion; bounded recursion must be unrolled manually. — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- The paper states the theoretical underpinning is prioritized default logic and claims to be the first programming language designed with default logic as its core. — [Catala paper (arXiv PDF)](https://arxiv.org/pdf/2103.03198)
- 2021 implementation facts: compiler in OCaml, ~13,000 lines, ~5 person-months; OCaml backend ~350 lines of compiler code plus 150 lines of runtime; JavaScript obtained via js_of_ocaml; design intended to target "any programming language that has functions, arrays, structures, unions, and support for exceptions". — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- Backends added since: R backend and ReScript runtime (0.9.0); Java backend compatible with Java 17 (1.2.1 / 1.3.0); Python backend (made more readable in 1.1.0); C backend exists but lacks trace support as of 1.3.0 ("available in the generated code for Java, Python and OCaml (not C yet)"). — [Catala releases](https://github.com/CatalaLang/catala/releases)
- A C89 backend was added in 2024 specifically to integrate with legacy backends used by public administrations. — [Inria PROSECCO 2024 activity report](https://radar.inria.fr/report/2024/prosecco/index.html)
- Module support (structs, enums, scope calls across modules) arrived in 0.9.0 ("900+ patches"); externally defined types for external modules in 1.1.0. — [Catala releases](https://github.com/CatalaLang/catala/releases)
- Independent critique of the semantics (Bob Atkey, 2023): the default operator decomposes into three algebraic operators over a three-point information order `Undefined ⊑ Value ⊑ Conflict`: a conflict-averse commutative monoid `<+>` (Undefined is the unit; two values, even equal ones, give Conflict), `guard`, and `unless` (a "backwards try-catch"); `default = unless (guard justification value) (combine_list exceptions)`. `unless` "is not monotone in its second argument". Atkey argues this formulation "must be easier to reason about in a theorem prover" and questions both the stated link to prioritized default logic and why two *equal* values should conflict. — [Bob Atkey, "Simple semantics for defaults in Catala"](https://bentnib.org/posts/2023-01-16-catala.html)

### Inferences
- The scope language (not the default calculus) is the layer that is isomorphic to the statute: unordered, label-addressed definitions with per-definition provenance. The default calculus is where ordering and exception structure become explicit and analyzable. A new IR needs both layers, and Catala shows they should be separate.
- Catala resolves priority *syntactically* (an explicit exception tree), not by a general superiority relation or specificity inference as in defeasible logic. That is what makes conflicts a well-defined, checkable error class rather than a semantic choice.
- Atkey's three-operator decomposition is a better starting point for a mechanized IR semantics than the operational rules in the ICFP paper: `<+>` is monotone and a commutative monoid, so only `unless` needs special treatment in proofs and in SMT encodings.

### Gaps
- I could not open book.catala-lang.org or catala-lang.org (both returned empty/404 content to the fetcher), so the current official backend list and current syntax documentation are not quoted from the primary docs. The backend list above is assembled from release notes and Inria reports.
- I did not verify the current size of the compiler or the current IR names in the source tree (e.g. whether `Dcalc`/`Lcalc`/`Scalc` are still the module names beyond the `Dcalc` name that appears in the verification docs).

---

## 2. Catala: what exactly has been formally proven, and what is unverified?

### Takeaway
Only one compiler pass has a machine-checked proof: default calculus → lambda calculus, in F* (2021, ~3,500 lines, with one admitted lemma, not covering all language features, and not the code that ships). A newer Rocq mechanization of a *fragment* of the default calculus (λδ, PPDP 2025) exists as a separate artifact. I found no Lean 4 mechanization and no original Coq proof; the shipped compiler is unverified OCaml end to end.

### Cited Findings
- **[MC-PROOF]** The F* development formalizes the semantics of the default calculus and of the target lambda calculus, type safety for each, and the translation between them, called "a critical Catala compilation step". Files: `Catala.DefaultCalculus.fst`, `Catala.LambdaCalculus.fst`, `Catala.Translation.Helpers.fst`, `Catala.Translation.fst`. — [Catala doc/formalization/README](https://github.com/CatalaLang/catala/blob/master/doc/formalization/README.md)
- The README itself calls this the "partial certification of the Catala compiler". — [CatalaLang/catala README](https://github.com/CatalaLang/catala)
- The proof contains one admitted lemma, `well_typed_terms_invariant_by_subst` (well-typed closed terms are invariant under substitution), described as temporary. Replay takes ~4–5 minutes, and the README warns that Z3 non-determinism may make some F* proofs fail on some machines. — [Catala doc/formalization/README](https://github.com/CatalaLang/catala/blob/master/doc/formalization/README.md)
- Theorem shape: a well-typed default-calculus term translates to a well-typed target term, and one source step is matched by target reductions reaching a common target term (the paper's "variant B"; a plain forward simulation, "variant A", does not hold because of thunking). — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- Proof size and effort: "approximately 3,500 lines of code and required 1 person-month". Excluded: user-defined algebraic data types and general (strong) reduction in the target. — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- The F*-extracted translation is **not** used in the production compiler: the proof does not cover all language features, the translation is only ~100 lines in both places, and propagating error messages and source locations through the proof would be difficult. — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- **[MC-PROOF, partial, SNIPPET]** Alain Delaët, Sandrine Blazy, Denis Merigoux, "Abstract machines and small-step semantics: a winning ticket for proof automation?", PPDP 2025, pp. 19:1–19:14: introduces "a novel mechanization of Catala's default calculus in Rocq, that they call λδ". — [ACM DL entry](https://dl.acm.org/doi/10.1145/3756907.3756926); [dblp PPDP 2025](https://dblp.org/db/conf/ppdp/ppdp2025.html); [Zenodo artifact](https://zenodo.org/records/15583348)
- The Rocq artifact repository covers "a fragment of the λδ calculus for Catala": syntax, a traditional small-step semantics, a continuation-based semantics, typing rules, simulation proofs between the two semantics in both directions, and a file `trans.v` that "handles the transformation that removes default terms". — [CatalaLang/catala-formalization](https://github.com/CatalaLang/catala-formalization)
- **[SNIPPET]** Search summaries of the HAL preprint ("Scaling Up Mechanized Proof Automation for Small-step Semantics", hal-04536981) and the PPDP paper say the Rocq work includes the correctness proof of a compilation pass, specifically an alternative scheme using an option monad instead of try/catch exceptions. I could not open either primary text to confirm the exact theorem. — [HAL hal-04536981](https://hal.science/hal-04536981v1/document); [ACM DL entry](https://dl.acm.org/doi/10.1145/3756907.3756926)
- Compiling "without exceptions, using option types" was listed as future work in the 2021 paper. — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- Related PhD work: Alain Delaët-Tixeuil, "interactive verification of programs derived from legal specifications", since September 2022 (supervisors Sandrine Blazy, Denis Merigoux); Pierre Goutagny, "Automated Verification of Catala Programs", since September 2024 (Patrick Baillot, Raphaël Monat, Aymeric Fromherz). — [Inria PROSECCO 2024 activity report](https://radar.inria.fr/report/2024/prosecco/index.html)
- **[MC-PROOF]** Separately, the date-arithmetic semantics used by Catala is mechanized in F* (see section 3). — [Monat, Fromherz, Merigoux, arXiv 2403.08935](https://arxiv.org/abs/2403.08935)
- The Inria 2025 report's Catala entries mention no Lean or Rocq formalization of the compiler; Lean and Coq appear there only for other projects (Aeneas, hacspec). — [Inria PROSECCO 2025 activity report](https://radar.inria.fr/report/2025/prosecco/index.html)

### Inferences
- Unverified parts of the Catala toolchain, by elimination: parsing, name resolution, typing, desugaring (including exception-tree construction and the topological reordering), scope → default-calculus lowering, optimizations, closure conversion, every backend code generator (OCaml, Python, C, Java, R, JS), and each backend's runtime library (including rounding and date arithmetic as implemented per backend). The CUTECat finding of a rounding discrepancy between the Python backend and the reference interpreter (section 3) is direct evidence that backend/runtime divergence is a real failure mode.
- The honest summary for a design document is: "Catala has a machine-checked proof of the *idea* of its central translation on a core calculus, not a verified compiler." It is not comparable to CompCert or CakeML.
- The stated reasons for not shipping extracted code (feature coverage, error messages, source locations) are exactly the pressures a new project will face. Two realistic options: (a) keep the verified core tiny and treat everything else as untrusted with translation validation per compilation, or (b) write the compiler in the proof assistant from day one (the route Ergo took, see section 6).

### Gaps
- No evidence found of a Lean 4 formalization of Catala by the Catala team. A third-party blog post about a different system ("Arxo") mentions a Lean mechanization in a comparison with Catala, and a third-party GitHub issue ("Yan Law: Catala default calculus as the semantics") suggests reuse of the default calculus elsewhere; I did not verify either. — pointers only: [dev.to post](https://dev.to/arxo/law-as-function-law-as-data-what-catala-and-arxo-compute-when-they-read-the-same-regulation-1ae7), [zaofang/yan issue 956](https://github.com/zaofang/yan/issues/956)
- Exact theorem statements, proof size, and feature coverage of the Rocq λδ development could not be confirmed (ACM DL returned 403, HAL returned an Anubis bot block).
- Whether the admitted F* lemma was ever discharged is unknown; the README still lists it.
- No published output from Delaët-Tixeuil's thesis beyond the PPDP 2025 paper was found.

---

## 3. Catala: how are conflicts detected, and is there SMT/Z3-based static analysis?

### Takeaway
By default, conflicts and missing cases are *runtime* errors: a program with overlapping exceptions is statically accepted and fails only when an input triggers the overlap. Three analysis tools exist on top: a Z3 "proof mode" generating verification conditions for absence of empty/conflict errors (shipped as `catala proof`, but with a soundness bug open as of December 2026), the CUTECat concolic test generator (SMT-guided, complete branch coverage on real programs), and an abstract-interpretation analysis for date-rounding ambiguity backed by an F* semantics.

### Cited Findings
- Runtime detection is the baseline: a program with conflicting exceptions "would be statically accepted by Catala, but would be rejected at run-time". — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- Governatori and Wong's L4 work characterizes Catala as having default rules that are not fully disambiguated at compile time. — [Lim, Mahajan, Strecker, Wong, arXiv 2205.07335](https://arxiv.org/abs/2205.07335v1)
- **Proof platform proposal (2022).** Alain Delaët, Denis Merigoux, Aymeric Fromherz, "Turning Catala into a Proof Platform for the Law", ProLaLa @ POPL 2022 (HAL hal-03447072). Sketches collecting verification conditions in the compiler and distributing them to proof backends, using "proof by refinement" (meaning-preserving simplification before sending VCs to provers). Targets: generated code free of crashes including zero-division errors, and "absence of conflict (⊛) errors, i.e., no two exceptions are valid inside the same default". — [POPL 2022 ProLaLa page](https://popl22.sigplan.org/details/prolala-2022-papers/12/Turning-Catala-into-a-Proof-Platform-for-the-Law); [HAL hal-03447072](https://inria.hal.science/hal-03447072v1/document) [SNIPPET for the quoted property text]
- **[SMT] Implemented VC generator.** The compiler's `Verification.Conditions` module generates verification conditions "for each scope definition present in the program" from the `Dcalc` (default calculus) IR; "if proven true, [they] can assert the well-behaved execution of the scope definition: absence of empty or conflict errors". The compiler has "a complete encoding of the Dcalc intermediate representation into Z3", behind a functorial solver interface intended to "mix and match different proof backends". — [catala 1.1.0 verification docs](https://ocaml.org/p/catala/1.1.0/verification.html)
- The Z3 backend is still maintained as an optional component: 0.9.0 added let-in constructions to the Z3 backend; 1.2.0 "separates the proof and JS builds of Catala" in its opam packaging. — [Catala releases](https://github.com/CatalaLang/catala/releases)
- **Documented unsoundness (Dec 2026).** Issue #1213, opened 11 Dec 2026 against Catala 1.3.2: `catala proof` prints "No errors found during the proof mode run." for programs that fail under `catala interpret` with "no applicable rule to define this variable in this situation" and with "conflict between multiple valid consequences for assigning the same variable". Cause identified by the reporter: the Z3 encoding uses integer division where real division is meant (`Arithmetic.mk_div` on integer arguments). No maintainer response on the issue; a fix is referenced in PR #1201; status "Backlog". — [CatalaLang/catala issue #1213](https://github.com/CatalaLang/catala/issues/1213)
- **[TESTED + SMT] CUTECat.** Pierre Goutagny, Aymeric Fromherz, Raphaël Monat, "CUTECat: Concolic Execution for Computational Law", arXiv 2410.18212 (v1 23 Oct 2024, v2 23 Jan 2025); ESOP 2025 with a distinguished artifact award per the Inria 2025 report. Combines concrete execution with SMT-based symbolic execution (Z3 via OCaml bindings, 3,400 lines of OCaml) and handles default terms by turning each exception's condition into a path constraint. — [arXiv 2410.18212](https://arxiv.org/abs/2410.18212); [CUTECat HTML v2](https://arxiv.org/html/2410.18212v2); [Inria PROSECCO 2025 activity report](https://radar.inria.fr/report/2025/prosecco/index.html)
- CUTECat detects conflict errors (two exceptions firing), missing cases (∅ surfacing as runtime exceptions) and division by zero (divisions treated as implicit branches). It "can automatically detect uncovered cases and ambiguities in existing Catala implementations". — [CUTECat HTML v2](https://arxiv.org/html/2410.18212v2); [Inria PROSECCO 2025 activity report](https://radar.inria.fr/report/2025/prosecco/index.html)
- CUTECat benchmark figures: Section 132 (133 LOC Catala, 15 default terms, 10 tests); SMIC (368 LOC, 17 default terms, 17 tests); Family Quotient (776 LOC, 46 default terms, 381 tests); Housing Benefits constrained (19,655 LOC including specification, 251 default terms, 17,435–24,995 tests); full unconstrained housing benefits: 186,390 tests, 1,338,575 solver calls, 6h37m (366 s solver time). Mutation testing found all 20 injected issues, averaging 0.55 s each. — [CUTECat HTML v2](https://arxiv.org/html/2410.18212v2)
- Real findings from CUTECat: (1) a conflict in French housing benefits when a household shares a bedroom with roommates, previously found manually by Merigoux; no other errors found in the rental housing benefits; (2) a rounding discrepancy between Catala's Python backend and the reference interpreter, reported and fixed upstream. — [CUTECat HTML v2](https://arxiv.org/html/2410.18212v2)
- CUTECat limitations: lists only partially supported (filter/aggregate/map fall back to concrete evaluation); dates only partially supported (day arithmetic modeled; month/year addition and first-day-of-month operations not); Z3 only; single-threaded; the input space is "under-constrained", producing legally impossible test cases (e.g. overseas households in housing zone 3) unless lawyers supply input assertions. Computational law having no loops or recursion is noted as what makes concolic execution tractable. — [CUTECat HTML v2](https://arxiv.org/html/2410.18212v2)
- **[MC-PROOF + static analysis] Dates.** Raphaël Monat, Aymeric Fromherz, Denis Merigoux, "Formalizing Date Arithmetic and Statically Detecting Ambiguities for the Law", arXiv 2403.08935 (13 Mar 2024), ESOP 2024, Best Tool Paper Award. Gives a formal semantics for date computations mechanized in F*, plus a static analysis by abstract interpretation that detects rounding ambiguities (e.g. what "one month after 31 January" means); integrated in Catala and applied to the French housing benefits implementation, where it found several date-related ambiguities. — [arXiv 2403.08935](https://arxiv.org/abs/2403.08935); [Inria PROSECCO 2024 activity report](https://radar.inria.fr/report/2024/prosecco/index.html); [CatalaLang/dates-calc](https://github.com/CatalaLang/dates-calc)
- Earlier fuzzing work on the French tax code compiler (Merigoux et al.) used AFL and kept 275 minimized test cases from 30,000 generated; CUTECat's authors contrast this with reaching "rare ambiguous or unhandled situations". — [CUTECat HTML v2](https://arxiv.org/html/2410.18212v2)

### Inferences
- Catala's verification story has moved in practice from "prove VCs with Z3" (2022 sketch, still shipped but evidently lightly exercised given the integer-vs-real division bug surviving to 1.3.2) toward "generate exhaustive tests with SMT" (CUTECat, 2024–2025) and toward interactive proof (Rocq, PhD work). For a new compiler, this is a signal that a fully automatic VC approach on a real language hits encoding-fidelity problems quickly. The SMT encoding is itself a second semantics that must be validated against the reference interpreter (differential testing between interpreter, SMT model and each backend).
- Because the default calculus has no loops or recursion, conflict-freedom and exhaustiveness for a scope are decidable modulo the theory used (linear arithmetic, enums, booleans). The undecidable/awkward parts are non-linear arithmetic, rounding, dates, and collection operations. A new IR should make this boundary explicit by tagging each rule with the theory fragment it needs.
- The "under-constrained input space" finding matters for contradiction detection generally: a conflict that is only reachable under facts the ontology rules out is a false positive. A domain ontology and data model (which the target project has as explicit inputs, and Catala does not) are precisely the missing input-space constraints.

### Gaps
- I could not read the body of the proof-platform paper, so which parts were implemented in 2022 versus sketched is not confirmed beyond the current docs.
- No published evaluation of the Z3 proof mode on large programs (e.g. housing benefits) was found; CUTECat's visible text does not compare itself with the VC approach.
- No Catala tool was found that statically proves conflict-freedom for all inputs with a soundness argument; CUTECat is exhaustive over explored paths but relies on concrete fallback for lists and partial date support.

---

## 4. Catala: current status (2025–2026), adoption and known limitations

### Takeaway
Catala reached 1.0.0 in November 2025 and is at 1.3.2 (November 2026), with an industrialization team at Inria. It is **not** confirmed in production anywhere: the DGFiP's production path for income tax is Mlang (a different Merigoux compiler for the legacy "M" language); Catala covered ~5% of the income tax in a year-long DGFiP experiment that ended July 2024, and is still described as "experimented" in the 2025 Inria report.

### Cited Findings
- Release sequence shown on GitHub (day/month only on the page; years inferred from the Inria 2025 report and from issue #1213 dating 1.3.2 to before 11 Dec 2026): 0.9.0 (25 Jan), 0.10.0 (3 May), 1.0.0-beta (23 Oct), **1.0.0 (10 Nov)** "first stable release" with a commitment to "limit breaking changes and provide an upgrade path when they appear", 1.1.0 (29 Jan), 1.2.0 (2 Jun; web playground, VS Code exception graphs), 1.2.1 (6 Jul), 1.3.0 (1 Oct; JSON traces, backend codegen changes), 1.3.2 (16 Nov). — [Catala releases](https://github.com/CatalaLang/catala/releases)
- Catala 1.0, "the first major version of Catala", was released in 2025 by Vincent Botbol with the Catala team led by Denis Merigoux; development is split between Inria's Apollo program and the Prosecco team. — [Inria PROSECCO 2025 activity report](https://radar.inria.fr/report/2025/prosecco/index.html)
- Conflict in sources: the repository README still says "The compiler is yet unstable and lacks some of its features" under "Limitations and disclaimer", which contradicts the 1.0.0 "first stable release" note. — [CatalaLang/catala README](https://github.com/CatalaLang/catala); contradicted by [Catala releases](https://github.com/CatalaLang/catala/releases)
- Industrialization: "the development of Catala is undergoing an industrialization process with three research engineers"; contributors listed: Vincent Botbol, Romain Primet, Denis Merigoux, Louis Gesbert, Aymeric Fromherz, Alain Delaët-Tixeuil, Raphaël Monat; academic partner Université Panthéon-Sorbonne. — [Inria PROSECCO 2024 activity report](https://radar.inria.fr/report/2024/prosecco/index.html)
- DGFiP + Catala: a year-long real-scale experiment ended July 2024 "with very positive results"; "around 5%" of French income tax computation modeled and tested in Catala; at end of 2024 DGFiP had not decided on follow-up amid political and budgetary constraints; code in a public GitLab repository "ir-catala". — [Inria PROSECCO 2024 activity report](https://radar.inria.fr/report/2024/prosecco/index.html)
- 2025 status: Catala "is currently experimented for use at DGFiP". — [Inria PROSECCO 2025 activity report](https://radar.inria.fr/report/2025/prosecco/index.html)
- DGFiP + Mlang (not Catala): "the income tax of all French people has been computed thanks to source code compiled with Mlang" (2024 milestone) and "The DGFiP is now officially transitioning to Mlang for their production system". — [Inria PROSECCO 2024 activity report](https://radar.inria.fr/report/2024/prosecco/index.html)
- CNAF: Catala is among technologies tested in a large-scale study on the future of CRISTAL (CNAF's benefits software); early results reportedly confirm Catala can model social-benefit clauses and integrate with a large information system (2024). CNAF is not mentioned in the 2025 report. — [Inria PROSECCO 2024 activity report](https://radar.inria.fr/report/2024/prosecco/index.html); [Inria PROSECCO 2025 activity report](https://radar.inria.fr/report/2025/prosecco/index.html)
- Largest program: French housing benefits (`aides_logement`), "the biggest and most ambitious for Catala so far", 19,655 lines of Catala including specification. — [CatalaLang/catala-examples](https://github.com/CatalaLang/catala-examples); [CUTECat HTML v2](https://arxiv.org/html/2410.18212v2)
- Experience report on that program: Denis Merigoux, "Experience report: implementing a real-world, medium-sized program derived from a legislative specification", ProLaLa @ POPL 2023; a replication of CNAF's CRISTAL computation. — [POPL 2023 ProLaLa page](https://popl23.sigplan.org/details/prolala-2023-papers/13/Experience-report-implementing-a-real-world-medium-sized-program-derived-from-a-leg)
- US law: Sarah Lawsky (Northwestern) held an Inria International Chair visit Oct–Dec 2024 working on Catala for the US tax code and the US–France tax treaty. — [Inria PROSECCO 2024 activity report](https://radar.inria.fr/report/2024/prosecco/index.html)
- Stated expressiveness limits (2021): no general recursion; sorting could not be expressed (the Section 121 period-merge step was assumed external). List sorting was added in 1.2.0. — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1); [Catala releases](https://github.com/CatalaLang/catala/releases)
- The OCaml package description frames Catala as "a programming language adapted for socio-fiscal legislative literate programming". — [catala 0.10.0 on ocaml.org](https://ocaml.org/p/catala/0.10.0)

### Inferences
- "Catala is used in production by the French tax administration" is a common overstatement. The supported claim as of the 2025 Inria report is: experiments at DGFiP and CNAF, a 1.x release line with stability commitments, and no public production deployment.
- Six years from first paper to 1.0, with a dedicated public-sector research team, is the realistic timescale for a legal DSL with a small verified core. Most of the engineering after 2021 went to modules, backends for legacy integration (C89, Java 17), tooling (LSP, test UI, traces/explanations), not to more proofs.

### Gaps
- No primary source for any 2026 decision by DGFiP or CNAF. The Inria 2026 activity report is not yet available.
- The Inria news article on Catala/DGFiP/CNAF (inria.fr/en/catala-software-dgfip-cnaf) was blocked by bot protection; search summaries describe both DGFiP and CNAF work as proofs of concept.
- Other adopters (outside France) could not be confirmed from primary sources.

---

## 5. Catala: literate programming, lawyer review, and natural-language translation (including LLMs)

### Takeaway
Catala's translation from statute to code is manual by design: pair programming between a programmer and a lawyer, with each paragraph of law followed by its code so lawyers can review locally. Catala itself has no NL-to-code component. Since 2024 there is a small external literature on LLMs generating Catala, reporting feasibility but with weak published numbers.

### Cited Findings
- Literate programming is a "key feature": each paragraph of law is followed by its Catala transcription; surface syntax "was designed in collaboration with lawyers". — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- Modeling is "best achieved through pair-programming, in which a Catala expert transcribes a statute with the help of a legal expert". Authors envision lawyers as reviewers/observers and programmers as authors. — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- Section 121 took four 2-hour pair-programming sessions to formalize ~15% of the section (~350 lines including statute text), slow because "every possible situation is considered". — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- Lawyer study: 15 law graduate students; after a short presentation the second questionnaire was more positive than the first; the authors report "a relatively good reception of the literate programming paradigm by lawyers" but mixed answers on whether they could *certify* the code matched the law. — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- Institutional observation: in French agencies the process is V-shaped (lawyers write a natural-language spec, programmers implement it, often without returning to the statute); that spec was often "insufficient or ambiguous". — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- The 2021 paper describes earlier NLP attempts at automatic translation of law to code as "unsuccessful" (citing Pertierra et al. 2017; Holzenberger et al. 2020) and positions Catala against low-code/"lawyers write the code" approaches. — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- LLM → Catala (1): "Large Language Models for Executable Tax Code Generation", ProLaLa 2024: documentation and prompting strategies improved the compilation rate of generated Catala; reasoning about context-dependent tax code remained difficult. — [ProLaLa 2024 listing](https://2024.splashcon.org/details/prolala-2024-papers/4/Large-Language-Models-for-Executable-Tax-Code-Generation)
- LLM → Catala (2): Gabriele Lorenzo, Aldo Pietromatera, Nils Holzenberger, "Translating Tax Law to Code with LLMs: A Benchmark and Evaluation Framework", NLLP 2025, pp. 31–47: a benchmark and fine-tuning set for Catala generation; experiments "suggest the feasibility of automating legal code generation". The abstract reports no numbers. — [ACL Anthology 2025.nllp-1.4](https://aclanthology.org/2025.nllp-1.4/)
- A later paper cites the NLLP work as reporting 88.8% syntactically valid Catala with GPT-4.1 few-shot on French tax law (secondhand; syntactic validity, not semantic correctness). — ["Closing the Loop: Formally Verified Law as a Reward Signal for Self-Improving Legal AI", arXiv 2606.23913](https://arxiv.org/pdf/2606.23913)
- LLM → Catala (3): Adnan Ahmad, Yulia Komarov, Stefan Hillmann, Sebastian Möller, "Law to Code: An End-to-End Pipeline for Catala Code Generation and Evaluation from German Statutory Text", AI for Law workshop @ ICML 2026, PMLR 356:2–20: graph representation of 6,867 statutes; multi-agent reference resolution producing a citation graph; multi-agent translation to paragraph-scoped Catala; evaluated on the first part of the German Corporate Income Tax Act (8 sections, 25 paragraphs) with 86 synthetic scenarios plus legal expert review. — [PMLR v356 ahmad26a](https://proceedings.mlr.press/v356/ahmad26a.html)
- US public-sector experiments (not Catala): Georgetown's Digital Benefits Network and Massive Data Institute, "AI-Powered Rules as Code: Experiments with Public Benefits Policy" (24 Mar 2025; research Oct 2024–Feb 2025), four experiments on SNAP and Medicaid across seven states; finding that "directly tasking LLMs with writing policy code results in subpar software code" and that chatbots risk "incorrect information presented in a confident tone". — [Beeck Center announcement](https://beeckcenter.georgetown.edu/the-digital-benefits-network-and-massive-data-institute-experiment-with-ai-to-translate-public-benefits-policies-into-software-code/); [Digital Government Hub summary](https://digitalgovernmenthub.org/library/ai-powered-rules-as-code-experiments-with-public-benefits-policy-summary-key-takeaways/)

### Inferences
- The published LLM-to-Catala evaluations measure compilation rate and unit tests on synthetic scenarios. None measures fidelity to the statute with a formal oracle. Compile rate is a weak proxy: a default-logic program can compile and still encode the wrong exception structure.
- Catala's paragraph-level literate structure is what makes LLM generation "paragraph-scoped" in the ICML 2026 pipeline, and what makes lawyer review tractable. For an LLM-fronted compiler this is the reusable unit: one source span ↔ one IR fragment ↔ one review item.
- Cross-reference resolution (a citation graph) appears as a separate pipeline stage in the 2026 work, which matches the domain-ontology/data-model inputs in the target project: references and term definitions must be resolved *before* rule translation.

### Gaps
- Model names, compile rates and test pass rates for the ICML 2026 and NLLP 2025 papers were not available from the abstracts.
- No Catala-team-authored work on LLM-assisted authoring was found.
- I found no primary source on Nava's rules-as-code work beyond a "Nava Labradors" demo at the Policy2Code challenge (benefits-navigator assistance, not a compiler). — [Policy2Code Demo Day recap](https://digitalgovernmenthub.org/publications/policy2code-demo-day-recap/)

---

## 6. Comparable systems: what each is, its semantics, its analysis capabilities, and maturity

### Takeaway
No surveyed system combines (i) a mechanized formal semantics, (ii) static contradiction and gap detection, (iii) version equivalence checking and (iv) verified compilation. The pieces exist separately: defeasible deontic logic (LegalRuleML, SPINdle, L4) for norm conflict semantics; DMN table analysis for overlap/gap detection; model checking for contract state machines (Symboleo); a Coq-written compiler (Ergo); and SAT-based comparison of formalizations (2026 research).

### Cited Findings

**L4 (SMU Centre for Computational Law → Legalese)**
- Current L4 is "a domain-specific programming language for law" formalizing rules and contracts as executable specifications; implemented in Haskell (GHC 9.10.2) with a TypeScript/Svelte web editor; Apache-2.0; 3,234 commits; no tagged releases shown; the smucclaw repository states the project "is being continued by Legalese". — [smucclaw/l4-ide](https://github.com/smucclaw/l4-ide)
- Features claimed: evaluation traces ("Every evaluation produces a trace you can follow from the top-level question down to the deciding condition"), "audit-grade explainability", REST decision service from `@export` functions, OpenAPI/JSON schema generation, WebAssembly targets, an MCP server and a `writing-l4-rules` skill for LLM agents; formal verification is cited for a pilot where it "discovered a double-bind" in regulatory clauses. [CLAIMED] — [smucclaw/l4-ide](https://github.com/smucclaw/l4-ide)
- Earlier generations: Natural L4 (Haskell parser/interpreter/transpiler, English-keyword syntax; Alloy verification listed "on roadmap"); Core L4 / baby-l4 with an SMT backend via Z3 (the first `assert` in a file is checked for satisfiability); l4-lp pointing to SMT-based Constrained Horn Clause solvers (Z3, Eldarica). — [smucclaw/dsl](https://github.com/smucclaw/dsl); [smucclaw/baby-l4](https://github.com/smucclaw/baby-l4); [smucclaw/l4-lp](https://github.com/smucclaw/l4-lp)
- Legalese's reference describes a SAT/SMT back-end (Z3, PySAT) for optimization and counterfactual synthesis (what inputs must change to flip an outcome). [CLAIMED] — [L4 reference](https://l4.legalese.com/reference)
- Semantics papers: Lim, Mahajan, Strecker, Wong, "Automating Defeasible Reasoning in Law" (arXiv 2205.07335, 2022): an L4 module has class definitions, function/predicate declarations, rules, and "assertions for stating and proving properties about the rules"; rule modifiers govern overriding. Governatori and Wong, "Defeasible Semantics for L4" (ProLaLa 2023): defeasible deontic logic semantics implemented in Answer Set Programming; the IF/THEN conditional "does not correspond to the material implication of classical logic". — [arXiv 2205.07335](https://arxiv.org/abs/2205.07335v1); [SMU CCLaw page](https://cclaw.smu.edu.sg/projects-papers/defeasible-semantics-l4)
- Naming hazard: "L4L" (arXiv 2511.21033, Nov 2025) is a different, LLM-plus-Z3 framework with a typed schema of actors/actions/conditions/deontic status compiled to SMT; not confirmed to be connected to smucclaw L4. — [arXiv 2511.21033](https://arxiv.org/html/2511.21033v2)

**Logical English (Kowalski, Dávila, Sartor, Calejo)**
- A controlled natural language in which English sentences are logic programs; presented as syntactic sugar for pure Prolog, ASP and s(CASP). — [Kowalski, "Logical English" position paper](https://www.doc.ic.ac.uk/~rak/papers/Logical%20English.pdf); [Kowalski papers index](https://www.doc.ic.ac.uk/~rak/papers/rak.html)
- Runs on SWI-Prolog/SWISH and through s(CASP), using s(CASP)'s explanation module; applied to Italy–France double-taxation conventions in the NILDE project. — [Sartor et al., GDE 2022 (CEUR Vol-3193)](https://ceur-ws.org/Vol-3193/paper5GDE.pdf); [GDE 2023 (CEUR Vol-3437)](https://ceur-ws.org/Vol-3437/paper7GDE.pdf)
- Semantics is inherited from logic programming; no dedicated static conflict/gap analysis or verified compilation was found in these sources.

**LegalRuleML and defeasible-logic engines (SPINdle, Regorous, RuleRS)**
- LegalRuleML Core Specification v1.0 became an OASIS Standard on 30 Aug 2021 (editors Palmirani, Governatori, Athan, Boley, Paschke, Wyner). It models defeasibility, deontic operators (obligation, permission, prohibition, right), temporal management and provenance; it is "independent from any legal ontology and logic framework". — [OASIS announcement](https://www.oasis-open.org/?p=7617); [LegalRuleML Core Spec v1.0](https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/legalruleml-core-spec-v1.0.html)
- It is an interchange format without an execution engine of its own: "a reasoner that directly acts on LegalRuleML representations is not currently available", so rules are converted to SPINdle's input. SPINdle "only accepts propositional formulae". Regorous and RuleRS build on SPINdle and Governatori–Rotolo defeasible deontic logic. Lam and Hashmi (2018) define a transformation from LegalRuleML to a modal defeasible logic variant. — [Lam & Hashmi, arXiv 1711.06128](https://arxiv.org/pdf/1711.06128); [AI & Law article 10.1007/s10506-023-09360-z](https://link.springer.com/10.1007/s10506-023-09360-z) [SNIPPET: the quoted sentences come from search summaries of these two sources]

**Blawx / s(CASP)**
- "A user-friendly web-based tool for Rules as Code" by Jason Morris (Lexpedite): Blockly visual editor over SWI-Prolog and s(CASP); MIT license; answers questions "and explain[s] the answers"; scenario explorer; hypothetical reasoning; API publishing. The README states "it is not production-quality software. It is intended for educational and experimental purposes"; version label v1.6.16-alpha. — [Lexpedite/blawx](https://www.github.com/Lexpedite/blawx)
- Re-implemented on s(CASP) from late 2021; defaults and exceptions implemented in 2022; an event-reasoning feature added by 2023. — [Blawx GDE 2023 paper (CEUR Vol-3437)](https://ceur-ws.org/Vol-3437/paper5GDE.pdf); [Blawx v1.3 update](https://gauntlet173.github.io/post/2022-03-29_blawx_v1.3)

**OpenFisca and PolicyEngine**
- A tax-benefit system consists of variables (Python formulas) and legislation parameters (dated data); periods are MONTH/YEAR/ETERNITY with day-level instants; formulas can be dated (`formula_YYYY`). "Reforms" are shallow copies that modify parameters and/or variables for hypothetical changes and can be stacked. The docs note it "doesn't take into account the retro-action of economic agents". — [OpenFisca reforms docs](https://openfisca.readthedocs.io/en/latest/key-concepts/reforms.html); [OpenFisca parameters docs](https://openfisca.readthedocs.io/en/latest/coding-the-legislation/legislation_parameters.html)
- Users: government departments and research organisations; LexImpact (French National Assembly); PolicyEngine UK. PolicyEngine is built on OpenFisca. — [Interoperable Europe: OpenFisca](https://interoperable-europe.ec.europa.eu/collection/joinup/solution/openfisca); [Digital Government Hub: PolicyEngine](https://digitalgovernmenthub.org/publications/policyengine/)
- Practitioner critique (Jason Morris, Canadian public service): OpenFisca "is primarily aimed at microsimulation"; it uses an object-oriented, not deductive, paradigm; by default treats missing inputs as "false-ish"; uncertainty and explanations are not features. — [Morris, "Using OpenFisca to Power Expert Systems… Lessons Learned" (2022)](https://gauntlet173.github.io/post/2022-03-02_openfisca_expert_systems)
- Catala's team found and disclosed a bug in OpenFisca's family benefits (see section 9). — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)

**Stipula (Crafa, Laneve, Sartor, Veschetti)**
- A DSL for legal contracts with a formal operational semantics "so that the behavior is fully specified and amenable to automatic verification"; toolchain has a runtime, type checker, graphical IDE, and a clause-reachability analyzer that is sound but not complete (every clause it flags is unreachable; it may miss some), plus a liquidity analyzer (assets not frozen forever). — [Stipula, arXiv 2110.11069](https://arxiv.org/pdf/2110.11069); [Stipula at ProLaLa 2022](https://www.math.unipd.it/~crafa/Pubblicazioni/ProLaLa22.pdf); [arXiv 2504.16703](https://arxiv.org/html/2504.16703v1)
- 2025: Stipula contracts are translated to Java annotated with JML and verified with the KeY deductive verifier. — [arXiv 2509.20421](https://arxiv.org/html/2509.20421v2)

**Symboleo (uOttawa / Trento)**
- A formal specification language for legal contracts: obligations and powers defining compliant executions. SymboleoPC translates specifications to nuXmv and checks liveness and safety properties in LTL/CTL (sound and complete over finite domains; time is not part of the state space). SymboleoCC is a conformance checker comparing a specification against the parties' expected behaviours. [SMT/model checking] — [Symboleo, SoSyM 2022](https://cserg0.eecs.uottawa.ca/~luigi/papers/22_SoSym.pdf); [uOttawa thesis](https://ruor.uottawa.ca/server/api/core/bitstreams/2c2ec3a3-fa7d-47a4-9704-9bbc89c87275/content)

**Accord Project / Ergo**
- "The Ergo compiler is written using the Coq proof assistant", with parsing and support code in OCaml; based on the verified query compiler Q*cert; "Most of the compiler is written in Coq as a stepping stone for formal specification and verification"; targets JavaScript, Java, WebAssembly. Both language and compiler are described as "in early development phase"; one metadata source marks the repository archived. — [accordproject/ergo](https://github.com/accordproject/ergo); ["Ergo – a programming language for Smart Legal Contracts", arXiv 2112.07064](https://arxiv.org/pdf/2112.07064); [ecosyste.ms metadata](https://awesome.ecosyste.ms/projects/github.com%2Faccordproject%2Fergo)
- A contributor reports that for Ergo → an imperative IR ("Imp"), evaluation-based equality of input and output "is proven in the proof assistant Coq". [CLAIMED; from a PR discussion, not a paper] — [accordproject/ergo PR 777](https://github.com/accordproject/ergo/pull/777)

**Lexon (Henning Diedrich)**
- A controlled-English contract language whose grammar is a subset of English; compiler 0.3 written in C with Flex/Bison; outputs Solidity, JavaScript, Sophia and a Lexon core syntax; translation is one-directional. No formal semantics or analysis found. — [Lexon README mirror](https://gh.r-mj.com/lexonian/lexon); [2023 press release](https://www.prweb.com/releases/lexon-launches-computer-language-that-allows-anyone-to-read-smart-contracts-301919031.html); [Devcon 5 talk](https://archive.devcon.org/devcon-5/japanese-human-readable-smart-contracts)

**DataLex (AustLII: Mowbray, Chung, Greenleaf)**
- Rule-based legal reasoning platform; knowledge bases are plain text in the quasi-natural-language `yscript`, produced by hand-editing statutory text imported from AustLII or via the `ylegis` pre-processor; inference engine YSH. Papers: "Representing legislative Rules as Code: Reducing the problems of 'scaling up'" and "Explainable AI (XAI) in Rules as Code (RaC): The DataLex approach", both Computer Law & Security Review 48 (2023). — [AustLII DataLex wiki](https://austlii.community/wiki/DataLex); [UTS record](https://opus.lib.uts.edu.au/handle/10453/172256)

**Oracle Policy Automation / Oracle Intelligent Advisor**
- Commercial natural-language rule authoring product. Oracle states cloud and on-premises editions remain the same product; on-premises Premier Support ends after September 2025, with a recommendation to move to cloud. No formal semantics or verification claims were found. — [Oracle Intelligent Advisor blog](https://blogs.oracle.com/ia/post/onpremises-to-cloud)

**DMN-based rules as code**
- Calvanese, Dumas, Laurson, Maggi, Montali, Teinemaa, "Semantics, Analysis and Simplification of DMN Decision Tables", Information Systems 78 (2018) 112–125: a formal semantics for DMN decision tables, a geometric interpretation, and algorithms for detecting overlapping rules and missing rules plus table simplification by rule merging; implemented in an open-source DMN editor and tested on large tables from a credit-lending dataset. — [Calvanese et al. 2018 PDF](https://www.inf.unibz.it/~calvanese/papers/calv-etal-IS-2018.pdf); [arXiv 1603.07466](https://arxiv.org/pdf/1603.07466.pdf)

**Government programmes**
- New Zealand "Better Rules for Government" discovery report (three-week sprint Feb 2018, published Apr 2018): co-developing machine-consumable legislation lets legislation, business rules and software be developed in parallel; "not all legislation is suitable for machine consumption". Follow-on ACC work found writing code at the same time as rule statements produced better rules and code. — [NZ digital.govt.nz report](https://www.digital.govt.nz/showcase/better-rules-for-government-discovery-report/); [Service Innovation Lab: ACC collaboration](https://serviceinnovationlab.github.io/2019/07/01/ACC-Better-Rules-Collaboration)
- OECD: James Mohun and Alex Roberts, "Cracking the code: Rulemaking for humans and machines", OECD Working Papers on Public Governance No. 42 (2020). Flags unresolved questions on the legal status of machine-consumable rules, version governance, and how coding errors are found and corrected. — [OECD OPSI](https://oecd-opsi.org/publications/cracking-the-code/); [OECD publication page](https://www.oecd.org/en/publications/cracking-the-code_3afe6ba5-en.html)
- US: Georgetown Beeck Center Digital Benefits Network reports (see section 5); the 2025 report notes "no U.S. government agency currently makes its eligibility code open source". — [Digital Government Hub summary](https://digitalgovernmenthub.org/library/ai-powered-rules-as-code-experiments-with-public-benefits-policy-summary-key-takeaways/)

### Inferences
- The field splits into three semantic families, and a domain-agnostic IR must pick one as its core and treat the others as views: (1) *functional with defaults* (Catala, OpenFisca, DMN): rules compute values; conflicts are overlapping definitions; (2) *defeasible deontic* (LegalRuleML, SPINdle, L4's ASP semantics): rules derive obligations/permissions; conflicts are incompatible norms resolved by a superiority relation; (3) *state-machine/contract* (Stipula, Symboleo, Ergo): rules are transitions over time; conflicts are unreachable or deadlocking clauses.
- Maturity is inversely related to formality in this sample: the most deployed systems (OpenFisca, Oracle Intelligent Advisor, DMN engines) have the weakest formal analysis, and the most formal (Symboleo, Stipula, Ergo, Catala's proofs) are research-grade.

### Gaps
- Current release status in 2025–2026 could not be verified for Blawx, Logical English, DataLex, SPINdle/Regorous, Symboleo and Lexon; sources found are mostly 2020–2023.
- I did not find a primary source describing how SPINdle/Regorous report conflicts between norms (as opposed to resolving them through the superiority relation).
- Whether Ergo's Coq development includes an end-to-end semantic preservation theorem (rather than being written in Coq with proofs for some passes) was not confirmed from a paper.
- The OECD ran a 2026 public consultation titled "the digital provision of law: towards a shared reference framework for law as code"; I saw only the page title in search results and did not read it. — pointer: [OECD consultation page](https://www.oecd.org/en/events/public-consultations/2026/07/consultation-on-the-digital-provision-of-law-towards-a-shared-reference-framework-for-law-as-code.html)

---

## 7. Which systems are domain-agnostic, and what makes them general or not?

### Takeaway
Generality comes from the core calculus, not the surface: systems whose core is a small logic (default calculus, defeasible deontic logic, DMN tables, logic programs) are domain-agnostic in principle; systems that bake in a domain's entities, time model or execution platform (OpenFisca's households and fiscal periods; Stipula/Ergo/Lexon's parties, assets and contract lifecycle) are not.

### Cited Findings
- LegalRuleML is explicitly "independent from any legal ontology and logic framework". — [LegalRuleML Core Spec v1.0](https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/legalruleml-core-spec-v1.0.html)
- Catala's own packaging describes it as "adapted for socio-fiscal legislative literate programming"; all major case studies are tax/benefit computations (French family benefits, housing benefits, income tax; US IRC §121, §132). — [catala 0.10.0 on ocaml.org](https://ocaml.org/p/catala/0.10.0); [CatalaLang/catala-examples](https://github.com/CatalaLang/catala-examples); [CUTECat HTML v2](https://arxiv.org/html/2410.18212v2)
- Catala's core has no domain entities: scopes compile to functions and the default calculus is "a λ-calculus extended with default-logic terms". — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- OpenFisca's model is structured around entities such as Person and Household, fiscal periods (MONTH/YEAR/ETERNITY) and dated legislative parameters, and is "primarily aimed at microsimulation". — [OpenFisca parameters docs](https://openfisca.readthedocs.io/en/latest/coding-the-legislation/legislation_parameters.html); [Morris 2022](https://gauntlet173.github.io/post/2022-03-02_openfisca_expert_systems)
- L4 presents itself as a language "for law", with libraries for jurisdiction, currency, legal persons and holdings, but also describes itself elsewhere as "a DSL for business rules". — [smucclaw/l4-ide](https://github.com/smucclaw/l4-ide); [smucclaw/l4-lp](https://github.com/smucclaw/l4-lp)
- Symboleo and Stipula are contract-specific: their primitives are obligations/powers between parties (Symboleo) and clauses, assets and parties with reachability/liquidity analyses (Stipula). — [Symboleo, SoSyM 2022](https://cserg0.eecs.uottawa.ca/~luigi/papers/22_SoSym.pdf); [Stipula, arXiv 2110.11069](https://arxiv.org/pdf/2110.11069)
- DMN's formal treatment is of decision tables over typed input attributes, with no legal or domain content. — [Calvanese et al. 2018](https://www.inf.unibz.it/~calvanese/papers/calv-etal-IS-2018.pdf)
- NZ Better Rules concluded "not all legislation is suitable for machine consumption". — [NZ digital.govt.nz report](https://www.digital.govt.nz/showcase/better-rules-for-government-discovery-report/)

### Inferences
- Rough classification: **domain-agnostic core** — LegalRuleML, defeasible logic engines, DMN, Logical English, Blawx/s(CASP), DataLex, Oracle Intelligent Advisor, and Catala's default calculus (though its surface, types and case studies are socio-fiscal). **Law-general but law-shaped** — L4. **Domain-tied** — OpenFisca/PolicyEngine (tax-benefit microsimulation); Stipula, Symboleo, Ergo, Lexon (contracts, some tied to blockchain targets).
- Catala is general about *structure* (rule + exception + scope) but narrow about *modality*: it computes values and has no first-class obligation/permission/prohibition, no actors, and no events. A policy compiler covering privacy, access control or conduct rules needs deontic modality that Catala does not offer; the defeasible-deontic family has it but lacks Catala's compile-to-code path.
- None of the surveyed systems takes a separate, user-supplied domain ontology and data model as typed compiler inputs in the way the target project intends. Catala declares its data structures inline per program; OpenFisca hard-codes entities per country package. Keeping the ontology/data model external is what would make a single IR reusable across domains, and (per section 3) it supplies the input-space constraints that static analysis needs.

### Gaps
- No source directly compares these systems on domain generality; the classification above is my inference from each system's stated scope.

---

## 8. Capability matrix: (a) static contradiction detection, (b) gap detection, (c) version equivalence / semantic diff, (d) verified compilation

### Takeaway
(a) and (b) are available in limited forms (DMN table analysis; Catala's Z3 proof mode and CUTECat; contract model checkers). (c) formal equivalence checking between two versions of a rule set is **not a shipped feature of any surveyed legal DSL**; the closest are simulation-based reform comparison (OpenFisca) and 2026 research on SAT-based comparison of formalizations. (d) exists only partially (Catala's one-pass F* proof; Ergo's Coq-written compiler).

### Cited Findings

| System | (a) static conflict detection | (b) gap / incompleteness | (c) version equivalence | (d) verified compilation |
|---|---|---|---|---|
| Catala | Runtime by default; Z3 VCs for "absence of … conflict errors" [SMT, known unsound case]; CUTECat finds conflicts by concolic testing [TESTED] | Same VCs cover "empty" errors; CUTECat finds uncovered cases | None found | Partial: one pass in F* with one admitted lemma [MC-PROOF]; Rocq fragment |
| L4 | Assertions checked by SMT in baby-l4; "double-bind" found in a pilot [CLAIMED] | Not documented | Not documented | None found |
| LegalRuleML / SPINdle | Conflicts resolved semantically by defeasible logic superiority | Not documented | None found | None |
| DMN (Calvanese et al.) | Overlapping-rule detection, with formal semantics | Missing-rule detection | None in that paper | None |
| Symboleo | LTL/CTL properties via nuXmv [model checking] | Liveness properties | None found | None |
| Stipula | Unreachable-clause analysis (sound, incomplete) | Liquidity analysis | None found | None; JML+KeY verifies generated Java contracts |
| Ergo | Type checking | None found | None found | Compiler written in Coq on Q*cert [CLAIMED scope] |
| OpenFisca / PolicyEngine | None | None (missing inputs default to "false-ish") | Reform vs baseline by simulation only | None |
| Logical English, Blawx, DataLex, Lexon, Oracle IA | None found | None found | None found | None |

Sources for the rows: [catala verification docs](https://ocaml.org/p/catala/1.1.0/verification.html); [Catala issue #1213](https://github.com/CatalaLang/catala/issues/1213); [CUTECat](https://arxiv.org/html/2410.18212v2); [Catala formalization README](https://github.com/CatalaLang/catala/blob/master/doc/formalization/README.md); [smucclaw/baby-l4](https://github.com/smucclaw/baby-l4); [smucclaw/l4-ide](https://github.com/smucclaw/l4-ide); [LegalRuleML spec](https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/legalruleml-core-spec-v1.0.html); [Calvanese et al. 2018](https://www.inf.unibz.it/~calvanese/papers/calv-etal-IS-2018.pdf); [Symboleo SoSyM 2022](https://cserg0.eecs.uottawa.ca/~luigi/papers/22_SoSym.pdf); [Stipula arXiv 2504.16703](https://arxiv.org/html/2504.16703v1); [Stipula + KeY arXiv 2509.20421](https://arxiv.org/html/2509.20421v2); [accordproject/ergo](https://github.com/accordproject/ergo); [OpenFisca reforms docs](https://openfisca.readthedocs.io/en/latest/key-concepts/reforms.html); [Morris 2022](https://gauntlet173.github.io/post/2022-03-02_openfisca_expert_systems).

Additional findings on (c):
- Julius Vernie and Matthias Grabmair, "By Their Fruits You Will Know Them: Comparing Formalizations of Law by the Decisions They Encode", arXiv 2605.25186 (May 2026; listed as accepted at EMNLP 2026): compares formalizations of the same provision by the decisions they yield; matches formalizations at node level, builds a shared interface per pair, and uses a SAT solver to enumerate edge cases where they disagree; selected cases are verbalized as concrete factual scenarios for legal expert review. Evaluated on formalizations by nine frontier LLMs of ten EU provisions. Key result: behavioural divergence is essentially uncorrelated with structural agreement. — [arXiv 2605.25186](https://arxiv.org/abs/2605.25186)
- OpenFisca "reforms" model proposed or hypothetical changes as a modified shallow copy of the tax-benefit system and compare by simulation over populations; this is empirical, not a proof of equivalence or difference. — [OpenFisca reforms docs](https://openfisca.readthedocs.io/en/latest/key-concepts/reforms.html)
- OpenFisca supports dated formulas and dated parameters, i.e. several versions of the law coexist in one model indexed by period. — [OpenFisca parameters docs](https://openfisca.readthedocs.io/en/latest/coding-the-legislation/legislation_parameters.html)
- CUTECat-generated cases can be saved as Catala test scopes and replayed, and a cross-backend comparison found a real discrepancy; the paper's motivation mentions the difficulty of maintaining code as laws change, but it does not describe comparing two versions of a law. — [CUTECat HTML v2](https://arxiv.org/html/2410.18212v2)
- The 2021 Catala paper lists "legal drafting, interpretation, simplification and comparison" as possible future formal analyses without detail. — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- The ICML 2026 German-law pipeline keeps a graph-native statute representation that "supports retrieval and change detection" at the text/structure level. — [PMLR v356 ahmad26a](https://proceedings.mlr.press/v356/ahmad26a.html)
- A general-audience source on US legislative change tracking argues that matching "the same" section across amended versions requires semantic judgement, so plain diff tools do not yield a "legally-relevant diff". — [Data Foundation, "Version Control for Law"](https://datafoundation.org/news/blogs/335/335-Version-Control-for-Law-Tracking-Changes-in-the-US-Congress)

### Inferences
- Formal version equivalence is the clearest open niche. The technique is not novel (regression verification / product programs / miter construction on two loop-free programs), and loop-free, recursion-free rule languages are the easy case for it. What the legal-DSL literature lacks is (i) a *shared interface* between versions (which inputs and outputs correspond after an amendment renames or restructures them) and (ii) a human-reviewable counterexample format. Vernie and Grabmair's pipeline addresses both for propositional formalizations, which is the pattern to extend to arithmetic via SMT.
- "Equivalent" needs a stated observational notion in the IR: same outputs for all inputs satisfying the ontology constraints; and a decision on whether error behaviour (conflict vs empty) and explanations/provenance count as observable. Catala's three-valued outcome (value / empty / conflict) makes this choice explicit.
- For (a)/(b), DMN's geometric overlap and missing-rule algorithms and Catala's VCs are the same two properties under different names: *at most one rule fires* (conflict-freedom) and *at least one rule fires* (exhaustiveness). A domain-agnostic IR can define both once at the default-term level.

### Gaps
- I found no legal DSL that ships a formal equivalence checker between two versions of a rule set, and no published study doing this for real amendments (e.g. two tax years in Catala). This is an absence-of-evidence statement from targeted searches, not an exhaustive survey.
- Details of how L4's verification found the "double-bind" (technique, solver) are not documented in the README.
- Coverage of generic SMT-based regression verification and of LLM autoformalization checking (e.g. "FOL-Proof", arXiv 2611.33078) belongs to other researchers' scopes and was not pursued here.

---

## 9. Documented failure modes and criticisms of rules-as-code; bugs surfaced by formalization

### Takeaway
Formalization reliably surfaces defects, but mostly in *implementations and specifications* (an OpenFisca bug, a rounding divergence between backends, date-rounding ambiguities, an overlapping-rule conflict in housing benefits), and it surfaces *open legal questions* rather than resolving them. The standing criticisms are about interpretation, open-textured terms, relocated discretion, legal status of coded rules, and maintenance cost.

### Cited Findings
- **French family benefits (2021).** The Catala implementation (~1,500 lines including law text; 6 scopes, 63 context variables, 83 definitions and rules) matched the official simulator; a discrepancy with OpenFisca (365 lines of Python for family benefits) exposed that OpenFisca did not apply article L755-12 (the income cap does not apply in overseas territories to single-child families). Disclosed and fixed. This is a bug in an implementation, not in the law. — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- **US IRC §121 (2021).** Only ~15% of the section was formalized. The work surfaced an open question for lawyers (whether a year with a deceased spouse involves a joint or separate return) and an expressiveness gap (sorting for the period-merge step). No bug in the statute is claimed. — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- **French housing benefits.** A conflict arises when a household shares a bedroom with roommates (found manually by Merigoux, rediscovered automatically by CUTECat); several date-related ambiguities were found by the ESOP 2024 analysis. — [CUTECat HTML v2](https://arxiv.org/html/2410.18212v2); [arXiv 2403.08935](https://arxiv.org/abs/2403.08935)
- **Toolchain divergence.** CUTECat found a rounding discrepancy between Catala's Python backend and its reference interpreter. — [CUTECat HTML v2](https://arxiv.org/html/2410.18212v2)
- **Analysis tool unsoundness.** `catala proof` reported no errors on programs with real empty and conflict errors due to an integer/real division mismatch in the Z3 encoding (Dec 2026). — [Catala issue #1213](https://github.com/CatalaLang/catala/issues/1213)
- **Specification quality.** Agency natural-language specifications handed from lawyers to programmers were often "insufficient or ambiguous". — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- **Cost.** Formalization is slow because "every possible situation is considered" (four 2-hour sessions for 15% of one section). — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- **Historical failure to scale.** Logic programming for law "never took hold" in industry (Leith 2016, as cited by the Catala authors), for reasons including the difficulty of translation and the gap between legal and computing communities. — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- **Open-textured terms.** A Cambridge University Press text on algorithmic rule by law uses a Belgian migration rule turning on "exceptional circumstances": a human authority can interpret it in various ways while code is far more rigid; once codified, a rule's prescriptive force becomes descriptive. — [Cambridge Core reader](https://www.cambridge.org/core/product/D6995B2C33EA476FE1B6FCE7BB177751/core-reader) [SNIPPET]
- **Relocated discretion.** A 2026 Cambridge Centre for Business Research working paper argues discretion "is not eliminated. It is relocated: into feature selection, training corpora, thresholds, and exception handling." — [CBR WP552](https://www.jbs.cam.ac.uk/wp-content/uploads/2026/07/cbr-wp552.pdf) [SNIPPET]
- **Legal status.** The NZ Law Foundation report "Legislation as Code for New Zealand" (2021), as summarized by Ma and Wilson, argues code-based rules "should remain subordinate to legislation" and that "enacting code creates serious constitutional confusion and risks undermining the separation of powers". — [Ma & Wilson, "The Legislative Recipe", arXiv 2108.08678](https://arxiv.org/pdf/2108.08678) [secondary]
- **Scope of the idea.** Matthew Waddington (legislative drafter) argues RaC is misread as an attempt to remove interpretation and discretion; "'Rules as Code' is currently a question, rather than a theory or a product". — [Waddington research note](https://www.academia.edu/44990638/Research_Note_Rules_as_Code) [SNIPPET]
- **Judicial review.** Rónán Kennedy, "Rules as code and the rule of law: ensuring effective judicial review of administration by software", Law, Innovation and Technology (2024). — [University of Galway record](https://researchrepository.universityofgalway.ie/entities/publication/e75c856c-82de-4889-94f9-6d0babb47a79) [citation only; argument not read]
- **Governance.** OECD (2020) flags unresolved questions on legal status of machine-consumable rules, version governance, and error identification and correction. — [OECD OPSI](https://oecd-opsi.org/publications/cracking-the-code/)
- **Suitability.** "Not all legislation is suitable for machine consumption". — [NZ Better Rules report](https://www.digital.govt.nz/showcase/better-rules-for-government-discovery-report/)
- **LLM translation.** Directly asking LLMs to write policy code "results in subpar software code"; common errors include misinterpreting policy. — [Digital Government Hub summary](https://digitalgovernmenthub.org/library/ai-powered-rules-as-code-experiments-with-public-benefits-policy-summary-key-takeaways/)
- **Divergent formalizations.** LLM-generated formalizations of the same provision that look structurally similar can decide cases differently; some disagreements "mirror real controversies in legal commentary". — [arXiv 2605.25186](https://arxiv.org/abs/2605.25186)
- **Semantics mismatch.** Missing inputs treated as "false-ish" by default in OpenFisca: an unknown silently becomes a decision. — [Morris 2022](https://gauntlet173.github.io/post/2022-03-02_openfisca_expert_systems)

### Inferences
- The premise in the brief that Catala found "bugs in real law" in §121 and housing benefits should be stated more carefully: the documented bug is in OpenFisca (family benefits); §121 produced an open interpretive question; housing benefits produced a rule conflict and date ambiguities whose legal status (drafting defect vs formalization choice) is not adjudicated in the sources.
- A formal "contradiction" report is therefore a *review item*, not a verdict: it may be a drafting defect, a missing priority that lawyers resolve by canon (lex specialis, lex posterior), an over-broad formalization, or an unreachable case. The IR should record which of these a human decided.
- Interpretive choices cannot be removed, only made explicit. An IR that stores each choice as a named, reviewable assumption (with alternatives) turns the "relocated discretion" criticism into an audit trail; an IR that hides it in extraction prompts confirms the criticism.
- The toolchain itself is a source of defects at every layer where a second semantics exists (SMT encoding, each backend runtime). "Formally checked" claims should be scoped per layer.

### Gaps
- I did not read Kennedy (2024), Hildebrandt, Diver, or the NZ Law Foundation report in the original; the critique summaries are from search snippets and secondary citations.
- No quantitative data on long-run maintenance cost of rules-as-code codebases was found.
- I found no published post-mortem of a failed large rules-as-code deployment.

---

## 10. Concrete lessons: what a new IR should borrow from Catala, and what it should avoid

### Takeaway
Borrow Catala's *shape* (two-layer IR with a statute-isomorphic layer and a small default-term core; explicit exception trees; distinct "empty" and "conflict" outcomes; no recursion; paragraph-level source pairing) and its honesty about proof scope. Do not borrow its assumptions that conflicts can be left to runtime, that humans write all code, that values are the only modality, or that one SMT encoding can be trusted without cross-validation.

### Cited Findings
(Each lesson below is an inference; the supporting facts are cited where they first appear and repeated here in brief.)
- Scope language separate from default calculus; definitions reordered by dependency so the source follows the statute. — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- Default term with distinct ∅ and ⊛ outcomes; static exception pre-order from labels; cycles rejected. — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1)
- Algebraic reformulation with a monotone conflict-averse monoid plus one non-monotone `unless`. — [Atkey 2023](https://bentnib.org/posts/2023-01-16-catala.html)
- F* proof: ~3,500 lines, 1 person-month, one pass, one admit, not shipped. — [Catala paper, HTML v1](https://arxiv.org/html/2103.03198v1); [formalization README](https://github.com/CatalaLang/catala/blob/master/doc/formalization/README.md)
- VCs for absence of empty/conflict errors generated from the default-calculus IR; unsound division encoding found in 2026. — [catala verification docs](https://ocaml.org/p/catala/1.1.0/verification.html); [issue #1213](https://github.com/CatalaLang/catala/issues/1213)
- Under-constrained inputs produce legally impossible counterexamples; no loops or recursion makes symbolic exploration tractable; lists and dates are the hard theories. — [CUTECat HTML v2](https://arxiv.org/html/2410.18212v2)
- Date arithmetic needs its own formal semantics and ambiguity analysis. — [arXiv 2403.08935](https://arxiv.org/abs/2403.08935)
- Missing-as-false is a documented pitfall. — [Morris 2022](https://gauntlet173.github.io/post/2022-03-02_openfisca_expert_systems)
- Defeasible deontic logic gives obligations/permissions/prohibitions and a non-material conditional. — [SMU CCLaw: Defeasible Semantics for L4](https://cclaw.smu.edu.sg/projects-papers/defeasible-semantics-l4); [LegalRuleML spec](https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/legalruleml-core-spec-v1.0.html)
- Overlap and missing-rule detection have a clean formal definition on decision tables. — [Calvanese et al. 2018](https://www.inf.unibz.it/~calvanese/papers/calv-etal-IS-2018.pdf)
- SAT-enumerated disagreement cases, verbalized for experts, as a comparison method. — [arXiv 2605.25186](https://arxiv.org/abs/2605.25186)

### Inferences

**Borrow**
1. **Two IR layers.** A source-faithful "scope" layer (unordered, labeled definitions, one per source span, with provenance) and a small core calculus that the proofs and analyses target. Lowering between them is where ordering and exception structure become explicit.
2. **Default terms as the single rule-plus-exception construct**, with three outcomes: value, *empty* (gap), *conflict* (contradiction). These two error classes are exactly the "gap" and "contradiction" the target project wants to report, and Catala shows they can be given precise semantics and VCs.
3. **Explicit, acyclic exception structure declared in the IR**, not inferred. If priority is inferred (lex specialis, later-in-time), record it as a reviewable assumption that produces an explicit edge.
4. **Total, loop-free, recursion-free core.** This is what keeps conflict-freedom, exhaustiveness and equivalence decidable modulo theories and what made CUTECat complete on 19.6k lines.
5. **Algebraic semantics first** (Atkey's `<+>` / `guard` / `unless`), then derive the operational semantics and SMT encoding from it, rather than the reverse.
6. **Paragraph-level literate pairing** as the unit of provenance, review and LLM generation.
7. **A reference interpreter as the semantic anchor**, with every backend and every solver encoding differentially tested against it; the Python rounding bug and the Z3 division bug were both instances of a second semantics drifting.
8. **Dedicated treatment of dates, rounding and money** with their own formal semantics, exact arithmetic by default, and ambiguity flagged rather than silently resolved.
9. **Small verified core, stated scope.** One person-month bought a mechanized proof of the central translation on a core calculus. Say exactly which pass, which features, which admits.

**Avoid / change**
1. **Do not leave conflicts to runtime.** Make conflict-freedom and exhaustiveness per rule a compile-time obligation with three statuses (proved / refuted with counterexample / unknown), and refuse to emit executable code on "refuted" (consistent with a fail-closed policy).
2. **Do not trust one SMT encoding.** Type-directed encoding (integer vs real division is the cautionary case), plus cross-validation of solver models by replaying counterexamples in the reference interpreter before reporting them.
3. **Do not analyse over an unconstrained input space.** Feed ontology and data-model constraints to the solver so reported contradictions are reachable under admissible facts; record which constraints were assumed.
4. **Do not ship an unverified translation next to a verified one without a link.** Either extract the shipped pass from the proof, or validate each compilation (translation validation) against the mechanized semantics. Catala's shipped pass is a hand-written twin of the proved one.
5. **Do not limit the IR to value computation** if the compiler is to be domain-agnostic: add a deontic layer (obligation / permission / prohibition, actor, action) as a typed view over the same default-term core, borrowing vocabulary from LegalRuleML and defeasible deontic logic.
6. **Do not treat "unknown" as false.** Keep unknown/missing input distinct from false and from empty-rule, end to end.
7. **Do not treat LLM compile-rate as correctness.** Use the formal checks (conflict, gap, cross-formalization disagreement with verbalized cases) as the review signal for LLM-produced IR.
8. **Do not overclaim adoption or proof.** The accurate prior-art statement is: Catala is the best-developed design, 1.x since Nov 2025, experimental at DGFiP/CNAF, one pass proved in F* on a core calculus.

### Gaps
- Whether Catala's default calculus can host a deontic layer without losing its decidability and its simple conflict semantics is not addressed by any source found; it is a design question for the project.
- No source evaluates Atkey's algebraic semantics in a proof assistant or relates it formally to the Rocq λδ development.
- No published cost data for translation validation or proof-assistant-first compiler construction in this domain beyond Catala's "1 person-month" figure for a 100-line pass.
