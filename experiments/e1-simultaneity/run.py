"""Seobe VI, E1 on ZTES Minimal 0.1.4: simultaneity against capability (DESIGN.md).

Executes N = 20 schedules in each of 180 cells (3,600 runs) and repeats 2 schedules per cell with
the agenda in reverse order. Every run is verified by judgment replay and full derivation replay and
compared, tick by tick, with the oracle. The exact probabilities come from the oracle. Without
--write the outcomes are compared with the stored results; nothing is rewritten.
"""
import argparse
from copy import deepcopy
import hashlib
import json
from multiprocessing import Pool
from pathlib import Path
import random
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

BOUNDARY = ("scene", "speech", "priority", "tick", "presence")
ORDER = oracle.ORDER
FOCAL = ("korak", "pljesak", "glas", "truba")                  # KPGT
N = 20
REVERSED = 2
BASE = read_directory(HERE)
INPUTS = json.loads((HERE / "inputs.json").read_text(encoding="utf-8"))
HISTORY = INPUTS["histories"]["A"]


def quiet(message):
    pass


def require(test, reason):
    if not test:
        raise ValueError(reason)


def seed_of(cell):
    return int(hashlib.sha256(("E1|" + oracle.cell_key(*cell)).encode()).hexdigest()[:8], 16)


def schedules(cell):
    lens = oracle.lengths(*cell)
    rng = random.Random(seed_of(cell))
    return lens, [{a: rng.randrange(0, oracle.T - lens[a] + 1) for a in ORDER} for _ in range(N)]


def variant(k_s, k_c):
    d = deepcopy(BASE)
    d["constants"]["K_S"], d["constants"]["K_C"] = k_s, k_c
    return System.from_dict(d)


class Run:
    """One execution: the boundary occurrences given by the driver, and the agenda, which visits the
    abstractions in system order or, for the control, in reverse order."""

    def __init__(self, system, reverse=False):
        self.system = system
        self.order = [a for a in system.abstractions if a not in BOUNDARY]
        if reverse:
            self.order.reverse()
        self.z0 = system.run(MemoryStore(), log=quiet, plan=[{"phase": 1}, {"phase": 2}])
        self.outcomes = system.outcomes

    def admit(self, name, occurrence=None):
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


def execute(system, starts, lens, reverse=False):
    run = Run(system, reverse)
    motifs = system.definition["constants"]["MOTIFS"]
    for index, (motif, order) in enumerate(zip(motifs, HISTORY, strict=True)):
        if index == 2:
            run.admit("speech", INPUTS["speech"])
        run.admit("scene", {"motif": motif, "order": order})
    run.settle()
    run.admit("priority", list(FOCAL))
    last = max(starts[a] + lens[a] for a in ORDER)
    for t in range(oracle.T):
        run.admit("tick", t)
        for a in ORDER:
            if starts[a] + lens[a] == t:
                run.admit("presence", {"agent": a, "present": False})
        for a in ORDER:
            if starts[a] == t:
                run.admit("presence", {"agent": a, "present": True})
        run.settle()
        if t >= last:
            break
    return list(run.z0.prefix())


def execs(events, name):
    return [e for e in events if e["coord"]["kind"] == "exec" and e["coord"]["abstraction"] == name]


def read_record(events):
    """The ticks of every step and the cause of a failure, read from the record alone."""
    acts = {e["payload"]["kind"]: e["payload"]["tick"] for e in execs(events, "aspasia")}
    out = {"certificate": acts.get("certificate"), "proposal": acts.get("proposal")}
    consent = {a: [e["payload"]["tick"] for e in execs(events, a)] for a in ("pericles", "socrates", "alcibiades")}
    inquiry = [e["payload"]["tick"] for e in execs(events, "inquiry")]
    agreed = [e["payload"]["tick"] for e in execs(events, "consensus")]
    chapter = [e["payload"]["tick"] for e in execs(events, "chapter")]
    seal = execs(events, "seal")
    for a in ("pericles", "socrates", "alcibiades"):
        require(len(consent[a]) <= 1, "more than one consent")
    if consent["pericles"]:
        out["consent_pericles"] = consent["pericles"][0]
    if consent["socrates"]:
        out["inquiry"] = [inquiry[0], inquiry[-1]]
        out["consent_socrates"] = consent["socrates"][0]
    if consent["alcibiades"]:
        out["consent_alcibiades"] = consent["alcibiades"][0]
    if agreed:
        out["consensus"] = agreed[0]
    if "governing" in acts:
        out["governing"] = acts["governing"]
    if len(chapter) == oracle.ITEMS:
        out["chapter"] = [chapter[0], chapter[-1]]
    out["goal"] = len(seal) == 1
    if out["goal"]:
        out["cause"] = None
    elif not consent["pericles"]:
        out["cause"] = "pericles"
    elif not consent["socrates"]:
        out["cause"] = "socrates"
    elif not consent["alcibiades"]:
        out["cause"] = "alcibiades"
    elif "governing" not in acts:
        out["cause"] = "simultaneity"
    else:
        out["cause"] = "execution"
    return out


