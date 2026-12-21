"""E1 oracle: the rules of DESIGN.md computed directly, independent of the ZTES code.

timeline() gives, for one schedule, the tick of every step, whether G* is reached and the cause of a
failure. exact() counts every start tuple of a cell; it uses numpy when it is installed and plain
Python otherwise (slow for small rho). Both read only the four starts and lengths.
"""
from itertools import product

T = 48
ORDER = ("aspasia", "pericles", "socrates", "alcibiades")
RHOS = (0.10, 0.20, 0.30, 0.45, 0.60, 0.80)
KS = (1, 2, 4, 8, 24)
KC = (1, 5)
BETAS = (0.0, 0.5, 1.0)
L_MIN = 2
ORDERS = 24            # the orders of the four actions that Socrates checks
ITEMS = 5              # the opening word and the four actions
CAUSES = ("pericles", "socrates", "alcibiades", "simultaneity", "execution")


def half_up(x):
    return int(x + 0.5)


def ceil_div(a, b):
    return -(-a // b)


def cells():
    return [(rho, k_s, k_c, beta) for rho in RHOS for k_s in KS for k_c in KC for beta in BETAS]


def cell_key(rho, k_s, k_c, beta):
    return f"rho={rho:.2f}|kS={k_s}|kC={k_c}|beta={beta:.1f}"


def lengths(rho, k_s, k_c, beta):
    l0 = half_up(rho * T)
    k = {"aspasia": 1, "pericles": 1, "socrates": k_s, "alcibiades": k_c}
    return {a: max(L_MIN, half_up(l0 * k[a] ** (-beta))) for a in ORDER}


def timeline(starts, lens, k_s, k_c):
    s = [starts[a] for a in ORDER]
    e = [starts[a] + lens[a] - 1 for a in ORDER]          # last tick of presence
    sA, sP, sS, sC = s
    eA, eP, eS, eC = e
    out = {"certificate": sA, "proposal": sA + 1, "goal": False, "cause": None}
    p = sA + 1                                             # lens >= 2, so Aspasia is present
    tP = max(sP, p + 1)
    i0 = max(sS, p + 1)
    v = ceil_div(ORDERS, k_s)
    tS = i0 + v
    tC = max(sC, p + 1)
    # each consent happens or not by its giver's presence alone; the cause is the first that fails
    if tP <= eP:
        out["consent_pericles"] = tP
    if tS <= eS:
        out["inquiry"] = [i0, i0 + v - 1]
        out["consent_socrates"] = tS
    if tC <= eC:
        out["consent_alcibiades"] = tC
    for cause, ok in (("pericles", tP <= eP), ("socrates", tS <= eS), ("alcibiades", tC <= eC)):
        if not ok:
            out["cause"] = cause
            return out
    tQ = max(max(tP, tS, tC) + 1, max(s))             # the first tick after the consents with all four present
    if tQ <= min(e):
        out["consensus"] = tQ
    if tQ + 1 > min(e):                                 # g needs all four in the next tick too
        out["cause"] = "simultaneity"
        return out
    out["governing"] = tQ + 1
    first, last = tQ + 2, tQ + 1 + ceil_div(ITEMS, k_c)
    if last > eC:
        out["cause"] = "execution"
        return out
    out["chapter"] = [first, last]
    out["goal"] = True
    return out


def _exact_python(lens, k_s, k_c):
    counts = dict.fromkeys(("goal",) + CAUSES, 0)
    ranges = [range(0, T - lens[a] + 1) for a in ORDER]
    total = 0
    for tup in product(*ranges):
        r = timeline(dict(zip(ORDER, tup)), lens, k_s, k_c)
        counts["goal" if r["goal"] else r["cause"]] += 1
        total += 1
    return counts, total


def _exact_numpy(lens, k_s, k_c):
    import numpy as np
    n = [T - lens[a] + 1 for a in ORDER]
    sA = np.arange(n[0], dtype=np.int32).reshape(-1, 1, 1, 1)
    sP = np.arange(n[1], dtype=np.int32).reshape(1, -1, 1, 1)
    sS = np.arange(n[2], dtype=np.int32).reshape(1, 1, -1, 1)
    sC = np.arange(n[3], dtype=np.int32).reshape(1, 1, 1, -1)
    eA, eP, eS, eC = sA + lens["aspasia"] - 1, sP + lens["pericles"] - 1, sS + lens["socrates"] - 1, sC + lens["alcibiades"] - 1
    shape = tuple(n)
    p = sA + 1
    tP = np.maximum(sP, p + 1)
    tS = np.maximum(sS, p + 1) + ceil_div(ORDERS, k_s)
    tC = np.maximum(sC, p + 1)
    okP = np.broadcast_to(tP <= eP, shape)
    okS = np.broadcast_to(tS <= eS, shape)
    okC = np.broadcast_to(tC <= eC, shape)
    tQ = np.maximum(np.maximum(np.maximum(tP, tS), tC) + 1, np.maximum(np.maximum(sA, sP), np.maximum(sS, sC)))
    hi = np.minimum(np.minimum(eA, eP), np.minimum(eS, eC))
    okQ = np.broadcast_to(tQ + 1 <= hi, shape)
    okE = np.broadcast_to(tQ + 1 + ceil_div(ITEMS, k_c) <= eC, shape)
    c_p = ~okP
    c_s = okP & ~okS
    c_c = okP & okS & ~okC
    c_q = okP & okS & okC & ~okQ
    c_e = okP & okS & okC & okQ & ~okE
    goal = okP & okS & okC & okQ & okE
    counts = {"goal": int(goal.sum()), "pericles": int(c_p.sum()), "socrates": int(c_s.sum()),
              "alcibiades": int(c_c.sum()), "simultaneity": int(c_q.sum()), "execution": int(c_e.sum())}
    return counts, int(np.prod(shape))


def exact(rho, k_s, k_c, beta, method="auto"):
    lens = lengths(rho, k_s, k_c, beta)
    if method == "auto":
        try:
            import numpy  # noqa: F401
            method = "numpy"
        except ImportError:
            method = "python"
    counts, total = (_exact_numpy if method == "numpy" else _exact_python)(lens, k_s, k_c)
    assert sum(counts.values()) == total
    return {"lengths": lens, "schedules": total, "counts": counts, "p_goal": [counts["goal"], total]}
