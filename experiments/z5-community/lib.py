# Z5: Aspasia's quadrangle with foresight, preparation, transmission of competence through work,
# succession from a pool filled by Aspasia's teaching and by a community that renews itself, and
# chapters that enable pair works.
# Functions used by the specifications.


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


def foreseen(terms, t, roles):
    # By the announced terms: is every role held by a competent holder in tick t?
    ok = True
    for r in roles:
        held = False
        for x in terms:
            if x["role"] == r and x["competent"] and x["start"] <= t and t < x["start"] + x["length"]:
                held = True
        ok = ok and held
    return ok


def co_present_at(presence, terms, now, t, roles):
    # The record for ticks up to now; the announced terms beyond.
    if t <= now:
        return co_present(presence, t, roles)
    return foreseen(terms, t, roles)


def work_spec(kind, works):
    for w in works:
        if w[0] == kind:
            return w
    return None


def open_work(acts):
    # The work in progress, if any: its last act, or None. Each act carries the work's length.
    if len(acts) == 0:
        return None
    a = acts[-1]
    if a["op"] == "abandon":
        return None
    if a["step"] == a["length"] - 1:
        return None
    return a


def completed(acts):
    out = []
    for a in acts:
        if a["op"] != "abandon" and a["step"] == a["length"] - 1:
            out.append(a)
    return out


def preparation(acts):
    # Distinct kinds of pair work completed since the last completed transformation.
    kinds = []
    for a in completed(acts):
        if a["kind"] == "transformation":
            kinds = []
        elif a["kind"] != "teaching" and not (a["kind"] in kinds):
            kinds = kinds + [a["kind"]]
    return len(kinds)


def pool_count(acts, terms, candidates):
    # Candidates in the pool: completed teachings plus the community's candidates minus terms filled from it.
    n = len(candidates)
    for a in completed(acts):
        if a["kind"] == "teaching":
            n = n + 1
    for x in terms:
        if x["via_pool"]:
            n = n - 1
    return n


def due_count(presence, terms, now, roles, horizon_need):
    # Competent holders present now whose announced term ends within horizon_need ticks.
    last = {}
    for r in roles:
        last[r] = {}
    for p in presence:
        if p["tick"] <= now:
            last[p["role"]][p["holder"]] = p
    n = 0
    for r in roles:
        for h in last[r]:
            p = last[r][h]
            if p["present"] and p["competent"]:
                for x in terms:
                    if x["role"] == r and x["holder"] == h and x["start"] + x["length"] <= now + horizon_need:
                        n = n + 1
    return n


def founding_allowed(presence, terms, acts, now, u, roles):
    # A transformation may start in tick u outside the co-presence interval of the first window
    # only if an anticipation is recorded.
    trans = [a for a in completed(acts) if a["kind"] == "transformation"]
    if len(trans) == 0:
        return True
    for a in trans:
        if a["anticipation"]:
            return True
    ok = True
    for t in range(trans[0]["tick"], u + 1):
        ok = ok and co_present_at(presence, terms, now, t, roles)
    return ok


def next_assembly(presence, terms, acts, now, roles, foresight, horizon):
    # t*: the first tick in (now, now + foresight] in which the four are foreseen and a
    # transformation would be allowed; None if there is none.
    for u in range(now + 1, min(now + foresight, horizon - 1) + 1):
        if foreseen(terms, u, roles) and founding_allowed(presence, terms, acts, now, u, roles):
            return u
    return None


def act(op, work, kind, members, step, now, anticipation, basis, length, prep):
    return {"op": op, "work": work, "kind": kind, "members": members, "step": step, "tick": now,
            "anticipation": anticipation, "basis": basis, "length": length, "preparation": prep}


def quad_next(presence, terms, candidates, acts, now, roles, works, anticipation, foresight, prepare, horizon, teach, need_h, reserve):
    if now < 0:
        return None
    for a in acts:
        if a["tick"] == now:
            return None
    cur = open_work(acts)
    if cur is not None:
        if not all_present(presence, now, cur["members"], roles):
            return act("abandon", cur["work"], cur["kind"], cur["members"], cur["step"], now, False,
                       cur["basis"], cur["length"], cur["preparation"])
        step = cur["step"] + 1
        last = step == cur["length"] - 1
        return act("step", cur["work"], cur["kind"], cur["members"], step, now,
                   last and cur["kind"] == "transformation" and anticipation,
                   cur["basis"], cur["length"], cur["preparation"])
    if not all_present(presence, now, ["T"], roles):
        return None
    number = 0
    if len(acts) > 0:
        number = acts[-1]["work"] + 1
    n_done = len(completed(acts))
    trans = works[0]
    teaching = work_spec("teaching", works)
    if teach == "need-first" and all_present(presence, now, teaching[1], roles):
        if pool_count(acts, terms, candidates) < due_count(presence, terms, now, roles, need_h):
            return act("start", number, teaching[0], teaching[1], 0, now, False, n_done, teaching[2], 0)
    if all_present(presence, now, trans[1], roles) and founding_allowed(presence, terms, acts, now, now, roles):
        p = 0
        if prepare:
            p = preparation(acts)
        return act("start", number, trans[0], trans[1], 0, now, False, n_done, max(1, trans[2] - p), p)
    tstar = next_assembly(presence, terms, acts, now, roles, foresight, horizon)
    candidates = []
    if teach == "need" and pool_count(acts, terms, candidates) < due_count(presence, terms, now, roles, need_h):
        candidates = [teaching]
    if teach == "reserve" and pool_count(acts, terms, candidates) < reserve:
        candidates = [teaching]
    for spec in candidates + [x for x in works[1:] if x[0] != "teaching"]:
        if not all_present(presence, now, spec[1], roles):
            continue
        if tstar is None or now + spec[2] - 1 < tstar:
            return act("start", number, spec[0], spec[1], 0, now, False, n_done, spec[2], 0)
    return None


