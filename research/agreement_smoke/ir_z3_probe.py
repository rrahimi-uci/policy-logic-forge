"""Feasibility probe: can a real SMT solver decide equivalence, overlap and
mutation queries on this repository's committed fixtures?

Usage (from the repository root, with z3-solver installed):
    PYTHONPATH=. python research/agreement_smoke/ir_z3_probe.py

Throwaway translator from lexec-ir/1.0 to Z3 using the Kleene encoding in
docs/ir-semantics-v1.md. It reads the fixtures and writes nothing.
"""
import json, sys, time, itertools, collections, copy
import z3
from utils.lexec_compile import compile_and_prove

def enc_operand(o, env):
    if "symbol" in o:
        v, k = env[o["symbol"]]
        return v, k
    lit, ty = o["literal"], o.get("type")
    if isinstance(lit, bool): return z3.BoolVal(lit), z3.BoolVal(True)
    if isinstance(lit, (int, float)): return z3.RealVal(str(lit)), z3.BoolVal(True)
    return z3.StringVal(str(lit)), z3.BoolVal(True)

CMP = {"eq": lambda a,b: a==b, "ne": lambda a,b: a!=b, "lt": lambda a,b: a<b,
       "le": lambda a,b: a<=b, "gt": lambda a,b: a>b, "ge": lambda a,b: a>=b}
unsupported = collections.Counter()

def enc(f, env):
    """Kleene pair (definitely_true, definitely_false)."""
    op = f["op"]
    if op in ("and", "or"):
        parts = [enc(a, env) for a in f["args"]]
        ts, fs = [p[0] for p in parts], [p[1] for p in parts]
        return (z3.And(ts), z3.Or(fs)) if op == "and" else (z3.Or(ts), z3.And(fs))
    if op == "not":
        t, fl = enc(f["args"][0] if "args" in f else f["arg"], env); return fl, t
    if op == "is_null":
        o = f.get("operand") or f.get("left") or f["args"][0]
        _, k = enc_operand(o, env); return z3.Not(k), k
    if op in CMP:
        (a, ka), (b, kb) = enc_operand(f["left"], env), enc_operand(f["right"], env)
        if a.sort() != b.sort():
            unsupported["sort_mismatch"] += 1; raise NotImplementedError("sort")
        if op in ("lt","le","gt","ge") and not z3.is_arith(a):
            unsupported["order_on_nonnumeric"] += 1; raise NotImplementedError("order")
        known = z3.And(ka, kb); c = CMP[op](a, b)
        return z3.And(known, c), z3.And(known, z3.Not(c))
    if op == "contains":
        (a, ka), (b, kb) = enc_operand(f["left"], env), enc_operand(f["right"], env)
        known = z3.And(ka, kb); c = z3.Contains(a, b)
        return z3.And(known, c), z3.And(known, z3.Not(c))
    unsupported[op] += 1; raise NotImplementedError(op)

def make_env(symbols, tag=""):
    env, legal = {}, []
    for s in symbols:
        sid, th = s["id"], s["theory"]
        v = {"bool": z3.Bool, "real": z3.Real, "int": z3.Int}.get(th, z3.String)(f"v_{sid}")
        k = z3.Bool(f"k_{sid}")
        env[sid] = (v, k)
        dom = s.get("domain") or {}
        vals = dom.get("values") or dom.get("allowed_values")
        if th == "enum" and vals:
            legal.append(z3.Implies(k, z3.Or([v == z3.StringVal(str(x)) for x in vals])))
    return env, legal

def fires(rule, env):
    """definitely-fires and definitely-not-fires for a rule (defeater_or exceptions)."""
    t, f = enc(rule["condition"], env)
    sp = (rule.get("scope") or {}).get("predicate")
    if sp:
        st, sf = enc(sp, env); t, f = z3.And(t, st), z3.Or(f, sf)
    for ex in rule.get("exceptions") or []:
        et, ef = enc(ex["condition"], env); t, f = z3.And(t, ef), z3.Or(f, et)
    return t, f

def check(*cs, timeout_ms=5000):
    s = z3.Solver(); s.set("timeout", timeout_ms); s.add(*cs)
    t0 = time.perf_counter(); r = s.check(); return str(r), (time.perf_counter()-t0)*1000, s

def equivalent(r1, r2, env, legal):
    t1, f1 = fires(r1, env); t2, f2 = fires(r2, env)
    return check(*legal, z3.Or(t1 != t2, f1 != f2))

