"""Seobe VI, Z5 on ZTES Minimal 0.1.4: a community that renews itself.

Computes every condition of DESIGN.md with the oracle (10,000 seeds, every coalition containing T),
the thresholds and the verdicts, and executes on ZTES 10 seeds of every condition with the full
coalition and of two conditions with each other coalition (500 runs). Every ZTES run is verified by
judgment replay and full derivation replay and compared with the oracle. Without --write the
outcomes are compared with the stored results; nothing is rewritten.
"""
import argparse
from copy import deepcopy
import hashlib
import json
from multiprocessing import Pool
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from ztes.substrate.replay import verify
from ztes.substrate.store import MemoryStore, read
from ztes.substrate.z0 import ADMITTED
from ztes.system import agenda
from ztes.system.authoring import read_directory
from ztes.system.system import System

import oracle

BOUNDARY = ("tick", "presence", "term")
N_ZTES = 10
BASE = read_directory(HERE)
FULL = oracle.FULL
REPRESENTATIVE = (("A", (0.0, 5, "none", "full"), FULL, 0), ("A", (0.0, 10, "need-first", "full"), FULL, 0))


def quiet(message):
    pass


def require(test, reason):
    if not test:
        raise ValueError(reason)


def variant(model):
    d = deepcopy(BASE)
    c = d["constants"]
    c["ANTICIPATION"], c["FORESIGHT"], c["PREPARATION"], c["MODE"] = model["A"], model["h"], model["prep"], model["mode"]
    c["TEACH"] = model["teach"]
    c["CYCLE"] = model["community"]
    return System.from_dict(d)


class Run:
    def __init__(self, system):
        self.system = system
        self.order = [a for a in system.abstractions if a not in BOUNDARY]
        self.z0 = system.run(MemoryStore(), log=quiet, plan=[{"phase": 1}, {"phase": 2}])
        self.outcomes = system.outcomes

    def admit(self, name, occurrence):
        n = len(self.z0.prefix())
        result, w = self.z0.execute(name, occurrence)
        agenda.count_outcome(self.outcomes[name], result, read(self.z0.store, n), name)
        require(result == ADMITTED, f"{name} at {n}: {result}")

    def settle(self):
        work = list(self.order)
        while work:
            a = work.pop(0)
            n = len(self.z0.prefix())
            result, w = self.z0.execute(a)
            agenda.count_outcome(self.outcomes[a], result, read(self.z0.store, n), a)
            if result == ADMITTED:
                C = read(self.z0.store, n + 1)
                for b in [a] + agenda.dependents(self.system, C, a):
                    if b not in work and b not in BOUNDARY:
                        work.append(b)


def execute(system, plan):
    run = Run(system)
    for t in range(oracle.T):
        run.admit("tick", t)
        for x in plan:
            if x["ann"] == t:
                run.admit("term", {"role": x["role"], "holder": x["id"], "start": x["start"], "length": x["length"],
                                   "competent": x["competent"], "tick": t, "after": x["after"],
                                   "predecessor": x["predecessor"], "lucky": x["lucky"], "via_pool": x["via_pool"]})
        for x in plan:
            if x["start"] + x["length"] == t:
                run.admit("presence", {"role": x["role"], "holder": x["id"], "present": False, "competent": x["competent"], "tick": t})
        for x in plan:
            if x["start"] == t:
                run.admit("presence", {"role": x["role"], "holder": x["id"], "present": True, "competent": x["competent"], "tick": t})
        run.settle()
    return list(run.z0.prefix())


def execs(events, name):
    return [e["payload"] for e in events if e["coord"]["kind"] == "exec" and e["coord"]["abstraction"] == name]


def read_record(events):
    """Works with lengths and enablement, competent presence per tick, anticipations and terms, from the record alone."""
    acts = execs(events, "quadrangle")
    works = {}
    for a in acts:
        w = works.setdefault(a["work"], {"kind": a["kind"], "start": a["tick"], "end": a["tick"], "status": "cut",
                                         "length": a["length"], "preparation": a["preparation"], "enabled": False})
        w["end"] = a["tick"]
        if a["op"] == "abandon":
            w["status"] = "abandoned"
        elif a["step"] == a["length"] - 1:
            w["status"] = "completed"
    out = [works[k] for k in sorted(works)]
    divs = execs(events, "synergy")
    done = [w for w in out if w["status"] == "completed"]
    require(len(divs) == len(done) and all(d["work"] in works for d in divs), "dividends")
    for d in divs:
        works[d["work"]]["enabled"] = d["enabled"]
    for w in out:
        if w["status"] == "cut":
            w["end"] = oracle.T - 1
    holders, mask = {}, [0] * oracle.T
    for p in execs(events, "presence"):
        holders.setdefault((p["role"], p["holder"]), []).append(p)
    for (role, _), ps in holders.items():
        for p in ps:
            if p["present"] and p["competent"]:
                end = next((q["tick"] for q in ps if not q["present"] and q["tick"] > p["tick"]), oracle.T)
                for t in range(p["tick"], end):
                    mask[t] |= oracle.BIT[role]
    anticip = [a["anticipation"] for a in acts if a["kind"] == "transformation" and a["op"] == "step"
               and a["step"] == a["length"] - 1]
    return out, mask, divs, anticip, execs(events, "term")