def quad_ok(w, presence, terms, candidates, acts, now, roles, works, anticipation, foresight, prepare, horizon, teach, need_h, reserve):
    # The criterion states each condition on its own; it then requires the policy's choice.
    if now < 0 or w["tick"] != now:
        return False
    for a in acts:
        if a["tick"] == now:
            return False
    spec = work_spec(w["kind"], works)
    if spec is None or w["members"] != spec[1]:
        return False
    cur = open_work(acts)
    if w["op"] == "abandon":
        return (cur is not None and w["work"] == cur["work"] and w["length"] == cur["length"]
                and not all_present(presence, now, spec[1], roles))
    if not all_present(presence, now, spec[1], roles):
        return False
    if w["op"] == "step":
        if cur is None or w["work"] != cur["work"] or w["step"] != cur["step"] + 1 or w["kind"] != cur["kind"]:
            return False
        if w["length"] != cur["length"] or w["preparation"] != cur["preparation"] or w["basis"] != cur["basis"]:
            return False
        last = w["step"] == w["length"] - 1
        return w["anticipation"] == (last and w["kind"] == "transformation" and anticipation)
    if w["op"] == "start":
        if cur is not None or w["step"] != 0 or w["anticipation"]:
            return False
        if w["basis"] != len(completed(acts)):
            return False
        if w["kind"] == "transformation":
            p = 0
            if prepare:
                p = preparation(acts)
            if w["preparation"] != p or w["length"] != max(1, spec[2] - p):
                return False
            if not founding_allowed(presence, terms, acts, now, now, roles):
                return False
        elif w["length"] != spec[2] or w["preparation"] != 0:
            return False
        return w == quad_next(presence, terms, candidates, acts, now, roles, works, anticipation, foresight, prepare, horizon, teach, need_h, reserve)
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


def enabled_flags(acts):
    # Chapters: a completed transformation opens a chapter whose content is one work of each pair
    # kind; a completed pair work is enabled if a chapter is open and its kind is not yet done in it.
    flags = []
    open_chapter = False
    content = []
    for a in completed(acts):
        if a["kind"] == "transformation":
            open_chapter = True
            content = []
            flags = flags + [True]
        elif a["kind"] == "teaching":
            flags = flags + [False]
        else:
            ok = open_chapter and not (a["kind"] in content)
            if ok:
                content = content + [a["kind"]]
            flags = flags + [ok]
    return flags


def dividend_next(acts, dividends, works, weights):
    done = completed(acts)
    if len(done) <= len(dividends):
        return None
    k = len(dividends)
    a = done[k]
    return {"work": a["work"], "kind": a["kind"], "members": a["members"],
            "equal": dividend(a["members"], [work_spec(a["kind"], works)], weights["equal"]),
            "control": dividend(a["members"], [work_spec(a["kind"], works)], weights["control"]),
            "super": dividend(a["members"], [work_spec(a["kind"], works)], weights["super"]),
            "enabled": enabled_flags(acts)[k]}


# ---- terms and presence: transmission of competence ----

def find_term(terms, role, holder):
    for x in terms:
        if x["role"] == role and x["holder"] == holder:
            return x
    return None


def took_part(acts, pred):
    # The predecessor took part in a completed work with Aspasia during his term.
    for a in completed(acts):
        if pred["role"] in a["members"] and pred["start"] <= a["tick"] and a["tick"] < pred["start"] + pred["length"]:
            return True
    return False


def term_ok(w, terms, candidates, acts, now, roles, foresight, mode):
    if now < 0 or w["tick"] != now or not (w["role"] in roles) or w["length"] <= 0:
        return False
    if find_term(terms, w["role"], w["holder"]) is not None:
        return False
    if w["predecessor"] < 0:
        return (w["after"] == -1 and w["competent"] and not w["via_pool"]
                and w["tick"] == max(0, w["start"] - foresight))
    pred = find_term(terms, w["role"], w["predecessor"])
    if pred is None:
        return False
    if w["after"] != pred["start"] + pred["length"] or w["start"] < w["after"]:
        return False
    if w["via_pool"]:
        if w["tick"] != w["after"] or pool_count(acts, terms, candidates) <= 0:
            return False
    else:
        due = max(0, w["start"] - foresight)
        if mode == "work":
            due = max(due, w["after"])
        if w["tick"] != due:
            return False
    expected = pred["competent"] and (w["lucky"] or (mode == "work" and took_part(acts, pred)))
    return w["competent"] == expected


def presence_ok(w, terms, now, roles):
    if now < 0 or w["tick"] != now or not (w["role"] in roles):
        return False
    x = find_term(terms, w["role"], w["holder"])
    if x is None or x["competent"] != w["competent"]:
        return False
    if w["present"]:
        return x["start"] == now
    return x["start"] + x["length"] == now


# ---- the community renews itself ----

def community_next(presence, candidates, acts, terms, now, roles, cycle, cap):
    if now < 0 or cycle <= 0:
        return None
    last = -1
    for c in candidates:
        if c["tick"] == now:
            return None
        last = c["tick"]
    n = 0
    for u in range(last + 1, now + 1):
        if role_state(presence, u, roles)["P"]:
            n = n + 1
    if n >= cycle and pool_count(acts, terms, candidates) < cap:
        return {"tick": now}
    return None


def community_ok(w, presence, candidates, acts, terms, now, roles, cycle, cap):
    if now < 0 or w["tick"] != now:
        return False
    return w == community_next(presence, candidates, acts, terms, now, roles, cycle, cap)
