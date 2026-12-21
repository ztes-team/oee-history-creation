"""Seobe IV. Synthesize a learner from recorded matches inside ZTES Minimal."""
import argparse
from copy import deepcopy
from itertools import combinations, permutations, product
import json

from run import (HERE, System, MemoryStore, NOT_YET, ADMITTED, admit, require,
                 judge, lookups, check_replay, evidence, event_of)
from selection_test import cases, languages, output, pending, compare_outputs
from ztes.model import realize
from ztes.model.language import library_subset

BASE = HERE / "synthesis"
VEC = {"list": "integer"}
MATRIX = {"list": VEC}
SPECS = {"list": "specification"}
REV = {"record": {"words": {"list": {"list": "text"}}, "specifications": SPECS}}


def make_system(policy="selective", limit=3):
    require(policy in ("selective", "shortest"), "Unknown assessment policy")
    require(limit in (1, 2, 3), "Unsupported synthesis bound")
    d = deepcopy(System(HERE).definition)
    lib = (BASE / "grammar.py").read_text(encoding="utf8")
    d["library"] = library_subset(d["library"], {"ending_of"}) + "\n\n" + lib
    alphabet = d["constants"]["ACTIONS"]
    d["constants"].update({
        "DOMAIN": [list(w) for w in permutations(alphabet)], "LIMIT": limit, "POLICY": policy,
        "DIGITS": "0123456789", "EXECUTOR": library_subset(lib, {"chapter_for"}), "SCHEMA": REV,
    })
    d["types"].update({
        "Trial": {"record": {"rows": {"list": MATRIX}, "past": VEC}},
        "Feedback": {"record": {"outcome": "integer", "hits": {"list": "boolean"}}},
        "Search": {"record": {"rounds": MATRIX, "cost": VEC, "best": {"list": "text"}}},
        "Method": {"record": {"code": "text", "specifications": SPECS}},
        "Revision": REV,
    })
    for var, name in (("trial", "probe"), ("feedbacks", "assess"),
                      ("search", "synthesize"), ("method", "invent")):
        d["abstractions"].append(name)
        d["declarations"][name] = {}
        d["bindings"][var] = {"from": name, "select": "last", "default": None}
    d["bindings"]["ended"] = {"from": "epilogue", "select": "exists"}
    d["bindings"]["bound"] = {"from": "priority", "select": "exists"}

    def pair(name, fields, out, condition, program, test=None):
        context = fields.split()
        result = f"{program} if {condition} else None" if program else "None"
        d["specifications"][name + "/ontology.v1"] = {
            "inputs": {"context": context}, "returns": out, "body": {"result": result}}
        d["specifications"][name + "/criterion.v1"] = {
            "inputs": {"context": context, "candidate": {"name": "w", "type": out}},
            "body": {"result": f"({condition}) and ({test or 'w == ' + program})"}}

    pair("probe", "scores trial", "Trial", "len(scores) == 2 and trial is None",
         "measurements(scores, DOMAIN)")
    pair("assess", "scores trial feedbacks ended bound", "Feedback",
         "ended and not bound and trial is not None and feedbacks is None",
         "feedback(trial, scores[-1]['order'], DOMAIN)")
    pair("synthesize", "trial feedbacks search bound", "Search",
         "feedbacks is not None and search is None and not bound",
         "grow(trial, feedbacks, DIGITS, LIMIT, POLICY)")
    pair("invent", "search method bound", "Method",
         "search is not None and method is None and not bound",
         "invent(search, DIGITS, DOMAIN, EXECUTOR, SCHEMA)",
         "permitted(search, DIGITS, DOMAIN, EXECUTOR, SCHEMA, w)")
    pair("learn", "method scores ended bound revised", "Revision",
         "method is not None and ended and not bound and not revised", None,
         "valid_chapter(method['code'], DIGITS, scores, DOMAIN, w)")
    system = System.from_dict(d)
    errors = system.check(log=lambda msg: None)
    require(not errors, str(errors))
    return system


