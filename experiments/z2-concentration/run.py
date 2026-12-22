"""Seobe VI, Z2 on ZTES Minimal 0.1.4: concentration of synergy and Aspasia's capacity.

Computes the oracle's frequencies (10,000 seeds per condition, 72 conditions) with the run-level
checks of DESIGN.md, and executes 20 seeds per condition on ZTES (1,440 runs), each verified by
judgment replay and full derivation replay and compared, work by work and tick by tick, with the
oracle. Without --write the outcomes are compared with the stored results; nothing is rewritten.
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
N_ZTES = 20
BASE = read_directory(HERE)
W12 = BASE["constants"]["WEIGHTS12"]
REPRESENTATIVE = ((1.0, 1.0, True, 0, False), (1.0, 1.0, True, 4, True))


def quiet(message):
    pass


def require(test, reason):
    if not test:
        raise ValueError(reason)


def variant(cond):
    d = deepcopy(BASE)
    d["constants"]["ANTICIPATION"] = cond[2]
    d["constants"]["FORESIGHT"] = cond[3]
    d["constants"]["PREPARATION"] = cond[4]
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


def execute(system, holders, h):
    run = Run(system)
    for t in range(oracle.T):
        run.admit("tick", t)
        for r in oracle.ROLES:
            for k, (s, l, c) in enumerate(holders[r]):
                if s + l == t:
                    run.admit("presence", {"role": r, "holder": k, "present": False, "competent": c, "tick": t})
        for r in oracle.ROLES:
            for k, (s, l, c) in enumerate(holders[r]):
                if s == t:
                    run.admit("presence", {"role": r, "holder": k, "present": True, "competent": c, "tick": t})
        for r in oracle.ROLES:
            for k, (s, l, c) in enumerate(holders[r]):
                if max(0, s - h) == t:
                    run.admit("term", {"role": r, "holder": k, "start": s, "length": l, "competent": c, "tick": t})
        run.settle()
    return list(run.z0.prefix())


def execs(events, name):
    return [e["payload"] for e in events if e["coord"]["kind"] == "exec" and e["coord"]["abstraction"] == name]


def read_record(events):
    """Works with their lengths, competent presence per tick, dividends and anticipations, from the record alone."""
    acts = execs(events, "quadrangle")
    works = {}
    for a in acts:
        w = works.setdefault(a["work"], {"kind": a["kind"], "start": a["tick"], "end": a["tick"], "status": "cut",
                                         "length": a["length"], "preparation": a["preparation"]})
        w["end"] = a["tick"]
        if a["op"] == "abandon":
            w["status"] = "abandoned"
        elif a["step"] == a["length"] - 1:
            w["status"] = "completed"
    out = [works[k] for k in sorted(works)]
    for w in out:
        if w["status"] == "cut":
            w["end"] = oracle.T - 1
    holders, mask = {}, [0] * oracle.T
    for p in execs(events, "presence"):
        holders[(p["role"], p["holder"])] = holders.get((p["role"], p["holder"]), []) + [p]
    for (role, _), ps in holders.items():
        for p in ps:
            if p["present"] and p["competent"]:
                end = next((q["tick"] for q in ps if not q["present"] and q["tick"] > p["tick"]), oracle.T)
                for t in range(p["tick"], end):
                    mask[t] |= oracle.BIT[role]
    anticip = [a["anticipation"] for a in acts if a["kind"] == "transformation" and a["op"] == "step"
               and a["step"] == a["length"] - 1]
    return out, mask, execs(events, "synergy"), anticip, execs(events, "term")


def digest(events):
    text = "\n".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) for e in events) + "\n"
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def check_replay(events):
    for judgments_only in (True, False):
        errors = verify(events, judgments_only=judgments_only)
        require(not errors, f"Replay failed (judgments_only={judgments_only}): {errors[:1]}")


def run_condition(cond):
    system = variant(cond)
    rows = []
    for i in range(N_ZTES):
        holders, want = oracle.run(cond, i)
        events = execute(system, holders, cond[3])
        check_replay(events)
        works, mask, divs, anticip, terms = read_record(events)
        tag = f"{oracle.condition_key(*cond)} seed {i}"
        require(works == want["works"], f"{tag}: works differ from the oracle")
        require(mask == oracle.z1.masks(holders), f"{tag}: presence differs from the oracle")
        require(len(terms) == sum(len(v) for v in holders.values()), f"{tag}: terms")
        done = [w for w in works if w["status"] == "completed"]
        require([d["kind"] for d in divs] == [w["kind"] for w in done], f"{tag}: dividends")
        for d in divs:
            require(all(d[name] == W12[name][d["kind"]] for name in ("equal", "control", "super")),
                    f"{tag}: dividend differs from the weight")
        for name in ("equal", "control", "super"):
            require(abs(sum(d[name] for d in divs) / 12 - want[f"sigma_{name}"]) < 1e-9, f"{tag}: sigma {name}")
        require(all(x == cond[2] for x in anticip), f"{tag}: anticipation")
        for w in done:
            if w["kind"] == "transformation":
                require(all(mask[t] == oracle.ALL for t in range(w["start"], w["end"] + 1)), f"{tag}: Z1-H1")
        rows.append({"seed": i, "holders": {r: [list(h) for h in hs] for r, hs in holders.items()},
                     "works": len(works), "completed": want["counts"],
                     "transformation_lengths": want["transformation_lengths"], "waiting": want["waiting"],
                     "windows": want["windows"], "first_window": want["first_window"],
                     "second_window": want["second_window"], "halt": want["halt"],
                     "sigma_equal": want["sigma_equal"], "sigma_control": want["sigma_control"],
                     "sigma_super": want["sigma_super"], "events": len(events), "record": digest(events)})
    return {"condition": oracle.condition_key(*cond), "pi": cond[0], "kappa": cond[1], "A": cond[2],
            "h": cond[3], "preparation": cond[4], "runs": rows}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    require(__debug__, "Run without -O. ZTES verification uses assertions.")
    problems = System(HERE).check(log=quiet)
    require(not problems, str(problems))
    start = time.time()
    conds = oracle.conditions()
    with Pool(args.workers) as pool:
        freq = dict(zip([oracle.condition_key(*c) for c in conds], pool.map(oracle.frequencies, conds, chunksize=1)))
        hyp, dev = oracle.hypotheses(freq)
        cells = pool.map(run_condition, conds, chunksize=1)
    report = {"design": "DESIGN.md", "engine": "ZTES Minimal 0.1.4", "T": oracle.T, "n_oracle": oracle.N_ORACLE,
              "n_ztes": N_ZTES, "ztes_runs": sum(len(c["runs"]) for c in cells),
              "frequencies": freq, "hypotheses": hyp, "deviations": dev, "conditions": cells}
    results = HERE / "results"
    if args.write:
        (results / "traces").mkdir(parents=True, exist_ok=True)
        for old in (results / "traces").glob("*.jsonl"):
            old.unlink()
        cell = {c["condition"]: c for c in cells}
        a, b = (cell[oracle.condition_key(*c)]["runs"] for c in REPRESENTATIVE)
        seed = next(i for i in range(N_ZTES) if b[i]["completed"]["transformation"] > a[i]["completed"]["transformation"])
        names = {}
        for label, cond in zip(("z1-policy", "capacity"), REPRESENTATIVE):
            run = cell[oracle.condition_key(*cond)]["runs"][seed]
            holders = {k: [tuple(h) for h in v] for k, v in run["holders"].items()}
            events = execute(variant(cond), holders, cond[3])
            require(digest(events) == run["record"], "representative record differs")
            (results / "traces" / f"{label}.jsonl").write_text(
                "".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) + "\n" for e in events), encoding="utf-8")
            names[label] = {"file": f"traces/{label}.jsonl", "condition": oracle.condition_key(*cond), "seed": seed}
        report["traces"] = names
        (results / "summary.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        files = ["summary.json"] + [v["file"] for v in names.values()]
        lines = [hashlib.sha256((results / f).read_bytes()).hexdigest() + "  " + f for f in sorted(files)]
        (results / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print("written:", results)
    else:
        stored = json.loads((results / "summary.json").read_text(encoding="utf-8"))
        stored.pop("traces", None)
        require(stored == json.loads(json.dumps(report)), "Outcomes differ from the stored results")
    print(f"OK: {report['ztes_runs']} ZTES runs, both replays, every run equal to the oracle; "
          f"oracle {oracle.N_ORACLE} seeds x {len(freq)} conditions ({time.time() - start:.0f} s)")
    print("deviations:", dev or "none")


if __name__ == "__main__":
    main()
