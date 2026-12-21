"""Seobe. Discover transformations inside ZTES, then test every priority."""
import argparse
from copy import deepcopy
from itertools import permutations
import json

from run import (HERE, System, check_authority, event_of, evidence, judge, lookups,
                 require, run)
from ztes.model.language import library_subset

DIRECTORY = HERE / "discovery"


def make_system(omit=None):
    # Reuse the stage. Replace the ENTIRE learning policy before bootstrapping.
    d = deepcopy(System(HERE).definition)
    stage = library_subset(d["library"], {"ending_of"})
    d["library"] = stage + "\n\n" + (DIRECTORY / "learner.py").read_text(encoding="utf-8")
    d["types"]["Revision"] = {"record": {
        "images": {"list": {"list": "text"}},
        "words": {"list": {"list": "text"}},
        "proof": {"list": {"list": "integer"}},
        "specifications": {"list": "specification"},
    }}
    scores = {"from": "scene", "select": "all"}
    if omit is not None:
        require(omit in d["constants"]["MOTIFS"], "Unknown motif")
        scores["where"] = f"x['motif'] != {omit!r}"
    # No indirect access to the last score via the ending, even in the omission test.
    context = {"scores": scores, "complete": {"from": "epilogue", "select": "exists"},
               "revised": "revised", "bound": {"from": "priority", "select": "exists"}}
    scope = "complete and not revised and not bound and len(scores) >= 2"
    d["specifications"]["learn/ontology.v1"] = {
        "inputs": {"context": context}, "returns": "Revision",
        "body": {"result": f"discover(scores, ACTIONS) if {scope} else None"},
    }
    d["specifications"]["learn/criterion.v1"] = {
        "inputs": {"context": context, "candidate": {"name": "w", "type": "Revision"}},
        "body": {"result": f"{scope} and certified(scores, ACTIONS, w)"},
    }
    system = System.from_dict(d)
    errors = system.check(log=lambda msg: None)
    require(not errors, str(errors))
    return system


def oracle(history, universe, alphabet):
    # Independent construction: all 24 bijections, all pairs of demonstrations,
    # undirected connected components on the 24 words. No chosen anchor or traces.
    samples = set(map(tuple, history))
    components = {word: {word} for word in universe}
    for image in universe:
        rename = dict(zip(alphabet, image, strict=True))
        if not any(tuple(map(rename.get, w)) in samples for w in samples):
            continue
        for word in universe:
            other = tuple(map(rename.get, word))
            if components[word] is not components[other]:
                merged = components[word] | components[other]
                for x in merged:
                    components[x] = merged
    return components[next(iter(samples))]


def check_result(events, options, priority, line):
    rule = event_of(events, "learn")
    pos = rule["coord"]["n"]
    proposal = rule["payload"]
    require(event_of(events, "priority")["coord"]["n"] == pos + 1, "Late revision")
    require(set(map(tuple, proposal["words"])) == options, "Language differs from oracle")
    data = proposal["specifications"][0]["constants"]
    if "ROLES" in data:
        slots = [data["ROLES"][j] for j in data["LAYOUT"]]
        allowed = {w for w in permutations(priority)
                   if all(a in slot for a, slot in zip(w, slots, strict=True))}
        require(allowed == options, "Role abstraction changes the language")
    else:
        moves = data["MOVES"]
        actual = {(tuple(prefix), action) for prefix, action in moves}
        expected = {(w[:i], a) for w in options for i, a in enumerate(w)}
        require(actual == expected and len(actual) == len(moves), "Transition relation differs")
    rank = {a: i for i, a in enumerate(priority)}
    best = min(options, key=lambda w: tuple(map(rank.get, w)))
    require(event_of(events, "seal")["payload"] == {"order": list(best), "entry": line},
            "Priority selection differs from independent oracle")
    return best


def check_provenance(events, alternative, alphabet):
    info = check_authority(events, event_of(alternative, "learn")["payload"])
    change = event_of(events, "learn")
    prior = events[:change["coord"]["n"]]
    policy = lookups.load(prior, change["coord"]["criterion"])
    rule = change["payload"]
    for what in ("non-bijection", "circular derivation", "missing word", "altered role"):
        broken = deepcopy(rule)
        if what == "non-bijection":
            broken["images"][0][0] = broken["images"][0][1]
        elif what == "circular derivation":
            broken["proof"][-1][0] = len(rule["words"]) - 1
        elif what == "missing word":
            broken["words"].pop()
            broken["proof"].pop()
        else:
            broken["specifications"][0]["constants"]["LAYOUT"].reverse()
        require(not judge(prior, policy, broken), f"Accepted {what}")
    name_maps = [dict(zip(alphabet, image, strict=True)) for image in rule["images"]]
    derivations = []
    for word, (parent, via) in zip(rule["words"], rule["proof"], strict=True):
        derivations.append({"word": word, "parent": parent, "via": via})
    chosen = event_of(events, "seal")["payload"]["order"]
    return {**info, "substitutions": name_maps, "derivations": derivations,
            "opening": chosen, "opening_index": rule["words"].index(chosen),
            "schema": rule["specifications"][0]["constants"]}


