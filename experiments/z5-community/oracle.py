"""Z5 oracle: the rules of DESIGN.md computed directly, independent of the ZTES code.

simulate() is Z4's run with one addition: the community trains candidates on its own, one for every
c ticks of competent presence of P, while the pool holds fewer than 3. Z4's oracle is loaded for the
reproduction check. Plain Python, no packages.
"""
from fractions import Fraction
import hashlib
import importlib.util
import math
from pathlib import Path
import random

_here = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("z4oracle", _here.parent / "z4-succession-valuation" / "oracle.py")
z4 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(z4)
z3 = z4.z3
z1 = z3.z1

T, ROLES, BIT, ALL = z1.T, z1.ROLES, z1.BIT, z1.ALL
PAIRS = z3.PAIRS
CONFIG = dict(z1.CONFIG)
CONFIG["teaching"] = ("T", "P")
LENGTH = dict(z3.lengths(z3.BASE))
LENGTH["teaching"] = 3
RULES = ("K1", "K2", "K3")
EPS = (Fraction(0), Fraction(1, 2), Fraction(1))
POLICIES = ("none", "need-first")
RATES = (0, 10, 5)
CAP = 3
CAPACITY = z3.CAPACITY
SETTINGS = z3.SETTINGS
NEED_H, RESERVE, K3_WINDOW = 10, 2, 10
N = 10000
FULL = ("T", "P", "F", "I")


def need_of(kind):
    return sum(BIT[r] for r in CONFIG[kind])


def model_a(pi0, rate, teach, cap):
    h, prep = CAPACITY[cap]
    return {"pi": pi0, "kappa": 1.0, "A": True, "mode": "work", "kappa0": 0.0, "teach": teach, "h": h, "prep": prep,
            "community": rate}


def model_b(setting, cap):
    pi, kappa, A = SETTINGS[setting]
    h, prep = CAPACITY[cap]
    return {"pi": pi, "kappa": kappa, "A": A, "mode": "exo", "kappa0": None, "teach": "none", "h": h, "prep": prep}


def seed_of(model, i):
    return z1.seed_of((model["pi"], model["kappa"] if model["mode"] == "exo" else 1.0, model["A"]), i)


def draw(model, i):
    seed = seed_of(model, i)
    rng = random.Random(seed)
    return seed, {r: z3.lineage(rng, model["pi"], z3.BASE) for r in ROLES}


def pool_rng(seed, role):
    return random.Random(int(hashlib.sha256(f"Z4|pool|{seed}|{role}".encode()).hexdigest()[:12], 16))