def digest(events):
    text = "\n".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) for e in events) + "\n"
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def check_replay(events):
    for judgments_only in (True, False):
        errors = verify(events, judgments_only=judgments_only)
        require(not errors, f"Replay failed (judgments_only={judgments_only}): {errors[:1]}")


def model_for(part, cond):
    return oracle.model_a(*cond)


def one(part, cond, coalition, i, system=None):
    model = model_for(part, cond)
    seed, lin = oracle.draw(model, i)
    want = oracle.simulate(model, seed, lin, coalition)
    events = execute(system or variant(model), want["plan"])
    return model, want, events


def run_cell(job):
    part, cond, coalition = job
    model = model_for(part, cond)
    system = variant(model)
    rows = []
    for i in range(N_ZTES):
        _, want, events = one(part, cond, coalition, i, system)
        check_replay(events)
        works, mask, divs, anticip, terms = read_record(events)
        tag = f"{part} {cond} {coalition} seed {i}"
        strip = [{k: w[k] for k in ("kind", "start", "end", "status", "length", "preparation")} for w in works]
        require(strip == want["works"], f"{tag}: works differ from the oracle")
        require(mask == want["mask"], f"{tag}: presence differs from the oracle")
        require([(x["role"], x["holder"], x["competent"], x["via_pool"]) for x in terms]
                == [(x["role"], x["id"], x["competent"], x["via_pool"]) for x in want["plan"]], f"{tag}: terms")
        W = BASE["constants"]["WEIGHTS12"]
        require(all(all(d[n] == W[n][d["kind"]] for n in ("equal", "control", "super")) for d in divs), f"{tag}: dividends by goal")
        en = sum(1 for d in divs if d["enabled"])
        un = sum(1 for d in divs if not d["enabled"] and d["kind"] != "teaching")
        require((en, un) == tuple(want["values"]["K1"]), f"{tag}: enablement under K1")
        require([c["tick"] for c in execs(events, "community")] == want["candidates"], f"{tag}: community candidates")
        require(all(x == model["A"] for x in anticip), f"{tag}: anticipation")
        rows.append({"seed": i, "works": len(works), "nT": want["nT"], "nP": want["nP"], "n_teach": want["n_teach"],
                     "pool_used": want["pool_used"], "candidates": want["candidates"],
                     "values": {k: list(v) for k, v in want["values"].items()},
                     "windows": want["windows"], "duration": want["duration"], "successions": want["successions"],
                     "inherited": want["inherited"], "events": len(events), "record": digest(events)})
    return {"part": part, "condition": list(cond), "coalition": list(coalition), "runs": rows}


def jobs():
    out = [("A", key, FULL) for (part, key) in oracle.tasks() if part == "A"]
    for cap in oracle.CAPACITY:
        for S in oracle.z3.coalitions_with_T(FULL):
            if S != FULL:
                out.append(("A", (0.0, 5, "none", cap), S))
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    require(__debug__, "Run without -O. ZTES verification uses assertions.")
    problems = System(HERE).check(log=quiet)
    require(not problems, str(problems))
    start = time.time()
    with Pool(args.workers) as pool:
        results = pool.map(oracle.condition, oracle.tasks(), chunksize=1)
        hyp, dev, thresholds = oracle.hypotheses(results)
        cells = pool.map(run_cell, jobs(), chunksize=1)
    report = {"design": "DESIGN.md", "engine": "ZTES Minimal 0.1.4", "T": oracle.T, "n": oracle.N,
              "n_ztes": N_ZTES, "ztes_runs": sum(len(c["runs"]) for c in cells),
              "conditions": results, "thresholds": thresholds, "hypotheses": hyp, "deviations": dev, "ztes": cells}
    results_dir = HERE / "results"
    if args.write:
        (results_dir / "traces").mkdir(parents=True, exist_ok=True)
        for old in (results_dir / "traces").glob("*.jsonl"):
            old.unlink()
        names = {}
        for label, (part, cond, coalition, i) in zip(("community-5", "community-10-need-first"), REPRESENTATIVE):
            _, _, events = one(part, cond, coalition, i)
            cell = next(c for c in cells if c["part"] == part and c["condition"] == list(cond) and c["coalition"] == list(coalition))
            require(digest(events) == cell["runs"][i]["record"], "representative record differs")
            (results_dir / "traces" / f"{label}.jsonl").write_text(
                "".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) + "\n" for e in events), encoding="utf-8")
            names[label] = {"file": f"traces/{label}.jsonl", "part": part, "condition": list(cond),
                            "coalition": list(coalition), "seed": i}
        report["traces"] = names
        (results_dir / "summary.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        files = ["summary.json"] + [v["file"] for v in names.values()]
        lines = [hashlib.sha256((results_dir / f).read_bytes()).hexdigest() + "  " + f for f in sorted(files)]
        (results_dir / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print("written:", results_dir)
    else:
        stored = json.loads((results_dir / "summary.json").read_text(encoding="utf-8"))
        stored.pop("traces", None)
        require(stored == json.loads(json.dumps(report)), "Outcomes differ from the stored results")
    print(f"OK: {report['ztes_runs']} ZTES runs, both replays, every run equal to the oracle; "
          f"{len(oracle.tasks())} oracle conditions ({time.time() - start:.0f} s)")
    print("deviations:", dev or "none")


if __name__ == "__main__":
    main()
