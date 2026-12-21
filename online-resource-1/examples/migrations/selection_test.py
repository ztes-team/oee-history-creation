"""Seobe III. Select and install a learner inside ZTES, then compile a chapter."""
import argparse
from copy import deepcopy
from itertools import permutations
import json

from run import (HERE, System, MemoryStore, ADMITTED, NOT_YET, admit, require, judge, lookups,
                 check_replay, evidence, event_of, admissible_orders, run)
from discover import make_system as transfer_system, oracle
from ztes.model.language import library_subset

BASE = HERE / "selection"
METHODS = ("precedence", "analogy")
WORDS = {"list": {"list": "text"}}
CARRIED = {"list": "specification"}
REVISION = {"record": {
    "method": "text", "precedence": WORDS, "images": WORDS, "words": WORDS,
    "proof": {"list": {"list": "integer"}}, "specifications": CARRIED,
}}


def catalog(source, alphabet):
    # These are possible learner programs, never precomputed chapter rules.
    result = {}
    for key, fn in zip(METHODS, ("learn_order", "learn_transfer"), strict=True):
        result[key] = {
            "abstraction": "learn", "role": "ontology", "version": 2, "partial": True,
            "returns": REVISION, "constants": {"ACTIONS": alphabet},
            "inputs": {"context": {
                "scores": {"from": "scene", "select": "all"},
                "revised": {"from": "learn", "select": "exists"},
                "bound": {"from": "priority", "select": "exists"},
            }},
            "library": library_subset(source, {fn}),
            "body": {"result": f"{fn}(scores, ACTIONS) if not revised and not bound else None"},
        }
    return result


def system_for(purpose="continuity"):
    require(purpose in ("continuity", "feasibility", "unused"), "Invalid purpose")
    d = deepcopy(System(HERE).definition)
    alphabet = d["constants"]["ACTIONS"]
    d["library"] += "\n\n" + (HERE / "discovery" / "learner.py").read_text(encoding="utf8")
    d["library"] += "\n\n" + (BASE / "policy.py").read_text(encoding="utf8")
    d["constants"].update({
        "UNIVERSE": [list(w) for w in permutations(alphabet)],
        "PURPOSE": purpose, "CATALOG": catalog(d["library"], alphabet),
    })
    d["types"].update({
        "Revision": REVISION,
        "Forecast": {"record": {name: WORDS for name in METHODS}},
        "Experience": {"record": {name: "boolean" for name in METHODS}},
        "Decision": {"record": {"method": "text", "specifications": CARRIED}},
    })
    for name in ("forecast", "assess", "choose"):
        d["abstractions"].append(name)
        d["declarations"][name] = {}
    for var, name in (("predictions", "forecast"), ("marks", "assess"), ("decision", "choose")):
        d["bindings"][var] = {"from": name, "select": "last", "default": None}
    for var, name in (("ended", "epilogue"), ("bound", "priority"), ("chosen", "choose")):
        d["bindings"][var] = {"from": name, "select": "exists"}

    def pair(name, context, typename, scope, algorithm, judgment):
        term = f"{algorithm} if {scope} else None" if algorithm else "None"
        d["specifications"][name + "/ontology.v1"] = {
            "inputs": {"context": context}, "returns": typename, "body": {"result": term}}
        d["specifications"][name + "/criterion.v1"] = {
            "inputs": {"context": context, "candidate": {"name": "w", "type": typename}},
            "body": {"result": f"({scope}) and ({judgment})"}}

    predict = "forecast(scores, ACTIONS, UNIVERSE)"
    pair("forecast", ["scores", "predictions"], "Forecast",
         "len(scores) == 2 and predictions is None", predict, "w == " + predict)
    score = "assess(predictions, scores, ACTIONS, PURPOSE)"
    pair("assess", ["predictions", "scores", "marks", "ended", "bound"], "Experience",
         "predictions is not None and ended and not bound and marks is None", score, "w == " + score)
    pair("choose", ["marks", "ended", "bound", "chosen"], "Decision",
         "marks is not None and ended and not chosen and not bound",
         "choose(marks, CATALOG)", "permitted(marks, CATALOG, w)")
    # Initial learn is dormant. Only an admitted choice can supply its v2 ontology.
    pair("learn", ["scores", "decision", "ended", "bound", "revised"], "Revision",
         "decision is not None and ended and not bound and not revised", None,
         "valid_revision(scores, ACTIONS, decision, w)")
    system = System.from_dict(d)
    errors = system.check(log=lambda msg: None)
    require(not errors, str(errors))
    return system