def simulate(model, seed, lin, coalition=FULL):
    h, prep, A, mode, teach = model["h"], model["prep"], model["A"], model["mode"], model["teach"]
    thr = model["kappa"] if mode == "exo" else model["kappa0"]
    holders, plan = [], []

    def make(role, k, start, length, u, pred, via_pool):
        hd = {"role": role, "id": k, "start": start, "length": length, "end": start + length, "u": u,
              "pred": pred, "comp": None, "worked": False, "via_pool": via_pool, "last": False, "announced": False}
        if pred is None or mode == "exo" and not via_pool:
            hd["ann"] = max(0, start - h)
        elif via_pool:
            hd["ann"] = pred["end"]
        else:
            hd["ann"] = max(0, start - h, pred["end"])
        holders.append(hd)
        return hd

    for r in ROLES:
        if r not in coalition:
            continue
        prev = None
        for k, x in enumerate(lin[r]):
            prev = make(r, k, x["start"], x["length"], x["u"], prev, False)
        prev["last"] = True
    pools = {r: pool_rng(seed, r) for r in ROLES}
    pool, pool_used, next_id = 0, 0, {r: len(lin[r]) for r in ROLES}
    rate, counter, candidates = model.get("community", 0), 0, []

    def decide(hd):
        if hd["comp"] is None:
            p = hd["pred"]
            if p is None:
                hd["comp"] = True
            else:
                hd["comp"] = decide(p) and (hd["u"] < thr or (mode == "work" and p["worked"]))
        return hd["comp"]

    m = [0] * T
    works, current = [], None
    first_end, cont, anticipated = None, False, False
    prepared = set()
    waiting = n_teach = 0
    for t in range(T):
        for r in ROLES:                                   # departures in role order: the pool may fill the lineage
            for hd in [x for x in holders if x["role"] == r and x["end"] == t and x["last"]]:
                hd["last"] = False
                rp = pools[r]
                gap, l2, u = rp.randint(0, 10), rp.randint(20, 40), rp.random()
                if t + gap >= T or pool == 0:
                    continue
                pool -= 1
                pool_used += 1
                new = make(r, next_id[r], t + gap, l2, u, hd, True)
                next_id[r] += 1
                new["last"] = True
        for hd in sorted((x for x in holders if x["ann"] == t and not x["announced"]), key=lambda x: (ROLES.index(x["role"]), x["id"])):
            hd["announced"] = True
            decide(hd)
            plan.append(hd)
        v = 0
        for hd in holders:
            if hd["start"] <= t < hd["end"] and decide(hd):
                v |= BIT[hd["role"]]
        m[t] = v
        if first_end is not None and cont and m[t] != ALL:
            cont = False
        if rate and m[t] & BIT["P"]:                     # the community's own teaching
            counter += 1
        if rate and counter >= rate and pool < CAP:
            pool += 1
            counter = 0
            candidates.append(t)
        announced = [x for x in holders if x["announced"]]
        if current is not None:
            kind, start, length, p = current
            if m[t] & need_of(kind) != need_of(kind):
                works.append({"kind": kind, "start": start, "end": t, "status": "abandoned", "length": length, "preparation": p})
                current = None
                continue
            if t == start + length - 1:
                current = None
                for hd in holders:
                    if hd["role"] in CONFIG[kind] and hd["start"] <= t < hd["end"] and hd["comp"]:
                        hd["worked"] = True
                if kind == "transformation":
                    if first_end is None:
                        first_end, cont = t, True
                    if A:
                        anticipated = True
                    prepared = set()
                elif kind == "teaching":
                    pool += 1
                    n_teach += 1
                else:
                    prepared.add(kind)
                works.append({"kind": kind, "start": start, "end": t, "status": "completed", "length": length, "preparation": p})
            continue
        if not m[t] & BIT["T"]:
            continue
        if teach == "need-first" and m[t] & need_of("teaching") == need_of("teaching"):
            due = sum(1 for x in holders if x["start"] <= t < x["end"] and x["comp"] and x["end"] <= t + NEED_H)
            if pool < due:
                current = ("teaching", t, LENGTH["teaching"], 0)
                continue
        if m[t] == ALL and (first_end is None or anticipated or cont):
            p = len(prepared) if prep else 0
            current = ("transformation", t, max(1, LENGTH["transformation"] - p), p)
            continue
        tstar = None
        if first_end is None or anticipated or cont:
            for u in range(t + 1, min(t + h, T - 1) + 1):
                f = 0
                for x in announced:
                    if x["start"] <= u < x["end"] and x["comp"]:
                        f |= BIT[x["role"]]
                if f != ALL:
                    if first_end is not None and not anticipated:
                        break
                    continue
                tstar = u
                break
        kinds = []
        if teach == "need":
            due = sum(1 for x in holders if x["start"] <= t < x["end"] and x["comp"] and x["end"] <= t + NEED_H)
            if pool < due:
                kinds.append("teaching")
        elif teach == "reserve" and pool < RESERVE:
            kinds.append("teaching")
        kinds += list(PAIRS)
        some = False
        for kind in kinds:
            if m[t] & need_of(kind) != need_of(kind):
                continue
            some = True
            if tstar is None or t + LENGTH[kind] - 1 < tstar:
                current = (kind, t, LENGTH[kind], 0)
                break
        if current is None and some:
            waiting += 1
    if current is not None:
        works.append({"kind": current[0], "start": current[1], "end": T - 1, "status": "cut", "length": current[2], "preparation": current[3]})
    out = summarize(m, works, waiting, holders, plan, n_teach, pool_used, thr)
    out["candidates"] = candidates
    return out


