"""Z2 oracle: the rules of DESIGN.md computed directly, independent of the ZTES code.

The holders are drawn by Z1's oracle with Z1's seeds, so that h = 0 without preparation reproduces
Z1 run by run. simulate() runs Aspasia's policy with foresight h and, optionally, preparation, and
returns every work with its length, the windows, the halt, the class of the end of the first window,
the waiting ticks and the cumulative synergy under three weightings. Plain Python, no packages.
"""
from fractions import Fraction
import importlib.util
import math
from pathlib import Path

_spec = importlib.util.spec_from_file_location("z1oracle", Path(__file__).resolve().parent.parent / "z1-golden-age" / "oracle.py")
z1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(z1)

T, ROLES, BIT, ALL = z1.T, z1.ROLES, z1.BIT, z1.ALL
WORKS = z1.WORKS                          # transformation first, then the pair works in policy order
PAIRS = WORKS[1:]
CONFIG, LENGTH = z1.CONFIG, z1.LENGTH
WEIGHTS12 = {"equal": {"transformation": 3, "logos": 3, "legitimacy": 3, "transfer": 3},
             "control": {"transformation": 6, "logos": 2, "legitimacy": 2, "transfer": 2},
             "super": {"transformation": 8, "logos": 2, "legitimacy": 2, "transfer": 2}}
WEIGHTS = {name: {k: Fraction(v, 12) for k, v in wt.items()} for name, wt in WEIGHTS12.items()}
PIS, KAPPAS, ANTICIPATION = z1.PIS, z1.KAPPAS, z1.ANTICIPATION
FORESIGHT = (0, 2, 4)
PREPARATION = (False, True)
N_ORACLE = 10000


def conditions():
    return [(pi, kappa, a, h, prep) for pi in PIS for kappa in KAPPAS for a in ANTICIPATION
            for h in FORESIGHT for prep in PREPARATION]


def condition_key(pi, kappa, a, h, prep):
    return f"{z1.condition_key(pi, kappa, a)}|h={h}|prep={'yes' if prep else 'no'}"


def draw(cond, i):
    pi, kappa, a = cond[:3]
    return z1.draw(z1.seed_of((pi, kappa, a), i), pi, kappa)


def simulate(holders, anticipation, h, prep):
    m = z1.masks(holders)
    ivs = z1.intervals(m)
    works, current, first_iv, anticipated = [], None, None, False
    prepared, waiting = set(), 0

    def allowed(u):
        return first_iv is None or anticipated or z1.interval_of(ivs, u) == first_iv

    for t in range(T):
        if current is not None:
            kind, start, length, p = current
            if not z1.present(m, CONFIG[kind], t):
                works.append({"kind": kind, "start": start, "end": t, "status": "abandoned", "length": length, "preparation": p})
                current = None
                continue
            if t == start + length - 1:
                works.append({"kind": kind, "start": start, "end": t, "status": "completed", "length": length, "preparation": p})
                current = None
                if kind == "transformation":
                    if first_iv is None:
                        first_iv = z1.interval_of(ivs, t)
                    if anticipation:
                        anticipated = True
                    prepared = set()
                else:
                    prepared.add(kind)
            continue
        if not m[t] & BIT["T"]:
            continue
        if m[t] == ALL and allowed(t):                                   # rule 1
            p = len(prepared) if prep else 0
            current = ("transformation", t, LENGTH["transformation"] - p, p)
            continue
        tstar = next((u for u in range(t + 1, min(t + h, T - 1) + 1) if m[u] == ALL and allowed(u)), None)
        some = False
        for kind, members, length in PAIRS:                              # rule 2
            if not z1.present(m, members, t):
                continue
            some = True
            if tstar is None or t + length - 1 < tstar:
                current = (kind, t, length, 0)
                break
        if current is None and some:                                     # rule 3
            waiting += 1
    if current is not None:
        works.append({"kind": current[0], "start": current[1], "end": T - 1, "status": "cut", "length": current[2], "preparation": current[3]})
    return summarize(m, ivs, works, anticipation, waiting)


