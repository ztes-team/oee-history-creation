"""Z1 oracle: the rules of DESIGN.md computed directly, independent of the ZTES code.

draw() gives the holders of every role from a seed; simulate() runs Aspasia's policy tick by tick
and returns every work, the windows, the halt, the cause and the class of the end of the first
window, and the cumulative synergy under both weightings. Plain Python, no packages.
"""
import hashlib
import math
import random
from fractions import Fraction

T = 100
ROLES = ("T", "P", "F", "I")
BIT = {r: 1 << i for i, r in enumerate(ROLES)}
ALL = 0b1111
WORKS = (("transformation", ("T", "P", "F", "I"), 7),     # in the order of Aspasia's policy
         ("logos", ("T", "F"), 5),
         ("legitimacy", ("T", "P"), 3),
         ("transfer", ("T", "I"), 4))
CONFIG = {k: m for k, m, _ in WORKS}
LENGTH = {k: d for k, _, d in WORKS}
WEIGHTS12 = {"equal": {"transformation": 3, "logos": 3, "legitimacy": 3, "transfer": 3},   # in twelfths
             "control": {"transformation": 6, "logos": 2, "legitimacy": 2, "transfer": 2}}
WEIGHTS = {name: {k: Fraction(v, 12) for k, v in wt.items()} for name, wt in WEIGHTS12.items()}
PIS = (0.0, 0.5, 1.0)
KAPPAS = (0.5, 1.0)
ANTICIPATION = (False, True)
N_ORACLE = 20000


def conditions():
    return [(pi, kappa, a) for pi in PIS for kappa in KAPPAS for a in ANTICIPATION]


def condition_key(pi, kappa, a):
    return f"pi={pi:.1f}|kappa={kappa:.1f}|A={'yes' if a else 'no'}"


def seed_of(cond, i):
    return int(hashlib.sha256(f"Z1|{condition_key(*cond)}|{i}".encode()).hexdigest()[:12], 16)


def draw(seed, pi, kappa):
    """Holders of every role: (start, length, competent), in the order of DESIGN.md."""
    rng = random.Random(seed)
    holders = {}
    for r in ROLES:
        s, l, comp = rng.randint(0, 30), rng.randint(20, 40), True
        hs = [(s, l, comp)]
        while s + l < T:
            if not rng.random() < pi:
                break
            gap, l2, u = rng.randint(0, 10), rng.randint(20, 40), rng.random()
            comp = comp and u < kappa
            s = s + l + gap
            l = l2
            if s >= T:
                break
            hs.append((s, l, comp))
        holders[r] = hs
    return holders


def masks(holders):
    """Bit mask per tick of the roles with a competent holder present."""
    m = [0] * T
    for r, hs in holders.items():
        for s, l, comp in hs:
            if comp:
                for t in range(s, min(s + l, T)):
                    m[t] |= BIT[r]
    return m


def intervals(m):
    out, start = [], None
    for t in range(T):
        if m[t] == ALL and start is None:
            start = t
        if m[t] != ALL and start is not None:
            out.append((start, t - 1))
            start = None
    if start is not None:
        out.append((start, T - 1))
    return out


def interval_of(ivs, t):
    for k, (a, b) in enumerate(ivs):
        if a <= t <= b:
            return k
    return None


def present(m, members, t):
    need = 0
    for r in members:
        need |= BIT[r]
    return m[t] & need == need


def simulate(holders, anticipation):
    m = masks(holders)
    ivs = intervals(m)
    works, current, first_iv, anticipated = [], None, None, False
    for t in range(T):
        if current is not None:
            kind, start = current
            if not present(m, CONFIG[kind], t):
                works.append({"kind": kind, "start": start, "end": t, "status": "abandoned"})
                current = None
                continue
            if t == start + LENGTH[kind] - 1:
                works.append({"kind": kind, "start": start, "end": t, "status": "completed"})
                current = None
                if kind == "transformation":
                    iv = interval_of(ivs, t)
                    if first_iv is None:
                        first_iv = iv
                    if anticipation:
                        anticipated = True
            continue
        if not m[t] & BIT["T"]:
            continue
        for kind, members, _ in WORKS:
            if not present(m, members, t):
                continue
            if kind == "transformation" and first_iv is not None and interval_of(ivs, t) != first_iv and not anticipated:
                continue
            current = (kind, t)
            break
    if current is not None:
        works.append({"kind": current[0], "start": current[1], "end": T - 1, "status": "cut"})
    return summarize(holders, m, ivs, works, anticipation)


