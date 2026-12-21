def ending_of(scores, said, inscription):
    return {
        "dance": "closed",
        "music": "Đurđevdan",
        "inscription": inscription,
        "silent": True,
        "entry": said[0],
        "last_order": scores[-1]["order"],
    }


def compile_ontology(edges, actions):
    # Only fixed action names enter program text. Evidence chooses the guards.
    body = {}
    for action in actions:
        checks = ["'" + action + "' not in played"]
        for first, second in edges:
            if second == action:
                checks.append("'" + first + "' in played")
        body["allow_" + action] = " and ".join(checks)
    cases = ["'" + action + "': allow_" + action for action in actions]
    body["allowed"] = "{" + ", ".join(cases) + "}"
    body["ready"] = "[a for a in priority if allowed[a]]"
    body["result"] = "ready[0] if ready else None"
    return {
        "abstraction": "chapter",
        "role": "ontology",
        "version": 2,
        "partial": True,
        "returns": "text",
        "inputs": {"context": {
            "priority": {"from": "priority", "select": "last"},
            "played": {"from": "chapter", "select": "all"},
        }},
        "body": body,
    }


def induce(scores, actions):
    # The first score supplies possible pairs. Each subsequent inversion removes a pair.
    pairs = [[a, b] for a in actions for b in actions if a != b]
    for score in scores:
        order = score["order"]
        pairs = [[a, b] for a, b in pairs if order.index(a) < order.index(b)]
    return {"precedence": pairs, "specifications": [compile_ontology(pairs, actions)]}


def authorized(scores, actions, proposal):
    # A separate tally checks necessity AND completeness, including omitted edges.
    if len(scores) < 2 or len(proposal["specifications"]) != 1:
        return False
    support = {}
    for score in scores:
        earlier = []
        for current in score["order"]:
            for previous in earlier:
                pair = (previous, current)
                support[pair] = support.get(pair, 0) + 1
            earlier.append(current)
    required = [[a, b] for a in actions for b in actions if support.get((a, b), 0) == len(scores)]
    if proposal["precedence"] != required:
        return False
    spec = proposal["specifications"][0]
    expected = compile_ontology(required, actions)
    # Z0 binds this address and checks that it is the active one under tau_root.
    expected["criterion"] = spec.get("criterion")
    return spec == expected
