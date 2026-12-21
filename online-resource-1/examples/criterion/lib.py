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


def compile_chapter(delta, actions):
    # The new chapter rule (criterion) and, as its tool, the ontology bound to it. Both are
    # self-contained, so they can be carried by the governing event and recorded unchanged.
    context = {
        "ending": {"from": "epilogue", "select": "last", "default": None},
        "priority": {"from": "priority", "select": "last", "default": None},
        "played": {"from": "chapter", "select": "all"},
        "alc": {"from": "presence", "select": "all", "where": "x['agent'] == 'alcibiades'"},
    }
    word = "(ending['entry'] if OPENING == 'inherited' else '') if ending is not None else None"
    present = "len(alc) > 0 and alc[-1]['present']"
    criterion = {
        "abstraction": "chapter", "role": "criterion", "version": 2,
        "returns": "boolean", "total": True,
        "constants": {"ACTIONS": actions, "OPENING": delta["opening"]},
        "inputs": {"context": context, "candidate": {"name": "w", "type": "text"}},
        "body": {
            "present": present,
            "word": word,
            "result": "ending is not None and priority is not None and present and "
                      "((len(played) == 0 and w == word) or "
                      "(0 < len(played) <= len(ACTIONS) and w in ACTIONS and w not in played))",
        },
    }
    ontology = {
        "abstraction": "chapter", "role": "ontology", "version": 2,
        "partial": True, "returns": "text",
        "constants": {"ACTIONS": actions, "OPENING": delta["opening"]},
        "inputs": {"context": context},
        "body": {
            "present": present,
            "word": word,
            "ready": "[a for a in priority if a not in played] if priority is not None else []",
            "result": "None if ending is None or priority is None or not present else "
                      "(word if len(played) == 0 else (ready[0] if ready else None))",
        },
    }
    return [criterion, ontology]


def carried_ok(specs, delta, actions):
    # The governing event carries exactly the compilation of the declared delta. Z0 binds the
    # carried ontology to the carried criterion; that address is copied before comparing.
    expected = compile_chapter(delta, actions)
    if len(specs) != 2 or specs[0] != expected[0]:
        return False
    onto = {k: v for k, v in expected[1].items()}
    onto["criterion"] = specs[1].get("criterion")
    return specs[1] == onto


def aspasia_next(ending, priority, presence, played, acts, agreed, members, actions, mode, require):
    if ending is None or priority is None or not here(presence, "aspasia") or len(played) > 0:
        return None
    if last_kind(acts, "certificate") is None:
        return {"kind": "certificate", "certificate": certificate(ending, played, actions),
                "delta": None, "specifications": []}
    if last_kind(acts, "proposal") is None:
        delta = derive_delta(ending, mode)
        if delta is None:
            return None
        return {"kind": "proposal", "certificate": None, "delta": delta, "specifications": []}
    if last_kind(acts, "governing") is not None:
        return None
    delta = proposal_delta(acts)
    if require and (len(agreed_for(agreed, delta)) == 0 or not all_here(presence, members)):
        return None
    return {"kind": "governing", "certificate": None, "delta": delta,
            "specifications": compile_chapter(delta, actions)}


def aspasia_ok(w, ending, priority, presence, played, acts, agreed, members, actions, mode, require):
    if ending is None or priority is None or not here(presence, "aspasia") or len(played) > 0:
        return False
    if w["kind"] == "certificate":
        return (last_kind(acts, "certificate") is None and w["delta"] is None
                and w["certificate"] == certificate(ending, played, actions)
                and len(w["specifications"]) == 0)
    if w["kind"] == "proposal":
        return (last_kind(acts, "certificate") is not None and last_kind(acts, "proposal") is None
                and w["certificate"] is None and w["delta"] is not None
                and w["delta"] == derive_delta(ending, mode) and len(w["specifications"]) == 0)
    if w["kind"] == "governing":
        delta = proposal_delta(acts)
        if delta is None or last_kind(acts, "governing") is not None or w["delta"] != delta:
            return False
        if require and (len(agreed_for(agreed, delta)) == 0 or not all_here(presence, members)):
            return False
        return w["certificate"] is None and carried_ok(w["specifications"], delta, actions)
    return False


def consent_next(agent, authority, ending, presence, acts, mine, clock):
    if ending is None or not here(presence, agent):
        return None
    delta = proposal_delta(acts)
    if delta is None or len(consents_for(mine, delta)) > 0:
        return None
    return {"agent": agent, "authority": authority, "delta": delta, "clock": clock}


def consent_ok(w, agent, authority, ending, presence, played, acts, mine, clock, actions):
    delta = proposal_delta(acts)
    return (ending is not None and here(presence, agent) and delta is not None
            and w["agent"] == agent and w["authority"] == authority and w["delta"] == delta
            and w["clock"] == clock and len(consents_for(mine, delta)) == 0
            and member_ok(authority, delta, ending, acts, played, actions))


def consensus_value(presence, acts, consents, agreed, clock, members, authorities):
    delta = proposal_delta(acts)
    if delta is None or len(agreed_for(agreed, delta)) > 0:
        return None
    given = consents_for(consents, delta)
    agents = sorted(set([c["agent"] for c in given]))
    needed = sorted([m for m in members if authorities[m] != "creator"])
    if agents != needed or len(given) != len(needed) or not all_here(presence, members):
        return None
    return {
        "delta": delta,
        "members": members,
        "authorities": [authorities[m] for m in members],
        "consents": [{"agent": c["agent"], "authority": c["authority"], "clock": c["clock"]} for c in given],
        "present": [m for m in members if here(presence, m)],
        "clock": clock,
        "window": clock - min([c["clock"] for c in given]),
        "coalition": "+".join(members),
    }


def consensus_ok(w, ending, presence, played, acts, consents, agreed, clock, members, authorities, actions):
    # tau_Q = AND of the members' conditions, evaluated again on this one prefix (FUEE 8.1-8.2).
    expected = consensus_value(presence, acts, consents, agreed, clock, members, authorities)
    if expected is None or w != expected:
        return False
    ok = ending is not None and last_kind(acts, "certificate") is not None
    for m in members:
        if authorities[m] != "creator":
            ok = ok and member_ok(authorities[m], w["delta"], ending, acts, played, actions)
    return ok
