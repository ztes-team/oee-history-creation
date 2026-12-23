"""S-A corpus: the 39 stored traces of Seobe I–IV, read only.  Standard library only.

Every trace is checked against the digest list of Online Resource 1 before it is used. Nothing in
online-resource-1/ is written.
"""
import hashlib
import itertools
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OR1 = ROOT / "online-resource-1"
MIGRATIONS = OR1 / "examples" / "migrations"
FOLDERS = ("results", "selection/results", "synthesis/results")

QS = (0.5, 0.7, 0.8, 0.9, 0.95, 0.99)
ORACLE_SUBSETS = 10_000
ZTES_SUBSETS = 300
TARGETS = ("T1", "T2")


def canon(x):
    """Canonical JSON text (sorted keys, no spaces), used here only for sizes in bytes."""
    return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def size(x):
    return len(canon(x).encode("utf-8"))


def digests():
    out = {}
    for line in (OR1 / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        if line.strip():
            digest, name = line.split("  ", 1)
            out[name] = digest
    return out


def names():
    """The trace names in a fixed order: folder/case, e.g. selection/A-12."""
    out = []
    for folder in FOLDERS:
        for p in sorted((MIGRATIONS / folder).glob("*.jsonl")):
            label = folder.split("/")[0]
            out.append(f"{label}/{p.stem}")
    return out


def path_of(name):
    label, case = name.split("/")
    folder = next(f for f in FOLDERS if f.split("/")[0] == label)
    return MIGRATIONS / folder / f"{case}.jsonl"


def load(name, sums=None):
    """The events of one trace, after its digest has been checked."""
    sums = digests() if sums is None else sums
    p = path_of(name)
    rel = p.relative_to(OR1).as_posix()
    data = p.read_bytes()
    if sums.get(rel) != hashlib.sha256(data).hexdigest():
        raise ValueError(f"digest differs or missing: {rel}")
    return [json.loads(x) for x in data.decode("utf-8").splitlines() if x.strip()]


def corpus():
    sums = digests()
    return {name: load(name, sums) for name in names()}


# ---- Part C: the random inheritances, shared by both instruments ----

def seed_of(name, q, i):
    """A seed fixed by the trace, q and the index of the inheritance."""
    h = hashlib.sha256(f"S-A|{name}|{q}|{i}".encode()).hexdigest()
    return int(h[:16], 16)


def random_inheritance(name, n_events, q, i):
    """Each event kept independently with probability q."""
    rng = random.Random(seed_of(name, q, i))
    return frozenset(k for k in range(n_events) if rng.random() < q)


# ---- the executor of Section 9.4 ----

def execute(repertoire, priority):
    """The highest-priority unused action that still permits completion by a score in the set."""
    played = []
    while len(played) < len(priority):
        for a in priority:
            if a in played:
                continue
            nxt = played + [a]
            if any(list(s[:len(nxt)]) == nxt for s in repertoire):
                played = nxt
                break
        else:
            return None
    return played


def priorities(actions):
    return [list(p) for p in itertools.permutations(actions)]