def enablement(works):
    """Per content rule, (enabled incl. transformations, unenabled) among completed works, teaching excluded."""
    out = {}
    for rule in RULES:
        en = un = 0
        opened, content, any_chapter = None, set(), False
        for w in works:
            if w["status"] != "completed" or w["kind"] == "teaching":
                continue
            if w["kind"] == "transformation":
                en += 1
                opened, content, any_chapter = w["end"], set(), True
                continue
            if rule == "K2":
                ok = any_chapter
            elif rule == "K1":
                ok = any_chapter and w["kind"] not in content
            else:
                ok = any_chapter and w["kind"] not in content and w["end"] - opened <= K3_WINDOW
            if ok:
                content.add(w["kind"])
                en += 1
            else:
                un += 1
        out[rule] = (en, un)
    return out


def summarize(m, works, waiting, holders, plan, n_teach, pool_used, thr):
    ivs = z1.intervals(m)
    done = [w for w in works if w["status"] == "completed"]
    trans = [w for w in done if w["kind"] == "transformation"]
    windows = {}
    for w in trans:
        k = z1.interval_of(ivs, w["start"])
        a, b = windows.get(k, (w["start"], w["end"]))
        windows[k] = (min(a, w["start"]), max(b, w["end"]))
    win = [list(windows[k]) for k in sorted(windows)]
    succ = [hd for hd in holders if hd["pred"] is not None and hd["pred"]["comp"]]
    return {"works": works, "mask": m, "windows": win, "n_windows": len(win),
            "duration": (win[-1][1] - win[0][0] + 1) if win else 0, "founding": bool(win),
            "nT": len(trans), "nP": sum(1 for w in done if w["kind"] in PAIRS), "n_teach": n_teach,
            "pool_used": pool_used, "waiting": waiting, "values": enablement(works),
            "successions": len(succ), "inherited": sum(1 for hd in succ if hd["comp"]),
            "plan": [{"role": x["role"], "id": x["id"], "start": x["start"], "length": x["length"], "ann": x["ann"],
                      "after": x["pred"]["end"] if x["pred"] else -1, "predecessor": x["pred"]["id"] if x["pred"] else -1,
                      "lucky": True if x["pred"] is None else bool(x["u"] < thr),
                      "via_pool": x["via_pool"], "competent": x["comp"]} for x in plan]}


def reproduces_z4(model, i, r):
    zm = z4.model_a(model["pi"], model["teach"], "full" if model["prep"] else "z1")
    seed, lin = z4.draw(zm, i)
    z = z4.simulate(zm, seed, lin)
    return (z["works"] == r["works"] and z["windows"] == r["windows"] and z["values"] == r["values"]
            and z["pool_used"] == r["pool_used"] and z["plan"] == r["plan"])


def mean(xs):
    xs = list(xs)
    return math.fsum(float(x) for x in xs) / len(xs) if xs else None


