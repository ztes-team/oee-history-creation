def measurements(scores, domain):
    # For each slot, record on which words each past example witnesses a match.
    table = []
    for slot in range(len(domain[0])):
        row = []
        for s in scores:
            row.append([i for i in range(len(domain)) if domain[i][slot] == s["order"][slot]])
        table.append(row)
    return {"rows": table, "past": [domain.index(s["order"]) for s in scores]}


def feedback(trial, outcome, domain):
    k = domain.index(outcome)
    hits = [any(k in cell for cell in row) for row in trial["rows"]]
    return {"outcome": k, "hits": hits}


def quantify(terms):
    # Open predicates retain witness identities. E eliminates the witness.
    closed = []
    for slots, code, row in terms:
        merged = 0
        for mask in row:
            merged = merged | mask
        closed.append([slots, code + "E", [merged]])
    return closed


def combine(left, right, equal_size):
    # Commutative operators. No repeated slot within one tree.
    result = []
    for x, u, a in left:
        for y, v, b in right:
            if x & y or (equal_size and x >= y):
                continue
            result.append([x | y, u + v + "&", [a[i] & b[i] for i in range(len(a))]])
            result.append([x | y, u + v + "|", [a[i] | b[i] for i in range(len(a))]])
    return result


def grow(trial, assessment, digits, depth, policy):
    # A term is [set of slots as bits, postfix source, possible words per witness].
    target = 1 << assessment["outcome"]
    past = 0
    for i in trial["past"]:
        past = past | (1 << i)
    required = past | target
    atoms = []
    for j in range(len(trial["rows"])):
        masks = [sum([1 << i for i in cell]) for cell in trial["rows"][j]]
        atoms.append([1 << j, digits[j + 1], masks])
    opens = [[], atoms]
    closed = [[], quantify(atoms)]
    rounds = []
    optimum = []
    winners = []
    for size in range(1, depth + 1):
        if size > 1:
            raw = []
            complete = []
            for i in range(1, size // 2 + 1):
                j = size - i
                raw.extend(combine(opens[i], opens[j], i == j))
                complete.extend(combine(closed[i], closed[j], i == j))
            opens.append(raw)
            closed.append(quantify(raw) + complete)
        viable = 0
        for slots, code, result in closed[size]:
            mask = result[0]
            if (mask & required) != required or mask == required:
                continue
            viable += 1
            cost = [mask.bit_count(), len(code)]
            if policy == "shortest":
                cost = [len(code), mask.bit_count()]
            if not optimum or cost < optimum:
                optimum = cost
                winners = [code]
            elif cost == optimum:
                winners.append(code)
        rounds.append([size, len(closed[size]), viable])
        # A larger tree needs at least 2*(size+1) nodes. No admissible word
        # set can be smaller than all distinct observations plus one new word.
        if optimum and policy == "shortest" and optimum[0] < 2 * (size + 1):
            break
        if optimum and policy == "selective" and optimum[0] == required.bit_count() + 1 and optimum[1] < 2 * (size + 1):
            break
    return {"rounds": rounds, "cost": optimum, "best": sorted(winners)}


def chapter_for(words):
    # Generic executor. It never reads the training history.
    return {
        "abstraction": "chapter", "role": "ontology", "version": 2,
        "returns": "text", "partial": True, "constants": {"WORDS": words},
        "inputs": {"context": {
            "played": {"from": "chapter", "select": "all"},
            "priority": {"from": "priority", "select": "last"},
        }},
        "body": {
            "nexts": "[w[len(played)] for w in WORDS if len(played) < len(w) and w[:len(played)] == played]",
            "ready": "[x for x in priority if x in nexts]",
            "result": "ready[0] if ready else None",
        },
    }


def compile_method(code, digits, domain, library, schema):
    # Only generated syntax and trusted slot indices enter the source code.
    expr = []
    for t in code:
        if t in digits:
            sub = "[" + digits[digits.index(t) - 1] + "]"
            expr.append("w" + sub + " == s['order']" + sub)
        elif t == "E":
            expr.append("any(" + expr.pop() + " for s in scores)")
        else:
            rhs = expr.pop()
            lhs = expr.pop()
            op = " and " if t == "&" else " or "
            expr.append("(" + lhs + op + rhs + ")")
    return {
        "abstraction": "learn", "role": "ontology", "version": 2,
        "returns": schema, "partial": True, "library": library,
        "constants": {"DOMAIN": domain},
        "inputs": {"context": {
            "scores": {"from": "scene", "select": "all"},
            "revised": {"from": "learn", "select": "exists"},
            "bound": {"from": "priority", "select": "exists"},
        }},
        "body": {
            "words": "[w for w in DOMAIN if " + expr[0] + "]",
            "result": "{'words': words, 'specifications': [chapter_for(words)]} if not revised and not bound else None",
        },
    }


def invent(search, digits, domain, library, schema):
    if len(search["best"]) != 1:
        return {"code": "", "specifications": []}
    code = search["best"][0]
    return {"code": code, "specifications": [compile_method(code, digits, domain, library, schema)]}


def permitted(search, digits, domain, library, schema, candidate):
    if len(search["best"]) != 1:
        return candidate == {"code": "", "specifications": []}
    code = search["best"][0]
    if candidate["code"] != code or len(candidate["specifications"]) != 1:
        return False
    spec = candidate["specifications"][0]
    expected = compile_method(code, digits, domain, library, schema)
    expected["criterion"] = spec.get("criterion")
    return spec == expected


def interpret(code, digits, scores, word):
    # Independent evaluation of the admitted syntax on one fresh input.
    stack = []
    for t in code:
        if t in digits:
            index = digits.index(t) - 1
            stack.append([word[index] == s["order"][index] for s in scores])
        elif t == "E":
            stack.append([any(stack.pop())])
        else:
            right = stack.pop()
            left = stack.pop()
            if t == "&":
                stack.append([left[i] and right[i] for i in range(len(left))])
            else:
                stack.append([left[i] or right[i] for i in range(len(left))])
    return stack == [[True]]


def valid_chapter(code, digits, scores, domain, candidate):
    if not code or len(candidate["specifications"]) != 1:
        return False
    words = [w for w in domain if interpret(code, digits, scores, w)]
    if candidate["words"] != words or any(s["order"] not in words for s in scores):
        return False
    spec = candidate["specifications"][0]
    expected = chapter_for(words)
    expected["criterion"] = spec.get("criterion")
    return spec == expected