def omissions(inputs, universe, alphabet, motifs, traces):
    rows = []
    for index, motif in enumerate(motifs):
        masked = make_system(motif)
        for name, history in inputs["histories"].items():
            training = history[:index] + history[index + 1:]
            options = oracle(training, universe, alphabet)
            events = run(masked, history, inputs["speech"], inputs["priority"], True)
            result = check_result(events, options, inputs["priority"], inputs["speech"])
            require(event_of(events, "epilogue")["payload"] ==
                    event_of(traces[name], "epilogue")["payload"], "Changed stage in omission")
            traces[name + "-without-" + motif] = events
            data = event_of(events, "learn")["payload"]["specifications"][0]["constants"]
            mode = "roles" if "ROLES" in data else "transitions"
            rows.append({"encoding": mode, "history": name, "omitted": motif, "retained": training,
                         "target": history[index], "options": sorted(options),
                         "recovered": tuple(history[index]) in options, "opening": result})
    for name in ("learn", "seal"):
        require(event_of(traces["A-without-zora"], name)["payload"] ==
                event_of(traces["B-without-zora"], name)["payload"],
                "The hidden middle episode affected learning or execution")
    return rows


def anonymize(inputs, alphabet, traces):
    # Hold the declared neutral alphabet fixed while changing its correspondence
    # with stage actions. The boundary priority changes by the same bijection.
    codes = ["u", "v", "w", "x"]
    definition = deepcopy(make_system().definition)
    definition["constants"]["ACTIONS"] = codes
    neutral = System.from_dict(definition)
    errors = neutral.check(log=lambda msg: None)
    require(not errors, str(errors))
    counts = {name: 0 for name in inputs["histories"]}
    for image in permutations(codes):
        encode = dict(zip(alphabet, image, strict=True))
        decode = dict(zip(image, alphabet, strict=True))
        priority = [encode[a] for a in inputs["priority"]]
        for name, history in inputs["histories"].items():
            plain = event_of(traces[name], "learn")["payload"]
            scores = [[encode[x] for x in w] for w in history]
            events = run(neutral, scores, inputs["speech"], priority, True)
            rule = event_of(events, "learn")["payload"]
            words = [[decode[x] for x in w] for w in rule["words"]]
            require(words == plain["words"] and rule["proof"] == plain["proof"],
                    "Renaming changed the derivation")
            data = rule["specifications"][0]["constants"]
            roles = [sorted(decode[x] for x in role) for role in data["ROLES"]]
            require({"ROLES": roles, "LAYOUT": data["LAYOUT"]} ==
                    plain["specifications"][0]["constants"], "Renaming changed roles")
            opening = [decode[x] for x in event_of(events, "seal")["payload"]["order"]]
            require(opening == event_of(traces[name], "seal")["payload"]["order"],
                    "Renaming changed execution")
            counts[name] += 1
    return counts


def original_masked(motif):
    # Isolated comparator. Retain the original induction and authorization functions.
    d = deepcopy(System(HERE).definition)
    require(motif in d["constants"]["MOTIFS"], "Unknown comparison mask")
    for role in ("criterion", "ontology"):
        spec = d["specifications"]["learn/" + role + ".v1"]
        spec["inputs"]["context"] = {
            "scores": {"from": "scene", "select": "all", "where": f"x['motif'] != {motif!r}"},
            "ending": {"from": "epilogue", "select": "exists"},
            "revised": "revised", "priority": "priority"}
        spec["body"]["result"] = spec["body"]["result"].replace("ending is not None", "ending")
    ref = System.from_dict(d)
    errors = ref.check(log=lambda msg: None)
    require(not errors, str(errors))
    return ref


def compare_original(inputs, universe, rows, omissions_report):
    # Read the old results ONLY after the new rules and all outputs are fixed.
    # Check the original masked learner independently against its finite oracle.
    from run import admissible_orders
    old = json.loads((HERE / "results" / "summary.json").read_text(encoding="utf-8"))
    reference = {tuple(r["priority"]): r for r in old["orders"]}
    require(set(reference) == set(universe), "Incomplete original results")
    matches = {}
    for name in inputs["histories"]:
        matches[name] = sum(row[name] == reference[row["priority"]][name] for row in rows)
    for case in omissions_report:
        ref = original_masked(case["omitted"])
        history = inputs["histories"][case["history"]]
        events = run(ref, history, inputs["speech"], inputs["priority"], True)
        pairs = event_of(events, "learn")["payload"]["precedence"]
        words = [w for w in universe if all(w.index(x) < w.index(y) for x, y in pairs)]
        old_options = admissible_orders(case["retained"], universe)
        require(words == old_options, "Original masked rule differs from its oracle")
        rank = inputs["priority"].index
        best = min(words, key=lambda w: tuple(map(rank, w)))
        require(list(best) == event_of(events, "seal")["payload"]["order"], "Old opening differs")
        case["original_opening"] = best
        case["original_options"] = words
        case["original_recovered"] = tuple(case["target"]) in words
    return matches