def summarize(holders, m, ivs, works, anticipation):
    done = [w for w in works if w["status"] == "completed"]
    trans = [w for w in done if w["kind"] == "transformation"]
    windows = {}
    for w in trans:
        k = interval_of(ivs, w["start"])
        a, b = windows.get(k, (w["start"], w["end"]))
        windows[k] = (min(a, w["start"]), max(b, w["end"]))
    order = sorted(windows)
    win = [list(windows[k]) for k in order]
    out = {"works": works, "windows": win, "co_presence": [list(iv) for iv in ivs],
           "halt": works[-1]["end"] if works else None}
    if win:
        k0 = order[0]
        end_iv = ivs[k0][1]
        if end_iv == T - 1:
            cause = ["horizon"]
        else:
            cause = [r for r in ROLES if not m[end_iv + 1] & BIT[r]]
        out["first_window"] = {"founding": win[0][0], "end": win[0][1], "length": win[0][1] - win[0][0] + 1,
                               "interval": list(ivs[k0]), "cause": cause,
                               "class": ("end" if not anticipation else ("migration" if len(win) > 1 else "open"))}
    else:
        out["first_window"] = None
    out["second_window"] = len(win) > 1
    for name, wt in WEIGHTS.items():
        sigma = sum(wt[w["kind"]] for w in done)
        share = {r: sum(wt[w["kind"]] / len(CONFIG[w["kind"]]) for w in done if r in CONFIG[w["kind"]]) for r in ROLES}
        out[f"sigma_{name}"] = round(float(sigma), 12)       # exact sums, one rounding
        out[f"shapley_{name}"] = {r: round(float(v), 12) for r, v in share.items()}
        out[f"sigma_transformation_{name}"] = round(float(sum(wt["transformation"] for w in trans)), 12)
    out["counts"] = {k: sum(1 for w in done if w["kind"] == k) for k in CONFIG}
    return out


def run(cond, i):
    pi, kappa, a = cond
    holders = draw(seed_of(cond, i), pi, kappa)
    return holders, simulate(holders, a)


def frequencies(cond, n=N_ORACLE):
    """The quantities reported for one condition, over n seeds."""
    f = {"n": n, "founding": 0, "second_window": 0, "class": {"end": 0, "migration": 0, "open": 0},
         "cause": {}, "length": [], "sigma_equal": [], "sigma_control": [],
         "share_transformation_equal": [], "share_transformation_control": [],
         "shapley_equal": {r: [] for r in ROLES}, "aspasia_largest": 0, "runs_with_works": 0}
    for i in range(n):
        _, r = run(cond, i)
        if r["works"]:
            f["runs_with_works"] += 1
        for name in ("equal", "control"):
            f[f"sigma_{name}"].append(r[f"sigma_{name}"])
            if r[f"sigma_{name}"] > 0:
                f[f"share_transformation_{name}"].append(r[f"sigma_transformation_{name}"] / r[f"sigma_{name}"])
        for role in ROLES:
            f["shapley_equal"][role].append(r["shapley_equal"][role])
        sh = r["shapley_equal"]
        if r["sigma_equal"] > 0 and all(sh["T"] >= sh[x] for x in ROLES):
            f["aspasia_largest"] += 1
        fw = r["first_window"]
        if fw:
            f["founding"] += 1
            f["second_window"] += r["second_window"]
            f["class"][fw["class"]] += 1
            key = "+".join(fw["cause"])
            f["cause"][key] = f["cause"].get(key, 0) + 1
            f["length"].append(fw["length"])
    L = sorted(f.pop("length"))
    out = {"n": n, "p_founding": f["founding"] / n,
           "p_second_given_first": (f["second_window"] / f["founding"]) if f["founding"] else 0.0,
           "class_given_first": {k: v / f["founding"] for k, v in f["class"].items()} if f["founding"] else {},
           "cause_given_first": {k: v / f["founding"] for k, v in sorted(f["cause"].items())} if f["founding"] else {},
           "first_window_length": ({"median": L[len(L) // 2], "q10": L[len(L) // 10], "q90": L[(9 * len(L)) // 10], "mean": sum(L) / len(L)} if L else None),
           "mean_sigma_equal": math.fsum(f["sigma_equal"]) / n, "mean_sigma_control": math.fsum(f["sigma_control"]) / n,
           "mean_share_transformation_equal": (math.fsum(f["share_transformation_equal"]) / len(f["share_transformation_equal"])) if f["share_transformation_equal"] else 0.0,
           "mean_share_transformation_control": (math.fsum(f["share_transformation_control"]) / len(f["share_transformation_control"])) if f["share_transformation_control"] else 0.0,
           "mean_shapley_equal": {r: math.fsum(v) / n for r, v in f["shapley_equal"].items()},
           "aspasia_largest": f["aspasia_largest"], "runs_with_works": f["runs_with_works"]}
    return out
