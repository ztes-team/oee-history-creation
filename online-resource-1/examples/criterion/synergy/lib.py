def coalition_key(members):
    if len(members) == 0:
        return "-"
    return "+".join(members)


def subsets(agents):
    # Every coalition of the agents, each in the agents' order.
    out = []
    for mask in range(2 ** len(agents)):
        out.append([agents[i] for i in range(len(agents)) if (mask // (2 ** i)) % 2 == 1])
    return out


def mobius(values, agents):
    # Harsanyi dividends: the Mobius inversion of the coalition values (Harsanyi 1963).
    m = {}
    for t in subsets(agents):
        total = 0
        for s in subsets(t):
            sign = 1 if (len(t) - len(s)) % 2 == 0 else -1
            total = total + sign * values[coalition_key(s)]
        m[coalition_key(t)] = total
    return m


def interaction(m, agents, t):
    # The interaction index of Grabisch and Roubens (1999): I(T) = sum over B outside T of m(T u B)/(|B|+1).
    rest = [a for a in agents if a not in t]
    total = Fraction(0)
    for b in subsets(rest):
        u = [a for a in agents if a in t or a in b]
        total = total + Fraction(m[coalition_key(u)], len(b) + 1)
    return total


def frac(x):
    return [x.numerator, x.denominator]


def measure(values, agents):
    m = mobius(values, agents)
    full = coalition_key(agents)
    n = len(agents)
    return {
        "v": {k: values[k] for k in sorted(values)},
        "dividends": {k: m[k] for k in sorted(m) if m[k] != 0},
        "interaction_Q": frac(interaction(m, agents, agents)),
        "shapley": {a: frac(interaction(m, agents, [a])) for a in agents},
        "pairs": {coalition_key([agents[i], agents[j]]): frac(interaction(m, agents, [agents[i], agents[j]]))
                  for i in range(n) for j in range(i + 1, n)},
        "share": frac(Fraction(m[full], values[full])) if values[full] != 0 else [0, 1],
    }


def synergy_of(runs, agents):
    out = {}
    for h in sorted(set([r["history"] for r in runs])):
        mine = [r for r in runs if r["history"] == h]
        n_a = {coalition_key(r["coalition"]): r["n_A"] for r in mine}
        goal = {coalition_key(r["coalition"]): (1 if r["goal"] else 0) for r in mine}
        if len(n_a) != 2 ** len(agents):
            return None
        out[h] = {"n_A": measure(n_a, agents), "goal": measure(goal, agents)}
    return out


def run_ok(w, runs, agents, segment):
    # One recorded run: a coalition in the agents' order, recorded once per history, with n_A
    # recomputed from its profile over the segment of the second process.
    ordered = [a for a in agents if a in w["coalition"]]
    seen = [r for r in runs if r["history"] == w["history"] and r["coalition"] == w["coalition"]]
    counted = sum([r["A"] for r in w["profile"] if r["abstraction"] in segment])
    return (w["history"] in ["A", "B"] and w["coalition"] == ordered and len(seen) == 0
            and w["n_A"] == counted and len(w["record"]) == 64)
