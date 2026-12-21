"""Execute the Seobe contrast on ZTES Minimal. No network or external services."""
import argparse
from copy import deepcopy
from itertools import permutations
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "vendor" / "ztes-minimal"))

from ztes.model import judge
from ztes.substrate import lookups
from ztes.substrate.replay import verify
from ztes.substrate.store import MemoryStore
from ztes.substrate.z0 import ADMITTED, NOT_YET
from ztes.system.system import System


def require(test, reason):
    if not test:
        raise ValueError(reason)


def admit(machine, name, occurrence=None):
    status, candidate = machine.execute(name, occurrence)
    require(status == ADMITTED, f"{name} at {machine.position}: {status}")
    return candidate


def check_replay(events):
    for judgments_only in (True, False):
        errors = verify(events, judgments_only=judgments_only)
        require(not errors, f"Replay failed (judgments_only={judgments_only}): {errors[:1]}")


def run(system, history, line, priority, learn):
    # Only the boundary supplies the three demonstrations, the line and the priority.
    # The control omits the learn invocation. All admitted events are written by Z0.
    machine = system.run(MemoryStore(), log=lambda message: None)
    motifs = system.definition["constants"]["MOTIFS"]
    for index, (motif, order) in enumerate(zip(motifs, history, strict=True)):
        if index == 2:
            admit(machine, "speech", line)
        admit(machine, "scene", {"motif": motif, "order": order})
    admit(machine, "epilogue")
    if learn:
        admit(machine, "learn")
    before = len(machine.prefix())
    require(machine.execute("chapter")[0] == NOT_YET, "Opening used an unbound priority")
    require(len(machine.prefix()) == before, "Waiting changed the record")
    admit(machine, "priority", list(priority))
    for _ in priority:
        admit(machine, "chapter")
    admit(machine, "seal")
    events = list(machine.prefix())
    check_replay(events)
    return events


def event_of(events, name):
    matches = [e for e in events if e["coord"]["kind"] == "exec"
               and e["coord"]["abstraction"] == name]
    require(len(matches) == 1, f"Expected one event of {name}")
    return matches[0]


def admissible_orders(history, universe):
    # Independent finite oracle. A pair may be reversed only if some episode did so.
    observed = set()
    for order in history:
        observed.update((a, b) for i, a in enumerate(order) for b in order[i + 1:])
    return [order for order in universe if all(
        (a, b) in observed for i, a in enumerate(order) for b in order[i + 1:]
    )]


def check_authority(events, foreign):
    change = event_of(events, "learn")
    n = change["coord"]["n"]
    prior = events[:n]
    original = change["payload"]
    spec = original["specifications"][0]
    authority = lookups.load(prior, change["coord"]["criterion"])
    address = lookups.active(events[:n + 1], "chapter", "ontology")
    require(spec["criterion"] == lookups.active(prior, "chapter", "criterion"),
            "Unexpected authority on generated rule")
    require(address != lookups.active(prior, "chapter", "ontology"), "No activation")
    require(lookups.load(events, address) == spec, "Different ontology became active")
    for name in ("chapter", "learn", "seal"):
        require(lookups.active(events, name, "criterion") == lookups.active(prior, name, "criterion"),
                f"Changed {name} criterion")
    steps = [e for e in events if e["coord"].get("kind") == "exec"
             and e["coord"]["abstraction"] == "chapter"]
    require(len(steps) == 4 and all(e["coord"]["ontology"] == address for e in steps),
            "Generated ontology was not used on every step")
    require(judge(prior, authority, original), "Original governance judgment failed")
    # These are tests of the old authority at the exact prefix, not additional admissions.
    invalid = deepcopy(original)
    invalid["specifications"][0]["role"] = "criterion"
    wrong_body = deepcopy(original)
    wrong_body["specifications"][0]["body"]["result"] = "None"
    for candidate in (foreign, invalid, wrong_body):
        require(not judge(prior, authority, candidate), "Incorrect revision passed governance")
    return {"governance_event": n, "ontology_address": address,
            "criterion_address": spec["criterion"], "first_use": steps[0]["coord"]["n"],
            "body": spec["body"]}


