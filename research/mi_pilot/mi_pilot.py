"""Mortgage-insurance pilot for the policy workbench report.

A hand-written model of when primary mortgage insurance is required, read
from Selling Guide topics B7-1-01 and B2-1.2-01. It holds three things kept
deliberately separate: a Python reference, a Z3 encoding, and a case
generator used to compare the reference with a Catala program.

    python research/mi_pilot/mi_pilot.py checks
    python research/mi_pilot/mi_pilot.py emit OUT_DIR
    research/mi_pilot/run_catala.sh OUT_DIR
    python research/mi_pilot/mi_pilot.py compare OUT_DIR

Money is whole cents. Needs z3-solver, which is not a repository dependency.
"""
import json
import random
import sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).parent
PROGRAM = HERE / "mortgage_insurance.catala_en"
OUTPUTS = ("mi_ltv_percent", "standard_ltv_percent", "pmi_required", "mi_absence_reason_429")
CONTRACT_INPUTS = {
    "conventional_first": "boolean", "transaction": "Transaction", "in_new_york": "boolean",
    "other_credit_enhancement": "boolean", "upb": "money", "sales_price": "money",
    "appraised_value": "money", "origination_value": "money",
}


# ---------------------------------------------------------------- reference
def ltv_whole(upb, value):
    """Truncate the percentage to two decimals, then round up to a whole percent."""
    hundredths = (10000 * upb) // value
    return (hundredths + 99) // 100


def reference(c, threshold=80, rounded=True):
    if c["coop"]:
        return {"status": "unsupported"}
    standard_value = min(c["sales"], c["appraised"]) if c["purchase"] else c["orig_value"]
    if c["ny"] and not c["has_appraisal"]:
        return {"status": "unknown", "missing": ["property.appraised_value"]}
    mi_value = c["appraised"] if c["ny"] else standard_value

    def required(value):
        if rounded:
            over = ltv_whole(c["upb"], value) > threshold
        else:
            over = 100 * c["upb"] > threshold * value
        return c["conv"] and over and not c["enh"]

    pmi, standard = required(mi_value), required(standard_value)
    return {
        "status": "decided",
        "mi_ltv_percent": ltv_whole(c["upb"], mi_value),
        "standard_ltv_percent": ltv_whole(c["upb"], standard_value),
        "pmi_required": pmi,
        "mi_absence_reason_429": c["ny"] and not pmi and standard,
    }


# ------------------------------------------------------------------- solver
def encoding():
    """Variables, the admitted domain and the insurance test. Shared with policy_ops.py."""
    import z3 as z

    conv, purchase, ny, coop, enh, has_appr = z.Bools("conv purchase ny coop enh has_appraisal")
    upb, sales, appraised, orig_value = z.Ints("upb sales appraised orig_value")
    domain = z.And(
        z.Not(coop), upb > 0,
        z.Implies(purchase, z.And(sales > 0, has_appr)),
        z.Implies(has_appr, appraised > 0),
        z.Implies(z.Not(purchase), orig_value > 0),
    )
    defined = z.Or(z.Not(ny), has_appr)
    standard_value = z.If(purchase, z.If(sales <= appraised, sales, appraised), orig_value)
    mi_value = z.If(ny, appraised, standard_value)

    def over(value, t, rounded=True):
        # ltv_whole > t  <=>  10000 * upb >= (100 t + 1) * value, which keeps the query linear
        return 10000 * upb >= (100 * t + 1) * value if rounded else 100 * upb > t * value

    def pmi(t, rounded=True, value=None):
        return z.And(conv, over(mi_value if value is None else value, t, rounded), z.Not(enh))

    return SimpleNamespace(z=z, conv=conv, purchase=purchase, ny=ny, enh=enh, upb=upb, orig_value=orig_value,
                           domain=domain, defined=defined, standard_value=standard_value, mi_value=mi_value,
                           over=over, pmi=pmi)


