def ending_of(scores, said, inscription):
    # John records what the criterion in force admits: Agathon's line if it was spoken, silence otherwise.
    entry = said[0] if said else ""
    return {
        "dance": "closed",
        "music": "Đurđevdan",
        "inscription": inscription,
        "silent": True,
        "entry": entry,
        "last_order": scores[-1]["order"],
    }


def here(presence, agent):
    # Presence is recorded: the last entry or departure of the agent decides.
    status = False
    for p in presence:
        if p["agent"] == agent:
            status = p["present"]
    return status


def all_here(presence, members):
    ok = True
    for m in members:
        ok = ok and here(presence, m)
    return ok


def first_word(delta, ending):
    # The opening word a chapter rule demands: the inherited word, or none (a rule without history).
    if delta["opening"] == "inherited":
        return ending["entry"]
    return ""


def goal_holds(word, order, ending, actions):
    # G*: the inherited word opens the new chapter and each action is performed exactly once.
    return (ending["entry"] != "" and word == ending["entry"]
            and len(order) == len(actions) and sorted(order) == sorted(actions))


def orders(actions):
    # All orders of the four actions, enumerated without recursion.
    out = []
    for a in actions:
        for b in actions:
            for c in actions:
                for d in actions:
                    o = [a, b, c, d]
                    if len(set(o)) == len(actions):
                        out.append(o)
    return out


def reachable(delta, ending, actions):
    # Is G* reachable under the chapter rule delta? Checked over all 24 orders.
    word = first_word(delta, ending)
    found = False
    for o in orders(actions):
        found = found or goal_holds(word, o, ending, actions)
    return found


def certificate(ending, played, actions):
    # Proposition 14 of the calculus: under chapter/criterion.v1 no event of the new chapter is
    # admissible after the last image, so the chapter lineage stays empty; G* needs the opening
    # word and all actions in that lineage. The certificate records the invariant and its data.
    return {
        "invariant": "chapter lineage empty under chapter/criterion.v1",
        "ending": ending["dance"],
        "chapter_events": len(played),
        "goal_needs": len(actions) + 1,
    }


def derive_delta(ending, mode):
    # From the anticipation recorded by John: the new chapter opens with the inherited word.
    # mode "none" is the destructive variant (H5): a rule that ignores the record.
    if mode == "inherited" and ending["entry"] != "":
        return {"opening": "inherited"}
    if mode == "none":
        return {"opening": "none"}
    return None


def last_kind(acts, kind):
    found = None
    for a in acts:
        if a["kind"] == kind:
            found = a
    return found


def proposal_delta(acts):
    p = last_kind(acts, "proposal")
    if p is None:
        return None
    return p["delta"]


def consents_for(consents, delta):
    return [c for c in consents if c["delta"] == delta]


def agreed_for(agreed, delta):
    return [a for a in agreed if a["delta"] == delta]


def political_ok(delta, ending):
    # Pericles: the community keeps its inherited word first.
    return ending["entry"] != "" and first_word(delta, ending) == ending["entry"]


def scientific_ok(delta, ending, acts, played, actions):
    # Socrates: the obstruction certificate holds over the record, and G* is reachable under delta.
    cert = last_kind(acts, "certificate")
    return (cert is not None and cert["certificate"] == certificate(ending, played, actions)
            and len(played) == 0 and reachable(delta, ending, actions))


def executable(delta, actions):
    # Alcibiades: the rule can be carried out with the four actions.
    return delta["opening"] in ["inherited", "none"] and len(set(actions)) == len(actions)


def ready(authority, inquiries, now, actions):
    # Socrates consents only after his inquiry has covered all 24 orders in earlier ticks.
    if "philosophical" not in authority.split("+"):
        return True
    covered = []
    last = -1
    for q in inquiries:
        for i in q["orders"]:
            if i not in covered:
                covered.append(i)
        if q["tick"] > last:
            last = q["tick"]
    return len(covered) == len(orders(actions)) and last < now


def member_ok(authority, delta, ending, acts, played, actions):
    ok = True
    for part in authority.split("+"):
        if part == "political":
            ok = ok and political_ok(delta, ending)
        elif part == "philosophical":
            ok = ok and scientific_ok(delta, ending, acts, played, actions)
        elif part == "instrument":
            ok = ok and executable(delta, actions)
        else:
            ok = False
    return ok


def governing_act(acts):
    return last_kind(acts, "governing")


