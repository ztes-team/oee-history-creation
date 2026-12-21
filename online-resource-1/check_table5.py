"""Check Table 5 (Seobe V) from the stored summary and traces, offline.

The digests of SHA256SUMS.txt are verified first. The synergy indicators are then computed again here,
independently of the ZTES library code, from the coalition values stored in the summary, and compared
with the stored KPI events and with the predictions registered before the runs.
"""
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import json

if not __debug__:
    raise SystemExit("Run python check_table5.py without optimization (-O).")
root = Path(__file__).resolve().parent
for line in (root / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
    expected, name = line.split("  ", 1)
    path = (root / name).resolve()
    assert root in path.parents and sha256(path.read_bytes()).hexdigest() == expected, name

base = root / "examples" / "criterion" / "results"
summary = json.loads((base / "summary.json").read_text(encoding="utf-8"))


def trace(name):
    return [json.loads(x) for x in (base / f"{name}.jsonl").read_text(encoding="utf-8").splitlines()]


def execs(events, name):
    return [e for e in events if e["coord"]["kind"] == "exec" and e["coord"]["abstraction"] == name]


def key(members):
    return "+".join(members) if members else "-"


def subsets(agents):
    return [list(c) for r in range(len(agents) + 1) for c in combinations(agents, r)]


def dividends(v, agents):
    return {key(t): sum((-1) ** (len(t) - len(s)) * v[key(s)] for s in subsets(t)) for t in subsets(agents)}


def interaction(m, agents, t):
    rest = [a for a in agents if a not in t]
    return sum((Fraction(m[key([a for a in agents if a in t or a in b])], len(b) + 1) for b in subsets(rest)),
               Fraction(0))


def check_synergy(stored, agents, predicted):
    for h, value in stored.items():
        v = value["n_A"]["v"]
        m = dividends(v, agents)
        assert {k: x for k, x in m.items() if x} == value["n_A"]["dividends"] == predicted["dividends"], h
        iq = interaction(m, agents, agents)
        assert [iq.numerator, iq.denominator] == value["n_A"]["interaction_Q"] and iq == predicted["I_Q"], h
        assert v[key(agents)] == predicted["v_Q"], h
        for a in agents:
            s = interaction(m, agents, [a])
            assert [s.numerator, s.denominator] == value["n_A"]["shapley"][a], (h, a)
        g = value["goal"]["v"]
        mg = dividends(g, agents)
        assert {k: x for k, x in mg.items() if x} == {key(agents): 1} == value["goal"]["dividends"], h
        print(f"  history {h}: v(Q) = {v[key(agents)]}, I(Q) = {iq}, share {iq / v[key(agents)]}, "
              + ", ".join(f"Shapley {a} = {interaction(m, agents, [a])}" for a in agents))


rows = {r["id"]: r for r in summary["table5"]}
assert summary["total_runs"] == 252
assert rows["H1-E"]["runs"] == 48 and rows["H1-E"]["governing"] == 0 and rows["H1-E"]["goal"] == 0
assert rows["H1-M"]["runs"] == 48 and rows["H1-M"]["governing"] == 48 and rows["H1-M"]["goal"] == 48
assert rows["H2"]["runs"] == 32 and rows["H2"]["goal"] == 2 and rows["H2"]["governing"] == 2
assert rows["H3"]["runs"] == 16 and rows["H3"]["goal"] == 2
assert rows["H4"]["pairs"] == 48 and rows["H4"]["same_outputs"] == 48 and rows["H4"]["same_rule_address"] == 48
assert rows["H5-consent"]["governing"] == 0 and rows["H5-consent"]["goal"] == 0
assert rows["H5-coercion"]["governing"] == 2 and rows["H5-coercion"]["goal"] == 0
assert [rows[f"H6-S{i}"]["goal"] for i in range(1, 5)] == [2, 0, 0, 0]
assert rows["H6-S3"]["governing"] == 2 and rows["H6-S2"]["all_present_somewhere"] == 0
assert rows["H6-S4"]["all_present_somewhere"] == 0
for r in summary["H2"]["rows"]:
    absent = [a for a in ("aspasia", "pericles", "socrates", "alcibiades") if a not in r["coalition"]]
    assert r["goal"] == (not absent) and (not absent or r["cause"]["first_missing"] == absent[0])

quad = ["aspasia", "pericles", "socrates", "alcibiades"]
print("Synergy H2 (four agents)")
check_synergy(summary["H2"]["synergy"], quad,
              {"v_Q": 13, "I_Q": Fraction(8), "dividends": {"aspasia": 2, "aspasia+pericles": 1, "aspasia+socrates": 1,
               "aspasia+alcibiades": 1, "aspasia+pericles+socrates+alcibiades": 8}})
print("Synergy H3 (two authorities in one agent)")
check_synergy(summary["H3"]["synergy"], ["aspasia", "statesman", "alcibiades"],
              {"v_Q": 12, "I_Q": Fraction(8), "dividends": {"aspasia": 2, "aspasia+statesman": 1,
               "aspasia+alcibiades": 1, "aspasia+statesman+alcibiades": 8}})
for name, h in (("synergy-H2", "H2"), ("synergy-H3", "H3")):
    events = trace(name)
    kpi = execs(events, "synergy")
    assert len(kpi) == 1 and kpi[0]["payload"] == summary[h]["synergy"], name
    assert len(execs(events, "run")) == rows[h]["runs"], name

for h in "AB":
    governed, installed = trace(f"H4-G-{h}"), trace(f"H4-P-{h}")
    g = [e for e in execs(governed, "aspasia") if e["payload"]["kind"] == "governing"][0]
    carried = {s["role"]: s["addr"] for s in g["coord"]["carries"]["specs"]}
    spec = {e["coord"]["role"]: e["coord"]["addr"] for e in installed
            if e["coord"]["kind"] == "spec" and e["coord"].get("version") == 2}
    assert carried == spec, h                                  # the same rule, different provenance
    assert [e["payload"] for e in execs(governed, "chapter")] == [e["payload"] for e in execs(installed, "chapter")]
    assert all(e["coord"]["criterion"] == carried["criterion"] for e in execs(governed, "chapter") + execs(installed, "chapter"))
    agreed = execs(governed, "consensus")[0]
    assert agreed["coord"]["n"] < g["coord"]["n"] and agreed["payload"]["present"] == quad
    assert sorted(c["agent"] for c in agreed["payload"]["consents"]) == ["alcibiades", "pericles", "socrates"]
    end, go = trace(f"H1-E-{h}"), trace(f"H1-M-{h}")
    assert not execs(end, "seal") and execs(go, "seal")[0]["payload"]["entry"] == execs(go, "epilogue")[0]["payload"]["entry"]
    assert execs(end, "epilogue")[0]["payload"]["entry"] == ""
s3 = trace("H6-S3-A")
assert any(e["payload"]["kind"] == "governing" for e in execs(s3, "aspasia")) and not execs(s3, "chapter")
coerced = trace("H5-coercion-A")
assert execs(coerced, "chapter")[0]["payload"] == "" and not execs(coerced, "seal") and not execs(coerced, "consensus")

print("Table 5")
for r in summary["table5"]:
    print("  " + ", ".join(f"{k}={v}" for k, v in r.items() if k not in ("configuration",)))
print("Deviations from the registered design:", len(summary["deviations"]))
for d in summary["deviations"]:
    print("  ", json.dumps(d, ensure_ascii=False))
print("PASS. Stored summary and traces agree with Table 5.")
