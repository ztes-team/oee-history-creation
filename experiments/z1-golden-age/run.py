"""Seobe VI, Z1 on ZTES Minimal 0.1.4: the golden age as a process of Aspasia's quadrangle.

Computes the oracle's frequencies (20,000 seeds per condition) and executes 100 seeds per
condition on ZTES (1,200 runs), each verified by judgment replay and full derivation replay and
compared, work by work and tick by tick, with the oracle. Without --write the outcomes are compared
with the stored results; nothing is rewritten.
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

BOUNDARY = ("tick", "presence")
N_ZTES = 100
BASE = read_directory(HERE)
W12 = BASE["constants"]["WEIGHTS12"]


def quiet(message):
    pass


def require(test, reason):
    if not test:
        raise ValueError(reason)


def variant(anticipation):
    d = deepcopy(BASE)
    d["constants"]["ANTICIPATION"] = anticipation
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


def execute(system, holders):
    run = Run(system)
    for t in range(oracle.T):
        run.admit("tick", t)
        for r in oracle.ROLES:
            for h, (s, l, c) in enumerate(holders[r]):
                if s + l == t:
                    run.admit("presence", {"role": r, "holder": h, "present": False, "competent": c, "tick": t})
        for r in oracle.ROLES:
            for h, (s, l, c) in enumerate(holders[r]):
                if s == t:
                    run.admit("presence", {"role": r, "holder": h, "present": True, "competent": c, "tick": t})
        run.settle()
    return list(run.z0.prefix())


def execs(events, name):
    return [e["payload"] for e in events if e["coord"]["kind"] == "exec" and e["coord"]["abstraction"] == name]


def read_record(events):
    """Works, competent presence per tick, dividends and anticipations, read from the record alone."""
    length = {k: d for k, _, d in BASE["constants"]["WORKS"]}
    acts = execs(events, "quadrangle")
    works = {}
    for a in acts:
        w = works.setdefault(a["work"], {"kind": a["kind"], "start": a["tick"], "end": a["tick"], "status": "cut"})
        w["end"] = a["tick"]
        if a["op"] == "abandon":
            w["status"] = "abandoned"
        elif a["step"] == length[a["kind"]] - 1:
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
               and a["step"] == length["transformation"] - 1]
    return out, mask, execs(events, "synergy"), anticip


def digest(events):
    text = "\n".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) for e in events) + "\n"
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def check_replay(events):
    for judgments_only in (True, False):
        errors = verify(events, judgments_only=judgments_only)
        require(not errors, f"Replay failed (judgments_only={judgments_only}): {errors[:1]}")


def run_condition(cond):
    system = variant(cond[2])
    rows = []
    for i in range(N_ZTES):
        holders, want = oracle.run(cond, i)
        events = execute(system, holders)
        check_replay(events)
        works, mask, divs, anticip = read_record(events)
        tag = f"{oracle.condition_key(*cond)} seed {i}"
        require(works == want["works"], f"{tag}: works differ from the oracle")
        require(mask == oracle.masks(holders), f"{tag}: presence differs from the oracle")
        done = [w for w in works if w["status"] == "completed"]
        require([d["kind"] for d in divs] == [w["kind"] for w in done], f"{tag}: dividends")
        for d in divs:
            require(d["equal"] == W12["equal"][d["kind"]] and d["control"] == W12["control"][d["kind"]],
                    f"{tag}: Z1-H2 dividend differs from the weight")
        require(abs(sum(d["equal"] for d in divs) / 12 - want["sigma_equal"]) < 1e-9, f"{tag}: sigma")
        require(all(x == cond[2] for x in anticip), f"{tag}: anticipation")
        for w in done:
            if w["kind"] == "transformation":
                require(all(mask[t] == oracle.ALL for t in range(w["start"], w["end"] + 1)), f"{tag}: Z1-H1")
        fw = want["first_window"]
        rows.append({"seed": i, "holders": {r: [list(h) for h in hs] for r, hs in holders.items()},
                     "works": len(works), "completed": want["counts"], "windows": want["windows"],
                     "first_window": fw, "second_window": want["second_window"], "halt": want["halt"],
                     "sigma_equal": want["sigma_equal"], "sigma_control": want["sigma_control"],
                     "events": len(events), "record": digest(events)})
    return {"condition": oracle.condition_key(*cond), "pi": cond[0], "kappa": cond[1], "A": cond[2], "runs": rows}


# ---- predictions (DESIGN.md) on all oracle seeds ----

def predictions(freq):
    dev, out = [], {}
    h1 = h2 = h3 = h4 = 0
    for cond in oracle.conditions():
        for i in range(oracle.N_ORACLE):
            holders, r = oracle.run(cond, i)
            m = oracle.masks(holders)
            for w in r["works"]:
                if w["status"] == "completed" and w["kind"] == "transformation":
                    if not all(m[t] == oracle.ALL for t in range(w["start"], w["end"] + 1)):
                        h1 += 1
            sh = r["shapley_equal"]
            if r["sigma_equal"] > 0 and not all(sh["T"] >= sh[x] for x in oracle.ROLES):
                h2 += 1
            for a, b in r["windows"]:
                iv = [iv for iv in r["co_presence"] if iv[0] <= a and b <= iv[1]]
                if len(iv) != 1 or not (iv[0][1] - b <= 6 or b + 7 > oracle.T - 1):
                    h3 += 1
            if not cond[2] and (r["second_window"] or (r["first_window"] and r["first_window"]["class"] == "migration")):
                h4 += 1
    out["Z1-H1"] = {"violations": h1}
    out["Z1-H2"] = {"violations_aspasia_largest": h2, "dividends": "checked in every ZTES run"}
    out["Z1-H3"] = {"violations": h3}
    out["Z1-H4"] = {"violations": h4}
    for k in ("Z1-H1", "Z1-H3", "Z1-H4"):
        if out[k]["violations"]:
            dev.append(k)
    if h2:
        dev.append("Z1-H2")
    p = {(c[0], c[1]): freq[oracle.condition_key(*c)]["p_second_given_first"] for c in oracle.conditions() if c[2]}
    below = all(p[(pi, k)] < 0.10 for pi in (0.0, 0.5) for k in oracle.KAPPAS)
    mono_pi = all(p[(0.0, k)] <= p[(0.5, k)] <= p[(1.0, k)] for k in oracle.KAPPAS)
    mono_k = all(p[(pi, 0.5)] <= p[(pi, 1.0)] for pi in oracle.PIS)
    out["Z1-H5"] = {"p_second_given_first": {f"pi={a}|kappa={b}": v for (a, b), v in p.items()},
                    "below_0.10_for_pi<=0.5": below, "non_decreasing_in_pi": mono_pi, "non_decreasing_in_kappa": mono_k}
    if not (below and mono_pi and mono_k):
        dev.append("Z1-H5")
    return out, dev


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    require(__debug__, "Run without -O. ZTES verification uses assertions.")
    problems = System(HERE).check(log=quiet)
    require(not problems, str(problems))
    start = time.time()
    freq = {oracle.condition_key(*c): oracle.frequencies(c) for c in oracle.conditions()}
    hyp, dev = predictions(freq)
    with Pool(args.workers) as pool:
        cells = pool.map(run_condition, oracle.conditions(), chunksize=1)
    report = {"design": "DESIGN.md", "engine": "ZTES Minimal 0.1.4", "T": oracle.T, "n_oracle": oracle.N_ORACLE,
              "n_ztes": N_ZTES, "ztes_runs": sum(len(c["runs"]) for c in cells),
              "frequencies": freq, "hypotheses": hyp, "deviations": dev, "conditions": cells}
    results = HERE / "results"
    if args.write:
        (results / "traces").mkdir(parents=True, exist_ok=True)
        for old in (results / "traces").glob("*.jsonl"):
            old.unlink()
        names = {}
        for c in cells:                       # the first ZTES run of each outcome, in condition order
            for r in c["runs"]:
                fw = r["first_window"]
                outcome = fw["class"] if fw else "no-founding"
                if outcome in names:
                    continue
                cond = (c["pi"], c["kappa"], c["A"])
                holders = {k: [tuple(h) for h in v] for k, v in r["holders"].items()}
                events = execute(variant(c["A"]), holders)
                require(digest(events) == r["record"], "representative record differs")
                (results / "traces" / f"{outcome}.jsonl").write_text(
                    "".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) + "\n" for e in events), encoding="utf-8")
                names[outcome] = {"file": f"traces/{outcome}.jsonl", "condition": c["condition"], "seed": r["seed"]}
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