def pending(machine, name):
    n = len(machine.prefix())
    require(machine.execute(name)[0] == NOT_YET and len(machine.prefix()) == n,
            f"{name} should have waited at {n}")


def execute(system, history, line, priority):
    machine = system.run(MemoryStore(), log=lambda msg: None)
    for i, (motif, order) in enumerate(zip(system.definition["constants"]["MOTIFS"],
                                           history, strict=True)):
        if i == 2:
            admit(machine, "forecast")
            pending(machine, "assess")
            admit(machine, "speech", line)
        admit(machine, "scene", {"motif": motif, "order": order})
    admit(machine, "epilogue")
    pending(machine, "forecast")
    pending(machine, "choose")
    pending(machine, "learn")
    admit(machine, "assess")
    admit(machine, "choose")
    # Same invocation in every arm. The driver never passes a method to ZTES.
    status, _ = machine.execute("learn")
    pending(machine, "chapter")
    admit(machine, "priority", list(priority))
    for _ in priority:
        admit(machine, "chapter")
    admit(machine, "seal")
    events = list(machine.prefix())
    check_replay(events)
    deferred = event_of(events, "choose")["payload"]["method"] == "defer"
    require(status == (NOT_YET if deferred else ADMITTED), "Unexpected learning status")
    return events


def languages(history, universe, actions):
    # Independent tests from the two earlier examples. Neither is in the chooser.
    return {"precedence": set(admissible_orders(history, universe)),
            "analogy": oracle(history, universe, actions)}


def check_choice(events, predictions, history, purpose):
    committed = event_of(events, "forecast")
    observed = [e for e in events if e["coord"]["kind"] == "exec"
                and e["coord"]["abstraction"] == "scene"]
    assessment = event_of(events, "assess")
    decision = event_of(events, "choose")
    pre = events[:decision["coord"]["n"]]
    require([e["payload"]["order"] for e in observed] == history, "Changed observations")
    require(observed[1]["coord"]["n"] < committed["coord"]["n"] < observed[2]["coord"]["n"]
            < assessment["coord"]["n"] < len(pre) < event_of(events, "priority")["coord"]["n"],
            "Invalid chronology")
    expected = {k: [list(w) for w in sorted(s)] for k, s in predictions.items()}
    require(committed["payload"] == expected, "Precommitted language differs from oracle")
    if purpose == "continuity":
        marks = {k: tuple(history[-1]) in words for k, words in predictions.items()}
    elif purpose == "unused":
        marks = {k: bool(words - set(map(tuple, history))) for k, words in predictions.items()}
    else:
        marks = {k: True for k in predictions}
    require(assessment["payload"] == marks, "Incorrect recorded performance")
    method = { (True, False): "precedence", (False, True): "analogy" }.get(
        (marks["precedence"], marks["analogy"]), "defer")
    require(decision["payload"]["method"] == method, "Incorrect selection")
    active = lookups.active
    for name in ("assess", "choose", "learn", "chapter", "seal"):
        require(active(pre, name, "criterion") == active(events, name, "criterion"),
                f"Authority changed for {name}")
    steps = [e for e in events if e["coord"]["kind"] == "exec"
             and e["coord"]["abstraction"] == "chapter"]
    require(len(steps) == 4 and all(e["coord"]["ontology"] == active(events, "chapter", "ontology")
                                   for e in steps), "Chapter failed to use its active ontology")
    if method == "defer":
        require(not decision["payload"]["specifications"] and
                not any(e["coord"]["kind"] == "exec" and e["coord"]["abstraction"] == "learn"
                        for e in events), "Deferred decision created a revision")
        for name in ("learn", "chapter"):
            require(active(pre, name, "ontology") == active(events, name, "ontology"),
                    "Abstention changed the active rule")
    else:
        revision = event_of(events, "learn")
        require(revision["payload"]["method"] == method, "Different learner used")
        for change, user, name in ((decision, revision, "learn"), (revision, steps[0], "chapter")):
            spec, = change["payload"]["specifications"]
            addr = active(events[:change["coord"]["n"] + 1], name, "ontology")
            require(addr != active(pre, name, "ontology") and lookups.load(events, addr) == spec
                    and spec["criterion"] == active(pre, name, "criterion")
                    and user["coord"]["ontology"] == addr, "Broken activation chain")
    return method


