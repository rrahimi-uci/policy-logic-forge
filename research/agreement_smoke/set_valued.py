"""Pilots for the set-valued idea in research-plan.md, on the smoke-test data.

Usage (from the repository root, with z3-solver installed):
    python research/agreement_smoke/set_valued.py

Three tables:
1. How much of the input space the gold readings of each planted ambiguity disagree on.
2. Answering only where all five model outputs agree, against majority vote and a single model.
3. Adding mechanical structural variants to the five outputs before taking the agreed region.

Inputs are sampled: enums and booleans uniformly, numbers from a short list that hits
every threshold in the task. "Share of inputs" always means share of that sample.
"""
import contextlib
import importlib.util
import io
import json
import itertools
import random
from pathlib import Path

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("score", HERE / "score.py")
score = importlib.util.module_from_spec(_spec)
with contextlib.redirect_stdout(io.StringIO()):
    _spec.loader.exec_module(score)

OPS = {"==": lambda a, b: a == b, "!=": lambda a, b: a != b, "<": lambda a, b: a < b,
       "<=": lambda a, b: a <= b, ">": lambda a, b: a > b, ">=": lambda a, b: a >= b}
AMOUNTS = [10, 60, 90, 250, 400, 499, 500, 501, 750, 1000, 1001, 3000, 6000]
DAYS = [5, 29, 30, 31, 45, 60, 61, 90]


def ev(f, x):
    if "and" in f: return all(ev(g, x) for g in f["and"])
    if "or" in f: return any(ev(g, x) for g in f["or"])
    if "not" in f: return not ev(f["not"], x)
    v, op, val = f["cmp"]
    return OPS[op](x[v], val)


def sample(rng, domains=(score.A, score.B)):
    x = {}
    for dom in domains:
        for n, t in dom.items():
            if t == "bool": x[n] = rng.random() < .5
            elif t in ("real", "int"): x[n] = rng.choice(AMOUNTS if n == "amount" else DAYS)
            else: x[n] = rng.choice(t)
    return x


def kind(f): return next(iter(f))


def _local(f):
    """Structural rewrites of the root node: re-bracketing of a mixed and/or,
    and<->or over or under negation, strict<->non-strict bound."""
    k = kind(f); out = []
    if k in ("and", "or"):
        dual = "or" if k == "and" else "and"; ch = f[k]
        for i, c in enumerate(ch):
            if kind(c) != dual: continue
            sib = [s for j, s in enumerate(ch) if j != i]
            for j, o in enumerate(c[dual]):
                rest = [p for q, p in enumerate(c[dual]) if q != j]
                for r in range(1, len(sib) + 1):
                    for S in itertools.combinations(range(len(sib)), r):
                        node = {dual: [{k: [sib[t] for t in S] + [o]}] + rest}
                        outside = [sib[t] for t in range(len(sib)) if t not in S]
                        out.append({k: outside + [node]} if outside else node)
        if all(kind(c) == "not" for c in ch): out.append({dual: ch})
    if k == "not" and kind(f["not"]) in ("and", "or"):
        g = f["not"]; kk = kind(g)
        out.append({"not": {("or" if kk == "and" else "and"): g[kk]}})
    if k == "cmp" and f["cmp"][1] in ("<", "<=", ">", ">="):
        v, op, val = f["cmp"]
        out.append({"cmp": [v, {"<": "<=", "<=": "<", ">": ">=", ">=": ">"}[op], val]})
    return out


def one_step(f):
    """Every formula one structural rewrite away from f."""
    out = list(_local(f)); k = kind(f)
    if k in ("and", "or"):
        for i, c in enumerate(f[k]):
            out += [{k: f[k][:i] + [v] + f[k][i + 1:]} for v in one_step(c)]
    elif k == "not":
        out += [{"not": v} for v in one_step(f["not"])]
    return out


def expand(f, depth):
    seen = {json.dumps(f, sort_keys=True): f}; frontier = [f]
    for _ in range(depth):
        nxt = []
        for g in frontier:
            for v in one_step(g):
                s = json.dumps(v, sort_keys=True)
                if s not in seen: seen[s] = v; nxt.append(v)
        frontier = nxt
    return list(seen.values())


def classes(fs):
    """One representative per SMT equivalence class."""
    reps = []
    for f in fs:
        if not any(score.equiv(f, r) for r in reps): reps.append(f)
    return reps


def main():
    rng = random.Random(0)
    xs = [sample(rng) for _ in range(4000)]
    N = len(xs)
    amb = sorted(score.AMBIG)
    unamb = [p for p in sorted(score.GOLD) if p not in score.AMBIG]

    print("1. Share of inputs on which the gold readings of a planted ambiguity disagree")
    tot = 0
    for pid in amb:
        rs = score.GOLD[pid]
        d = sum(len({ev(r, x) for r in rs}) > 1 for x in xs) / N; tot += d
        print(f"   {pid}  readings {len(rs)}  disagree {100 * d:5.1f}%")
    print(f"   mean {100 * tot / len(amb):.1f}%")

    print("\n2. Five model outputs as the set. Error is against each gold reading in turn, averaged.")
    print("   group         answered   answered and wrong   majority wrong   single model wrong")
    for name, pids in (("unambiguous", unamb), ("ambiguous", amb)):
        cov = es = em = e1 = 0
        for pid in pids:
            cands = [score.runs[k][pid] for k in score.RUNS]; gold = score.GOLD[pid]
            for x in xs:
                votes = [ev(f, x) for f in cands]; truths = [ev(g, x) for g in gold]
                if len(set(votes)) == 1:
                    cov += 1; es += sum(votes[0] != t for t in truths) / len(gold)
                em += sum((sum(votes) >= 3) != t for t in truths) / len(gold)
                e1 += sum(v != t for v in votes for t in truths) / (5 * len(gold))
        d = len(pids) * N
        print(f"   {name:12}  {100 * cov / d:6.1f}%   {100 * es / d:8.2f}%           {100 * em / d:6.2f}%          {100 * e1 / d:6.2f}%")

    print("\n3. The same, after adding structural variants of each output (depth = rewrites applied).")
    print("   'avg' averages the error over the gold readings; 'any' counts a case as wrong if the")
    print("   answer differs from at least one gold reading. 'gold' is the set of gold readings itself.")
    print("   set    group         classes   gold readings in set   answered   wrong (avg)   wrong (any)")
    for depth in (0, 1, 2, "gold"):
        for name, pids in (("unambiguous", unamb), ("ambiguous", amb)):
            ncl = cov = tot = dec = wrong = wrong_any = 0
            for pid in pids:
                gold = score.GOLD[pid]
                base = classes([score.runs[k][pid] for k in score.RUNS])
                if depth == "gold": reps = gold
                elif depth == 0: reps = base
                else: reps = classes([v for f in base for v in expand(f, depth)])
                ncl += len(reps); tot += len(gold)
                cov += sum(any(score.equiv(g, r) for r in reps) for g in gold)
                for x in xs:
                    votes = {ev(r, x) for r in reps}
                    if len(votes) == 1:
                        v = votes.pop(); dec += 1
                        miss = sum(ev(g, x) != v for g in gold)
                        wrong += miss / len(gold); wrong_any += miss > 0
            d = len(pids) * N
            print(f"   {str(depth):5}  {name:12}  {ncl / len(pids):6.1f}    {cov:2}/{tot:<2}                  "
                  f"{100 * dec / d:5.1f}%     {100 * wrong / d:5.2f}%        {100 * wrong_any / d:5.2f}%")

if __name__ == "__main__":
    main()
