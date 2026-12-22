"""Offline check of Z5 without ZTES or third-party packages.

Verifies the digests, recomputes the oracle for every stored ZTES run, recomputes every condition
with every coalition, the thresholds and the verdicts, and reads the works again from the
representative records. Python 3.10 or later; several minutes on two cores.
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
KEYS = ("nT", "nP", "n_teach", "pool_used", "candidates", "windows", "duration", "successions", "inherited")


def model_for(part, cond):
    return oracle.model_a(*cond)


def main():
    problems = []
    for line in (RESULTS / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        if hashlib.sha256((RESULTS / name).read_bytes()).hexdigest() != digest:
            problems.append(f"digest differs: {name}")
    S = json.loads((RESULTS / "summary.json").read_text(encoding="utf-8"))

    n = 0
    for c in S["ztes"]:
        model = model_for(c["part"], tuple(c["condition"]))
        for r in c["runs"]:
            n += 1
            seed, lin = oracle.draw(model, r["seed"])
            want = oracle.simulate(model, seed, lin, tuple(c["coalition"]))
            for key in KEYS:
                if want[key] != r[key]:
                    problems.append(f"{c['condition']} {c['coalition']} seed {r['seed']}: {key}")
            if {k: list(v) for k, v in want["values"].items()} != r["values"]:
                problems.append(f"{c['condition']} {c['coalition']} seed {r['seed']}: values")
    if n != 500:
        problems.append("number of ZTES runs")

    with Pool(2) as pool:
        results = pool.map(oracle.condition, oracle.tasks(), chunksize=1)
    if json.loads(json.dumps(results)) != S["conditions"]:
        problems.append("oracle results differ")
    hyp, dev, thresholds = oracle.hypotheses(results)
    if (json.loads(json.dumps(hyp)) != S["hypotheses"] or dev != S["deviations"]
            or json.loads(json.dumps(thresholds)) != S["thresholds"]):
        problems.append("verdicts or thresholds differ")

    for label, t in S["traces"].items():
        events = [json.loads(x) for x in (RESULTS / t["file"]).read_text(encoding="utf-8").splitlines()]
        text = "\n".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) for e in events) + "\n"
        cell = next(c for c in S["ztes"] if c["part"] == t["part"] and c["condition"] == t["condition"]
                    and c["coalition"] == t["coalition"])
        run = cell["runs"][t["seed"]]
        if hashlib.sha256(text.encode("utf-8")).hexdigest() != run["record"]:
            problems.append(f"trace {label}: digest")
        acts = [e["payload"] for e in events if e["coord"]["kind"] == "exec" and e["coord"]["abstraction"] == "quadrangle"]
        done = [a for a in acts if a["op"] == "step" and a["step"] == a["length"] - 1]
        if sum(1 for a in done if a["kind"] == "teaching") != run["n_teach"]:
            problems.append(f"trace {label}: teachings")
        terms = [e["payload"] for e in events if e["coord"]["kind"] == "exec" and e["coord"]["abstraction"] == "term"]
        if sum(1 for x in terms if x["via_pool"]) != run["pool_used"]:
            problems.append(f"trace {label}: pool successions")
        cands = [e["payload"]["tick"] for e in events if e["coord"]["kind"] == "exec" and e["coord"]["abstraction"] == "community"]
        if cands != run["candidates"]:
            problems.append(f"trace {label}: community candidates")

    for k, v in hyp.items():
        print(f"  {k}: {'holds' if v['holds'] else 'does not hold'}")
    print("  deviations recorded by run.py:", S["deviations"] or "none")
    if problems:
        print("FAIL.")
        for m in problems[:20]:
            print("  " + m)
        sys.exit(1)
    print(f"PASS. {n} stored ZTES runs agree with the oracle; {len(results)} conditions, the thresholds and the "
          f"verdicts recomputed; {len(S['traces'])} representative records read again.")


if __name__ == "__main__":
    main()