def evaluate():
    require(__debug__, "Run without -O. ZTES verification uses assertions.")
    system = make_system()
    alphabet = system.definition["constants"]["ACTIONS"]
    motifs = system.definition["constants"]["MOTIFS"]
    universe = list(permutations(alphabet))
    inputs = json.loads((HERE / "inputs.json").read_text(encoding="utf-8"))
    histories = inputs["histories"]
    preferred = tuple(inputs["priority"])
    line = inputs["speech"]
    options = {name: oracle(h, universe, alphabet) for name, h in histories.items()}
    produced = {name: set() for name in histories}
    rules, traces, rows = {}, {}, []
    for priority in universe:
        row = {"priority": priority}
        for name, history in histories.items():
            events = run(system, history, line, priority, True)
            frozen = run(system, history, line, priority, False)
            change = event_of(events, "learn")
            n = change["coord"]["n"]
            require(events[:n] == frozen[:n], "Unequal histories across control arms")
            require(rules.setdefault(name, change["payload"]) == change["payload"],
                    "Rule depends on a future priority")
            require(event_of(frozen, "seal")["payload"] == {"order": history[-1], "entry": line},
                    "Frozen control changed")
            chosen = check_result(events, options[name], priority, line)
            produced[name].add(chosen)
            row[name] = list(chosen)
            if priority == preferred:
                traces[name], traces[name + "-frozen"] = events, frozen
        rows.append(row)
    require(produced == options, "Some derivable words were unreachable")
    end = event_of(traces["A"], "epilogue")
    pos = end["coord"]["n"]
    changed = [i for i in range(pos + 1)
               if traces["A"][i]["payload"] != traces["B"][i]["payload"]]
    require(changed == [16] and traces["A"][16]["payload"]["motif"] == "zora",
            "Only Zora may differ through the epilogue")
    require(traces["A"][:16] == traces["B"][:16], "Unequal initial records")
    require(event_of(traces["B"], "epilogue")["payload"] == end["payload"], "Ending mismatch")
    boot = json.dumps(traces["A"][:15])
    for term in ("precedence", "induce(", "compile_ontology(", "authorized("):
        require(term not in boot, f"Old learning policy leaked into the record: {term}")
    details = {}
    for name, other in (("A", "B"), ("B", "A")):
        unseen = produced[name] - set(map(tuple, histories[name]))
        detail = check_provenance(traces[name], traces[other], alphabet)
        require(tuple(detail["opening"]) in unseen, "Focal opening was copied")
        details[name] = {**detail, "unseen": sorted(unseen)}
    masked = omissions(inputs, universe, alphabet, motifs, traces)
    anonymous = anonymize(inputs, alphabet, traces)
    matches = compare_original(inputs, universe, rows, masked)
    report = {
        "alphabet": alphabet, "priority": preferred, "different_input_event": changed[0],
        "epilogue_event": pos, "same_projection": end["payload"], "histories": details,
        "common_orders": sorted(produced["A"] & produced["B"]),
        "changed_first": sum(r["A"][0] != r["B"][0] for r in rows),
        "changed_sequence": sum(r["A"] != r["B"] for r in rows),
        "matches_original_by_history": matches, "orders": rows,
        "omissions": masked, "recovered": sum(r["recovered"] for r in masked),
        "original_recovered": sum(r["original_recovered"] for r in masked),
        "anonymous_matches": anonymous,
        "runs": 2 * len(histories) * len(universe) + 2 * len(masked) + sum(anonymous.values()),
        "replay": "judgment-only and full replay passed for each ZTES execution",
        "negative_checks_per_history": [
            "foreign revision", "criterion replacement", "altered code", "non-bijection",
            "circular derivation", "missing word", "altered role"],
    }
    return traces, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Refresh only discovery evidence")
    args = parser.parse_args()
    traces, report = evaluate()
    evidence(traces, report, args.write, DIRECTORY / "results")
    print("Same ending:", report["same_projection"]["entry"])
    for name, item in report["histories"].items():
        print(name, "|", " -> ".join(item["opening"]), "| reachable:", len(item["derivations"]),
              "| unseen:", len(item["unseen"]), "| matches original:",
              report["matches_original_by_history"][name], "/ 24")
        print("  Schema:", item["schema"])
        for i, mapping in enumerate(item["substitutions"]):
            print(" ", i, ", ".join(f"{x} -> {y}" for x, y in mapping.items() if x != y))
    print("A/B differences across 24 priorities:", report["changed_first"], "first,",
          report["changed_sequence"], "whole")
    print("Anonymous recodings preserved:", report["anonymous_matches"])
    print("Omitted score recovered:", report["recovered"], "/ 6. Original learner:",
          report["original_recovered"], "/ 6")
    print("OK:", report["runs"], "ZTES runs, both replays, oracle and governance checks")


if __name__ == "__main__":
    main()
