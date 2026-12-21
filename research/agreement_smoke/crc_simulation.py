"""Simulation: does conformal risk control hold for the 'answered and wrong' loss,
and how does answering per case compare with accepting or refusing a whole provision?

Usage (from the repository root; needs no solver):
    python research/agreement_smoke/crc_simulation.py [seed]

Nothing here involves a language model. Gold formulas are drawn at random from the
smoke-test grammar and the "formalizer" is a noise model:
  - with probability SHARED the five samples share a wrong preferred reading,
    otherwise the preferred reading is the gold;
  - each sample returns the preferred reading with probability 1 - NOISE and a wrong
    neighbour of it otherwise;
  - a wrong reading is a structural rewrite (the kind the expander can undo) with
    probability 1 - OUTSIDE, and an added, dropped or changed test (which the expander
    cannot undo) with probability OUTSIDE.
The rates are chosen by hand. The numbers say whether the calibration is valid and how
the policies compare under this noise model. They say nothing about real model output.

Cases are a fixed sample Z; "share of cases" is the share of Z, and two formulas are
treated as the same reading when they agree on all of Z.
"""
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from set_valued import ev, kind, one_step, sample, score  # noqa: E402

SHARED, NOISE, OUTSIDE, K = 0.15, 0.15, 0.4, 5
POOL, N_CAL, N_TEST, TRIALS = 1500, 200, 500, 200
ALPHAS = (0.005, 0.01, 0.02, 0.05)
SHARES = (1.0, 0.5, 0.3, 0.2, 0.15, 0.1, 0.07, 0.05, 0.03, 0.02, 0.01, 0.0)
rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 7)
Z = [sample(rng, (score.A,)) for _ in range(200)]


def c(v, op, val): return {"cmp": [v, op, val]}


def atoms():
    pool = [c("amount", rng.choice([">", ">=", "<", "<="]), rng.choice([100, 500, 1000])),
            c("category", "==", rng.choice(score.A["category"])),
            c("employee_level", "==", rng.choice(score.A["employee_level"])),
            c("has_receipt", "==", True), c("is_international", "==", True),
            c("preapproved", "==", True), c("client_billable", "==", True),
            c("days_since_expense", rng.choice([">", ">="]), rng.choice([30, 60])),
            c("department", "==", rng.choice(score.A["department"]))]
    rng.shuffle(pool)
    return [a if rng.random() > .2 else {"not": a} for a in pool]


def gold():
    a, b, d, e = atoms()[:4]
    return rng.choice([
        lambda: {"and": [a, {"or": [b, d]}]}, lambda: {"or": [{"and": [a, b]}, d]},
        lambda: {"and": [a, b, {"or": [d, e]}]}, lambda: {"or": [a, {"and": [b, d]}, e]},
        lambda: {"and": [{"or": [a, b]}, {"or": [d, e]}]}, lambda: {"and": [a, {"not": {"or": [b, d]}}]},
    ])()


def test_errors(f):
    """Formulas that differ from f by one added, dropped or changed test."""
    k = kind(f); out = []
    if k in ("and", "or"):
        ch = f[k]
        out += [({k: ch[:i] + ch[i + 1:]} if len(ch) > 2 else ch[1 - i]) for i in range(len(ch))]
        out += [{k: ch + [a]} for a in atoms()[:2]]
        for i, x in enumerate(ch):
            out += [{k: ch[:i] + [v] + ch[i + 1:]} for v in test_errors(x)]
    elif k == "not":
        out += [{"not": v} for v in test_errors(f["not"])]
    else:
        out.append(atoms()[0])
    return out


def wrong(f):
    """A wrong neighbour of f. A bare test has no structural rewrite, so it gets a test error."""
    structural = one_step(f)
    return rng.choice(structural if structural and rng.random() >= OUTSIDE else test_errors(f))


def sig(f): return tuple(ev(f, z) for z in Z)


