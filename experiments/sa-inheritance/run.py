"""S-A: both instruments on the 39 traces of Seobe I–IV.

    python -B -X utf8 run.py            recompute everything and compare with results/
    python -B -X utf8 run.py --write    recompute and write results/ (the first run only)

Uses the copy of ZTES Minimal 0.1.4 in online-resource-1/vendor; needs no packages. About half an
hour on two cores, most of it Part C on ZTES.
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
import verify  # noqa: E402

RESULTS = HERE / "results"
FILES = ("oracle.json", "ztes.json", "partc.json", "summary.json")


def bits(xs):
    return "".join("1" if x else "0" for x in xs)


# ---- oracle, Part C ----

def oracle_partc(job):
    name, q = job
    K = corpus.load(name)
    r = oracle.random_part(name, K, q, corpus.ORACLE_SUBSETS)
    return name, q, {t: {"freq": sum(r[t]) / len(r[t]), "first": bits(r[t][:corpus.ZTES_SUBSETS])}
                     for t in corpus.TARGETS}


# ---- ZTES, Parts A and B ----

def ztes_trace(name):
    K = corpus.load(name)
    T = oracle.Trace(name, K)  # only to name the targets and the inheritances of the design
    ts = T.targets()
    out = {"replay_errors": [list(x) for x in verify.full_replay_errors(K)],
           "gapped_errors": [list(x) for x in verify.gapped_full(K)], "per_target": {}, "outputs": {}}
    sp = T.speech()
    out["entry_from_anticipation"] = verify.skeleton_verdict(K, {sp}, sp)[0]
    held = {n: K[n] for n in range(T.N)}
    out["outputs"]["full"] = verify.rule_outputs(held, ts["T1"], oracle.ACTIONS)
    outcome = sorted({ts["T1"], ts["T2"]})
    out["outputs"]["outcome"] = verify.rule_outputs({n: K[n] for n in outcome}, ts["T1"], oracle.ACTIONS)
    out["outputs"]["anticipation"] = verify.rule_outputs({sp: K[sp]}, ts["T1"], oracle.ACTIONS)
    for target in corpus.TARGETS:
        t = ts[target]
        inh = T.inheritances(target)
        W = inh["witness"]
        E = T.evidence_payloads(W)
        sk, nv = {}, {}
        for key, S in inh.items():
            sk[key] = verify.skeleton_verdict(K, set(S), t)[0]
            nv[key] = verify.naive_verdict(K, set(S), t)[0]
        ok, v = verify.skeleton_verdict(K, set(), t, recompute=True, payload_positions=set(E))
        sk["evidence"] = ok
        recomputed = sorted(n for n in v.done if n not in E)
        out["outputs"][f"witness {target}"] = verify.rule_outputs({n: K[n] for n in W}, ts["T1"], oracle.ACTIONS)
        out["outputs"][f"evidence {target}"] = verify.rule_outputs(v.done, ts["T1"], oracle.ACTIONS)
        out["per_target"][target] = {
            "skeleton": sk, "naive": nv,
            "recomputed": recomputed,
            "suffix_skeleton": [verify.skeleton_verdict(K, set(range(T.N - k, T.N)), t)[0] for k in range(1, T.N + 1)],
            "suffix_naive": [verify.naive_verdict(K, set(range(T.N - k, T.N)), t)[0] for k in range(1, T.N + 1)],
            "minus_witness_skeleton": {str(u): verify.skeleton_verdict(K, set(W) - {u}, t)[0] for u in W},
            "minus_witness_naive": {str(u): verify.naive_verdict(K, set(W) - {u}, t)[0] for u in W},
            "minus_evidence_skeleton": {str(u): verify.skeleton_verdict(
                K, set(), t, recompute=True, payload_positions=set(E) - {u})[0] for u in E},
        }
    return name, out


# ---- ZTES, Part C ----

def ztes_partc(job):
    name, q = job
    K = corpus.load(name)
    T = oracle.Trace(name, K)
    ts = T.targets()
    res = {t: {"skeleton": [], "naive": []} for t in corpus.TARGETS}
    for i in range(corpus.ZTES_SUBSETS):
        S = corpus.random_inheritance(name, T.N, q, i)
        for target in corpus.TARGETS:
            res[target]["skeleton"].append(verify.skeleton_verdict(K, S, ts[target])[0])
            res[target]["naive"].append(verify.naive_verdict(K, S, ts[target])[0])
    return name, q, {t: {k: bits(v) for k, v in d.items()} for t, d in res.items()}


def compute():
    names = corpus.names()
    C = corpus.corpus()
    oracle_res = {n: oracle.analyse(n, C[n]) for n in names}
    jobs = [(n, q) for n in names for q in corpus.QS]
    with Pool(2) as pool:
        pc_o = pool.map(oracle_partc, jobs, chunksize=4)
        zt = pool.map(ztes_trace, names, chunksize=1)
        pc_z = pool.map(ztes_partc, jobs, chunksize=1)
    partc_oracle = {n: {} for n in names}
    for n, q, r in pc_o:
        partc_oracle[n][str(q)] = r
    partc_ztes = {n: {} for n in names}
    for n, q, r in pc_z:
        partc_ztes[n][str(q)] = r
    ztes_res = dict(zt)
    H, dev, agreement, rows = hypotheses.evaluate(oracle_res, ztes_res, partc_oracle, partc_ztes)
    summary = {
        "engine": "ZTES Minimal 0.1.4 (copy in online-resource-1/vendor)",
        "traces": len(names), "qs": list(corpus.QS),
        "oracle_subsets": corpus.ORACLE_SUBSETS, "ztes_subsets": corpus.ZTES_SUBSETS,
        "hypotheses": H, "deviations": dev, "agreement": agreement,
        "table": [{"trace": n, "N": oracle_res[n]["N"], "route": oracle_res[n]["route"],
                   **{f"{t} |W*|": len(oracle_res[n]["per_target"][t]["W"]) for t in corpus.TARGETS},
                   **{f"{t} |E|": len(oracle_res[n]["per_target"][t]["E"]) for t in corpus.TARGETS},
                   **{f"{t} k*": oracle_res[n]["per_target"][t]["kstar"] for t in corpus.TARGETS},
                   **{f"{t} bytes": oracle_res[n]["per_target"][t]["bytes"] for t in corpus.TARGETS}}
                  for n in names],
        "random_loss": rows,
    }
    return {"oracle.json": oracle_res, "ztes.json": ztes_res,
            "partc.json": {"oracle": partc_oracle, "ztes": partc_ztes}, "summary.json": summary}


def dump(x):
    return json.dumps(x, ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def main():
    out = compute()
    if "--write" in sys.argv:
        RESULTS.mkdir(exist_ok=True)
        lines = []
        for f in FILES:
            text = dump(out[f])
            (RESULTS / f).write_text(text, encoding="utf-8")
            lines.append(f"{hashlib.sha256(text.encode('utf-8')).hexdigest()}  {f}")
        (RESULTS / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print("written")
    else:
        bad = [f for f in FILES if dump(out[f]) != (RESULTS / f).read_text(encoding="utf-8")]
        if bad:
            print("DIFFERS:", ", ".join(bad))
            sys.exit(1)
        print("all results agree with the stored results")
    S = out["summary.json"]
    for k, v in S["hypotheses"].items():
        print(k, {c: x for c, x in v.items() if not isinstance(x, (dict, list))})
    print("agreement", S["agreement"])
    print("deviations", S["deviations"] or "none")


if __name__ == "__main__":
    main()