def condition(task):
    part, key = task
    model = model_a(*key)
    coal = z3.coalitions_with_T(FULL)
    acc = {"founding": 0, "dur50": 0, "duration": [], "sigma": [], "share": [], "teach": [], "pool": [],
           "succ": 0, "inh": 0, "nT": [], "cand": []}
    men = {k: [] for k in RULES}
    mun = {k: [] for k in RULES}
    ven = {k: [] for k in RULES}
    vun = {k: [] for k in RULES}
    viol = {"H0": 0, "H1": 0}
    for i in range(N):
        seed, lin = draw(model, i)
        runs = {S: simulate(model, seed, lin, S) for S in coal}
        r = runs[FULL]
        if key[1] == 0 and not reproduces_z4(model, i, r):
            viol["H0"] += 1
        sign = {S: (-1) ** (4 - len(S)) for S in coal}
        for k in RULES:
            e = sum(sign[S] * runs[S]["values"][k][0] for S in coal)
            u = sum(sign[S] * runs[S]["values"][k][1] for S in coal)
            if any(runs[S]["values"][k][0] for S in coal if S != FULL) or e != r["values"][k][0]:
                viol["H1"] += 1
            men[k].append(e); mun[k].append(u)
            ven[k].append(r["values"][k][0]); vun[k].append(r["values"][k][1])
        acc["founding"] += r["founding"]; acc["dur50"] += r["duration"] >= 50
        if r["founding"]:
            acc["duration"].append(r["duration"])
        acc["sigma"].append(Fraction(r["nT"] + r["nP"], 4)); acc["nT"].append(r["nT"])
        if r["nT"] + r["nP"]:
            acc["share"].append(Fraction(r["nT"], r["nT"] + r["nP"]))
        acc["teach"].append(r["n_teach"]); acc["pool"].append(r["pool_used"]); acc["cand"].append(len(r["candidates"]))
        acc["succ"] += r["successions"]; acc["inh"] += r["inherited"]
    d = sorted(acc["duration"])
    return {"part": part, "key": list(key), "n": N, "p_founding": acc["founding"] / N, "p_duration_50": acc["dur50"] / N,
            "duration": {"median": d[len(d) // 2], "q90": d[9 * len(d) // 10]} if d else None,
            "mean_sigma": mean(acc["sigma"]), "mean_share": mean(acc["share"]), "mean_nT": mean(acc["nT"]),
            "mean_teachings": mean(acc["teach"]), "mean_pool_successions": mean(acc["pool"]),
            "mean_community_candidates": mean(acc["cand"]),
            "inheritance_rate": acc["inh"] / acc["succ"] if acc["succ"] else None,
            "m": {k: {"en": mean(men[k]) / 4, "un": mean(mun[k]) / 4} for k in RULES},
            "v": {k: {"en": mean(ven[k]) / 4, "un": mean(vun[k]) / 4} for k in RULES},
            "violations": viol}


def tasks():
    return [("A", (pi0, c, t, cap)) for pi0 in (0.0, 0.5, 1.0) for c in RATES for t in POLICIES for cap in CAPACITY]


def m_at(r, rule, eps):
    return r["m"][rule]["en"] + float(eps) * r["m"][rule]["un"]


def threshold(full, z1r, rule):
    de = full["m"][rule]["en"] - z1r["m"][rule]["en"]
    du = full["m"][rule]["un"] - z1r["m"][rule]["un"]
    if de >= 0 and de + du >= 0:
        return "always"
    if de <= 0 and de + du <= 0:
        return "never"
    return -de / du


def ge(x, y, kind):
    return x >= y - (0.01 if kind == "p" else 0.01 * abs(y))


def hypotheses(results):
    R = {tuple(r["key"]): r for r in results}
    out = {}
    h0 = sum(r["violations"]["H0"] for r in results)
    out["Z5-H0"] = {"runs_differing_from_z4": h0, "holds": h0 == 0}
    h1 = sum(r["violations"]["H1"] for r in results)
    out["Z5-H1"] = {"violations": h1, "holds": h1 == 0}
    f = [c for c in CAPACITY if not R[(0.0, 5, "none", c)]["p_duration_50"] >= 0.5 * R[(1.0, 0, "none", c)]["p_duration_50"]]
    out["Z5-H2"] = {"p_dur50": {c: [R[(0.0, 5, "none", c)]["p_duration_50"], R[(1.0, 0, "none", c)]["p_duration_50"]] for c in CAPACITY},
                    "failing": f, "holds": not f}
    f = [c for c in CAPACITY if not R[(0.0, 5, "none", c)]["p_duration_50"] > R[(0.0, 10, "none", c)]["p_duration_50"]]
    out["Z5-H3"] = {"failing": f, "holds": not f}
    f = [c for c in CAPACITY if not m_at(R[(0.0, 5, "none", c)], "K1", 0) > m_at(R[(0.0, 0, "need-first", c)], "K1", 0)]
    out["Z5-H4"] = {"failing": f, "holds": not f}
    f = [f"{pi0}|{c}" for pi0 in (0.0, 0.5, 1.0) for c in CAPACITY
         if not R[(pi0, 5, "need-first", c)]["mean_sigma"] < R[(pi0, 5, "none", c)]["mean_sigma"]]
    out["Z5-H5"] = {"failing": f, "holds": not f}
    thresholds = {"|".join(str(v) for v in k[:-1]): {rule: threshold(R[k[:-1] + ("full",)], R[k[:-1] + ("z1",)], rule) for rule in RULES}
                  for k in R if k[-1] == "full"}
    return out, [k for k, v in out.items() if not v["holds"]], thresholds
