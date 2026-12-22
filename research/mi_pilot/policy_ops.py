"""Difference, intersection, union and contradiction of policy models, on the pilot.

Each model is a small set of records with stable IDs. The operations are run
twice: on the records (structural) and on what the records compute (semantic,
with Z3). A three-way merge at the end shows the two can disagree.

    python research/mi_pilot/policy_ops.py

Policy C and branch Y are invented for this test. Neither comes from the
Selling Guide or from any law. Needs z3-solver.
"""
import hashlib
import json
from pathlib import Path

from mi_pilot import encoding

HERE = Path(__file__).parent
DECISION = "rule:pmi_rule"


# ------------------------------------------------------------------ records
def model(threshold):
    """The pilot as records. Revision A is model(80), revision B is model(78)."""
    return {
        "fact:mi_value": {"kind": "definition", "base": "standard_value",
                          "exceptions": [{"when": ["in_new_york"], "then": "appraised_value"}]},
        "fact:mi_ltv_percent": {"kind": "definition", "expr": "ltv_whole_percent(upb, mi_value)"},
        "rule:pmi_rule": {"kind": "decision_rule", "writes": "pmi_required",
                          "when": ["conventional_first", ["mi_ltv_percent", ">", threshold]]},
        "rule:pmi_enhancement": {"kind": "exception", "of": "rule:pmi_rule", "priority": 1,
                                 "when": ["other_credit_enhancement"], "then": False},
        "rule:standard_rule": {"kind": "decision_rule", "writes": "standard_pmi_required",
                               "when": ["conventional_first", ["standard_ltv_percent", ">", threshold]]},
        "rule:standard_enhancement": {"kind": "exception", "of": "rule:standard_rule", "priority": 1,
                                      "when": ["other_credit_enhancement"], "then": False},
        "rule:absence_429": {"kind": "definition", "writes": "mi_absence_reason_429",
                             "expr": "in_new_york and not pmi_required and standard_pmi_required"},
    }


