"""Offline check of Z3 without ZTES or third-party packages.

Verifies the digests, recomputes the oracle for every stored ZTES run, recomputes every part of the
design (A–D and the person-level game) and the verdicts on the hypotheses, and reads the works again
from the representative records. Python 3.10 or later; about ten minutes on two cores.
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
KEYS = ("nT", "nP", "V_en", "V_un", "windows", "duration", "successions", "inherited")


def model_for(part, cond):
    return oracle.model_of(*cond) if part == "A" else oracle.model_b(*cond)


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
            want = oracle.simulate(model, oracle.draw(model, r["seed"]), tuple(c["coalition"]))
            for key in KEYS:
                if want[key] != r[key]:
                    problems.append(f"{c['part']} {c['condition']} {c['coalition']} seed {r['seed']}: {key}")
    if n != 960:
        problems.append("number of ZTES runs")

    with Pool(2) as pool:
        parts = oracle.assemble(pool.map(oracle.run_task, oracle.tasks(), chunksize=1))
    if json.loads(json.dumps(parts)) != S["parts"]:
        problems.append("oracle results differ")
    hyp, dev = oracle.hypotheses(parts)
    if json.loads(json.dumps(hyp)) != S["hypotheses"] or dev != S["deviations"]:
        problems.append("verdicts differ")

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
        if len(done) != run["nT"] + run["nP"]:
            problems.append(f"trace {label}: completed works")
        divs = [e["payload"] for e in events if e["coord"]["kind"] == "exec" and e["coord"]["abstraction"] == "synergy"]
        if sum(1 for d in divs if d["enabled"]) != run["V_en"]:
            problems.append(f"trace {label}: enabled works")

    for k, v in hyp.items():
        print(f"  {k}: {'holds' if v['holds'] else 'does not hold'}")
    print("  deviations recorded by run.py:", S["deviations"] or "none")
    if problems:
        print("FAIL.")
        for m in problems[:20]:
            print("  " + m)
        sys.exit(1)
    print(f"PASS. {n} stored ZTES runs agree with the oracle; all parts and the verdicts recomputed; "
          f"{len(S['traces'])} representative records read again.")


if __name__ == "__main__":
    main()