def compile_chapter(delta, actions, k_c):
    # The new chapter rule and its ontology, carried by the governing event. In E1 every item
    # carries its tick: the first item comes after the tick of g, at most K_C items per tick,
    # and only while Alcibiades is present.
    context = {
        "ending": {"from": "epilogue", "select": "last", "default": None},
        "priority": {"from": "priority", "select": "last", "default": None},
        "played": {"from": "chapter", "select": "all"},
        "acts": {"from": "aspasia", "select": "all"},
        "now": {"from": "tick", "select": "last", "default": -1},
        "alc": {"from": "presence", "select": "all", "where": "x['agent'] == 'alcibiades'"},
    }
    word = "(ending['entry'] if OPENING == 'inherited' else '') if ending is not None else None"
    present = "len(alc) > 0 and alc[-1]['present']"
    after = "len([a for a in acts if a['kind'] == 'governing' and a['tick'] < now]) == 1"
    room = "len([p for p in played if p['tick'] == now]) < K_C"
    done = "[p['item'] for p in played]"
    item = {"record": {"item": "text", "tick": "integer"}}    # carried specifications are self-contained
    criterion = {
        "abstraction": "chapter", "role": "criterion", "version": 2,
        "returns": "boolean", "total": True,
        "constants": {"ACTIONS": actions, "OPENING": delta["opening"], "K_C": k_c},
        "inputs": {"context": context, "candidate": {"name": "w", "type": item}},
        "body": {
            "present": present,
            "word": word,
            "after": after,
            "room": room,
            "done": done,
            "result": "ending is not None and priority is not None and present and after and room and "
                      "w['tick'] == now and ((len(done) == 0 and w['item'] == word) or "
                      "(0 < len(done) <= len(ACTIONS) and w['item'] in ACTIONS and w['item'] not in done))",
        },
    }
    ontology = {
        "abstraction": "chapter", "role": "ontology", "version": 2,
        "partial": True, "returns": item,
        "constants": {"ACTIONS": actions, "OPENING": delta["opening"], "K_C": k_c},
        "inputs": {"context": context},
        "body": {
            "present": present,
            "word": word,
            "after": after,
            "room": room,
            "done": done,
            "ready": "[a for a in priority if a not in done] if priority is not None else []",
            "result": "None if ending is None or priority is None or not present or not after or not room else "
                      "({'item': word, 'tick': now} if len(done) == 0 else "
                      "({'item': ready[0], 'tick': now} if ready else None))",
        },
    }
    return [criterion, ontology]


def carried_ok(specs, delta, actions, k_c):
    # The governing event carries exactly the compilation of the declared delta. Z0 binds the
    # carried ontology to the carried criterion; that address is copied before comparing.
    expected = compile_chapter(delta, actions, k_c)
    if len(specs) != 2 or specs[0] != expected[0]:
        return False
    onto = {k: v for k, v in expected[1].items()}
    onto["criterion"] = specs[1].get("criterion")
    return specs[1] == onto


def aspasia_next(ending, priority, presence, played, acts, agreed, now, members, actions, mode, k_c):
    # One step per tick, each resting only on acts of earlier ticks.
    if ending is None or priority is None or now < 0 or not here(presence, "aspasia") or len(played) > 0:
        return None
    cert = last_kind(acts, "certificate")
    if cert is None:
        return {"kind": "certificate", "certificate": certificate(ending, played, actions),
                "delta": None, "specifications": [], "tick": now}
    prop = last_kind(acts, "proposal")
    if prop is None:
        delta = derive_delta(ending, mode)
        if delta is None or cert["tick"] >= now:
            return None
        return {"kind": "proposal", "certificate": None, "delta": delta, "specifications": [], "tick": now}
    if last_kind(acts, "governing") is not None:
        return None
    delta = prop["delta"]
    agreed_before = [a for a in agreed_for(agreed, delta) if a["tick"] < now]
    if len(agreed_before) == 0 or not all_here(presence, members):
        return None
    return {"kind": "governing", "certificate": None, "delta": delta,
            "specifications": compile_chapter(delta, actions, k_c), "tick": now}


