"""Z3 oracle: the rules of DESIGN.md computed directly, independent of the ZTES code.

simulate() runs one coalition of lineages tick by tick: arrivals and departures, the competence of
successors (exogenous or through work), the announcement of terms, Aspasia's policy with foresight
and preparation, the founding rule, anticipation, chapters and enablement. bound() is the best
policy after the fact (Part C). The holders are drawn in the order of Z1's oracle, so exogenous
conditions reproduce Z2 run by run. Plain Python, no packages.
"""
from fractions import Fraction
from functools import lru_cache
import hashlib
import importlib.util
import math
from pathlib import Path
import random
import sys

sys.setrecursionlimit(10000)

_here = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("z2oracle", _here.parent / "z2-concentration" / "oracle.py")
z2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(z2)
z1 = z2.z1

T, ROLES, BIT, ALL = z1.T, z1.ROLES, z1.BIT, z1.ALL
PAIRS = ("logos", "legitimacy", "transfer")
KINDS = ("transformation",) + PAIRS
CONFIG = z1.CONFIG
KEYS = ("T", "P", "F", "F2", "I")                 # lineages; F2 is the second lineage of role F
ROLE_OF = {"T": "T", "P": "P", "F": "F", "F2": "F", "I": "I"}
BASE = {"LT": 7, "scale": 1.0, "term": (20, 40), "gap": 10}
SETTINGS = {"C1": (0.0, 0.5, True), "C2": (0.5, 1.0, True), "C3": (1.0, 1.0, False), "C4": (1.0, 1.0, True)}
CAPACITY = {"z1": (0, False), "full": (4, True)}
EPS = (Fraction(1), Fraction(1, 2), Fraction(0))
LAMBDAS = (50, 60, 70, 80, 90, 99)                # in hundredths
N_AB, N_C, N_D, N_PERSON = 10000, 1000, 2000, 1000


def lengths(par):
    pl = {k: max(2, math.floor(z1.LENGTH[k] * par["scale"] + 0.5)) for k in PAIRS}
    return {"transformation": par["LT"], **pl}


def full_foresight(par):
    return max(lengths(par)[k] for k in PAIRS) - 1


# ---- draws ----

def lineage(rng, pi, par):
    a, b = par["term"]
    s, l = rng.randint(0, 30), rng.randint(a, b)
    hs = [{"start": s, "length": l, "u": None}]
    while s + l < T:
        if not rng.random() < pi:
            break
        gap, l2, u = rng.randint(0, par["gap"]), rng.randint(a, b), rng.random()
        s, l = s + l + gap, l2
        if s >= T:
            break
        hs.append({"start": s, "length": l, "u": u})
    return hs


def seed_of(model, i):
    kappa = model["kappa"] if model["mode"] == "exo" else 1.0
    return z1.seed_of((model["pi"], kappa, model["A"]), i)


def draw(model, i):
    """Lineages of the five keys; F2 only with redundancy."""
    par, seed = model.get("par", BASE), seed_of(model, i)
    rng = random.Random(seed)
    lin = {r: lineage(rng, model["pi"], par) for r in ROLES}
    if model.get("redundancy"):
        s2 = int(hashlib.sha256(f"Z3|F2|{seed}".encode()).hexdigest()[:12], 16)
        lin["F2"] = lineage(random.Random(s2), model["pi"], par)
    return lin


# ---- one run ----