def rejection_checks(events, other):
    # Judge altered candidates against their exact original prefixes. No event is appended.
    def refuse(name, candidate):
        e = event_of(events, name)
        pre = events[:e["coord"]["n"]]
        authority = lookups.load(pre, e["coord"]["criterion"])
        require(judge(pre, authority, e["payload"]), "Expected original judgment")
        require(not judge(pre, authority, candidate), f"{name} accepted a false candidate")

    forecast = deepcopy(event_of(events, "forecast")["payload"])
    forecast["precedence"].pop()
    refuse("forecast", forecast)
    scores = deepcopy(event_of(events, "assess")["payload"])
    scores["analogy"] = not scores["analogy"]
    refuse("assess", scores)
    refuse("choose", event_of(other, "choose")["payload"])
    decision = deepcopy(event_of(events, "choose")["payload"])
    if decision["specifications"]:
        decision["specifications"][0]["role"] = "criterion"
        refuse("choose", decision)
        broken = deepcopy(event_of(events, "learn")["payload"])
        broken["specifications"][0]["body"]["result"] = "None"
        refuse("learn", broken)


def cases(inputs):
    for name, original in inputs["histories"].items():
        yield name, original
        # Exhaust all adjacent transpositions in the FIRST episode only.
        for i in range(len(original[0]) - 1):
            variant = deepcopy(original)
            first = variant[0]
            first[i], first[i + 1] = first[i + 1], first[i]
            yield f"{name}-{i+1}{i+2}", variant


def output(events, line):
    seal = event_of(events, "seal")["payload"]
    require(seal["entry"] == line, "Lost entry")
    return seal["order"]


def compare_outputs(rows, a, b):
    diff = [next((i + 1 for i, (x, y) in enumerate(zip(r[a], r[b], strict=True)) if x != y),
                 0) for r in rows]
    return {"different": sum(i > 0 for i in diff),
            "first_action_changed": diff.count(1),
            "first_difference_by_position": [diff.count(i) for i in range(1, 5)]}


def outcome_sweep(system, inputs, universe, options, traces):
    # Keep the prefix identical and vary ONLY the observation after commitment.
    # This is a diagnostic on possible inputs, not another sample of plays.
    base = deepcopy(inputs["histories"]["A"])
    base[0][2], base[0][3] = base[0][3], base[0][2]
    reference = traces["A-34"]
    result = []
    for final in universe:
        case = base[:2] + [list(final)]
        events = execute(system, case, inputs["speech"], inputs["priority"])
        stop = event_of(reference, "speech")["coord"]["n"] + 1
        require(events[:stop] == reference[:stop], "Future outcome leaked into forecast")
        choice = check_choice(events, options, case, "continuity")
        result.append({"outcome": final, "marks": event_of(events, "assess")["payload"],
                       "choice": choice, "opening": output(events, inputs["speech"])})
        if choice == "precedence":
            traces["A-34-changed-kolo"] = events
    return result


def novelty(rows, history, key):
    unseen = [tuple(r[key]) for r in rows if r[key] not in history]
    return {"novel_outputs": len(unseen), "distinct_new_scores": len(set(unseen))}


def same_inputs(record, other):
    # All comparisons except the explicit outcome sweep keep the observed scores fixed
    # within a case. The assessment policy changes but the selector and catalog do not.
    for name in ("forecast", "epilogue", "priority"):
        require(event_of(record, name)["payload"] == event_of(other, name)["payload"],
                f"Unequal {name} across purposes")
    for role in ("criterion", "ontology"):
        require(lookups.active(record, "choose", role) == lookups.active(other, "choose", role),
                "Different selection rule or catalog across purposes")