def co_presence(events):
    """E1-H1: are there two consecutive ticks, after the last consent, with all four present?"""
    status, ticks, now, last_consent = {a: False for a in ORDER}, [], -1, -1
    for e in events:
        c = e["coord"]
        if c["kind"] != "exec":
            continue
        if c["abstraction"] == "tick":
            if now >= 0 and all(status.values()):
                ticks.append(now)
            now = e["payload"]
        elif c["abstraction"] == "presence":
            status[e["payload"]["agent"]] = e["payload"]["present"]
        elif c["abstraction"] in ("pericles", "socrates", "alcibiades"):
            last_consent = max(last_consent, e["payload"]["tick"])
    if now >= 0 and all(status.values()):
        ticks.append(now)
    late = [t for t in ticks if t > last_consent]
    return any(t + 1 in late for t in late)


def check_replay(events):
    for judgments_only in (True, False):
        errors = verify(events, judgments_only=judgments_only)
        require(not errors, f"Replay failed (judgments_only={judgments_only}): {errors[:1]}")


def digest(events):
    text = "\n".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) for e in events) + "\n"
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def one(system, cell, j, starts, lens):
    events = execute(system, starts, lens)
    check_replay(events)
    rec = read_record(events)
    want = oracle.timeline(starts, lens, cell[1], cell[2])
    require(rec == want, f"{oracle.cell_key(*cell)} run {j}: record {rec} differs from oracle {want}")
    row = {"run": j, "starts": starts, "outcome": "goal" if rec["goal"] else rec["cause"], "ticks": rec,
           "co_presence": co_presence(events), "events": len(events), "record": digest(events)}
    if j < REVERSED:
        back = execute(system, starts, lens, reverse=True)
        check_replay(back)
        require(read_record(back) == rec, f"{oracle.cell_key(*cell)} run {j}: reversed agenda differs")
        row["reversed_same"] = True
    return row


def run_cell(cell):
    lens, plan = schedules(cell)
    system = variant(cell[1], cell[2])
    rows = [one(system, cell, j, starts, lens) for j, starts in enumerate(plan)]
    return {"cell": oracle.cell_key(*cell), "rho": cell[0], "kS": cell[1], "kC": cell[2], "beta": cell[3],
            "seed": seed_of(cell), "lengths": lens, "runs": rows}


# ---- predictions (DESIGN.md, registered before the first run) ----

def p(ex, key):
    a, b = ex[key]["p_goal"]
    return a / b


