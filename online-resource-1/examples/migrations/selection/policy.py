def forecast(scores, actions, universe):
    # Execute both registered learning methods on the same observed prefix.
    edges = induce(scores, actions)["precedence"]
    by_order = [w for w in universe if all(w.index(a) < w.index(b) for a, b in edges)]
    by_transfer = discover(scores, actions)["words"]
    return {"precedence": sorted(by_order), "analogy": sorted(by_transfer)}


def assess(predictions, scores, actions, purpose):
    seen = [score["order"] for score in scores]
    marks = {}
    for method in predictions:
        language = predictions[method]
        valid = len(language) > 0 and all(sorted(w) == sorted(actions) for w in language)
        if purpose == "continuity":
            valid = valid and seen[-1] in language
        if purpose == "unused":
            valid = valid and any(word not in seen for word in language)
        marks[method] = valid
    return marks


def choose(marks, catalog):
    # No preferred family. With no unique success there is no governance change.
    successful = [key for key in marks if marks[key]]
    if len(successful) != 1:
        return {"method": "defer", "specifications": []}
    key = successful[0]
    return {"method": key, "specifications": [catalog[key]]}


def permitted(marks, catalog, candidate):
    left = marks["precedence"]
    right = marks["analogy"]
    if left == right:
        return candidate == {"method": "defer", "specifications": []}
    name = "precedence" if left else "analogy"
    if candidate["method"] != name or len(candidate["specifications"]) != 1:
        return False
    spec = candidate["specifications"][0]
    expected = {k: catalog[name][k] for k in catalog[name]}
    expected["criterion"] = spec.get("criterion")
    return spec == expected


def learn_order(scores, actions):
    r = induce(scores, actions)
    return {"method": "precedence", "precedence": r["precedence"],
            "images": [], "words": [], "proof": [], "specifications": r["specifications"]}


def learn_transfer(scores, actions):
    r = discover(scores, actions)
    return {"method": "analogy", "precedence": [], "images": r["images"],
            "words": r["words"], "proof": r["proof"], "specifications": r["specifications"]}


def valid_revision(scores, actions, decision, candidate):
    if candidate["method"] != decision["method"]:
        return False
    if candidate["method"] == "precedence":
        return (not candidate["images"] and not candidate["words"] and not candidate["proof"]
                and authorized(scores, actions, candidate))
    if candidate["method"] == "analogy":
        return not candidate["precedence"] and certified(scores, actions, candidate)
    return False