def evaluate():
    require(__debug__, "Run without -O. ZTES verification uses assertions.")
    inputs = json.loads((HERE / "inputs.json").read_text(encoding="utf8"))
    system = system_for()
    unused = system_for("unused")
    feasibility = system_for("feasibility")
    fixed = {"precedence": System(HERE), "analogy": transfer_system()}
    actions = system.definition["constants"]["ACTIONS"]
    universe = list(permutations(actions))
    preferred = tuple(inputs["priority"])
    line = inputs["speech"]
    results, traces, options = {}, {}, {}
    for name, history in cases(inputs):
        options[name] = languages(history[:2], universe, actions)
        full = languages(history, universe, actions)
        simple = execute(feasibility, history, line, preferred)
        check_choice(simple, options[name], history, "feasibility")
        require(output(simple, line) == history[-1], "Feasibility control changed the ending")
        if name in inputs["histories"]:
            traces[name + "-feasibility"] = simple
        rows, prefix, unused_prefix = [], None, None
        for priority in universe:
            events = execute(system, history, line, priority)
            chosen = check_choice(events, options[name], history, "continuity")
            before_priority = events[:event_of(events, "priority")["coord"]["n"]]
            if prefix is None:
                prefix = before_priority
            require(prefix == before_priority, "Priorities changed past decisions")
            exploratory = execute(unused, history, line, priority)
            alternate = check_choice(exploratory, options[name], history, "unused")
            same_inputs(events, exploratory)
            stop = event_of(exploratory, "priority")["coord"]["n"]
            if unused_prefix is None:
                unused_prefix = exploratory[:stop]
            require(unused_prefix == exploratory[:stop], "Priority leaked into exploratory choice")
            row = {"priority": priority, "selected": output(events, line),
                   "unused": output(exploratory, line)}
            for method, comparator in fixed.items():
                rival = run(comparator, history, line, priority, True)
                row[method] = output(rival, line)
                rank = priority.index
                expected = min(full[method], key=lambda w: tuple(map(rank, w)))
                require(tuple(row[method]) == expected, f"Wrong fixed output for {method}")
                for which, execution in ((chosen, events), (alternate, exploratory)):
                    if method == which:
                        generated = event_of(execution, "learn")["payload"]["specifications"][0]
                        original = event_of(rival, "learn")["payload"]["specifications"][0]
                        require(generated == original, "Selected chapter differs from fixed rule")
            require(row["selected"] == (history[-1] if chosen == "defer" else row[chosen]),
                    "Selected output disagrees with chosen learner")
            require(row["unused"] == (history[-1] if alternate == "defer" else row[alternate]),
                    "Exploratory output disagrees with chosen learner")
            rows.append(row)
            if priority == preferred:
                traces[name] = events
                traces[name + "-unused"] = exploratory
                focal = row
        record = traces[name]
        same_inputs(record, simple)
        require(event_of(record, "epilogue")["payload"] ==
                event_of(traces["A"], "epilogue")["payload"], "Changed projection")
        learned = chosen != "defer"
        results[name] = {
            "kind": "original" if name in inputs["histories"] else "adjacent swap in Zemlja",
            "history": history, "forecast": event_of(record, "forecast")["payload"],
            "assessment": event_of(record, "assess")["payload"],
            "choice": chosen, "feasibility_only": event_of(simple, "choose")["payload"]["method"],
            "unused_test": {
                "remaining_before_refit": {k: len(v - set(map(tuple, history))) for k, v in options[name].items()},
                "assessment": event_of(traces[name + "-unused"], "assess")["payload"],
                "choice": alternate, "difference_from_continuity": compare_outputs(rows, "selected", "unused"),
            },
            "novelty_after_refit": {key: novelty(rows, history, key) for key in ("selected", "unused", *METHODS)},
            "learn_v2": lookups.active(record, "learn", "ontology") if learned else None,
            "chapter_v2": lookups.active(record, "chapter", "ontology") if learned else None,
            "full_language_sizes": {k: len(v) for k, v in full.items()},
            "focal": focal, "fixed_comparison": compare_outputs(rows, *METHODS),
            "selected_vs_fixed": {k: compare_outputs(rows, "selected", k) for k in METHODS},
            "orders": rows,
        }
    for key in results:
        rival = "A" if results[key]["choice"] != "precedence" else "A-34"
        rejection_checks(traces[key], traces[rival])
    sweep = outcome_sweep(system, inputs, universe, options["A-34"], traces)
    counts = {k: sum(r["choice"] == k for r in sweep) for k in (*METHODS, "defer")}
    arms = len(results) * len(universe)
    report = {
        "purpose": "Unique admission of the observed next score by a precommitted language",
        "exploratory": "At least one unused score remains among precommitted options after observing Kolo.",
        "base_control": "All proposed scores must be permutations. The entry is checked at seal.",
        "common_epilogue": event_of(traces["A"], "epilogue")["payload"],
        "cases": results,
        "sweep": {"reference": "A-34", "counts": counts, "outcomes": sweep},
        "runs": {"selection": arms, "exploratory": arms, "fixed_methods": 2 * arms,
                 "feasibility": len(results), "sweep": len(sweep),
                 "total": 4 * arms + len(results) + len(sweep)},
        "replay": "Both judgment-only and full replay passed for each execution.",
        "interpretation": "Kolo scores the two forecasts and is used for refitting. No held-out fourth episode.",
    }
    return traces, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate selection evidence only")
    args = parser.parse_args()
    traces, report = evaluate()
    evidence(traces, report, args.write, BASE / "results")
    print("History | forecasts | continuity | unused | different openings / 24")
    for name, case in report["cases"].items():
        print(name, [len(case["forecast"][m]) for m in METHODS], case["choice"],
              case["unused_test"]["choice"], case["unused_test"]["difference_from_continuity"]["different"])
    print("A-34 with all possible final scores:", report["sweep"]["counts"])
    print("OK:", report["runs"]["total"], "ZTES runs. Both replays and controls passed.")


if __name__ == "__main__":
    main()
