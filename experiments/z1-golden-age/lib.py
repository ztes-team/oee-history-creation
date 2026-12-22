# Z1: Aspasia's quadrangle as one abstraction over ticks. Functions used by the specifications.


def role_state(presence, now, roles):
    # For every role: is a competent holder present in tick `now`? Each holder's last event counts.
    last = {}
    for r in roles:
        last[r] = {}
    for p in presence:
        if p["tick"] <= now:
            last[p["role"]][p["holder"]] = p
    state = {}
    for r in roles:
        state[r] = False
        for h in last[r]:
            p = last[r][h]
            if p["present"] and p["competent"]:
                state[r] = True
    return state


def all_present(presence, now, members, roles):
    state = role_state(presence, now, roles)
    ok = True
    for r in members:
        ok = ok and state[r]
    return ok


def co_present(presence, t, roles):
    return all_present(presence, t, roles, roles)


def same_interval(presence, a, b, roles):
    # Ticks a <= b lie in one co-presence interval: all four present at every tick between them.
    ok = True
    for t in range(a, b + 1):
        ok = ok and co_present(presence, t, roles)
    return ok


def work_spec(kind, works):
    for w in works:
        if w[0] == kind:
            return w
    return None


def open_work(acts, works):
    # The work in progress, if any: its last act, or None.
    if len(acts) == 0:
        return None
    a = acts[-1]
    if a["op"] == "abandon":
        return None
    spec = work_spec(a["kind"], works)
    if a["step"] == spec[2] - 1:
        return None
    return a


def completed(acts, works):
    out = []
    for a in acts:
        if a["op"] != "abandon":
            spec = work_spec(a["kind"], works)
            if a["step"] == spec[2] - 1:
                out.append(a)
    return out


def founding_allowed(presence, acts, now, roles, works):
    # A transformation may start outside the co-presence interval of the first window only if an
    # anticipation is recorded.
    trans = [a for a in completed(acts, works) if a["kind"] == "transformation"]
    if len(trans) == 0:
        return True
    for a in trans:
        if a["anticipation"]:
            return True
    return same_interval(presence, trans[0]["tick"], now, roles)


def quad_next(presence, acts, now, roles, works, anticipation):
    if now < 0:
        return None
    for a in acts:
        if a["tick"] == now:
            return None
    cur = open_work(acts, works)
    n_done = len(completed(acts, works))
    if cur is not None:
        spec = work_spec(cur["kind"], works)
        if not all_present(presence, now, spec[1], roles):
            return {"op": "abandon", "work": cur["work"], "kind": cur["kind"], "members": spec[1],
                    "step": cur["step"], "tick": now, "anticipation": False, "basis": cur["basis"]}
        step = cur["step"] + 1
        last = step == spec[2] - 1
        return {"op": "step", "work": cur["work"], "kind": cur["kind"], "members": spec[1], "step": step,
                "tick": now, "anticipation": last and cur["kind"] == "transformation" and anticipation,
                "basis": cur["basis"]}
    if not all_present(presence, now, ["T"], roles):
        return None
    for spec in works:
        if not all_present(presence, now, spec[1], roles):
            continue
        if spec[0] == "transformation" and not founding_allowed(presence, acts, now, roles, works):
            continue
        number = 0
        if len(acts) > 0:
            number = acts[-1]["work"] + 1
        return {"op": "start", "work": number, "kind": spec[0], "members": spec[1], "step": 0,
                "tick": now, "anticipation": False, "basis": n_done}
    return None


def quad_ok(w, presence, acts, now, roles, works, anticipation):
    # The criterion states each condition on its own; it then requires the policy's choice.
    if now < 0 or w["tick"] != now:
        return False
    for a in acts:
        if a["tick"] == now:
            return False
    spec = work_spec(w["kind"], works)
    if spec is None or w["members"] != spec[1]:
        return False
    cur = open_work(acts, works)
    if w["op"] == "abandon":
        return cur is not None and w["work"] == cur["work"] and not all_present(presence, now, spec[1], roles)
    if not all_present(presence, now, spec[1], roles):
        return False
    if w["op"] == "step":
        if cur is None or w["work"] != cur["work"] or w["step"] != cur["step"] + 1 or w["kind"] != cur["kind"]:
            return False
        last = w["step"] == spec[2] - 1
        return w["anticipation"] == (last and w["kind"] == "transformation" and anticipation) and w["basis"] == cur["basis"]
    if w["op"] == "start":
        if cur is not None or w["step"] != 0 or w["anticipation"]:
            return False
        if w["basis"] != len(completed(acts, works)):
            return False
        if w["kind"] == "transformation" and not founding_allowed(presence, acts, now, roles, works):
            return False
        return w == quad_next(presence, acts, now, roles, works, anticipation)
    return False


def value(coalition, works, weights):
    # v(S): the weights of the goals whose configuration S contains.
    v = 0
    for spec in works:
        inside = True
        for r in spec[1]:
            inside = inside and r in coalition
        if inside:
            v = v + weights[spec[0]]
    return v


def subsets(members):
    out = [[]]
    for r in members:
        out = out + [s + [r] for s in out]
    return out


def dividend(members, works, weights):
    # Harsanyi dividend of the configuration: Moebius inversion of v over its subsets.
    m = 0
    for s in subsets(members):
        sign = 1
        if (len(members) - len(s)) % 2 == 1:
            sign = -1
        m = m + sign * value(s, works, weights)
    return m


def dividend_next(acts, dividends, works, weights):
    done = completed(acts, works)
    if len(done) <= len(dividends):
        return None
    a = done[len(dividends)]
    return {"work": a["work"], "kind": a["kind"], "members": a["members"],
            "equal": dividend(a["members"], works, weights["equal"]),
            "control": dividend(a["members"], works, weights["control"])}