def execute(system, history, line, priority):
    m = system.run(MemoryStore(), log=lambda msg: None)
    for i, (motif, order) in enumerate(zip(system.definition["constants"]["MOTIFS"],
                                           history, strict=True)):
        if i == 2:
            admit(m, "probe")
            pending(m, "assess")
            pending(m, "synthesize")
            admit(m, "speech", line)
        admit(m, "scene", {"motif": motif, "order": order})
    admit(m, "epilogue")
    pending(m, "probe")
    pending(m, "synthesize")
    admit(m, "assess")
    pending(m, "invent")
    admit(m, "synthesize")
    pending(m, "learn")
    admit(m, "invent")
    status, _ = m.execute("learn")
    pending(m, "chapter")
    admit(m, "priority", list(priority))
    for _ in priority:
        admit(m, "chapter")
    admit(m, "seal")
    events = list(m.prefix())
    check_replay(events)
    code = event_of(events, "invent")["payload"]["code"]
    require(status == (ADMITTED if code else NOT_YET), "Invalid installation")
    return events


def all_sources(n):
    # Independent direct enumeration of all witness scopes for up to three slots.
    digits = [str(i + 1) for i in range(n)]
    for a in digits:
        yield a + "E"
    for a, b in combinations(digits, 2):
        for op in "&|":
            yield a + b + op + "E"
            yield a + "E" + b + "E" + op
    for a in digits:
        for b, c in combinations([d for d in digits if d != a], 2):
            for inner, outer in product("&|", repeat=2):
                yield a + b + c + inner + outer + "E"
                yield a + "E" + b + c + inner + "E" + outer
                yield a + "E" + b + "E" + c + "E" + inner + outer


def tree(code):
    items = []
    for token in code:
        if token.isdigit():
            items.append(int(token) - 1)
        elif token == "E":
            items.append(("E", items.pop()))
        else:
            right, left = items.pop(), items.pop()
            items.append((token, left, right))
    require(len(items) == 1, "Malformed tree")
    return items[0]


def language(code, history, universe):
    # Set semantics over words. No bit masks, generator or emitted code involved.
    def solve(expr, witness=None):
        if isinstance(expr, int):
            return {w for w in universe if w[expr] == witness[expr]}
        if expr[0] == "E":
            return set.union(*(solve(expr[1], h) for h in history))
        lhs = solve(expr[1], witness)
        rhs = solve(expr[2], witness)
        return (lhs & rhs) if expr[0] == "&" else (lhs | rhs)
    return solve(tree(code))


def oracle(history, universe):
    all_codes = list(all_sources(len(history[0])))
    require(len(set(all_codes)) == len(all_codes) == 172, "Incomplete grammar")
    observed = set(map(tuple, history))
    words = {c: language(c, history[:2], universe) for c in all_codes}
    viable = {c: len(w) for c, w in words.items() if observed < w}
    tests = {}
    for policy in ("selective", "shortest"):
        rank = {c: [size, len(c)] if policy == "selective" else [len(c), size]
                for c, size in viable.items()}
        cost = min(rank.values(), default=[])
        best = sorted(c for c, v in rank.items() if v == cost)
        code = best[0] if len(best) == 1 else ""
        tests[policy] = {
            "cost": cost, "best": best, "code": code,
            "viable_in_full_grammar": len(viable),
            "same_minimum_width": sorted(c for c, n in viable.items() if n == min(viable.values())),
            "without_last_observation": sorted(words[code]) if code else None,
            "full": sorted(language(code, history, universe)) if code else [tuple(history[-1])],
        }
    return tests


def check_execution(events, expected, priority, line):
    result = event_of(events, "synthesize")["payload"]
    proposal = event_of(events, "invent")["payload"]
    code = expected["code"]
    require(result["cost"] == expected["cost"] and result["best"] == expected["best"]
            and code == proposal["code"], "Disagreement with exhaustive synthesis oracle")
    p = event_of(events, "invent")["coord"]["n"]
    before = events[:p]
    active = lookups.active
    for name in ("synthesize", "invent", "learn", "chapter", "seal"):
        require(active(before, name, "criterion") == active(events, name, "criterion"),
                "Criterion changed")
    if code:
        rule = event_of(events, "learn")
        require(sorted(map(tuple, rule["payload"]["words"])) == expected["full"],
                "Generated learner differs from independent semantics")
        first = next(e for e in events if e["coord"]["kind"] == "exec"
                     and e["coord"]["abstraction"] == "chapter")
        for change, name, use in ((event_of(events, "invent"), "learn", rule),
                                  (rule, "chapter", first)):
            spec, = change["payload"]["specifications"]
            addr = active(events[:change["coord"]["n"] + 1], name, "ontology")
            require(addr != active(before, name, "ontology") and lookups.load(events, addr) == spec
                    and spec["criterion"] == active(before, name, "criterion")
                    and use["coord"]["ontology"] == addr, "Activation failed")
    else:
        require(not proposal["specifications"] and all(active(before, name, "ontology") ==
                active(events, name, "ontology") for name in ("learn", "chapter")), "Tie changed rule")
    best = min(expected["full"], key=lambda w: tuple(map(priority.index, w)))
    require(output(events, line) == list(best), "Wrong priority response")
    return output(events, line)