def summarize(m, ivs, works, anticipation, waiting):
    done = [w for w in works if w["status"] == "completed"]
    trans = [w for w in done if w["kind"] == "transformation"]
    windows = {}
    for w in trans:
        k = z1.interval_of(ivs, w["start"])
        a, b = windows.get(k, (w["start"], w["end"]))
        windows[k] = (min(a, w["start"]), max(b, w["end"]))
    order = sorted(windows)
    win = [list(windows[k]) for k in order]
    out = {"works": works, "windows": win, "co_presence": [list(iv) for iv in ivs],
           "halt": works[-1]["end"] if works else None}
    if win:
        k0 = order[0]
        end_iv = ivs[k0][1]
        cause = ["horizon"] if end_iv == T - 1 else [r for r in ROLES if not m[end_iv + 1] & BIT[r]]
        out["first_window"] = {"founding": win[0][0], "end": win[0][1], "length": win[0][1] - win[0][0] + 1,
                               "interval": list(ivs[k0]), "cause": cause,
                               "class": ("end" if not anticipation else ("migration" if len(win) > 1 else "open"))}
    else:
        out["first_window"] = None
    out["second_window"] = len(win) > 1
    for name, wt in WEIGHTS.items():
        sigma = sum(wt[w["kind"]] for w in done)
        out[f"sigma_{name}"] = round(float(sigma), 12)
        out[f"sigma_transformation_{name}"] = round(float(sum(wt["transformation"] for w in trans)), 12)
        out[f"share_{name}"] = float(sum(wt["transformation"] for w in trans) / sigma) if sigma else None
    share = {r: sum(WEIGHTS["equal"][w["kind"]] / len(CONFIG[w["kind"]]) for w in done if r in CONFIG[w["kind"]]) for r in ROLES}
    out["shapley_equal"] = {r: round(float(v), 12) for r, v in share.items()}
    out["counts"] = {k: sum(1 for w in done if w["kind"] == k) for k in CONFIG}
    out["abandoned_transformations"] = sum(1 for w in works if w["kind"] == "transformation" and w["status"] == "abandoned")
    out["transformation_lengths"] = [w["length"] for w in trans]
    out["waiting"] = waiting
    return out


def run(cond, i):
    holders = draw(cond, i)
    return holders, simulate(holders, cond[2], cond[3], cond[4])


def structure(cond, holders, r):
    """Violations of Z2-H1 in one run: Z1-H1 to Z1-H4, Aspasia's share, the length rule."""
    m = z1.masks(holders)
    v = {"H1": 0, "H3": 0, "H4": 0, "aspasia": 0, "length": 0}
    prepared = set()
    for w in r["works"]:
        if w["status"] != "completed":
            continue
        if w["kind"] == "transformation":
            if not all(m[t] == ALL for t in range(w["start"], w["end"] + 1)):
                v["H1"] += 1
            want = len(prepared) if cond[4] else 0
            if w["preparation"] != want or w["length"] != LENGTH["transformation"] - want or w["end"] - w["start"] + 1 != w["length"]:
                v["length"] += 1
            prepared = set()
        else:
            prepared.add(w["kind"])
    for a, b in r["windows"]:
        iv = [iv for iv in r["co_presence"] if iv[0] <= a and b <= iv[1]]
        if len(iv) != 1 or not (iv[0][1] - b <= 6 or b + 7 > T - 1):
            v["H3"] += 1
    if not cond[2] and (r["second_window"] or (r["first_window"] and r["first_window"]["class"] == "migration")):
        v["H4"] += 1
    sh = r["shapley_equal"]
    if r["sigma_equal"] > 0 and not all(sh["T"] >= sh[x] for x in ROLES):
        v["aspasia"] += 1
    return v


def reproduces_z1(cond, holders, r):
    """Z2-H0 for one run: the same as Z1's oracle with the same seed."""
    z = z1.simulate(holders, cond[2])
    strip = [{k: w[k] for k in ("kind", "start", "end", "status")} for w in r["works"]]
    return (strip == z["works"] and r["windows"] == z["windows"] and r["halt"] == z["halt"]
            and r["first_window"] == z["first_window"] and r["second_window"] == z["second_window"]
            and r["sigma_equal"] == z["sigma_equal"] and r["sigma_control"] == z["sigma_control"])


def mean(xs):
    return math.fsum(xs) / len(xs) if xs else None


