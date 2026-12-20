"""Score the five smoke-test runs against gold with Z3.

Usage (from the repository root, with z3-solver installed):
    python research/agreement_smoke/score.py

Gold formulas live in this file, not in task.md, so that a formalizer given
task.md never sees them.
"""
import json
from pathlib import Path

import z3

D = Path(__file__).parent / "runs"
RUNS = ("small-1", "small-2", "small-3", "mid-1", "large-1")
A = dict(amount="real", category=["travel","meals","lodging","equipment","training"],
         employee_level=["staff","manager","director","executive"], has_receipt="bool",
         is_international="bool", preapproved="bool", days_since_expense="int",
         client_billable="bool", department=["sales","engineering","finance","legal"])
B = dict(requester_role=["employee","contractor","auditor","admin"],
         data_class=["public","internal","confidential","restricted"], completed_training="bool",
         has_nda="bool", manager_approved="bool", purpose=["support","analytics","audit","marketing"],
         subject_is_minor="bool", consent_given="bool", region=["us","eu","other"], account_age_days="int")
VARS, LEGAL, ENUMS = {}, [], {}
for dom in (A, B):
    for n, t in dom.items():
        if t == "bool": VARS[n] = z3.Bool(n)
        elif t == "real": VARS[n] = z3.Real(n); LEGAL.append(VARS[n] >= 0)
        elif t == "int": VARS[n] = z3.Int(n); LEGAL.append(VARS[n] >= 0)
        else:
            VARS[n] = z3.Int(n); ENUMS[n] = t; LEGAL.append(z3.And(VARS[n] >= 0, VARS[n] < len(t)))
OPS = {"==": lambda a,b: a==b, "!=": lambda a,b: a!=b, "<": lambda a,b: a<b, "<=": lambda a,b: a<=b,
       ">": lambda a,b: a>b, ">=": lambda a,b: a>=b}
def enc(f):
    if "and" in f: return z3.And([enc(x) for x in f["and"]])
    if "or" in f: return z3.Or([enc(x) for x in f["or"]])
    if "not" in f: return z3.Not(enc(f["not"]))
    v, op, val = f["cmp"]; x = VARS[v]
    if v in ENUMS: val = ENUMS[v].index(val)
    elif isinstance(val, bool): val = z3.BoolVal(val)
    return OPS[op](x, val)