def solver_checks():
    e = encoding()
    z, conv, purchase, ny, enh, upb, orig_value = e.z, e.conv, e.purchase, e.ny, e.enh, e.upb, e.orig_value
    domain, defined, standard_value, mi_value, pmi = e.domain, e.defined, e.standard_value, e.mi_value, e.pmi
    upb2 = z.Int("upb2")

    def absence(t):
        return z.And(ny, z.Not(pmi(t)), pmi(t, value=standard_value))

    changed = z.Xor(pmi(80), pmi(78))
    region = z.And(conv, z.Not(enh), 10000 * upb >= 7801 * mi_value, z.Not(10000 * upb >= 8001 * mi_value))
    queries = [
        ("an admitted input", [], "sat"),
        ("a case that requires insurance", [defined, pmi(80)], "sat"),
        ("a case where the rounded and unrounded LTV readings disagree", [defined, z.Xor(pmi(80, True), pmi(80, False))], "sat"),
        ("that disagreement at a $160,002.00 balance on a $200,000.00 value",
         [defined, conv, z.Not(enh), z.Not(ny), z.Not(purchase), upb == 16000200, orig_value == 20000000,
          z.Not(pmi(80, True)), pmi(80, False)], "sat"),
        ("a New York loan with no appraisal, which has no value basis", [z.Not(defined)], "sat"),
        ("a case with another credit enhancement and required insurance", [defined, enh, pmi(80)], "unsat"),
        ("a case with the absence reason", [defined, absence(80)], "sat"),
        ("an absence reason outside New York", [defined, z.Not(ny), absence(80)], "unsat"),
        ("fixture R-120-004 exception ex1 firing while its own condition holds",
         [conv, 100 * upb > 80 * orig_value, z.Not(enh), enh], "unsat"),
        ("a case changed by moving 80 to 78", [defined, changed], "sat"),
        ("a change outside 78 < LTV <= 80 with the other guards true, or no change inside it",
         [defined, z.Xor(changed, region)], "unsat"),
        ("a case where 80 to 78 removes insurance", [defined, pmi(80), z.Not(pmi(78))], "unsat"),
        ("a case where 80 to 78 changes the absence reason but not insurance",
         [defined, pmi(80) == pmi(78), z.Xor(absence(80), absence(78))], "sat"),
        ("a larger balance that removes insurance",
         [defined, upb2 >= upb, pmi(80), z.Not(z.substitute(pmi(80), (upb, upb2)))], "unsat"),
    ]
    # Each query names what the solver searches for: sat means found, unsat means none exists.
    results = []
    for name, claims, expected in queries:
        s = z.Solver()
        s.add(domain, *claims)
        verdict = str(s.check())
        row = {"search_for": name, "result": verdict, "expected": expected}
        if verdict == "sat":
            model = s.model()
            row["witness"] = {str(d): str(model[d]) for d in sorted(model.decls(), key=str)}
        assert verdict == expected, row
        results.append(row)

    # the linear form used above against the integer-division form used by the reference
    rng = random.Random(20261222)
    tried = 0
    for _ in range(200000):
        t = rng.choice([75, 78, 80, 95, 97])
        value = rng.randint(10**5, 10**8)
        balance = max(1, (t * value) // 100 + rng.randint(-3, 3)) if rng.random() < 0.5 else rng.randint(1, 10**8)
        assert (ltv_whole(balance, value) > t) == (10000 * balance >= (100 * t + 1) * value)
        tried += 1
    assert ltv_whole(9401, 10000) == 95 and ltv_whole(80001, 100000) == 80  # the guide's two examples
    return {"z3": z.get_version_string(), "queries": results, "linear_form_agreement": tried}


# -------------------------------------------------------------------- cases
BASE = dict(conv=True, purchase=True, ny=False, coop=False, enh=False, has_appraisal=True,
            upb=0, sales=20000000, appraised=20000000, orig_value=0)
NAMED = {
    "MI-01": ("LTV 78.00%", dict(BASE, upb=15600000)),
    "MI-02": ("LTV 78.01%, rounds up to 79", dict(BASE, upb=15602000)),
    "MI-03": ("LTV 80.00%", dict(BASE, upb=16000000)),
    "MI-04": ("LTV 80.001%, truncates to 80", dict(BASE, upb=16000200)),
    "MI-05": ("LTV 80.01%, rounds up to 81", dict(BASE, upb=16002000)),
    "MI-06": ("LTV 81 with another credit enhancement", dict(BASE, upb=16002000, enh=True)),
    "MI-07": ("LTV 81, not a conventional first mortgage", dict(BASE, upb=16002000, conv=False)),
    "MI-08": ("Appraisal above price, standard basis", dict(BASE, upb=16200000, appraised=21000000)),
    "MI-09": ("Same loan in New York", dict(BASE, upb=16200000, appraised=21000000, ny=True)),
    "MI-10": ("New York, balance $158,000", dict(BASE, upb=15800000, appraised=21000000, ny=True)),
    "MI-11": ("New York refinance with no appraisal",
              dict(BASE, purchase=False, ny=True, has_appraisal=False, upb=16200000, sales=0, appraised=0,
                   orig_value=20000000)),
    "MI-12": ("Co-op share loan", dict(BASE, coop=True, upb=16200000)),
}


def generated(count=3000, seed=7):
    rng = random.Random(seed)
    for i in range(count):
        purchase = rng.random() < 0.6
        v1 = rng.randint(50_000_00, 900_000_00)
        v2 = max(1, v1 + rng.randint(-40_000_00, 40_000_00))
        basis = rng.choice([v1, v2, min(v1, v2)])
        near = rng.random() < 0.7
        upb = (rng.choice([78, 80]) * basis) // 100 + rng.randint(-400, 400) if near else rng.randint(1_000_00, 1_000_000_00)
        yield "G-%04d" % i, dict(
            conv=rng.random() < 0.85, purchase=purchase, ny=rng.random() < 0.4, coop=False,
            enh=rng.random() < 0.15, has_appraisal=True, upb=max(1, upb), sales=v1 if purchase else 0,
            appraised=v2, orig_value=0 if purchase else v1)


def all_cases():
    return [(k, c) for k, (_, c) in NAMED.items()] + list(generated())


def to_catala_input(c):
    def money(cents):
        return "%d.%02d" % divmod(cents, 100)
    return {
        "conventional_first": c["conv"], "transaction": "Purchase" if c["purchase"] else "Refinance",
        "in_new_york": c["ny"], "other_credit_enhancement": c["enh"], "upb": money(c["upb"]),
        "sales_price": money(c["sales"]), "appraised_value": money(c["appraised"]),
        "origination_value": money(c["orig_value"]),
    }


def replace_once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def emit(out):
    """Write the admitted cases plus versions A and B, four seeded defects, a gap and a conflict."""
    out.mkdir(parents=True, exist_ok=True)
    a = PROGRAM.read_text(encoding="utf-8")
    enhancement = ("  exception pmi_rule\n  definition pmi_required under condition other_credit_enhancement\n"
                   "  consequence equals false\n\n")
    new_york = ("  exception standard_basis\n  definition mi_value under condition in_new_york\n"
                "  consequence equals appraised_value\n")
    base = "  label pmi_rule definition pmi_required equals\n    conventional_first and mi_ltv_percent > 80\n"
    programs = {
        "a": a,
        "b": a.replace("_ltv_percent > 80", "_ltv_percent > 78"),
        "mutant_boundary": replace_once(a, "mi_ltv_percent > 80", "mi_ltv_percent >= 80"),
        "mutant_no_new_york": replace_once(a, new_york, ""),
        "mutant_no_enhancement": replace_once(a, enhancement, ""),
        "mutant_rounding": replace_once(a, "integer of ((balance / value) * 10000.0)",
                                        "integer of (round of ((balance / value) * 10000.0))"),
        "gap": replace_once(a, base, "  label pmi_rule definition pmi_required\n    under condition "
                            "conventional_first and mi_ltv_percent > 80\n    consequence equals true\n"),
        "conflict": replace_once(a, "  exception pmi_rule\n", ""),
    }
    assert programs["b"].count("> 78") == 2
    for name, text in programs.items():
        (out / (name + ".catala_en")).write_text(text, encoding="utf-8")
    admitted = [(k, c) for k, c in all_cases() if reference(c)["status"] == "decided"]
    (out / "cases.jsonl").write_text(
        "".join(json.dumps(to_catala_input(c)) + "\n" for _, c in admitted), encoding="utf-8")
    print("wrote", len(admitted), "admitted cases and", len(programs), "programs to", out)


def compare(out):
    admitted = [(k, c) for k, c in all_cases() if reference(c)["status"] == "decided"]

    def observed(name):
        rows = [json.loads(line) for line in (out / ("out_" + name + ".jsonl")).read_text().splitlines()]
        assert len(rows) == len(admitted), (name, len(rows))
        return [None if "error" in r else (int(r[OUTPUTS[0]]), int(r[OUTPUTS[1]]), r[OUTPUTS[2]], r[OUTPUTS[3]])
                for r in rows]

    def expected(threshold):
        return [tuple(reference(c, threshold)[o] for o in OUTPUTS) for _, c in admitted]

    exp_a, exp_b = expected(80), expected(78)
    summary = {"admitted_cases": len(admitted), "parity": {}, "seeded_defects": {}}
    for name, exp in (("a", exp_a), ("b", exp_b)):
        got = observed(name)
        summary["parity"][name] = {"agree": sum(g == e for g, e in zip(got, exp)), "of": len(exp)}
    for name in ("mutant_boundary", "mutant_no_new_york", "mutant_no_enhancement", "mutant_rounding"):
        got = observed(name)
        differing = [k for (k, _), g, e in zip(admitted, got, exp_a) if g != e]
        summary["seeded_defects"][name] = {
            "cases_exposing_it": len(differing),
            "named_cases_exposing_it": [k for k in differing if k.startswith("MI-")],
        }
    pmi_changed = sum(a[2] != b[2] for a, b in zip(exp_a, exp_b))
    downstream_only = sum(a[2] == b[2] and a[3] != b[3] for a, b in zip(exp_a, exp_b))
    summary["version_delta_on_generated_suite"] = {
        "insurance_changed": pmi_changed, "absence_reason_changed_only": downstream_only,
        "any_output_changed": sum(a != b for a, b in zip(exp_a, exp_b)),
        "insurance_required_a": sum(a[2] for a in exp_a), "insurance_required_b": sum(b[2] for b in exp_b),
    }
    for name, needle in (("gap", "no applicable rule"), ("conflict", "conflict between multiple valid consequences")):
        text = " ".join((out / (name + ".txt")).read_text().split())
        summary[name] = {"typechecks": "Typechecking successful" in text, "fails_at_run_time": needle in text}
    schema = json.loads((out / "schema.json").read_text())[0]["definitions"]["MortgageInsurance_in"]
    summary["catala_input_schema_matches_contract"] = set(schema["required"]) == set(CONTRACT_INPUTS)
    tree = json.loads((out / "exceptions_pmi_required.json").read_text())["trees"]
    summary["catala_exception_tree_pmi_required"] = [
        {"base": t["label"], "exceptions": [e["rules"][0].get("condition_text") for e in t["exceptions"]]} for t in tree]
    summary["catala"] = (out / "catala_version.txt").read_text().strip()
    return summary


def print_named():
    for key, (label, c) in NAMED.items():
        a, b, raw = reference(c, 80), reference(c, 78), reference(c, 80, rounded=False)
        def short(o):
            return o["status"] if o["status"] != "decided" else "%s/%s pmi=%s r429=%s" % tuple(o[k] for k in OUTPUTS)
        print(key, label.ljust(44), "A", short(a).ljust(30), "B", short(b).ljust(30), "raw", raw.get("pmi_required"))


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else "checks"
    if command == "checks":
        report = solver_checks()
        for row in report["queries"]:
            print({"sat": "found ", "unsat": "none  "}[row["result"]], row["search_for"])
        print("linear form agrees with the reference on", report["linear_form_agreement"], "random comparisons")
        print_named()
        (HERE / "results").mkdir(exist_ok=True)
        (HERE / "results" / "solver.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    elif command == "emit":
        emit(Path(sys.argv[2]))
    elif command == "compare":
        result = compare(Path(sys.argv[2]))
        print(json.dumps(result, indent=1))
        (HERE / "results").mkdir(exist_ok=True)
        (HERE / "results" / "catala_parity.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    else:
        sys.exit(__doc__)
