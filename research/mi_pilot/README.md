# Mortgage-insurance pilot

A small experiment run on 2026-12-22 for [the policy workbench report](../../pilicy-formal-development-simulation.md). It takes one decision, whether primary mortgage insurance is required, through a hand-written model, solver checks, a Catala program and a comparison of the two. It is evidence for the report and is not part of the product.

The reading comes from two Selling Guide topics, B7-1-01 and B2-1.2-01, in the edition published on 2 September 2026. It was written for this experiment and no mortgage specialist has reviewed it. The 78% threshold in version B is the hypothetical edit already used by [the mortgage fixture](../../fixtures/regdelta/mortgage_tier1/edit_manifest.json), not a real announcement.

## Files

| File | Purpose |
| --- | --- |
| [`mortgage_insurance.catala_en`](mortgage_insurance.catala_en) | Version A as a Catala program, written by hand |
| [`mi_pilot.py`](mi_pilot.py) | Python reference, Z3 queries, case generator and comparison |
| [`run_catala.sh`](run_catala.sh), [`Dockerfile`](Dockerfile) | Run the programs in a container holding Catala 1.3.2 |
| [`results/`](results) | Output of the two commands that write results |

## Run it

The solver step needs `z3-solver`, which is not in this repository's requirements. The Catala step needs Docker. Building the image compiles Catala from source and took about five minutes.

```bash
pip install z3-solver
python research/mi_pilot/mi_pilot.py checks

docker build -t catala-pilot:1.3.2 research/mi_pilot
python research/mi_pilot/mi_pilot.py emit /tmp/mi_pilot
research/mi_pilot/run_catala.sh /tmp/mi_pilot
python research/mi_pilot/mi_pilot.py compare /tmp/mi_pilot
```

## Results on 2026-12-22

Z3 5.5.0, Python 3.14.4, Catala 1.3.2 built on `ocaml/opam:debian-12-ocaml-4.14`.

| Check | Result |
| --- | --- |
| Solver queries | 14 of 14 returned the expected answer ([`results/solver.json`](results/solver.json)) |
| Linear form of the LTV test against the integer-division form | Equal on 200,000 random comparisons |
| Catala against the Python reference, version A | 3,010 of 3,010 cases agree on all four outputs |
| Catala against the Python reference, version B | 3,010 of 3,010 |
| Seeded defect: `>` changed to `>=` | Exposed by 509 cases, including named cases MI-03 and MI-04 |
| Seeded defect: New York exception removed | Exposed by 764 cases, including MI-09 and MI-10 |
| Seeded defect: credit-enhancement exception removed | Exposed by 109 cases, including MI-06 |
| Seeded defect: truncation replaced by rounding to nearest | Exposed by 22 generated cases and by none of the named cases |
| Program with no base definition | Type-checks, then fails at run time with "no applicable rule" |
| Program with two unordered definitions | Type-checks, then fails at run time with a conflict, including where both give the same value |

The 3,010 cases are the ten named cases the model admits and 3,000 generated ones, 70% of them placed within $4 of a 78% or 80% boundary. Counts over this suite describe the test suite. They say nothing about a loan portfolio.

## Limits

- The reference, the solver encoding and the Catala program were all written by one author from one reading. Their agreement shows the three are consistent with each other. It does not show the reading is right.
- No emitter exists. The Catala program was written by hand, so nothing here tests a generator.
- The first run in a clean container failed every case because `catala interpret` needs `clerk start` to set up the standard library. The comparison reported 0 of 3,010 in agreement, which is the behaviour the report asks for when a tool is missing.
