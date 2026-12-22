"""Offline check of Z1 without ZTES or third-party packages.

Verifies the digests, recomputes the oracle for every stored ZTES run and the frequencies of every
condition (20,000 seeds each), reads the works again from the representative records, and checks
the registered predictions. Python 3.10 or later; about half a minute.
"""
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import oracle  # noqa: E402

RESULTS = HERE / "results"
problems = []
for line in (RESULTS / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
    digest, name = line.split("  ", 1)
    if hashlib.sha256((RESULTS / name).read_bytes()).hexdigest() != digest:
        problems.append(f"digest differs: {name}")
S = json.loads((RESULTS / "summary.json").read_text(encoding="utf-8"))

n = 0
for c in S["conditions"]:
    cond = (c["pi"], c["kappa"], c["A"])
    for r in c["runs"]:
        n += 1
        holders, want = oracle.run(cond, r["seed"])
        if {k: [list(h) for h in v] for k, v in holders.items()} != r["holders"]:
            problems.append(f"{c['condition']} seed {r['seed']}: holders")
        for key in ("windows", "first_window", "second_window", "halt", "sigma_equal", "sigma_control"):
            if want[key] != r[key]:
                problems.append(f"{c['condition']} seed {r['seed']}: {key}")
if n != 1200:
    problems.append("number of runs")

freq = {oracle.condition_key(*c): oracle.frequencies(c) for c in oracle.conditions()}
if json.loads(json.dumps(freq)) != S["frequencies"]:
    problems.append("oracle frequencies differ")

for outcome, t in S["traces"].items():
    events = [json.loads(x) for x in (RESULTS / t["file"]).read_text(encoding="utf-8").splitlines()]
    text = "".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) + "\n" for e in events)
    cell = next(c for c in S["conditions"] if c["condition"] == t["condition"])
    run = cell["runs"][t["seed"]]
    if hashlib.sha256(text.encode("utf-8")).hexdigest() != run["record"]:
        problems.append(f"trace {outcome}: digest")
    acts = [e["payload"] for e in events if e["coord"]["kind"] == "exec" and e["coord"]["abstraction"] == "quadrangle"]
    done = sum(1 for a in acts if a["op"] == "step" and a["step"] == oracle.LENGTH[a["kind"]] - 1)
    if done != sum(run["completed"].values()):
        problems.append(f"trace {outcome}: completed works")

p = {(c[0], c[1]): freq[oracle.condition_key(*c)]["p_second_given_first"] for c in oracle.conditions() if c[2]}
verdicts = {
    "Z1-H1, Z1-H3, Z1-H4 (recorded violations)": all(S["hypotheses"][k]["violations"] == 0 for k in ("Z1-H1", "Z1-H3", "Z1-H4")),
    "Z1-H2 (Aspasia's share largest)": S["hypotheses"]["Z1-H2"]["violations_aspasia_largest"] == 0,
    "Z1-H5 (below 0.10 for pi <= 0.5)": all(p[(pi, k)] < 0.10 for pi in (0.0, 0.5) for k in oracle.KAPPAS),
    "Z1-H5 (not decreasing in pi)": all(p[(0.0, k)] <= p[(0.5, k)] <= p[(1.0, k)] for k in oracle.KAPPAS),
    "Z1-H5 (not decreasing in kappa)": all(p[(pi, 0.5)] <= p[(pi, 1.0)] for pi in oracle.PIS),
}
for name, ok in verdicts.items():
    print(f"  {name}: {'holds' if ok else 'does not hold'}")
print("  deviations recorded by run.py:", S["deviations"] or "none")
if problems:
    print("FAIL.")
    for m in problems[:20]:
        print("  " + m)
    sys.exit(1)
print(f"PASS. {n} stored runs agree with the oracle; frequencies of {len(freq)} conditions recomputed; "
      f"{len(S['traces'])} representative records read again.")