def simulate(model, lin, coalition=KEYS):
    par = model.get("par", BASE)
    L = lengths(par)
    h, prep, A, mode = model["h"], model["prep"], model["A"], model["mode"]
    thr = model["kappa"] if mode == "exo" else model["kappa0"]
    holders = []
    for key in KEYS:
        if key not in coalition or key not in lin:
            continue
        prev = None
        for k, x in enumerate(lin[key]):
            hd = {"key": key, "role": ROLE_OF[key], "id": (100 if key == "F2" else 0) + k, "start": x["start"],
                  "length": x["length"], "end": x["start"] + x["length"], "u": x["u"], "pred": prev,
                  "comp": None, "worked": False}
            if prev is None:
                hd["ann"] = max(0, hd["start"] - h)
            elif mode == "work":
                hd["ann"] = max(0, hd["start"] - h, prev["end"])
            else:
                hd["ann"] = max(0, hd["start"] - h)
            holders.append(hd)
            prev = hd

    def decide(hd):
        if hd["comp"] is None:
            p = hd["pred"]
            if p is None:
                hd["comp"] = True
            else:
                lucky = hd["u"] < thr
                hd["comp"] = decide(p) and (lucky or (mode == "work" and p["worked"]))
        return hd["comp"]

    m = [0] * T
    works, current = [], None
    first_end, cont, anticipated = None, False, False
    prepared, chapter, content = set(), False, set()
    waiting = 0

    def mask_at(t):
        v = 0
        for hd in holders:
            if hd["start"] <= t < hd["end"] and decide(hd):
                v |= BIT[hd["role"]]
        return v

    for t in range(T):
        for hd in holders:                       # announcements in tick t fix the competence
            if hd["ann"] == t:
                decide(hd)
        m[t] = mask_at(t)
        if first_end is not None and cont and m[t] != ALL:
            cont = False
        announced = [hd for hd in holders if hd["ann"] <= t]

        def foreseen(u):
            v = 0
            for hd in announced:
                if hd["start"] <= u < hd["end"] and hd["comp"]:
                    v |= BIT[hd["role"]]
            return v

        if current is not None:
            kind, start, length, p = current
            need = 0
            for r in CONFIG[kind]:
                need |= BIT[r]
            if m[t] & need != need:
                works.append({"kind": kind, "start": start, "end": t, "status": "abandoned", "length": length,
                              "preparation": p, "enabled": False})
                current = None
                continue
            if t == start + length - 1:
                current = None
                for hd in holders:
                    if hd["role"] in CONFIG[kind] and hd["start"] <= t < hd["end"] and hd["comp"]:
                        hd["worked"] = True
                if kind == "transformation":
                    enabled = True
                    if first_end is None:
                        first_end, cont = t, True
                    if A:
                        anticipated = True
                    prepared, chapter, content = set(), True, set()
                else:
                    prepared.add(kind)
                    enabled = chapter and kind not in content
                    if enabled:
                        content.add(kind)
                works.append({"kind": kind, "start": start, "end": t, "status": "completed", "length": length,
                              "preparation": p, "enabled": enabled})
            continue
        if not m[t] & BIT["T"]:
            continue
        if m[t] == ALL and (first_end is None or anticipated or cont):                   # rule 1
            p = len(prepared) if prep else 0
            current = ("transformation", t, max(1, L["transformation"] - p), p)
            continue
        tstar = None
        if first_end is None or anticipated or cont:
            for u in range(t + 1, min(t + h, T - 1) + 1):
                if foreseen(u) != ALL:
                    if first_end is not None and not anticipated:
                        break                                                         # continuity broken
                    continue
                tstar = u
                break
        some = False
        for kind in PAIRS:                                                                # rule 2
            need = 0
            for r in CONFIG[kind]:
                need |= BIT[r]
            if m[t] & need != need:
                continue
            some = True
            if tstar is None or t + L[kind] - 1 < tstar:
                current = (kind, t, L[kind], 0)
                break
        if current is None and some:                                                      # rule 3
            waiting += 1
    if current is not None:
        works.append({"kind": current[0], "start": current[1], "end": T - 1, "status": "cut", "length": current[2],
                      "preparation": current[3], "enabled": False})
    return summarize(m, works, A, waiting, holders)


def summarize(m, works, A, waiting, holders):
    ivs = z1.intervals(m)
    done = [w for w in works if w["status"] == "completed"]
    trans = [w for w in done if w["kind"] == "transformation"]
    windows = {}
    for w in trans:
        k = z1.interval_of(ivs, w["start"])
        a, b = windows.get(k, (w["start"], w["end"]))
        windows[k] = (min(a, w["start"]), max(b, w["end"]))
    win = [list(windows[k]) for k in sorted(windows)]
    nT, nP = len(trans), len(done) - len(trans)
    succ = [hd for hd in holders if hd["pred"] is not None and hd["pred"]["comp"]]
    return {"works": works, "mask": m, "windows": win, "n_windows": len(win),
            "duration": (win[-1][1] - win[0][0] + 1) if win else 0, "founding": bool(win),
            "nT": nT, "nP": nP, "share": Fraction(nT, nT + nP) if nT + nP else None,
            "V_en": sum(1 for w in done if w["enabled"]), "V_un": sum(1 for w in done if not w["enabled"]),
            "waiting": waiting, "successions": len(succ), "inherited": sum(1 for hd in succ if hd["comp"]),
            "competence": {f"{hd['key']}{hd['id']}": hd["comp"] for hd in holders}}