def frequencies(cond, n=N_ORACLE):
    """The quantities reported for one condition over n seeds, with the run-level checks."""
    acc = {k: [] for k in ("sigma_equal", "sigma_control", "sigma_super", "share_equal", "share_control",
                           "share_super", "waiting", "n_transformations", "abandoned_transformations",
                           "transformation_length", "first_window_length")}
    shap = {r: [] for r in ROLES}
    founding = second = concentrated = 0
    klass, cause = {"end": 0, "migration": 0, "open": 0}, {}
    viol = {"H0": 0, "H1": 0, "H3": 0, "H4": 0, "aspasia": 0, "length": 0}
    for i in range(n):
        holders, r = run(cond, i)
        for name in WEIGHTS:
            acc[f"sigma_{name}"].append(r[f"sigma_{name}"])
            if r[f"share_{name}"] is not None:
                acc[f"share_{name}"].append(r[f"share_{name}"])
        if r["share_equal"] is not None and r["share_equal"] > 0.5:
            concentrated += 1
        acc["waiting"].append(r["waiting"])
        acc["n_transformations"].append(r["counts"]["transformation"])
        acc["abandoned_transformations"].append(r["abandoned_transformations"])
        acc["transformation_length"].extend(r["transformation_lengths"])
        for x in ROLES:
            shap[x].append(r["shapley_equal"][x])
        fw = r["first_window"]
        if fw:
            founding += 1
            second += r["second_window"]
            klass[fw["class"]] += 1
            key = "+".join(fw["cause"])
            cause[key] = cause.get(key, 0) + 1
            acc["first_window_length"].append(fw["length"])
        for k, x in structure(cond, holders, r).items():
            viol[k] += x
        if cond[3] == 0 and not cond[4] and not reproduces_z1(cond, holders, r):
            viol["H0"] += 1
    L = sorted(acc["first_window_length"])
    return {"n": n, "p_founding": founding / n,
            "p_second_given_first": second / founding if founding else 0.0,
            "class_given_first": {k: v / founding for k, v in klass.items()} if founding else {},
            "cause_given_first": {k: v / founding for k, v in sorted(cause.items())} if founding else {},
            "first_window_length": ({"median": L[len(L) // 2], "q90": L[(9 * len(L)) // 10], "mean": mean(L)} if L else None),
            "mean_sigma": {name: mean(acc[f"sigma_{name}"]) for name in WEIGHTS},
            "mean_share_transformation": {name: mean(acc[f"share_{name}"]) for name in WEIGHTS},
            "p_share_equal_above_half": concentrated / n,
            "mean_waiting": mean(acc["waiting"]),
            "mean_transformations": mean(acc["n_transformations"]),
            "mean_abandoned_transformations": mean(acc["abandoned_transformations"]),
            "mean_transformation_length": mean(acc["transformation_length"]),
            "mean_shapley_equal": {x: mean(v) for x, v in shap.items()},
            "violations": viol}


# ---- hypotheses (DESIGN.md) ----

def hypotheses(freq):
    def f(c):
        return freq[condition_key(*c)]
    base = [(pi, k, a) for pi in PIS for k in KAPPAS for a in ANTICIPATION]
    total = {k: sum(f(c)["violations"][k] for c in conditions()) for k in ("H0", "H1", "H3", "H4", "aspasia", "length")}
    share = lambda c, name="equal": f(c)["mean_share_transformation"][name]
    sigma = lambda c, name: f(c)["mean_sigma"][name]
    h2 = [b + (p,) for b in base for p in PREPARATION
          if not share(b + (0, p)) <= share(b + (2, p)) <= share(b + (4, p))]
    h3 = [b + (h,) for b in base for h in FORESIGHT if not share(b + (h, False)) <= share(b + (h, True))]
    h4a = [condition_key(*c) for c in conditions() if not share(c) < 0.5]
    h4b = share((1.0, 1.0, True, 4, True), "super")
    h5 = [b + (p,) for b in base for p in PREPARATION
          if not (sigma(b + (0, p), "equal") >= sigma(b + (2, p), "equal") >= sigma(b + (4, p), "equal")
                  and sigma(b + (0, p), "super") <= sigma(b + (2, p), "super") <= sigma(b + (4, p), "super"))]
    key3 = lambda c: "|".join(str(x) for x in c)
    out = {
        "Z2-H0": {"runs_differing_from_z1": total["H0"], "holds": total["H0"] == 0},
        "Z2-H1": {"violations": {k: total[k] for k in ("H1", "H3", "H4", "aspasia", "length")},
                  "holds": all(total[k] == 0 for k in ("H1", "H3", "H4", "aspasia", "length"))},
        "Z2-H2": {"combinations_where_share_decreases_with_h": [key3(c) for c in h2], "holds": not h2},
        "Z2-H3": {"combinations_where_preparation_lowers_share": [key3(c) for c in h3], "holds": not h3},
        "Z2-H4": {"conditions_with_equal_share_at_least_half": h4a,
                  "super_share_at_pi1_kappa1_Ayes_h4_prep": h4b, "first_part_holds": not h4a,
                  "second_part_holds": h4b > 0.5, "holds": not h4a and h4b > 0.5},
        "Z2-H5": {"combinations_violating": [key3(c) for c in h5], "holds": not h5},
    }
    return out, [k for k, v in out.items() if not v["holds"]]