def evaluate():
    require(__debug__, "Run without -O. ZTES verification uses assertions.")
    system = System(HERE)
    problems = system.check(log=lambda message: None)
    require(not problems, str(problems))
    inputs = json.loads((HERE / "inputs.json").read_text(encoding="utf-8"))
    histories = inputs["histories"]
    actions = system.definition["constants"]["ACTIONS"]
    universe = list(permutations(actions))
    line = inputs["speech"]
    preferred = tuple(inputs["priority"])
    require(preferred in universe, "Invalid focal priority")
    require([i for i, (a, b) in enumerate(zip(histories["A"], histories["B"], strict=True))
             if a != b] == [1], "Only the middle episode may change")
    traces = {}
    report = {"priority": preferred, "histories": {}, "orders": []}
    options = {}
    controls = {}
    for key, history in histories.items():
        options[key] = admissible_orders(history, universe)
        require(len(set(map(tuple, history))) == 3, "Expected three distinct demonstrations")
        controls[key] = set()

    produced = {key: set() for key in histories}
    for priority in universe:
        row = {"priority": priority}
        for key, history in histories.items():
            frozen = run(system, history, line, priority, False)
            learned = run(system, history, line, priority, True)
            split = event_of(learned, "learn")["coord"]["n"]
            require(learned[:split] == frozen[:split], "Control has a different starting history")
            require(event_of(learned, "priority")["coord"]["n"] == split + 1,
                    "Priority must be bound after activation")
            baseline = event_of(frozen, "seal")["payload"]
            output = event_of(learned, "seal")["payload"]
            require(baseline == {"entry": line, "order": history[-1]}, "Unexpected v1 result")
            controls[key].add(tuple(baseline["order"]))
            rank = {action: i for i, action in enumerate(priority)}
            expected = min(options[key], key=lambda order: tuple(rank[action] for action in order))
            require(output == {"entry": line, "order": list(expected)}, "Oracle disagrees with ZTES")
            produced[key].add(expected)
            row[key] = output["order"]
            if priority == preferred:
                traces[key] = learned
                traces[key + "-v1"] = frozen
        report["orders"].append(row)

    end_a = event_of(traces["A"], "epilogue")
    end_b = event_of(traces["B"], "epilogue")
    require(end_a["payload"] == end_b["payload"], "Different final scene projections")
    end = end_a["coord"]["n"]
    require(end == end_b["coord"]["n"], "Different epilogue positions")
    for i in range(end + 1):
        left, right = traces["A"][i], traces["B"][i]
        require({k: v for k, v in left["coord"].items() if k != "prev"} ==
                {k: v for k, v in right["coord"].items() if k != "prev"}, "Mismatched coordinates")
    changed = [i for i in range(end + 1) if traces["A"][i]["payload"] != traces["B"][i]["payload"]]
    require(len(changed) == 1 and traces["A"][changed[0]]["coord"]["abstraction"] == "scene",
            "Different initial specifications or extra evidence")
    report.update({"different_input_event": changed[0], "epilogue_event": end,
                   "same_projection": end_a["payload"]})
    for key, other in (("A", "B"), ("B", "A")):
        record = traces[key]
        rule = check_authority(record, event_of(traces[other], "learn")["payload"])
        rule["precedence"] = event_of(record, "learn")["payload"]["precedence"]
        require(produced[key] == set(options[key]), "Incomplete coverage of the learned order")
        seen = set(map(tuple, histories[key]))
        require(controls[key] <= seen <= produced[key], "A demonstration was lost")
        result = event_of(record, "seal")["payload"]["order"]
        require(tuple(result) not in seen, "The focal example only copied an episode")
        report["histories"][key] = {
            **rule, "events": len(record), "v1_events": len(traces[key + "-v1"]),
            "opening": result, "v1_repertoire": sorted(controls[key]),
            "v2_repertoire": sorted(produced[key]), "unseen": sorted(produced[key] - seen),
        }
    report["common_orders"] = sorted(produced["A"] & produced["B"])
    report["changed_first"] = sum(r["A"][0] != r["B"][0] for r in report["orders"])
    report["changed_sequence"] = sum(r["A"] != r["B"] for r in report["orders"])
    report["runs"] = len(universe) * len(histories) * 2
    report["replay"] = "judgments and full derivation passed for every run"
    report["negative_checks"] = "foreign rule, criterion replacement and altered code refused on both prefixes"
    return traces, report


def evidence(traces, report, write, directory=HERE / "results"):
    if write:
        directory.mkdir(exist_ok=True)
    for name, events in traces.items():
        path = directory / (name + ".jsonl")
        if write:
            lines = [json.dumps(e, ensure_ascii=False, separators=(",", ":")) for e in events]
            path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        saved = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        require(saved == events, f"Record differs from {path.name}")
        check_replay(saved)
    summary = directory / "summary.json"
    text = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if write:
        summary.write_text(text, encoding="utf-8", newline="\n")
    require(json.loads(summary.read_text(encoding="utf-8")) == json.loads(text), "Summary differs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate the four focal traces and summary")
    args = parser.parse_args()
    traces, report = evaluate()
    evidence(traces, report, args.write)
    print("Same final scene:", report["same_projection"]["entry"])
    print("v1:", " -> ".join(report["same_projection"]["last_order"]))
    print("Priority:", " > ".join(report["priority"]))
    for key, item in report["histories"].items():
        print(key, "|", ", ".join(a + " < " + b for a, b in item["precedence"]))
        print("  v2:", " -> ".join(item["opening"]))
        print("  Reachable:", len(item["v2_repertoire"]), "unseen:", len(item["unseen"]))
    print("Different first actions:", report["changed_first"], "/ 24")
    print("Different full orders:", report["changed_sequence"], "/ 24")
    print("OK:", report["runs"], "ZTES runs, both replays, finite oracle and governance controls")


if __name__ == "__main__":
    main()