def audit(events, history, universe):
    def refuse(name, candidate):
        e = event_of(events, name)
        before = events[:e["coord"]["n"]]
        authority = lookups.load(before, e["coord"]["criterion"])
        require(judge(before, authority, e["payload"]) and not judge(before, authority, candidate),
                "Counterfactual admitted at " + name)

    probes = event_of(events, "probe")
    index = probes["coord"]["n"]
    require([e["payload"]["order"] for e in events[:index] if e["coord"]["kind"] == "exec"
             and e["coord"]["abstraction"] == "scene"] == history[:2], "Wrong probe horizon")
    require(index < event_of(events, "epilogue")["coord"]["n"] <
            event_of(events, "assess")["coord"]["n"] < event_of(events, "synthesize")["coord"]["n"]
            < event_of(events, "invent")["coord"]["n"] < event_of(events, "priority")["coord"]["n"],
            "Event sequence invalid")
    for word in ("precedence", "discover(", "induce(", "CATALOG", "learn_transfer"):
        require(word not in json.dumps(events[:index]), "Old methods in boot record")
    trial = deepcopy(probes["payload"])
    trial["rows"][0][0].pop()
    refuse("probe", trial)
    feedback = deepcopy(event_of(events, "assess")["payload"])
    require(universe[feedback["outcome"]] == tuple(history[-1]), "Wrong outcome")
    feedback["outcome"] = (feedback["outcome"] + 1) % len(universe)
    refuse("assess", feedback)
    claim = deepcopy(event_of(events, "synthesize")["payload"])
    claim["best"].append("1E")
    refuse("synthesize", claim)
    draft = deepcopy(event_of(events, "invent")["payload"])
    if draft["code"]:
        draft["specifications"][0]["body"]["words"] = "DOMAIN"
        refuse("invent", draft)
        forged = deepcopy(event_of(events, "invent")["payload"])
        forged["specifications"][0]["role"] = "criterion"
        refuse("invent", forged)
        bad = deepcopy(event_of(events, "learn")["payload"])
        bad["specifications"][0]["body"]["result"] = "None"
        refuse("learn", bad)
    else:
        draft["code"] = "1E"
        refuse("invent", draft)


def frozen_methods(traces, histories, universe):
    # Counterfactual realizations only. No installation in a different lineage.
    rows = []
    for source in ("A", "A-12"):
        origin = event_of(traces[source], "invent")["payload"]
        spec, = origin["specifications"]
        for name, history in histories.items():
            target = traces[name]
            prefix = target[:event_of(target, "probe")["coord"]["n"]]
            words = realize(prefix, spec)["words"]
            require(set(map(tuple, words)) == language(origin["code"], history[:2], universe),
                    "Frozen code failed on another prefix")
            rows.append({"source": source, "target": name, "code": origin["code"],
                         "words": words, "covers_kolo": history[-1] in words})
    return rows


