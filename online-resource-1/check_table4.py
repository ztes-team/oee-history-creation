"""Check Table 4 from the stored summaries and the corresponding event traces."""
from pathlib import Path
from collections import Counter
from itertools import permutations
from hashlib import sha256
import json

if not __debug__:
    raise SystemExit("Run python check_table4.py without optimization (-O).")
root = Path(__file__).resolve().parent
base = root / "examples" / "migrations"
for line in (root / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
    expected, name = line.split("  ", 1)
    path = (root / name).resolve()
    assert root in path.parents and sha256(path.read_bytes()).hexdigest() == expected, name

priority = ("korak", "pljesak", "glas", "truba")
universe = set(permutations(priority))

def get(name):
    return (base / name).read_text(encoding="utf-8-sig")

def J(name):
    return json.loads(get(name))

def index(rows, key):
    result = {tuple(row["priority"]): tuple(row[key]) for row in rows}
    assert len(rows) == 24 and set(result) == universe
    assert set(result.values()) <= universe
    return result

direct = J("results/summary.json")
selection = J("selection/results/summary.json")
synthesis = J("synthesis/results/summary.json")
assert direct["priority"] == list(priority)

for h in "AB":
    s, t = selection["cases"][h], synthesis["cases"][h]
    assert s["history"] == t["history"] and s["choice"] == "precedence"
    a = index(direct["orders"], h)
    b = index(s["orders"], "selected")
    c = index(t["orders"], "shortest")
    g = index(t["orders"], "selective")
    assert a == b == c
    assert index(t["orders"], "analogy") == index(t["orders"], "precedence") == a
    assert [len(set(row.values())) for row in (a, b, c, g)] == [6, 6, 6, 4]
    differences = Counter(
        next(i + 1 for i in range(4) if score[i] != g[u][i])
        for u, score in a.items() if score != g[u]
    )
    assert differences == ({3: 8} if h == "A" else {1: 8})
    paths = [f"results/{h}.jsonl", f"selection/results/{h}.jsonl",
             f"synthesis/results/{h}-shortest.jsonl", f"synthesis/results/{h}.jsonl"]
    rec = [[json.loads(x) for x in get(f).splitlines()] for f in paths]
    assert rec[0][20]["coord"]["carries"]["specs"][0]["addr"] == rec[1][29]["coord"]["carries"]["specs"][0]["addr"]
    assert [rec[1][n]["coord"]["abstraction"] for n in (23, 27, 28)] == ["forecast", "assess", "choose"]
    assert rec[1][28]["payload"]["method"] == "precedence"
    for trace, code in zip(rec[2:], ("1E" if h == "A" else "4E", "14&E")):
        assert trace[30]["coord"]["abstraction"] == "synthesize"
        assert trace[30]["payload"]["best"] == [code]
        assert trace[31]["coord"]["abstraction"] == "invent" and trace[31]["payload"]["code"] == code
    print("History", h)
    for trace, ix, row, label in zip(rec, (20, 29, 32, 32), (a, b, c, g),
                                    ("supplied", "selected", "length first", "repertoire size first")):
        assert all(e["coord"]["n"] == i for i, e in enumerate(trace))
        assert trace[ix]["coord"]["abstraction"] == "learn"
        assert trace[ix+1]["payload"] == list(priority)
        assert trace[ix+2]["coord"]["abstraction"] == "chapter"
        order = trace[-1]["payload"]["order"]
        assert tuple(order) == row[priority] and trace[ix+2]["payload"] == order[0]
        score = "".join(w[0].upper() for w in order)
        assert score == ("GKPT" if h == "A" else "KGTP")
        n = sum(row[u] != a[u] for u in universe)
        print(f"  {label:22} scores={len(set(row.values()))}  differences={n}/24  events={ix},{ix+2}  KPGT -> {score}")
    print("  First differences by position", dict(differences))
print("PASS. Stored summaries and example traces agree with Table 4.")