def aspasia_ok(w, ending, priority, presence, played, acts, agreed, now, members, actions, mode, k_c):
    if ending is None or priority is None or now < 0 or not here(presence, "aspasia") or len(played) > 0:
        return False
    if w["tick"] != now:
        return False
    if w["kind"] == "certificate":
        return (last_kind(acts, "certificate") is None and w["delta"] is None
                and w["certificate"] == certificate(ending, played, actions)
                and len(w["specifications"]) == 0)
    if w["kind"] == "proposal":
        cert = last_kind(acts, "certificate")
        return (cert is not None and cert["tick"] < now and last_kind(acts, "proposal") is None
                and w["certificate"] is None and w["delta"] is not None
                and w["delta"] == derive_delta(ending, mode) and len(w["specifications"]) == 0)
    if w["kind"] == "governing":
        delta = proposal_delta(acts)
        if delta is None or last_kind(acts, "governing") is not None or w["delta"] != delta:
            return False
        agreed_before = [a for a in agreed_for(agreed, delta) if a["tick"] < now]
        if len(agreed_before) == 0 or not all_here(presence, members):
            return False
        return w["certificate"] is None and carried_ok(w["specifications"], delta, actions, k_c)
    return False


def proposal_before(acts, now):
    p = last_kind(acts, "proposal")
    if p is None or p["tick"] >= now:
        return None
    return p["delta"]


def inquiry_next(ending, presence, acts, inquiries, now, actions, k_s):
    # Socrates checks, k_s orders per tick, that G* is reached under the proposed rule.
    if ending is None or now < 0 or not here(presence, "socrates"):
        return None
    delta = proposal_before(acts, now)
    if delta is None:
        return None
    covered = []
    for q in inquiries:
        if q["tick"] == now:
            return None
        for i in q["orders"]:
            covered.append(i)
    batch = []
    for i in range(len(orders(actions))):
        if i not in covered and len(batch) < k_s:
            batch.append(i)
    if len(batch) == 0:
        return None
    return {"orders": batch, "tick": now}


def inquiry_ok(w, ending, presence, acts, inquiries, now, actions, k_s):
    expected = inquiry_next(ending, presence, acts, inquiries, now, actions, k_s)
    if expected is None or w != expected:
        return False
    delta = proposal_before(acts, now)
    word = first_word(delta, ending)
    table = orders(actions)
    ok = True
    for i in w["orders"]:
        ok = ok and goal_holds(word, table[i], ending, actions)
    return ok


def consent_next(agent, authority, ending, presence, acts, mine, inquiries, now, actions):
    if ending is None or now < 0 or not here(presence, agent):
        return None
    delta = proposal_before(acts, now)
    if delta is None or len(consents_for(mine, delta)) > 0:
        return None
    if not ready(authority, inquiries, now, actions):
        return None
    return {"agent": agent, "authority": authority, "delta": delta, "tick": now}


def consent_ok(w, agent, authority, ending, presence, played, acts, mine, inquiries, now, actions):
    delta = proposal_before(acts, now)
    return (ending is not None and here(presence, agent) and delta is not None
            and w["agent"] == agent and w["authority"] == authority and w["delta"] == delta
            and w["tick"] == now and len(consents_for(mine, delta)) == 0
            and ready(authority, inquiries, now, actions)
            and member_ok(authority, delta, ending, acts, played, actions))


def consensus_value(presence, acts, consents, agreed, now, members, authorities):
    # tau_Q over one prefix: every consent from an earlier tick, all members present now.
    delta = proposal_delta(acts)
    if delta is None or now < 0 or len(agreed_for(agreed, delta)) > 0:
        return None
    given = [c for c in consents_for(consents, delta) if c["tick"] < now]
    agents = sorted(set([c["agent"] for c in given]))
    needed = sorted([m for m in members if authorities[m] != "creator"])
    if agents != needed or len(given) != len(needed) or not all_here(presence, members):
        return None
    return {
        "delta": delta,
        "members": members,
        "authorities": [authorities[m] for m in members],
        "consents": [{"agent": c["agent"], "authority": c["authority"], "tick": c["tick"]} for c in given],
        "present": [m for m in members if here(presence, m)],
        "tick": now,
        "window": now - min([c["tick"] for c in given]),
        "coalition": "+".join(members),
    }


def consensus_ok(w, ending, presence, played, acts, consents, agreed, now, members, authorities, actions):
    expected = consensus_value(presence, acts, consents, agreed, now, members, authorities)
    if expected is None or w != expected:
        return False
    ok = ending is not None and last_kind(acts, "certificate") is not None
    for m in members:
        if authorities[m] != "creator":
            ok = ok and member_ok(authorities[m], w["delta"], ending, acts, played, actions)
    return ok
