"""Offline check of S-A without ZTES or third-party packages.

Verifies the digests of the traces and of the results, recomputes everything the oracle computes
(Parts A, B and C), compares it with the stored results, and recomputes the verdicts of the
hypotheses and the agreement of the instruments from the stored ZTES results. Python 3.10 or
later; about two minutes on two cores.
"""
import hashlib
import json
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import corpus  # noqa: E402
import hypotheses  # noqa: E402
import oracle  # noqa: E402

RESULTS = HERE / "results"


def oracle_partc(job):
    name, q = job
    K = corpus.load(name)
    r = oracle.random_part(name, K, q, corpus.ORACLE_SUBSETS)
    return name, q, {t: {"freq": sum(r[t]) / len(r[t]),
                         "first": "".join("1" if x else "0" for x in r[t][:corpus.ZTES_SUBSETS])}
                     for t in corpus.TARGETS}


def norm(x):
    return json.loads(json.dumps(x))


def main():
    problems = []
    for line in (RESULTS / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        if hashlib.sha256((RESULTS / name).read_bytes()).hexdigest() != digest:
            problems.append(f"digest differs: {name}")
    stored = {f: json.loads((RESULTS / f).read_text(encoding="utf-8"))
              for f in ("oracle.json", "ztes.json", "partc.json", "summary.json")}

    names = corpus.names()
    if len(names) != 39:
        problems.append("number of traces")
    C = corpus.corpus()  # checks the digests of Online Resource 1
    oracle_res = norm({n: oracle.analyse(n, C[n]) for n in names})
    if oracle_res != stored["oracle.json"]:
        problems.append("oracle, Parts A and B, differs")

    jobs = [(n, q) for n in names for q in corpus.QS]
    with Pool(2) as pool:
        pc = pool.map(oracle_partc, jobs, chunksize=4)
    partc_oracle = {n: {} for n in names}
    for n, q, r in pc:
        partc_oracle[n][str(q)] = r
    if norm(partc_oracle) != stored["partc.json"]["oracle"]:
        problems.append("oracle, Part C, differs")

    H, dev, agreement, rows = hypotheses.evaluate(oracle_res, stored["ztes.json"], partc_oracle,
                                                  stored["partc.json"]["ztes"])
    S = stored["summary.json"]
    if norm(H) != S["hypotheses"] or dev != S["deviations"] or norm(agreement) != S["agreement"]:
        problems.append("verdicts or agreement differ")
    if norm(rows) != S["random_loss"]:
        problems.append("random-loss table differs")
    if not all(agreement.values()):
        problems.append("the instruments disagree")

    for k, v in H.items():
        print(k, {c: x for c, x in v.items() if not isinstance(x, (dict, list))})
    print("agreement", agreement)
    print("deviations", dev or "none")
    if problems:
        print("FAIL")
        for p in problems:
            print(" -", p)
        sys.exit(1)
    print("PASS")


if __name__ == "__main__":
    main()
