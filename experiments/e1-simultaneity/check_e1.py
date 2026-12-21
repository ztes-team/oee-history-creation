"""Offline check of E1 without ZTES or third-party packages.

Verifies the digests of the stored results, recomputes the oracle for every stored run, recounts
the exact probabilities of the cells with rho in {0.60, 0.80} and beta = 0 by plain enumeration,
reads the ticks again from the representative records, and checks the registered predictions on
the stored exact probabilities. Python 3.10 or later.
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


def fail(message):
    problems.append(message)


for line in (RESULTS / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
    digest, name = line.split("  ", 1)
    if hashlib.sha256((RESULTS / name).read_bytes()).hexdigest() != digest:
        fail(f"digest differs: {name}")

S = json.loads((RESULTS / "summary.json").read_text(encoding="utf-8"))
exact = S["exact"]

# every stored run against the oracle
n_runs = 0
for c in S["cells"]:
    lens = oracle.lengths(c["rho"], c["kS"], c["kC"], c["beta"])
    if lens != c["lengths"]:
        fail(f"lengths differ in {c['cell']}")
    for r in c["runs"]:
        n_runs += 1
        want = oracle.timeline(r["starts"], lens, c["kS"], c["kC"])
        if want != r["ticks"] or r["outcome"] != ("goal" if want["goal"] else want["cause"]):
            fail(f"{c['cell']} run {r['run']} differs from the oracle")
        e = [r["starts"][a] + lens[a] - 1 for a in oracle.ORDER]
        consents = [want[k] for k in ("consent_pericles", "consent_socrates", "consent_alcibiades") if k in want]
        last = max(consents) if consents else -1     # the last consent given, as run.py reads it
        together = max(last + 1, max(r["starts"].values())) + 1 <= min(e)
        if together != r["co_presence"]:
            fail(f"{c['cell']} run {r['run']}: co-presence flag differs")
if n_runs != S["runs"] or n_runs != 3600:
    fail("number of runs")

# exact probabilities of a subset, recounted by plain enumeration
subset = [(rho, ks, kc, 0.0) for rho in (0.60, 0.80) for ks in oracle.KS for kc in oracle.KC]
for cell in subset:
    again = oracle.exact(*cell, method="python")
    stored = exact[oracle.cell_key(*cell)]
    if again["counts"] != stored["counts"] or again["schedules"] != stored["schedules"]:
        fail(f"exact count differs in {oracle.cell_key(*cell)}")

# representative records: the ticks read again from the trace
for outcome, t in S["traces"].items():
    events = [json.loads(x) for x in (RESULTS / t["file"]).read_text(encoding="utf-8").splitlines()]
    cell = next(c for c in S["cells"] if c["cell"] == t["cell"])
    run = cell["runs"][t["run"]]
    text = "".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) + "\n" for e in events)
    if hashlib.sha256(text.encode("utf-8")).hexdigest() != run["record"]:
        fail(f"trace {outcome}: record digest differs")
    ex = lambda name: [e["payload"] for e in events if e["coord"]["kind"] == "exec" and e["coord"]["abstraction"] == name]
    if (len(ex("seal")) == 1) != (outcome == "goal"):
        fail(f"trace {outcome}: seal")
    acts = {a["kind"]: a["tick"] for a in ex("aspasia")}
    if acts.get("governing") != run["ticks"].get("governing") or acts.get("proposal") != run["ticks"]["proposal"]:
        fail(f"trace {outcome}: ticks of Aspasia's acts")


# predictions
def p(rho, ks, kc, beta):
    a, b = exact[oracle.cell_key(rho, ks, kc, beta)]["p_goal"]
    return a / b


runs = [r for c in S["cells"] for r in c["runs"]]
h1 = all(r["co_presence"] for r in runs if r["outcome"] == "goal")
h2a = all(p(0.10, ks, kc, b) == 0 for ks in oracle.KS for kc in oracle.KC for b in oracle.BETAS)
h2b = all(all(y >= x for x, y in zip(seq, seq[1:]))
          for seq in ([p(r, ks, kc, 0.0) for r in oracle.RHOS] for ks in oracle.KS for kc in oracle.KC))
h3 = {}
for kc in oracle.KC:
    gain = [p(r, 24, kc, 0.0) - p(r, 1, kc, 0.0) for r in oracle.RHOS]
    top = max(range(6), key=lambda i: gain[i])
    h3[kc] = gain[0] == 0 and 1 <= top <= 4 and gain[5] < gain[top]
h4a = all(p(r, 24, kc, 1.0) == 0 for r in oracle.RHOS for kc in oracle.KC)
h4b = True
for r in oracle.RHOS:
    for kc in oracle.KC:
        ps = {ks: p(r, ks, kc, 1.0) for ks in oracle.KS}
        best = max(ps.values())
        if best > 0 and (ps[8] == best or ps[24] == best):
            h4b = False
h5 = sum(1 for r in runs if r.get("reversed_same")) == 360

verdicts = {"E1-H1": h1, "E1-H2 (zero at 0.10)": h2a, "E1-H2 (not decreasing in rho)": h2b,
            "E1-H3 (kC=1)": h3[1], "E1-H3 (kC=5)": h3[5], "E1-H4 (kS=24 never)": h4a,
            "E1-H4 (never best at kS>=8)": h4b, "E1-H5 (reversed agenda, 360 runs)": h5}
for name, ok in verdicts.items():
    print(f"  {name}: {'holds' if ok else 'does not hold'}")
stored_dev = sorted(S["deviations"])
print("  deviations recorded by run.py:", stored_dev or "none")

if problems:
    print("FAIL.")
    for m in problems[:20]:
        print("  " + m)
    sys.exit(1)
print(f"PASS. {n_runs} stored runs agree with the oracle; {len(subset)} cells recounted by enumeration; "
      f"{len(S['traces'])} representative records read again.")
