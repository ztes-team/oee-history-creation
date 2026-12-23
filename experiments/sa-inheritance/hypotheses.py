"""S-A: the verdicts of the registered hypotheses, from the stored or recomputed results.

Standard library only; used by run.py and check_sa.py.
"""
import math

import corpus

POLICIES = ("full", "outcome", "anticipation", "witness", "evidence")


def revised(o):
    return o["route"] != "initial"


def table4(oracle_res, ztes_res):
    """Distinct scores and differences against the supplied route, for histories A and B."""
    out = {}
    for h in ("A", "B"):
        rows = {"supplied": f"results/{h}", "selected": f"selection/{h}",
                "shortest": f"synthesis/{h}-shortest", "smallest": f"synthesis/{h}"}
        outs = {k: ztes_res[v]["outputs"]["full"] for k, v in rows.items()}
        base = outs["supplied"]
        out[h] = {k: {"distinct": len({tuple(x) for x in v}),
                      "differences": sum(1 for a, b in zip(v, base) if a != b)} for k, v in outs.items()}
    return out


def evaluate(oracle_res, ztes_res, partc_oracle, partc_ztes):
    H, dev = {}, []
    names = list(oracle_res)

    # H0
    a = all(not ztes_res[n]["replay_errors"] and not ztes_res[n]["gapped_errors"] for n in names)
    b = all(ztes_res[n]["outputs"]["full"] == oracle_res[n]["outputs"] for n in names)
    pri = corpus.priorities(("glas", "truba", "korak", "pljesak"))
    focal = all(oracle_res[n]["outputs"][pri.index(oracle_res[n]["focal"][0])] == oracle_res[n]["focal"][1]
                for n in names)
    t4 = table4(oracle_res, ztes_res)
    c = all([t4[h][k]["distinct"] for k in ("supplied", "selected", "shortest", "smallest")] == [6, 6, 6, 4]
            and [t4[h][k]["differences"] for k in ("selected", "shortest", "smallest")] == [0, 0, 8]
            for h in ("A", "B"))
    H["H0"] = {"full replay passes": a, "outputs agree": b, "focal output is the recorded order": focal,
               "Table 4": c, "table4": t4}

    # H1
    rev_ok = all(ztes_res[n]["outputs"]["outcome"] == ztes_res[n]["outputs"]["full"]
                 for n in names if revised(oracle_res[n]))
    init_none = all(ztes_res[n]["outputs"]["outcome"] is None for n in names if not revised(oracle_res[n]))
    no_grounds = all(not oracle_res[n]["per_target"][t]["verdicts"]["outcome"]
                     and not ztes_res[n]["per_target"][t]["skeleton"]["outcome"]
                     for n in names for t in corpus.TARGETS)
    H["H1"] = {"revised rules: outputs from the outcome alone": rev_ok,
               "initial rule: no outputs from the outcome alone": init_none,
               "the outcome verifies no target": no_grounds}

    # H2
    H["H2"] = {
        "the anticipation verifies no target": all(
            not oracle_res[n]["per_target"][t]["verdicts"]["anticipation"]
            and not ztes_res[n]["per_target"][t]["skeleton"]["anticipation"]
            for n in names for t in corpus.TARGETS),
        "nor the admission of the entry": all(
            not oracle_res[n]["entry_from_anticipation"] and not ztes_res[n]["entry_from_anticipation"]
            for n in names)}

    # H3
    kformula = all(oracle_res[n]["per_target"][t]["kstar"] == oracle_res[n]["N"] - oracle_res[n]["per_target"][t]["m"]
                   for n in names for t in corpus.TARGETS)
    m1 = all(oracle_res[n]["per_target"]["T2"]["m"] == 1 for n in names) and all(
        oracle_res[n]["per_target"]["T1"]["m"] == 1 for n in names if revised(oracle_res[n]))
    H["H3"] = {"k* = N − m": kformula, "m = 1 for T2, and for T1 with a revised rule": m1}

    # H4
    wa = all(oracle_res[n]["per_target"][t]["verdicts"]["witness"] and ztes_res[n]["per_target"][t]["skeleton"]["witness"]
             for n in names for t in corpus.TARGETS)
    wb = all(not any(oracle_res[n]["per_target"][t]["minus_witness"].values())
             and not any(ztes_res[n]["per_target"][t]["minus_witness_skeleton"].values())
             for n in names for t in corpus.TARGETS)
    size = {n: len(oracle_res[n]["per_target"]["T1"]["W"]) for n in names}
    wc = all(size[f"results/{h}"] < size[f"selection/{h}"] < min(size[f"synthesis/{h}"], size[f"synthesis/{h}-shortest"])
             for h in ("A", "B"))
    wd = all(len(oracle_res[n]["per_target"]["T1"]["W"]) < oracle_res[n]["N"] - 1 for n in names)
    we = all((len(oracle_res[n]["per_target"]["T2"]["W"]) == oracle_res[n]["N"] - 1) == revised(oracle_res[n])
             for n in names)
    H["H4"] = {"(a) the witness set verifies": wa, "(b) every event of it is needed": wb,
               "(c) supplied < selected < constructed": wc, "(d) |W*(T1)| < N − 1": wd,
               "(e) |W*(T2)| = N − 1 exactly with a revised rule": we}

    # H5
    ea = all(oracle_res[n]["per_target"][t]["verdicts"]["evidence"] and ztes_res[n]["per_target"][t]["skeleton"]["evidence"]
             for n in names for t in corpus.TARGETS)
    eb = all(not any(oracle_res[n]["per_target"][t]["minus_evidence"].values())
             and not any(ztes_res[n]["per_target"][t]["minus_evidence_skeleton"].values())
             for n in names for t in corpus.TARGETS)
    H["H5"] = {"the skeleton and the evidence verify": ea, "every payload of the evidence is needed": eb}

    # H6
    fa_b = sum(1 for n in names for t in corpus.TARGETS
               for u, v in ztes_res[n]["per_target"][t]["minus_witness_naive"].items()
               if v and not oracle_res[n]["per_target"][t]["minus_witness"][u])
    fa_a = sum(1 for n in names for t in corpus.TARGETS
               for k, v in enumerate(ztes_res[n]["per_target"][t]["suffix_naive"])
               if v and not oracle_res[n]["per_target"][t]["suffix"][k])
    fa_c = 0
    shared = 0
    disagree_c = 0
    for n in names:
        for q in corpus.QS:
            for t in corpus.TARGETS:
                o = partc_oracle[n][str(q)][t]["first"]
                s = partc_ztes[n][str(q)][t]["skeleton"]
                v = partc_ztes[n][str(q)][t]["naive"]
                shared += len(s)
                disagree_c += sum(1 for x, y in zip(o, s) if x != y)
                fa_c += sum(1 for x, y in zip(o, v) if y == "1" and x == "0")
    H["H6"] = {"false acceptances, suffixes": fa_a, "false acceptances, Part B": fa_b,
               "false acceptances, Part C": fa_c}

    # H7
    bound_ok, rows = True, []
    for n in names:
        for t in corpus.TARGETS:
            w = len(oracle_res[n]["per_target"][t]["W"])
            for q in corpus.QS:
                p_hat = partc_oracle[n][str(q)][t]["freq"]
                p0 = q ** w
                se = math.sqrt(max(p0 * (1 - p0), 1e-12) / corpus.ORACLE_SUBSETS)
                if p_hat < p0 - 3 * se:
                    bound_ok = False
                rows.append([n, t, q, w, round(p_hat, 4), round(p0, 4)])
    H["H7"] = {"agreement on the shared inheritances": disagree_c == 0, "shared": shared,
               "bound q^|W*| holds within 3 SE": bound_ok}

    # agreement of the instruments
    agree_a = all(oracle_res[n]["per_target"][t]["verdicts"][p] == ztes_res[n]["per_target"][t]["skeleton"][p]
                  for n in names for t in corpus.TARGETS for p in POLICIES)
    agree_s = all(oracle_res[n]["per_target"][t]["suffix"] == ztes_res[n]["per_target"][t]["suffix_skeleton"]
                  for n in names for t in corpus.TARGETS)
    agree_b = all(
        oracle_res[n]["per_target"][t]["minus_witness"] == ztes_res[n]["per_target"][t]["minus_witness_skeleton"]
        and oracle_res[n]["per_target"][t]["minus_evidence"] == ztes_res[n]["per_target"][t]["minus_evidence_skeleton"]
        for n in names for t in corpus.TARGETS)
    agree_o = all(ztes_res[n]["outputs"]["full"] == oracle_res[n]["outputs"] for n in names)
    agreement = {"Part A": agree_a, "suffixes": agree_s, "Part B": agree_b, "Part C": disagree_c == 0,
                 "outputs": agree_o}

    for key in ("H0", "H1", "H2", "H3", "H4", "H5", "H7"):
        for claim, ok in H[key].items():
            if isinstance(ok, bool) and not ok:
                dev.append(f"{key}: {claim}")
    return H, dev, agreement, rows