def c(v, op, val): return {"cmp": [v, op, val]}
def AND(*a): return {"and": list(a)}
def OR(*a): return {"or": list(a)}
def NOT(a): return {"not": a}
T = lambda v: c(v, "==", True)
cat = lambda x: c("category","==",x); lvl = lambda x: c("employee_level","==",x)
role = lambda x: c("requester_role","==",x); cls = lambda x: c("data_class","==",x); pur = lambda x: c("purpose","==",x)
eu = c("region","==","eu")
GOLD = {  # unambiguous: one reading
 "P01": [AND(c("amount",">",500), NOT(T("preapproved")))],
 "P03": [OR(cat("lodging"), AND(c("amount",">=",75), NOT(AND(cat("meals"), c("amount","<",100)))))],
 "P04": [AND(cat("travel"), OR(T("is_international"), c("amount",">",2000)))],
 "P06": [AND(NOT(lvl("executive")), OR(AND(T("client_billable"), c("days_since_expense",">",30)), AND(NOT(T("client_billable")), c("days_since_expense",">",60))))],
 "P07": [AND(cat("equipment"), OR(AND(c("department","==","engineering"), NOT(T("client_billable")), c("amount",">",5000)),
                                   AND(NOT(AND(c("department","==","engineering"), NOT(T("client_billable")))), c("amount",">",1000))))],
 "P09": [AND(cat("training"), OR(lvl("staff"), lvl("manager")), T("preapproved"))],
 "P10": [AND(cat("meals"), NOT(AND(c("amount","<=",50), T("has_receipt"))))],
 "P11": [AND(cat("lodging"), NOT(lvl("executive")), OR(AND(NOT(T("is_international")), c("amount",">",300)), AND(T("is_international"), c("amount",">",600))))],
 "P13": [AND(cls("restricted"), OR(role("admin"), AND(role("auditor"), pur("audit"))))],
 "P15": [AND(cls("confidential"), OR(AND(role("contractor"), T("has_nda"), T("manager_approved")), AND(role("employee"), T("completed_training"))))],
 "P16": [AND(T("subject_is_minor"), OR(pur("marketing"), NOT(T("consent_given"))))],
 "P18": [AND(pur("analytics"), OR(AND(eu, NOT(cls("public"))), AND(NOT(eu), OR(cls("confidential"), cls("restricted")))))],
 "P19": [AND(c("account_age_days","<",30), cls("internal"), NOT(OR(role("admin"), AND(role("employee"), T("manager_approved")))))],
 "P21": [AND(pur("support"), OR(cls("public"), cls("internal"), AND(cls("confidential"), T("completed_training"))))],
 "P22": [AND(NOT(role("auditor")), OR(cls("restricted"), AND(cls("confidential"), role("contractor"))))],
 "P24": [AND(pur("marketing"), T("consent_given"), NOT(T("subject_is_minor")), OR(NOT(eu), cls("public"), cls("internal")))],
 # ambiguous by construction: reading sets
 "P02": [OR(AND(T("has_receipt"), c("amount","<",100)), T("preapproved")), AND(T("has_receipt"), OR(c("amount","<",100), T("preapproved")))],
 "P05": [AND(OR(lvl("manager"), lvl("director")), c("department","==","finance")), OR(lvl("manager"), AND(lvl("director"), c("department","==","finance")))],
 "P08": [AND(OR(AND(cat("lodging"), c("amount",">",300)), cat("travel")), NOT(T("client_billable"))), OR(AND(cat("lodging"), c("amount",">",300)), AND(cat("travel"), NOT(T("client_billable"))))],
 "P12": [AND(c("amount",">=",500), c("amount","<=",1000)), AND(c("amount",">",500), c("amount","<",1000)), AND(c("amount",">=",500), c("amount","<",1000)), AND(c("amount",">",500), c("amount","<=",1000))],
 "P14": [AND(NOT(T("completed_training")), NOT(T("has_nda"))), OR(NOT(T("completed_training")), NOT(T("has_nda")))],
 "P17": [AND(OR(role("contractor"), role("employee")), T("completed_training")), OR(role("contractor"), AND(role("employee"), T("completed_training")))],
 "P20": [OR(AND(T("consent_given"), pur("support")), role("auditor")), AND(T("consent_given"), OR(pur("support"), role("auditor")))],
 "P23": [AND(pur("analytics"), cls("confidential"), OR(eu, role("contractor"))), AND(pur("analytics"), OR(AND(cls("confidential"), eu), role("contractor")))],
}
AMBIG = {"P02","P05","P08","P12","P14","P17","P20","P23"}
def equiv(f, g):
    s = z3.Solver(); s.add(*LEGAL); s.add(enc(f) != enc(g)); r = s.check()
    assert r != z3.unknown; return r == z3.unsat
runs = {k: json.loads((D / f"{k}.json").read_text()) for k in RUNS}
def reading(pid, f):
    try:
        for i, g in enumerate(GOLD[pid]):
            if equiv(f, g): return f"R{i+1}"
    except Exception as e: return f"ERR:{type(e).__name__}"
    return "none"
tab = {pid: {k: reading(pid, runs[k].get(pid)) for k in runs} for pid in sorted(GOLD)}
print("item  amb  " + "  ".join(f"{k:>7}" for k in runs))
for pid, row in tab.items(): print(f"{pid}   {'A' if pid in AMBIG else 'U'}   " + "  ".join(f"{row[k]:>7}" for k in runs))
U = [p for p in tab if p not in AMBIG]; Aitems = sorted(AMBIG)
print("\nper-run accuracy on 16 unambiguous items:", {k: sum(tab[p][k]=="R1" for p in U) for k in runs})
def agree(pid, ks):
    fs = [runs[k][pid] for k in ks]
    try: return all(equiv(fs[0], f) for f in fs[1:])
    except Exception: return False
for name, ks in (("same-model (small-1,2,3)", RUNS[:3]), ("cross-tier (small-1, mid-1, large-1)", ("small-1", "mid-1", "large-1")), ("all five", RUNS)):
    au = [p for p in U if agree(p, ks)]; wrong = [p for p in au if tab[p][ks[0]] != "R1"]
    aa = [p for p in Aitems if agree(p, ks)]
    print(f"{name}: unambiguous items with solver-certified agreement {len(au)}/16, of which wrong vs gold {len(wrong)} {wrong}; "
          f"disagreeing unambiguous items {sorted(set(U)-set(au))}")
    print(f"    ambiguous items: unanimous on one reading (ambiguity NOT flagged by disagreement) {len(aa)}/8 {aa}; disagreement on {sorted(set(Aitems)-set(aa))}")