def eval_all():
    from run import run
    from discover import make_system as analogy
    require(__debug__, "Run without -O")
    data = json.loads((HERE / "inputs.json").read_text(encoding="utf8"))
    histories = dict(cases(data))
    systems = {p: make_system(p) for p in ("selective", "shortest")}
    previous = {"precedence": System(HERE), "analogy": analogy()}
    alphabet = systems["selective"].definition["constants"]["ACTIONS"]
    universe = list(permutations(alphabet))
    preferred = tuple(data["priority"])
    line = data["speech"]
    traces, details = {}, {}
    for name, history in histories.items():
        expected = oracle(history, universe)
        references = languages(history, universe, alphabet)
        rows, prefixes = [], {}
        for priority in universe:
            row = {"priority": priority}
            for policy, model in systems.items():
                events = execute(model, history, line, priority)
                row[policy] = check_execution(events, expected[policy], priority, line)
                prefix = events[:event_of(events, "priority")["coord"]["n"]]
                require(prefixes.setdefault(policy, prefix) == prefix, "Future priority changed learning")
                if priority == preferred:
                    audit(events, history, universe)
                    key = name if policy == "selective" else name + "-shortest"
                    traces[key] = events
                    report = expected[policy]
                    report["rounds"] = event_of(events, "synthesize")["payload"]["rounds"]
                    report["learner"] = None
                    if report["code"]:
                        report["learner"] = lookups.active(events, "learn", "ontology")
                        report["expression"] = event_of(events, "invent")["payload"][
                            "specifications"][0]["body"]["words"]
            for key, model in previous.items():
                fixed = run(model, history, line, priority, True)
                row[key] = output(fixed, line)
                ref = min(references[key], key=lambda w: tuple(map(priority.index, w)))
                require(tuple(row[key]) == ref, "Fixed comparator disagrees with its oracle")
            rows.append(row)
        require(event_of(traces[name], "epilogue")["payload"] ==
                event_of(traces["A"], "epilogue")["payload"], "Changed ending")
        for actor in ("probe", "assess"):
            require(event_of(traces[name], actor)["payload"] ==
                    event_of(traces[name + "-shortest"], actor)["payload"], "Changed evidence")
        seen = set(map(tuple, history))
        for policy, report in expected.items():
            actual = {tuple(row[policy]) for row in rows}
            require(actual == set(report["full"]), "Incomplete output coverage")
            report["new_words"] = sorted(actual - seen)
            report["novel_outputs"] = sum(tuple(r[policy]) not in seen for r in rows)
        distinct = [r for r in rows if r["selective"] not in (r["precedence"], r["analogy"])]
        details[name] = {
            "history": history, "policies": expected,
            "forecasts_matched_kolo_by_slot": event_of(traces[name], "assess")["payload"]["hits"],
            "focal": next(r for r in rows if r["priority"] == preferred),
            "priorities_different_from_both": len(distinct),
            "first_difference_example": distinct[0] if distinct else None,
            "comparisons": {k: compare_outputs(rows, "selective", k)
                            for k in ("precedence", "analogy", "shortest")},
            "orders": rows,
        }
        print(name, expected["selective"]["code"] or "defer", "distinct from both:",
              len(distinct), "of 24", flush=True)
    frozen = frozen_methods(traces, histories, universe)
    # Change only the post-probe observation for a diagnostic on experience.
    sweep = []
    ref = traces["A"]
    n = event_of(ref, "speech")["coord"]["n"] + 1
    for final in universe:
        history = histories["A"][:2] + [list(final)]
        rec = execute(systems["selective"], history, line, preferred)
        require(rec[:n] == ref[:n], "Future score leaked into trial")
        pred = oracle(history, universe)["selective"]
        check_execution(rec, pred, preferred, line)
        sweep.append({"outcome": final, "code": pred["code"], "best": pred["best"],
                      "opening": output(rec, line)})
    count = len(universe) * len(histories)
    summary = {
        "scope": "Constructed histories. Kolo is feedback for synthesis, not a held-out prediction.",
        "criterion": "Cover all observations plus at least one unused word. Minimize width, then syntax size.",
        "control": "Reverse the priorities of width and syntax size. Defer on any remaining tie.",
        "common_epilogue": event_of(ref, "epilogue")["payload"],
        "cases": details, "fixed_method_realizations": frozen, "changed_kolo": sweep,
        "runs": {"per_policy_or_comparator": count, "different_final_observations": len(sweep),
                 "total": count * (len(systems) + len(previous)) + len(sweep)},
        "replay": "Both judgment and full replay passed for all executions.",
    }
    return traces, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate only Seobe IV records")
    args = parser.parse_args()
    traces, summary = eval_all()
    evidence(traces, summary, args.write, BASE / "results")
    print("OK:", summary["runs"]["total"], "ZTES executions, both replays, exhaustive grammar oracle")


if __name__ == "__main__":
    main()