def digest(record):
    text = json.dumps(record, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def structural(left, right):
    """Compare two models by record ID and content digest."""
    shared = set(left) & set(right)
    same = sorted(k for k in shared if digest(left[k]) == digest(right[k]))
    changed = sorted(shared - set(same))
    return {
        "difference": {"only_left": sorted(set(left) - set(right)), "only_right": sorted(set(right) - set(left)),
                       "changed": changed},
        "intersection": same,
        "union": {"records": len(set(left) | set(right)), "needing_a_choice": changed},
    }


def merge3(base, ours, theirs):
    """Three-way merge by record ID. A record changed on both sides in different ways is a conflict."""
    merged, conflicts = {}, []
    for key in sorted(set(base) | set(ours) | set(theirs)):
        b, o, t = (m.get(key) for m in (base, ours, theirs))
        if o == t or t == b:
            pick = o
        elif o == b:
            pick = t
        else:
            conflicts.append(key)
            continue
        if pick is not None:
            merged[key] = pick
    return merged, conflicts


# ----------------------------------------------------------------- semantic
def compile_pmi(records, e):
    """The insurance decision of a model as a formula: base rule, then exceptions by priority."""
    z = e.z

    def atom(a):
        if a == "conventional_first":
            return e.conv
        if a == "other_credit_enhancement":
            return e.enh
        fact, op, t = a
        assert fact == "mi_ltv_percent" and op in (">", "<="), a
        return e.over(e.mi_value, t) if op == ">" else z.Not(e.over(e.mi_value, t))

    value = z.And(*[atom(a) for a in records[DECISION]["when"]])
    exceptions = [r for r in records.values() if r.get("of") == DECISION]
    for r in sorted(exceptions, key=lambda r: -r["priority"]):  # priority 1 is applied last, so it wins
        value = z.If(z.And(*[atom(a) for a in r["when"]]), z.BoolVal(r["then"]), value)
    return value


def run():
    e = encoding()
    z = e.z
    a, b = model(80), model(78)

    # Branch X is revision B. Branch Y adds a restatement that changes nothing on its own.
    y = dict(a)
    y["rule:pmi_at_or_below_80"] = {"kind": "exception", "of": DECISION, "priority": 2,
                                    "when": [["mi_ltv_percent", "<=", 80]], "then": False}
    merged, conflicts = merge3(a, b, y)

    p_a, p_b, p_y, p_m = (compile_pmi(m, e) for m in (a, b, y, merged))
    over78, over80 = e.over(e.mi_value, 78), e.over(e.mi_value, 80)
    region = z.And(e.conv, z.Not(e.enh), over78, z.Not(over80))

    # Definition reading: each model says what pmi_required IS.
    required = z.Bool("pmi_required")
    # Obligation reading: each model says when a loan MUST carry insurance. has_mi is a fact about the loan.
    has_mi = z.Bool("has_mi")
    must_a, must_b = z.Implies(p_a, has_mi), z.Implies(p_b, has_mi)
    c_applies = z.And(e.conv, z.Not(over80))          # hypothetical policy C: no insurance at or below 80
    must_not_c = z.Implies(c_applies, z.Not(has_mi))
    must_b_under_c = z.Implies(z.And(p_b, z.Not(c_applies)), has_mi)

    def no_way_to_comply(*policies):
        both = z.And(*policies)
        return [z.Not(z.substitute(both, (has_mi, z.BoolVal(v)))) for v in (True, False)]

    groups = [
        ("compiled records against the pilot's own encoding", [
            ("a case where records A and the pilot encoding at 80 disagree", [p_a != e.pmi(80)], "unsat"),
            ("a case where records B and the pilot encoding at 78 disagree", [p_b != e.pmi(78)], "unsat"),
        ]),
        ("definition reading: A and B each define pmi_required", [
            ("difference: a case the two decide differently", [p_a != p_b], "sat"),
            ("difference: such a case outside 78 < LTV <= 80 with the other guards true, or none inside it",
             [z.Xor(p_a != p_b, region)], "unsat"),
            ("intersection: a case the two decide the same way", [p_a == p_b], "sat"),
            ("union: a case in that region where one answer satisfies both definitions",
             [region, required == p_a, required == p_b], "unsat"),
        ]),
        ("obligation reading: A and B each say when insurance must be in place", [
            ("union of A and B: a loan that cannot comply with both", no_way_to_comply(must_a, must_b), "unsat"),
            ("a loan that complies with B and breaks A", [must_b, z.Not(must_a)], "unsat"),
            ("difference B minus A: a loan that complies with A and breaks B", [must_a, z.Not(must_b)], "sat"),
            ("that difference being anything other than an uninsured loan in the region",
             [z.Xor(z.And(must_a, z.Not(must_b)), z.And(region, z.Not(has_mi)))], "unsat"),
            ("intersection: a loan on which 'complies with A or with B' and 'complies with A' differ",
             [z.Xor(z.Or(must_a, must_b), must_a)], "unsat"),
        ]),
        ("contradiction with hypothetical policy C: no insurance at or below 80", [
            ("union of A and C: a loan that cannot comply with both", no_way_to_comply(must_a, must_not_c), "unsat"),
            ("union of B and C: a loan that cannot comply with both", no_way_to_comply(must_b, must_not_c), "sat"),
            ("that contradiction outside the B-minus-A region, or a region loan without it",
             [z.Xor(z.And(*no_way_to_comply(must_b, must_not_c)), region)], "unsat"),
            ("B with C given priority: a loan that cannot comply",
             no_way_to_comply(must_b_under_c, must_not_c), "unsat"),
            ("B with C given priority, against A with C: a loan they treat differently",
             [z.Xor(z.And(must_b_under_c, must_not_c), z.And(must_a, must_not_c))], "unsat"),
        ]),
        ("alignment: two models that both say LTV, on different value bases", [
            ("a loan they decide differently", [e.pmi(80) != e.pmi(80, value=e.standard_value)], "sat"),
            ("such a loan outside New York", [z.Not(e.ny), e.pmi(80) != e.pmi(80, value=e.standard_value)], "unsat"),
        ]),
        ("three-way merge of base A, branch X (80 to 78) and branch Y (adds a restatement)", [
            ("branch Y alone: a case it decides differently from the base", [p_y != p_a], "unsat"),
            ("merged model: a case it decides differently from the base", [p_m != p_a], "unsat"),
            ("merged model: a case it decides differently from branch X", [p_m != p_b], "sat"),
            ("a case changed by X or Y and not by the merge, or the reverse",
             [z.Xor(p_m != p_a, z.Or(p_b != p_a, p_y != p_a))], "sat"),
        ]),
    ]

    report = {"z3": z.get_version_string(), "groups": []}
    for title, queries in groups:
        rows = []
        for name, claims, expected in queries:
            s = z.Solver()
            s.add(e.domain, e.defined, *claims)
            verdict = str(s.check())
            row = {"search_for": name, "result": verdict, "expected": expected}
            if verdict == "sat":
                found = s.model()
                row["witness"] = {str(d): str(found[d]) for d in sorted(found.decls(), key=str)}
            assert verdict == expected, row
            rows.append(row)
        report["groups"].append({"group": title, "queries": rows})

    report["structural"] = {
        "a_against_b": structural(a, b),
        "merge": {"conflicts": conflicts, "records": len(merged),
                  "changed_from_base": structural(a, merged)["difference"]},
    }
    assert conflicts == [] and len(merged) == 8
    return report


if __name__ == "__main__":
    result = run()
    for group in result["groups"]:
        print(group["group"])
        for row in group["queries"]:
            print("  " + {"sat": "found ", "unsat": "none  "}[row["result"]] + row["search_for"])
    s = result["structural"]
    print("structural A against B:", len(s["a_against_b"]["intersection"]), "records identical,",
          len(s["a_against_b"]["difference"]["changed"]), "changed")
    print("three-way merge:", len(s["merge"]["conflicts"]), "conflicts,", s["merge"]["records"], "records")
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "policy_ops.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