def run_fixture(name):
    old = compile_and_prove(json.load(open(f"fixtures/regdelta/{name}/old_graph.json")), document_id="old")
    new = compile_and_prove(json.load(open(f"fixtures/regdelta/{name}/new_graph.json")), document_id="new")
    manifest = json.load(open(f"fixtures/regdelta/{name}/edit_manifest.json"))["edits"]
    edited = {e["rule_id"] for e in manifest}
    syms = {s["id"]: s for s in old["symbols"]}; syms.update({s["id"]: s for s in new["symbols"]})
    env, legal = make_env(list(syms.values()))
    o = {r["id"]: r for r in old["rules"]}; n = {r["id"]: r for r in new["rules"]}
    res = collections.Counter(); times = []; diffs = []; skipped = 0
    for rid in sorted(set(o) & set(n)):
        try: r, ms, s = equivalent(o[rid], n[rid], env, legal)
        except NotImplementedError: skipped += 1; continue
        times.append(ms); res[r] += 1
        if r == "sat": diffs.append(rid)
    print(f"\n== {name}: old rules {len(o)}, new rules {len(n)}, aligned {len(set(o)&set(n))}, manifest edits {len(manifest)}")
    print("   condition-equivalence miter:", dict(res), "skipped(unsupported op):", skipped)
    print("   solver says DIFFERENT:", diffs)
    print("   manifest-edited rules that compiled in both:", sorted(edited & set(o) & set(n)))
    print("   manifest-edited rules not compiled (refused):", sorted(edited - (set(o) & set(n))))
    if times: print(f"   time per query ms: median {sorted(times)[len(times)//2]:.2f}, max {max(times):.2f}, total {sum(times):.0f}")
    # pairwise overlap among all compiled rules of the new version
    rules = list(n.values()); ov = collections.Counter(); t0 = time.perf_counter(); q = 0
    enc_ok = []
    for r in rules:
        try: enc_ok.append((r, fires(r, env)[0]))
        except NotImplementedError: pass
    for (a, ta), (b, tb) in itertools.combinations(enc_ok, 2):
        r, ms, _ = check(*legal, ta, tb); ov[r] += 1; q += 1
    print(f"   pairwise joint-satisfiability over {len(enc_ok)} rules: {q} queries, {dict(ov)}, total {(time.perf_counter()-t0)*1000:.0f} ms")
    # dead rules
    dead = [r["id"] for r, t in enc_ok if check(*legal, t)[0] == "unsat"]
    print("   rules that can never fire (unsat):", dead)
    return old, new, env, legal

print("z3", z3.get_version_string())
# 1. the numeric query the bounded enumerator cannot decide
ltv = z3.Real("ltv"); print("ltv>80 and ltv<50 ->", check(ltv > 80, ltv < 50)[0])
old, new, env, legal = run_fixture("mortgage_tier1")
run_fixture("mobile_tier1")

# 2. meaning-preserving rewrites that the structural diff reports as changes
def commute(f):
    f = copy.deepcopy(f)
    if f["op"] in ("and", "or"): f["args"] = [commute(a) for a in reversed(f["args"])]
    return f
NEG = {"gt": "le", "ge": "lt", "lt": "ge", "le": "gt", "eq": "ne", "ne": "eq"}
def demorgan(f):
    f = copy.deepcopy(f)
    if f["op"] in ("and", "or"):
        return {"op": "not", "args": [{"op": "or" if f["op"]=="and" else "and",
                "args": [{"op": "not", "args": [demorgan(a)]} for a in f["args"]]}]}
    if f["op"] in NEG and f["op"] not in ("eq","ne"):
        return {"op": "not", "args": [dict(f, op=NEG[f["op"]])]}
    return f
tot = collections.Counter()
for r in new["rules"]:
    for name, fn in (("commute", commute), ("demorgan+negated-comparison", demorgan)):
        r2 = dict(r, condition=fn(r["condition"]))
        try: res, ms, _ = equivalent(r, r2, env, legal)
        except NotImplementedError: continue
        tot[(name, "equivalent" if res=="unsat" else res, "structurally_changed" if r2["condition"]!=r["condition"] else "structurally_same")] += 1
print("\n== meaning-preserving rewrites on mortgage rules:")
for k, v in sorted(tot.items()): print("  ", k, v)
# 3. meaning-changing mutation: flip first and<->or, expect a witness
mut = collections.Counter(); example = None
for r in new["rules"]:
    c = copy.deepcopy(r["condition"])
    if c["op"] in ("and","or") and len(c["args"])>1:
        c["op"] = "or" if c["op"]=="and" else "and"
        try: res, ms, s = equivalent(r, dict(r, condition=c), env, legal)
        except NotImplementedError: continue
        mut[res] += 1
        if res=="sat" and example is None:
            m = s.model(); example = (r["id"], {str(d): str(m[d]) for d in m.decls()[:6]})
print("\n== and<->or mutation at the root:", dict(mut), "(sat = solver found a distinguishing case)")
print("   example witness:", example)
print("\nunsupported operators encountered:", dict(unsupported))