def plan(model, lin, coalition=KEYS):
    """The holders of a run with their announcement ticks, predecessors and the outcome of the draw, for the driver."""
    h, mode = model["h"], model["mode"]
    thr = model["kappa"] if mode == "exo" else model["kappa0"]
    out = []
    for key in KEYS:
        if key not in coalition or key not in lin:
            continue
        prev = None
        for k, x in enumerate(lin[key]):
            hid = (100 if key == "F2" else 0) + k
            end = x["start"] + x["length"]
            if prev is None:
                ann, after, pred, lucky = max(0, x["start"] - h), -1, -1, True
            else:
                after, pred, lucky = prev["end"], prev["id"], x["u"] < thr
                ann = max(0, x["start"] - h, after) if mode == "work" else max(0, x["start"] - h)
            hd = {"key": key, "role": ROLE_OF[key], "id": hid, "start": x["start"], "length": x["length"],
                  "end": end, "ann": ann, "after": after, "predecessor": pred, "lucky": lucky}
            out.append(hd)
            prev = hd
    return out


def model_of(setting, capacity, mode="exo", kappa0=None, redundancy=False, par=None, h=None, prep=None):
    pi, kappa, A = SETTINGS[setting] if isinstance(setting, str) else setting
    hh, pp = CAPACITY[capacity] if capacity in CAPACITY else (h, prep)
    return {"pi": pi, "kappa": kappa, "A": A, "mode": mode, "kappa0": kappa0, "redundancy": redundancy,
            "h": hh if h is None else h, "prep": pp if prep is None else prep, "par": par or BASE}


def as_z1_holders(model, lin):
    """Holders in the format of Z1 and Z2, competence by the exogenous rule."""
    out = {}
    for r in ROLES:
        comp, hs = True, []
        for x in lin[r]:
            if x["u"] is not None:
                comp = comp and x["u"] < model["kappa"]
            hs.append((x["start"], x["length"], comp))
        out[r] = hs
    return out


def reproduces_z2(model, lin, r):
    z = z2.simulate(as_z1_holders(model, lin), model["A"], model["h"], model["prep"])
    strip = [{k: w[k] for k in ("kind", "start", "end", "status", "length", "preparation")} for w in r["works"]]
    return (strip == z["works"] and r["windows"] == z["windows"]
            and abs((r["nT"] + r["nP"]) / 4 - z["sigma_equal"]) < 1e-9)


def mean(xs):
    xs = list(xs)
    return math.fsum(float(x) for x in xs) / len(xs) if xs else None


# ---- Part A: process game ----

def coalitions_with_T(keys):
    rest = [k for k in keys if k != "T"]
    out = []
    for mask in range(1 << len(rest)):
        out.append(("T",) + tuple(rest[j] for j in range(len(rest)) if mask >> j & 1))
    return out


def moebius_full(values, keys):
    """m(full) from v over coalitions containing T (v = 0 without T)."""
    n = len(keys)
    return sum((-1) ** (n - len(S)) * v for S, v in values.items())


