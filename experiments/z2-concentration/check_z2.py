"""Offline check of Z2 without ZTES or third-party packages.

Verifies the digests, recomputes the oracle for every stored ZTES run, recomputes the frequencies of
all 72 conditions (10,000 seeds each, with the run-level checks of Z2-H0 and Z2-H1) and the verdicts
on the hypotheses, and reads the works again from the representative records. Python 3.10 or later;
a few minutes on two cores.
"""
import hashlib
import json
from multiprocessing import Pool
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import oracle  # noqa: E402

RESULTS = HERE / "results"
KEYS = ("windows", "first_window", "second_window", "halt", "sigma_equal", "sigma_control", "sigma_super",
        "transformation_lengths", "waiting")


def main():
    problems = []
    for line in (RESULTS / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        if hashlib.sha256((RESULTS / name).read_bytes()).hexdigest() != digest:
            problems.append(f"digest differs: {name}")
    S = json.loads((RESULTS / "summary.json").read_text(encoding="utf-8"))

    n = 0
    for c in S["conditions"]:
        cond = (c["pi"], c["kappa"], c["A"], c["h"], c["preparation"])
        for r in c["runs"]:
            n += 1
            holders, want = oracle.run(cond, r["seed"])
            if {k: [list(h) for h in v] for k, v in holders.items()} != r["holders"]:
                problems.append(f"{c['condition']} seed {r['seed']}: holders")
            if want["counts"] != r["completed"]:
                problems.append(f"{c['condition']} seed {r['seed']}: completed works")
            for key in KEYS:
                if want[key] != r[key]:
                    problems.append(f"{c['condition']} seed {r['seed']}: {key}")
    if n != 1440:
        problems.append("number of runs")

    conds = oracle.conditions()
    with Pool(2) as pool:
        freq = dict(zip([oracle.condition_key(*c) for c in conds], pool.map(oracle.frequencies, conds, chunksize=1)))
    if json.loads(json.dumps(freq)) != S["frequencies"]:
        problems.append("oracle frequencies differ")
    hyp, dev = oracle.hypotheses(freq)
    if json.loads(json.dumps(hyp)) != S["hypotheses"] or dev != S["deviations"]:
        problems.append("verdicts differ")

    for label, t in S["traces"].items():
        events = [json.loads(x) for x in (RESULTS / t["file"]).read_text(encoding="utf-8").splitlines()]
        text = "\n".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) for e in events) + "\n"
        cell = next(c for c in S["conditions"] if c["condition"] == t["condition"])
        run = cell["runs"][t["seed"]]
        if hashlib.sha256(text.encode("utf-8")).hexdigest() != run["record"]:
            problems.append(f"trace {label}: digest")
        acts = [e["payload"] for e in events if e["coord"]["kind"] == "exec" and e["coord"]["abstraction"] == "quadrangle"]
        done = [a for a in acts if a["op"] == "step" and a["step"] == a["length"] - 1]
        if len(done) != sum(run["completed"].values()):
            problems.append(f"trace {label}: completed works")
        if [a["length"] for a in done if a["kind"] == "transformation"] != run["transformation_lengths"]:
            problems.append(f"trace {label}: lengths")

    for k, v in hyp.items():
        print(f"  {k}: {'holds' if v['holds'] else 'does not hold'}")
    print("  deviations recorded by run.py:", S["deviations"] or "none")
    if problems:
        print("FAIL.")
        for m in problems[:20]:
            print("  " + m)
        sys.exit(1)
    print(f"PASS. {n} stored runs agree with the oracle; frequencies of {len(freq)} conditions and the verdicts "
          f"recomputed; {len(S['traces'])} representative records read again.")


if __name__ == "__main__":
    main()