def region(S, gs):
    """(share of cases answered and wrong, share answered) when answering where all of S agree."""
    S = list(S); ans = bad = 0
    for i in range(len(Z)):
        v = S[0][i]
        if all(s[i] == v for s in S): ans += 1; bad += v != gs[i]
    return bad / len(Z), ans / len(Z)


def item():
    """Loss and share answered for one provision, under each policy at each of its levels."""
    g = gold(); gs = sig(g)
    pref = wrong(g) if rng.random() < SHARED else g
    outs = [pref if rng.random() > NOISE else wrong(pref) for _ in range(K)]
    freq = {}
    for f in outs: freq.setdefault(sig(f), [0, f])[0] += 1
    ranked = sorted(freq.values(), key=lambda t: -t[0])
    top = sig(ranked[0][1])
    sampled = {sig(f) for _, f in ranked}
    near_top = {sig(v) for v in one_step(ranked[0][1])}
    near_all = {sig(v) for _, f in ranked for v in one_step(f)}
    # nested sets of readings, smallest first
    nested = [{top}, {sig(f) for n, f in ranked if n >= 2} | {top}, sampled,
              sampled | near_top, sampled | near_all]
    stop = [(0.0, 0.0)]  # the last level of every policy refuses every case
    wrong_top = sum(a != b for a, b in zip(top, gs)) / len(Z)
    split = 1 - region(sampled | near_top, gs)[1]  # share of cases the wider set disagrees on
    return {
        "top": wrong_top,
        "per case, sampled readings": [region(S, gs) for S in nested[:3]] + stop,
        "per case, with variants": [region(S, gs) for S in nested] + stop,
        "whole provision, vote share": [((wrong_top, 1.0) if ranked[0][0] >= need else (0.0, 0.0))
                                        for need in range(1, K + 1)] + stop,
        "whole provision, same readings": [((wrong_top, 1.0) if split <= s else (0.0, 0.0))
                                           for s in SHARES] + stop,
    }


POLICIES = ("per case, sampled readings", "per case, with variants",
            "whole provision, vote share", "whole provision, same readings")


def calibrate(cal, alpha, name):
    """Smallest level whose inflated calibration risk is at most alpha (conformal risk control)."""
    n = len(cal); last = len(cal[0][name]) - 1
    for lv in range(last):
        if (sum(it[name][lv][0] for it in cal) + 1) / (n + 1) <= alpha: return lv
    return last


def main():
    pool = [item() for _ in range(POOL)]
    for name in POLICIES:  # the loss must not increase with the level, for every provision
        assert all(a[0] >= b[0] - 1e-12 for it in pool for a, b in zip(it[name], it[name][1:])), name
    print(f"noise model: shared wrong reading {SHARED}, per-sample noise {NOISE}, "
          f"errors the expander cannot undo {OUTSIDE}; {K} samples")
    print(f"{N_CAL} calibration and {N_TEST} test provisions, {TRIALS} random splits of {POOL}")
    print(f"share of cases the top reading alone gets wrong: {statistics.mean(it['top'] for it in pool):.4f}\n")
    print("alpha    policy                           mean test risk   answered   splits refusing everything")
    for alpha in ALPHAS:
        for name in POLICIES:
            risks, answered, refuse = [], [], 0
            for _ in range(TRIALS):
                s = rng.sample(pool, N_CAL + N_TEST); cal, test = s[:N_CAL], s[N_CAL:]
                lv = calibrate(cal, alpha, name)
                refuse += lv == len(cal[0][name]) - 1
                risks.append(statistics.mean(it[name][lv][0] for it in test))
                answered.append(statistics.mean(it[name][lv][1] for it in test))
            print(f"{alpha:<7}  {name:31}  {statistics.mean(risks):.4f}           "
                  f"{100 * statistics.mean(answered):5.1f}%     {refuse}/{TRIALS}")
        print()


if __name__ == "__main__":
    main()