def part_a(task):
    setting, capacity = task
    model = model_of(setting, capacity)
    full = tuple(KEYS[:2] + KEYS[2:3] + KEYS[4:])          # T, P, F, I
    coal = coalitions_with_T(full)
    acc = {"m_en": [], "m_un": [], "v_en": [], "v_un": [], "eta": {str(e): [] for e in EPS},
           "share": [], "sigma": [], "nT": [], "dur50": 0, "duration": [], "windows": [], "founding": 0}
    viol = {"H0": 0, "H1": 0}
    for i in range(N_AB):
        lin = draw(model, i)
        runs = {S: simulate(model, lin, S) for S in coal}
        r = runs[full]
        if not reproduces_z2(model, lin, r):
            viol["H0"] += 1
        sign = {S: (-1) ** (len(full) - len(S)) for S in coal}
        m_en = sum(sign[S] * runs[S]["V_en"] for S in coal)
        m_un = sum(sign[S] * runs[S]["V_un"] for S in coal)
        if any(runs[S]["V_en"] for S in coal if S != full) or m_en != r["V_en"]:
            viol["H1"] += 1
        acc["m_en"].append(m_en); acc["m_un"].append(m_un)
        acc["v_en"].append(r["V_en"]); acc["v_un"].append(r["V_un"])
        for e in EPS:
            v = r["V_en"] + e * r["V_un"]
            if v > 0:
                acc["eta"][str(e)].append(Fraction(m_en + e * m_un) / v)
        if r["share"] is not None:
            acc["share"].append(r["share"])
        acc["sigma"].append(Fraction(r["nT"] + r["nP"], 4)); acc["nT"].append(r["nT"])
        acc["founding"] += r["founding"]
        acc["dur50"] += r["duration"] >= 50
        if r["founding"]:
            acc["duration"].append(r["duration"]); acc["windows"].append(r["n_windows"])
    d = sorted(acc["duration"])
    return {"setting": setting, "capacity": capacity, "n": N_AB,
            "mean_m": {str(e): (mean(acc["m_en"]) + float(e) * mean(acc["m_un"])) / 4 for e in EPS},
            "mean_v": {str(e): (mean(acc["v_en"]) + float(e) * mean(acc["v_un"])) / 4 for e in EPS},
            "mean_eta": {k: mean(v) for k, v in acc["eta"].items()},
            "mean_share": mean(acc["share"]), "mean_sigma": mean(acc["sigma"]), "mean_nT": mean(acc["nT"]),
            "p_founding": acc["founding"] / N_AB, "p_duration_50": acc["dur50"] / N_AB,
            "duration": {"median": d[len(d) // 2], "q90": d[9 * len(d) // 10], "mean": mean(d)} if d else None,
            "mean_windows": mean(acc["windows"]), "violations": viol}


# ---- Part B: continuity as a mechanism ----

TRANSMISSION = {"exo0.5": ("exo", 0.5, None), "exo1": ("exo", 1.0, None),
                "work0": ("work", 1.0, 0.0), "work0.5": ("work", 1.0, 0.5)}


def part_b_conditions():
    return [(tr, red, pi, cap) for tr in TRANSMISSION for red in (False, True) for pi in (0.5, 1.0) for cap in CAPACITY]


def model_b(tr, red, pi, cap):
    mode, kappa, k0 = TRANSMISSION[tr]
    h, prep = CAPACITY[cap]
    return {"pi": pi, "kappa": kappa, "A": True, "mode": mode, "kappa0": k0, "redundancy": red,
            "h": h, "prep": prep, "par": BASE}


def part_b(task):
    tr, red, pi, cap = task
    model = model_b(*task)
    acc = {"founding": 0, "dur50": 0, "duration": [], "windows": [], "share": [], "sigma": [],
           "succ": 0, "inh": 0}
    viol = {"H0": 0}
    for i in range(N_AB):
        lin = draw(model, i)
        r = simulate(model, lin)
        if model["mode"] == "exo" and not red and not reproduces_z2(model, lin, r):
            viol["H0"] += 1
        acc["founding"] += r["founding"]; acc["dur50"] += r["duration"] >= 50
        if r["founding"]:
            acc["duration"].append(r["duration"]); acc["windows"].append(r["n_windows"])
        if r["share"] is not None:
            acc["share"].append(r["share"])
        acc["sigma"].append(Fraction(r["nT"] + r["nP"], 4))
        acc["succ"] += r["successions"]; acc["inh"] += r["inherited"]
    d = sorted(acc["duration"])
    return {"transmission": tr, "redundancy": red, "pi": pi, "capacity": cap, "n": N_AB,
            "p_founding": acc["founding"] / N_AB, "p_duration_50": acc["dur50"] / N_AB,
            "duration": {"median": d[len(d) // 2], "q90": d[9 * len(d) // 10], "mean": mean(d)} if d else None,
            "mean_windows": mean(acc["windows"]), "mean_share": mean(acc["share"]), "mean_sigma": mean(acc["sigma"]),
            "inheritance_rate": acc["inh"] / acc["succ"] if acc["succ"] else None, "violations": viol}


def person_game(cap):
    """Z3-H7: the game over the five lineages, work valued at its weight (eps = 1), first N_PERSON seeds."""
    model = model_b("work0", True, 1.0, cap)
    coal = coalitions_with_T(KEYS)
    negative, runs_with_both = 0, 0
    for i in range(N_PERSON):
        lin = draw(model, i)
        vals = {}
        for S in coal:
            r = simulate(model, lin, S)
            vals[S] = Fraction(r["nT"] + r["nP"], 4)
        found = False
        for S in coal:
            if "F" in S and "F2" in S:
                m = sum((-1) ** (len(S) - len(R)) * vals[R] for R in coal if set(R) <= set(S))
                if m < 0:
                    found = True
        negative += found
    return {"capacity": cap, "n": N_PERSON, "runs_with_negative_dividend_of_F_and_F2": negative}


# ---- Part C: the best policy after the fact ----

def bound(m, A, prep, lam, L):
    ivs = z1.intervals(m)
    iv_of = [z1.interval_of(ivs, t) for t in range(T)]
    need = {k: sum(BIT[r] for r in CONFIG[k]) for k in KINDS}
    reward = {k: (lam if k == "transformation" else 100 - lam) for k in KINDS}

    def outcome(k, t, length):
        for u in range(t, t + length):
            if u >= T:
                return ("cut", None)
            if m[u] & need[k] != need[k]:
                return ("abandoned", u)
        return ("completed", t + length - 1)

    @lru_cache(maxsize=None)
    def V(t, pmask, fiv):
        if t >= T:
            return (0, 0, 0)
        best = None
        if m[t] & BIT["T"]:
            for k in KINDS:
                if m[t] & need[k] != need[k]:
                    continue
                if k == "transformation":
                    if not (fiv is None or A or iv_of[t] == fiv):
                        continue
                    length = max(1, L[k] - bin(pmask).count("1")) if prep else L[k]
                else:
                    length = L[k]
                res, x = outcome(k, t, length)
                if res == "cut":
                    cand = (0, 0, 0)
                elif res == "abandoned":
                    cand = V(x + 1, pmask, fiv)
                else:
                    if k == "transformation":
                        nf = fiv if fiv is not None else ("done" if A else iv_of[x])
                        v, a, b = V(x + 1, 0, nf)
                        cand = (v + reward[k], a + 1, b)
                    else:
                        v, a, b = V(x + 1, (pmask | (1 << PAIRS.index(k))) if prep else 0, fiv)
                        cand = (v + reward[k], a, b + 1)
                if best is None or cand[0] > best[0]:
                    best = cand
        w = V(t + 1, pmask, fiv)
        if best is None or w[0] > best[0]:
            best = w
        return best

    return V(0, 0, None)


def part_c(task):
    setting, prep = task
    pi, kappa, A = SETTINGS[setting]
    L = lengths(BASE)
    out = {}
    for lam in LAMBDAS:
        shares, sig, nts = [], [], []
        for i in range(N_C):
            holders = z1.draw(z1.seed_of((pi, kappa, A), i), pi, kappa)
            _, a, b = bound(z1.masks(holders), A, prep, lam, L)
            if a + b:
                shares.append(Fraction(a, a + b))
            sig.append(Fraction(a + b, 4)); nts.append(a)
        out[str(lam / 100)] = {"mean_share": mean(shares), "mean_sigma": mean(sig), "mean_nT": mean(nts)}
    heur = {}
    for cap, (h, pp) in (("z1", (0, False)), ("foresight", (4, False)), ("preparation", (0, True)), ("full", (4, True))):
        if pp != prep:
            continue
        model = model_of(setting, None, h=h, prep=pp)
        shares, sig, nts = [], [], []
        for i in range(N_C):
            r = simulate(model, draw(model, i))
            if r["share"] is not None:
                shares.append(r["share"])
            sig.append(Fraction(r["nT"] + r["nP"], 4)); nts.append(r["nT"])
        heur[cap] = {"mean_share": mean(shares), "mean_sigma": mean(sig), "mean_nT": mean(nts)}
    return {"setting": setting, "preparation": prep, "n": N_C, "frontier": out, "heuristics": heur}


# ---- Part D: sensitivity ----

def lhs_points(n=24, seed=2026):
    rng = random.Random(seed)
    cols = []
    for lo, hi in ((0, 1), (0, 1), (0, 1), (0, 1)):
        bins = list(range(n))
        rng.shuffle(bins)
        cols.append([(b + rng.random()) / n for b in bins])
    pts = []
    for j in range(n):
        LT = 4 + min(6, int(cols[0][j] * 7))
        s = round(0.5 + cols[1][j], 3)
        mid = 15 + min(30, int(cols[2][j] * 31))
        g = min(20, int(cols[3][j] * 21))
        pts.append({"LT": LT, "scale": s, "term": (mid - 10, mid + 10), "gap": g})
    return pts


def sensitivity_points():
    pts = [("base", BASE)]
    for name, ch in (("LT=5", {"LT": 5}), ("LT=9", {"LT": 9}), ("scale=0.6", {"scale": 0.6}), ("scale=1.4", {"scale": 1.4}),
                     ("term=10-30", {"term": (10, 30)}), ("term=30-50", {"term": (30, 50)}), ("gap=5", {"gap": 5}),
                     ("gap=20", {"gap": 20})):
        pts.append((name, {**BASE, **ch}))
    for j, p in enumerate(lhs_points()):
        pts.append((f"lhs{j:02d}", p))
    return pts


def part_d(task):
    name, par = task
    hf = full_foresight(par)
    caps = {"z1": (0, False), "foresight": (hf, False), "preparation": (0, True), "full": (hf, True)}
    out = {}
    for setting in ("C2", "C4"):
        for cap, (h, pp) in caps.items():
            model = model_of(setting, None, h=h, prep=pp, par=par)
            dur50, shares, sig, ven = 0, [], [], []
            for i in range(N_D):
                r = simulate(model, draw(model, i))
                dur50 += r["duration"] >= 50
                if r["share"] is not None:
                    shares.append(r["share"])
                sig.append(Fraction(r["nT"] + r["nP"], 4)); ven.append(Fraction(r["V_en"], 4))
            out[f"{setting}|{cap}"] = {"p_duration_50": dur50 / N_D, "mean_share": mean(shares),
                                       "mean_sigma": mean(sig), "mean_v_enabled": mean(ven)}
    return {"point": name, "par": {**par, "term": list(par["term"])}, "conditions": out, "orderings": orderings(out)}


def ge(x, y, kind):
    tol = 0.01 if kind == "p" else 0.01 * abs(y)
    return x >= y - tol


def orderings(c):
    caps = ("z1", "foresight", "preparation", "full")
    o1 = all(c[f"C4|{k}"]["p_duration_50"] > c[f"C2|{k}"]["p_duration_50"] for k in caps)
    o2 = all(ge(c[f"{s}|foresight"]["mean_share"], c[f"{s}|z1"]["mean_share"], "p")
             and ge(c[f"{s}|full"]["mean_share"], c[f"{s}|preparation"]["mean_share"], "p") for s in ("C2", "C4"))
    o3 = all(ge(c[f"{s}|preparation"]["mean_sigma"], c[f"{s}|z1"]["mean_sigma"], "v")
             and ge(c[f"{s}|full"]["mean_sigma"], c[f"{s}|foresight"]["mean_sigma"], "v") for s in ("C2", "C4"))
    o4 = all(c[f"C4|{k}"]["mean_v_enabled"] > c[f"C2|{k}"]["mean_v_enabled"] for k in caps)
    return {"O1": o1, "O2": o2, "O3": o3, "O4": o4}


# ---- tasks and hypotheses ----

def tasks():
    return ([("A", (s, c)) for s in SETTINGS for c in CAPACITY]
            + [("B", t) for t in part_b_conditions()]
            + [("P", c) for c in CAPACITY]
            + [("C", (s, p)) for s in SETTINGS for p in (False, True)]
            + [("D", p) for p in sensitivity_points()])


def run_task(task):
    part, arg = task
    return {"A": part_a, "B": part_b, "P": person_game, "C": part_c, "D": part_d}[part](arg)


def assemble(results):
    out = {"A": [], "B": [], "P": [], "C": [], "D": []}
    for (part, _), r in zip(tasks(), results):
        out[part].append(r)
    return out


def hypotheses(R):
    A = {(r["setting"], r["capacity"]): r for r in R["A"]}
    B = {(r["transmission"], r["redundancy"], r["pi"], r["capacity"]): r for r in R["B"]}
    v = {}
    h0 = sum(r["violations"]["H0"] for r in R["A"] + R["B"])
    v["Z3-H0"] = {"runs_differing_from_z2": h0, "holds": h0 == 0}
    h1 = sum(r["violations"]["H1"] for r in R["A"])
    v["Z3-H1"] = {"runs_violating": h1, "holds": h1 == 0}
    m0 = {k: r["mean_m"]["0"] for k, r in A.items()}
    fails = [f"{s}|{c}" for c in CAPACITY for s in ("C1", "C2", "C3") if not m0[("C4", c)] > m0[(s, c)]]
    v["Z3-H2"] = {"mean_m_eps0": {f"{s}|{c}": x for (s, c), x in m0.items()}, "failing": fails, "holds": not fails}
    fails = [s for s in SETTINGS if not ge(m0[(s, "full")], m0[(s, "z1")], "v")]
    v["Z3-H3"] = {"failing": fails, "holds": not fails}
    fails = [f"{c}|red={red}" for c in CAPACITY for red in (False, True)
             if not B[("work0", red, 1.0, c)]["p_duration_50"] > B[("exo0.5", red, 1.0, c)]["p_duration_50"]]
    v["Z3-H4"] = {"failing": fails, "holds": not fails}
    fails = [f"pi={pi}|red={red}" for pi in (0.5, 1.0) for red in (False, True)
             if not B[("work0", red, pi, "full")]["inheritance_rate"] < B[("work0", red, pi, "z1")]["inheritance_rate"]]
    v["Z3-H5"] = {"failing": fails, "holds": not fails}
    fails = [f"{tr}|pi={pi}|{c}" for tr in TRANSMISSION for pi in (0.5, 1.0) for c in CAPACITY
             if not (ge(B[(tr, True, pi, c)]["p_founding"], B[(tr, False, pi, c)]["p_founding"], "p")
                     and ge(B[(tr, True, pi, c)]["p_duration_50"], B[(tr, False, pi, c)]["p_duration_50"], "p"))]
    v["Z3-H6"] = {"failing": fails, "holds": not fails}
    neg = {r["capacity"]: r["runs_with_negative_dividend_of_F_and_F2"] for r in R["P"]}
    v["Z3-H7"] = {"runs_with_negative_person_dividend": neg, "holds": any(x > 0 for x in neg.values())}
    fails = [f"{r['setting']}|prep={r['preparation']}" for r in R["C"] if not r["frontier"]["0.5"]["mean_share"] < 0.5]
    v["Z3-H8"] = {"failing": fails, "holds": not fails}
    oat = [r for r in R["D"] if not r["point"].startswith("lhs")]
    lhs = [r for r in R["D"] if r["point"].startswith("lhs")]
    oat_fail = [r["point"] for r in oat if not all(r["orderings"].values())]
    lhs_ok = sum(all(r["orderings"].values()) for r in lhs)
    v["Z3-H9"] = {"oat_failing": oat_fail, "lhs_passing": lhs_ok, "lhs_points": len(lhs),
                  "by_ordering": {o: {"oat": sum(r["orderings"][o] for r in oat), "lhs": sum(r["orderings"][o] for r in lhs)}
                                  for o in ("O1", "O2", "O3", "O4")},
                  "holds": not oat_fail and lhs_ok >= 0.9 * len(lhs)}
    return v, [k for k, x in v.items() if not x["holds"]]
