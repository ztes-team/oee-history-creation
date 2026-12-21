def representation(words):
    # Infer classes of substitutable tokens. Use a compact schema only if
    # independent assignment within the classes generates EXACTLY the orbit.
    roles = []
    layout = []
    for i in range(len(words[0])):
        domain = sorted(set([w[i] for w in words]))
        if domain not in roles:
            roles.append(domain)
        layout.append(roles.index(domain))
    partition = sum([len(r) for r in roles]) == len(words[0])
    capacity = prod([prod(range(1, len(r) + 1)) for r in roles])
    if partition and capacity == len(words):
        return {"ROLES": roles, "LAYOUT": layout}
    # Dependencies survive. Keep the exact transition relation instead.
    moves = []
    for word in sorted(words):
        for i in range(len(word)):
            edge = [word[:i], word[i]]
            if edge not in moves:
                moves.append(edge)
    return {"MOVES": moves}


def new_chapter(words):
    data = representation(words)
    if "ROLES" in data:
        options = "ROLES[LAYOUT[len(played)]] if len(played) < len(LAYOUT) else []"
    else:
        options = "[a for prefix, a in MOVES if prefix == played]"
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
        "constants": data,
        "body": {
            "options": options,
            "ready": "[a for a in priority if a in options and a not in played]",
            "result": "ready[0] if ready else None",
        },
    }


def discover(scores, alphabet):
    # Infer one uniform transformation from the anchor to each other score.
    # No significance is assigned to a particular actor, position or pair.
    anchor = scores[0]["order"]
    maps = []
    for target in scores[1:]:
        relation = {anchor[i]: target["order"][i] for i in range(len(anchor))}
        maps.append([relation[x] for x in alphabet])
    # Each word has a witness (earlier word, transformation). The anchor is the root.
    words = [anchor]
    proof = [[-1, -1]]
    for i in range(prod(range(1, len(alphabet) + 1))):
        if i >= len(words):
            break
        for j in range(len(maps)):
            image = [maps[j][alphabet.index(x)] for x in words[i]]
            if image not in words:
                words.append(image)
                proof.append([i, j])
    return {"images": maps, "words": words, "proof": proof,
            "specifications": [new_chapter(words)]}


def certified(scores, alphabet, proposal):
    # Check evidence, reachability and closure, without running the proposal search.
    maps = proposal["images"]
    words = proposal["words"]
    proof = proposal["proof"]
    if len(scores) < 2 or len(maps) != len(scores) - 1 or not words:
        return False
    if len(words) != len(proof) or proof[0] != [-1, -1] or words[0] != scores[0]["order"]:
        return False
    if any(score["order"] not in words for score in scores):
        return False
    if any(sorted(w) != sorted(alphabet) for w in words):
        return False
    renamings = []
    for j in range(len(maps)):
        if sorted(maps[j]) != sorted(alphabet):
            return False
        rename = {alphabet[k]: maps[j][k] for k in range(len(alphabet))}
        if [rename[x] for x in words[0]] != scores[j + 1]["order"]:
            return False
        renamings.append(rename)
    for i in range(len(words)):
        if i > 0:
            if len(proof[i]) != 2 or words[i] in words[:i]:
                return False
            parent, via = proof[i]
            if not (0 <= parent < i and 0 <= via < len(renamings)):
                return False
            if [renamings[via][x] for x in words[parent]] != words[i]:
                return False
        for rename in renamings:
            if [rename[x] for x in words[i]] not in words:
                return False
    if len(proposal["specifications"]) != 1:
        return False
    spec = proposal["specifications"][0]
    expected = new_chapter(words)
    expected["criterion"] = spec.get("criterion")
    return spec == expected