def hypotheses(cells, exact):
    out, dev = {}, []
    runs = [r for c in cells for r in c["runs"]]
    h1 = [r for r in runs if r["outcome"] == "goal" and not r["co_presence"]]
    out["E1-H1"] = {"goal_runs": sum(r["outcome"] == "goal" for r in runs), "without_co_presence": len(h1)}
    if h1:
        dev.append("E1-H1")
    key = oracle.cell_key
    low = [k for k in exact if exact[k]["rho"] == 0.10 and exact[k]["p_goal"][0] > 0]
    mono = []
    for ks in oracle.KS:
        for kc in oracle.KC:
            seq = [p(exact, key(r, ks, kc, 0.0)) for r in oracle.RHOS]
            if any(b < a for a, b in zip(seq, seq[1:])):
                mono.append([ks, kc, seq])
    out["E1-H2"] = {"cells_at_0.10_with_goal": low, "decreasing_in_rho": mono}
    if low or mono:
        dev.append("E1-H2")
    h3 = {}
    for kc in oracle.KC:
        gain = [p(exact, key(r, 24, kc, 0.0)) - p(exact, key(r, 1, kc, 0.0)) for r in oracle.RHOS]
        top = max(range(len(gain)), key=lambda i: gain[i])
        ok = gain[0] == 0 and 1 <= top <= 4 and gain[5] < gain[top]
        h3[f"kC={kc}"] = {"gain": gain, "argmax_rho": oracle.RHOS[top], "holds": ok}
        if not ok:
            dev.append(f"E1-H3 kC={kc}")
    out["E1-H3"] = h3
    h4_24 = [k for k in exact if exact[k]["beta"] == 1.0 and exact[k]["kS"] == 24 and exact[k]["p_goal"][0] > 0]
    h4_best = []
    for r in oracle.RHOS:
        for kc in oracle.KC:
            ps = {ks: p(exact, key(r, ks, kc, 1.0)) for ks in oracle.KS}
            best = max(ps.values())
            if best > 0 and any(ps[ks] == best for ks in (8, 24)):
                h4_best.append([r, kc, ps])
    out["E1-H4"] = {"kS=24_with_goal": h4_24, "best_at_kS>=8": h4_best}
    if h4_24 or h4_best:
        dev.append("E1-H4")
    out["E1-H5"] = {"runs": len(runs), "agree_with_oracle": len(runs),
                    "reversed_runs": sum(1 for r in runs if r.get("reversed_same"))}
    explore = {}
    for beta in (0.5, 1.0):
        for kc in oracle.KC:
            for r in oracle.RHOS:
                ps = {ks: p(exact, key(r, ks, kc, beta)) for ks in oracle.KS}
                best = max(ps.values())
                explore[f"beta={beta}|kC={kc}|rho={r:.2f}"] = {
                    "best_kS": [ks for ks in oracle.KS if ps[ks] == best and best > 0], "p": ps}
    out["exploratory"] = explore
    return out, dev


def summarize(cells, exact, elapsed):
    hyp, dev = hypotheses(cells, exact)
    return {"design": "DESIGN.md", "engine": "ZTES Minimal 0.1.4", "T": oracle.T, "N": N,
            "runs": sum(len(c["runs"]) for c in cells),
            "reversed_runs": sum(1 for c in cells for r in c["runs"] if r.get("reversed_same")),
            "hypotheses": hyp, "deviations": dev, "exact": exact, "cells": cells}, elapsed


def representative(cells):
    """One success and one record for each cause: the first such run in the fixed order of cells."""
    found = {}
    for c in cells:
        for r in c["runs"]:
            if r["outcome"] not in found:
                found[r["outcome"]] = (c, r)
    return found


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    require(__debug__, "Run without -O. ZTES verification uses assertions.")
    problems = System(HERE).check(log=quiet)
    require(not problems, str(problems))
    start = time.time()
    grid = oracle.cells()
    with Pool(args.workers) as pool:
        cells = pool.map(run_cell, grid, chunksize=1)
    exact = {}
    for cell in grid:
        ex = oracle.exact(*cell)
        ex.update({"rho": cell[0], "kS": cell[1], "kC": cell[2], "beta": cell[3]})
        exact[oracle.cell_key(*cell)] = ex
    report, elapsed = summarize(cells, exact, time.time() - start)
    results = HERE / "results"
    if args.write:
        (results / "traces").mkdir(parents=True, exist_ok=True)
        for old in (results / "traces").glob("*.jsonl"):
            old.unlink()
        names = {}
        for outcome, (c, r) in representative(cells).items():
            cell = (c["rho"], c["kS"], c["kC"], c["beta"])
            events = execute(variant(c["kS"], c["kC"]), r["starts"], c["lengths"])
            require(digest(events) == r["record"], "representative record differs")
            name = f"{outcome}.jsonl"
            (results / "traces" / name).write_text(
                "".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) + "\n" for e in events), encoding="utf-8")
            names[outcome] = {"file": f"traces/{name}", "cell": c["cell"], "run": r["run"]}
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
    print(f"OK: {report['runs']} ZTES runs and {report['reversed_runs']} reversed-agenda repetitions, "
          f"both replays, every run equal to the oracle; {len(exact)} cells counted exactly "
          f"({elapsed:.0f} s)")
    print("deviations:", report["deviations"] or "none")


if __name__ == "__main__":
    main()
