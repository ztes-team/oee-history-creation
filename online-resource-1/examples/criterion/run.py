"""Seobe V on ZTES Minimal: the transformation of the eschatological criterion under evolutive consensus.

Executes the six hypotheses of DESIGN.md (H1-H6), 252 runs, and two aggregate executions of the
KPI abstraction `synergy`. Every run is verified by judgment replay and full derivation replay.
Without --write the outcomes are compared with the stored results; nothing is rewritten.
No network or external services.
"""
import argparse
from copy import deepcopy
import hashlib
from itertools import permutations
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "vendor" / "ztes-minimal"))

from ztes.model import missing
from ztes.substrate import lookups
from ztes.substrate.governance import carried
from ztes.substrate.replay import verify
from ztes.substrate.store import MemoryStore, read
from ztes.substrate.z0 import ADMITTED, FALSE, NOT_YET
from ztes.system import agenda
from ztes.system.authoring import read_directory
from ztes.system.system import System

BOUNDARY = ("scene", "speech", "priority", "presence")
ORDER = ("aspasia", "pericles", "socrates", "alcibiades")          # the order in which causes are reported
FOCAL = ("korak", "pljesak", "glas", "truba")                       # KPGT


def quiet(message):
    pass


def require(test, reason):
    if not test:
        raise ValueError(reason)


def load_lib(path):
    """The example's library as a module, used only to compile the rule that P installs (H4)."""
    namespace = {}
    exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), namespace)
    return namespace


LIB = load_lib(HERE / "lib.py")


# ---- systems: the base definition and its documented variants ----

BASE = read_directory(HERE)
SYNERGY = read_directory(HERE / "synergy")


def variant(capability="ordinary", delta_mode="inherited", require_consensus=True, merged=False):
    """A variant of the base system. Each change is a constant or a renaming, never a new rule:
    capability (H6 S4, nominal), delta_mode and require_consensus (H5), merged (H3: Pericles and
    Socrates replaced by one agent that carries both authorities).
    """
    d = deepcopy(BASE)
    d["declarations"]["aspasia"]["constants"].update(
        {"DELTA_MODE": delta_mode, "REQUIRE_CONSENSUS": require_consensus, "CAPABILITY": capability})
    for agent in ("pericles", "socrates", "alcibiades"):
        d["declarations"][agent]["constants"]["CAPABILITY"] = capability
    if merged:
        d["abstractions"] = [a for a in d["abstractions"] if a not in ("pericles", "socrates")]
        d["abstractions"].insert(d["abstractions"].index("alcibiades"), "statesman")
        for role in ("criterion.v1", "ontology.v1"):
            d["specifications"][f"statesman/{role}"] = deepcopy(d["specifications"][f"pericles/{role}"])
            del d["specifications"][f"pericles/{role}"]
            del d["specifications"][f"socrates/{role}"]
        d["declarations"]["statesman"] = {"constants": {
            "AGENT": "statesman", "AUTHORITY": "political+philosophical", "CAPABILITY": capability}}
        del d["declarations"]["pericles"], d["declarations"]["socrates"]
        d["constants"]["MEMBERS"] = ["aspasia", "statesman", "alcibiades"]
        d["constants"]["AUTHORITIES"] = {"aspasia": "creator", "statesman": "political+philosophical",
                                         "alcibiades": "instrument"}
        d["bindings"]["consents"]["from"] = ["statesman", "alcibiades"]
        d["bindings"]["clock"]["from"] = ["presence", "aspasia", "statesman", "alcibiades", "consensus", "chapter"]
        d["specifications"]["consensus/ontology.v1"]["requires"] = {"aspasia": 2, "statesman": 1, "alcibiades": 1}
    return System.from_dict(d)


def members(system):
    return list(system.definition["constants"]["MEMBERS"])


def segment(system):
    """The abstractions of the second process: what n_A counts."""
    return [a for a in system.abstractions if a not in BOUNDARY and a != "epilogue"]


# ---- one run ----

class Run:
    """One execution: the plan, the boundary occurrences given by the driver, and the agenda.

    The agenda takes the computed abstractions in system order. After each admission the
    abstraction itself and every abstraction whose horizon contains it are evaluated again
    (agenda.py); outcomes are counted for the profile as by the agenda of ZTES Minimal.
    """

    def __init__(self, system, install=False):
        self.system = system
        plan = [{"phase": 1}, {"phase": 2}]
        if install:                                                   # H4, arm P: the rule from the start
            spec = LIB["compile_chapter"]({"opening": "inherited"}, system.definition["constants"]["ACTIONS"])
            system.specs["chapter/criterion.v2"] = spec[0]
            system.specs["chapter/ontology.v2"] = spec[1]
            plan.append({"govern": ["chapter/criterion.v2", "chapter/ontology.v2"]})
        self.z0 = system.run(MemoryStore(), log=quiet, plan=plan)
        self.outcomes = system.outcomes                               # this run's counts (system.run resets them)

    def events(self):
        return list(self.z0.prefix())

    def admit(self, name, occurrence=None):
        n = len(self.z0.prefix())
        result, w = self.z0.execute(name, occurrence)
        agenda.count_outcome(self.outcomes[name], result, read(self.z0.store, n), name)
        require(result == ADMITTED, f"{name} at {n}: {result}")
        return w

    def settle(self, stop=None):
        """Run the agenda until it is empty, or until an admitted event satisfies stop."""
        work = [a for a in self.system.abstractions if a not in BOUNDARY]
        while work:
            a = work.pop(0)
            n = len(self.z0.prefix())
            result, w = self.z0.execute(a)
            agenda.count_outcome(self.outcomes[a], result, read(self.z0.store, n), a)
            if result == ADMITTED:
                C = read(self.z0.store, n + 1)
                changed = [d["abstraction"] for d in carried(C[n])]
                for b in [a] + agenda.dependents(self.system, C, a) + changed:
                    if b not in work and b not in BOUNDARY:
                        work.append(b)
                if stop and stop(a, w):
                    return

    def enter(self, *agents):
        for agent in agents:
            self.admit("presence", {"agent": agent, "present": True})

    def leave(self, *agents):
        for agent in agents:
            self.admit("presence", {"agent": agent, "present": False})

    def profile(self):
        self.system.outcomes = self.outcomes                          # the profile observes this run
        profile, _ = self.system.measure(self.z0, log=quiet)
        require(profile[0] == ADMITTED, f"profile: {profile[0]}")
        return [dict(r) for r in profile[1]]


def performance(run, history, line, priority):
    """The first process: three episodes, Agathon's line (if spoken) before the last, the epilogue,
    and the priority of the new chapter."""
    motifs = run.system.definition["constants"]["MOTIFS"]
    for index, (motif, order) in enumerate(zip(motifs, history, strict=True)):
        if index == 2 and line is not None:
            run.admit("speech", line)
        run.admit("scene", {"motif": motif, "order": order})
    run.settle()
    run.admit("priority", list(priority))


def execs(events, name):
    return [e for e in events if e["coord"]["kind"] == "exec" and e["coord"]["abstraction"] == name]


def check_replay(events):
    for judgments_only in (True, False):
        errors = verify(events, judgments_only=judgments_only)
        require(not errors, f"Replay failed (judgments_only={judgments_only}): {errors[:1]}")


def digest(events):
    text = "\n".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) for e in events) + "\n"
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def check_john(events, system, installed=False):
    """Structural check J: John has no specification; the chapter rule changes only by the governing
    event (or, in arm P, by the govern step before the performance); replay is checked separately."""
    names = set(system.abstractions) | {"profile"}
    specs = [e for e in events if e["coord"]["kind"] == "spec"]
    require(all(e["coord"]["abstraction"] in names for e in specs), "A specification outside the system")
    require(not any(e["coord"].get("abstraction") in ("john", "jovan") for e in events), "John has a lineage")
    chapter_specs = [e for e in specs if e["coord"]["abstraction"] == "chapter"]
    governing = [e for e in execs(events, "aspasia") if e["payload"]["kind"] == "governing"]
    first_scene = execs(events, "scene")[0]["coord"]["n"]
    if installed:
        require(len(chapter_specs) == 4 and all(e["coord"]["n"] < first_scene for e in chapter_specs),
                "Arm P installs the rule before the performance")
        require(not governing, "Arm P has a governing event")
    else:
        require(len(chapter_specs) == 2, "The chapter rule changed outside a governing event")
        for e in governing:
            require([d["abstraction"] for d in carried(e)] == ["chapter", "chapter"], "Unexpected carried rule")


def outcome(run, coalition, installed=False):
    events = run.events()
    rows = run.profile()
    events = run.events()
    check_replay(events)
    check_john(events, run.system, installed)
    acts = [e["payload"] for e in execs(events, "aspasia")]
    seal = execs(events, "seal")
    agreed = execs(events, "consensus")
    seg = segment(run.system)
    result = {
        "coalition": coalition,
        "goal": len(seal) == 1,
        "governing": any(a["kind"] == "governing" for a in acts),
        "acts": [a["kind"] for a in acts],
        "chapter": [e["payload"] for e in execs(events, "chapter")],
        "opening": seal[0]["payload"] if seal else None,
        "consensus": agreed[0]["payload"] if agreed else None,
        "n_A": sum(r["A"] for r in rows if r["abstraction"] in seg),
        "profile": rows,
        "events": len(events),
        "record": digest(events),
    }
    return result, events


def cause(run, coalition):
    """Why G* is not reached, from the record: the first absent member in ORDER, and what the
    consensus abstraction still lacks according to ZTES (missing: the horizon)."""
    if "aspasia" not in coalition:
        return {"first_missing": "aspasia", "reason": "no proposer: no certificate, no proposal, no governing event"}
    C = run.events()
    spec = lookups.load(C, lookups.active(C, "consensus", "ontology"))
    lack = missing(C, spec)
    absent = [a for a in members(run.system) if a not in coalition]
    return {"first_missing": absent[0] if absent else None, "reason": lack or "body"}


def standard(system, history, line, priority, coalition, installed=False):
    run = Run(system, installed)
    performance(run, history, line, priority)
    run.enter(*coalition)
    run.settle()
    return run


# ---- the hypotheses ----

def h1(inputs, universe):
    rows, traces = [], {}
    system = variant()
    for priority in universe:
        for key, history in inputs["histories"].items():
            end = standard(system, history, None, priority, members(system))
            go = standard(system, history, inputs["speech"], priority, members(system))
            e_out, e_events = outcome(end, members(system))
            m_out, m_events = outcome(go, members(system))
            # the first process differs exactly in the line and in John's entry
            e_ep, m_ep = execs(e_events, "epilogue")[0], execs(m_events, "epilogue")[0]
            first_e = [(e["coord"]["abstraction"], e["payload"]) for e in e_events[:e_ep["coord"]["n"]]
                       if e["coord"]["kind"] == "exec"]
            first_m = [(e["coord"]["abstraction"], e["payload"]) for e in m_events[:m_ep["coord"]["n"]]
                       if e["coord"]["kind"] == "exec" and e["coord"]["abstraction"] != "speech"]
            require(first_e == first_m, "The first processes differ beyond the line")
            diff = {k for k in m_ep["payload"] if m_ep["payload"][k] != e_ep["payload"][k]}
            require(diff == {"entry"}, "The epilogues differ beyond John's entry")
            require(len(execs(m_events, "speech")) == 1 and not execs(e_events, "speech"), "Speech arms")
            rows.append({"priority": list(priority), "history": key,
                         "E": {"goal": e_out["goal"], "governing": e_out["governing"], "acts": e_out["acts"]},
                         "M": {"goal": m_out["goal"], "governing": m_out["governing"],
                               "opening": m_out["opening"]}})
            if tuple(priority) == FOCAL:
                traces[f"H1-E-{key}"], traces[f"H1-M-{key}"] = e_events, m_events
    return rows, traces


def coalitions(agents):
    out = []
    for mask in range(2 ** len(agents)):
        out.append([agents[i] for i in range(len(agents)) if mask >> i & 1])
    return out


def lattice(inputs, system, name):
    """All coalitions of the system's members, both histories, the focal priority (H2, H3)."""
    rows, runs = [], []
    for coalition in coalitions(members(system)):
        for key, history in inputs["histories"].items():
            run = standard(system, history, inputs["speech"], FOCAL, coalition)
            result, events = outcome(run, coalition)
            row = {"coalition": coalition, "history": key, "goal": result["goal"], "n_A": result["n_A"],
                   "acts": result["acts"], "consensus": result["consensus"] is not None}
            if not result["goal"]:
                row["cause"] = cause(run, coalition)
            rows.append(row)
            runs.append({"history": key, "coalition": coalition, "profile": result["profile"],
                         "n_A": result["n_A"], "goal": result["goal"], "record": result["record"]})
    return rows, runs


def synergy(runs, agents, seg):
    """The aggregate execution: every run is admitted as a boundary event, then the KPI step."""
    d = deepcopy(SYNERGY)
    d["constants"].update({"AGENTS": agents, "SEGMENT": seg, "RUNS": len(runs)})
    system = System.from_dict(d)
    z0 = system.run(MemoryStore(), log=quiet)
    for r in runs:
        n = len(z0.prefix())
        status, _ = z0.execute("run", r)
        agenda.count_outcome(system.outcomes["run"], status, read(z0.store, n), "run")
        require(status == ADMITTED, f"run event refused: {r['history']} {r['coalition']}")
    profile, measured = system.measure(z0, log=quiet)
    require(profile[0] == ADMITTED and measured[0] == ADMITTED, "KPI step failed")
    events = list(z0.prefix())
    check_replay(events)
    return measured[1], events


def h4(inputs, universe):
    rows, traces = [], {}
    system = variant()
    for priority in universe:
        for key, history in inputs["histories"].items():
            governed = standard(system, history, inputs["speech"], priority, members(system))
            installed = standard(variant(), history, inputs["speech"], priority, members(system), installed=True)
            g_out, g_events = outcome(governed, members(system))
            p_out, p_events = outcome(installed, members(system), installed=True)
            require(g_out["chapter"] == p_out["chapter"] and g_out["opening"] == p_out["opening"],
                    "Different outputs")
            g_only = sorted(e["coord"]["abstraction"] + (":" + e["payload"]["kind"] if e["coord"]["abstraction"] == "aspasia" else "")
                            for e in g_events if e["coord"]["kind"] == "exec"
                            and e["coord"]["abstraction"] in ("aspasia", "pericles", "socrates", "alcibiades", "consensus"))
            p_only = [e for e in p_events if e["coord"]["kind"] == "exec"
                      and e["coord"]["abstraction"] in ("aspasia", "pericles", "socrates", "alcibiades", "consensus")]
            p_specs = [e["coord"]["abstraction"] + "/" + e["coord"]["role"] + ".v" + str(e["coord"]["version"])
                       for e in p_events if e["coord"]["kind"] == "spec" and e["coord"]["version"] == 2]
            same_rule = ([e["coord"].get("criterion") for e in execs(g_events, "chapter")] ==
                         [e["coord"].get("criterion") for e in execs(p_events, "chapter")])
            rows.append({"priority": list(priority), "history": key, "same_outputs": True,
                         "G_only": g_only, "P_only_exec": len(p_only), "P_only_specs": p_specs,
                         "same_rule_address": same_rule, "opening": g_out["opening"]})
            if tuple(priority) == FOCAL:
                traces[f"H4-G-{key}"], traces[f"H4-P-{key}"] = g_events, p_events
    return rows, traces


def h5(inputs):
    rows, traces = [], {}
    for arm, require_consensus in (("consent", True), ("coercion", False)):
        system = variant(delta_mode="none", require_consensus=require_consensus)
        for key, history in inputs["histories"].items():
            run = standard(system, history, inputs["speech"], FOCAL, members(system))
            result, events = outcome(run, members(system))
            refused = {r["abstraction"]: r["F"] for r in result["profile"] if r["F"] > 0}
            rows.append({"arm": arm, "history": key, "governing": result["governing"], "goal": result["goal"],
                         "chapter": result["chapter"], "consents": [e["payload"]["agent"] for e in events
                         if e["coord"]["kind"] == "exec" and e["coord"]["abstraction"] in ("pericles", "socrates", "alcibiades")],
                         "consensus": result["consensus"] is not None, "refused": refused,
                         "seal_closed": refused.get("seal", 0) > 0})
            if key == "A":
                traces[f"H5-{arm}-A"] = events
    return rows, traces


def h6(inputs):
    rows, traces = [], {}
    for key, history in inputs["histories"].items():
        for case in ("S1", "S2", "S3", "S4"):
            system = variant(capability="extended" if case == "S4" else "ordinary")
            run = Run(system)
            performance(run, history, inputs["speech"], FOCAL)
            if case == "S1":
                run.enter(*ORDER)
                run.settle()
            elif case == "S2":
                run.enter("aspasia", "pericles"); run.settle()
                run.enter("socrates"); run.settle()
                run.leave("aspasia"); run.settle()
                run.enter("alcibiades"); run.settle()
                run.leave("pericles"); run.settle()
            elif case == "S3":
                run.enter(*ORDER)
                run.settle(stop=lambda a, w: a == "aspasia" and w["kind"] == "governing")
                run.leave("alcibiades")
                run.settle()
            else:
                for agent in ORDER:
                    run.enter(agent); run.settle(); run.leave(agent)
                run.settle()
            result, events = outcome(run, list(ORDER))
            together = co_presence(events)
            rows.append({"case": case, "history": key, "goal": result["goal"], "governing": result["governing"],
                         "consensus": result["consensus"] is not None, "chapter": result["chapter"],
                         "all_present_somewhere": together,
                         "consents": sorted(e["payload"]["agent"] for e in events if e["coord"]["kind"] == "exec"
                                            and e["coord"]["abstraction"] in ("pericles", "socrates", "alcibiades"))})
            if key == "A" and case in ("S2", "S3"):
                traces[f"H6-{case}-A"] = events
    return rows, traces


def co_presence(events):
    """Is there a prefix at which all four are present?"""
    status = {a: False for a in ORDER}
    for e in events:
        if e["coord"]["kind"] == "exec" and e["coord"]["abstraction"] == "presence":
            status[e["payload"]["agent"]] = e["payload"]["present"]
            if all(status.values()):
                return True
    return False


# ---- predictions (DESIGN.md, registered before the first run) ----

def frac(text):
    p, _, q = text.partition("/")
    return [int(p), int(q or 1)]


PREDICTED = {
    "H2": {"n_A": {"Q": 13, "dividends": {"aspasia": 2, "aspasia+pericles": 1, "aspasia+socrates": 1,
                                         "aspasia+alcibiades": 1, "aspasia+pericles+socrates+alcibiades": 8},
                   "interaction_Q": frac("8"), "shapley": {"aspasia": frac("11/2"), "pericles": frac("5/2"),
                                                           "socrates": frac("5/2"), "alcibiades": frac("5/2")}},
           "goal": {"dividends": {"aspasia+pericles+socrates+alcibiades": 1}, "interaction_Q": frac("1"),
                    "shapley": {a: frac("1/4") for a in ORDER}}},
    "H3": {"n_A": {"Q": 12, "dividends": {"aspasia": 2, "aspasia+statesman": 1, "aspasia+alcibiades": 1,
                                         "aspasia+statesman+alcibiades": 8}, "interaction_Q": frac("8")}},
}


def compare_synergy(measured, predicted, agents):
    full = "+".join(agents)
    for key, value in measured.items():
        n_a = value["n_A"]
        require(n_a["v"][full] == predicted["n_A"]["Q"], f"v(Q) differs in {key}")
        require(n_a["dividends"] == predicted["n_A"]["dividends"], f"dividends differ in {key}: {n_a['dividends']}")
        require(n_a["interaction_Q"] == predicted["n_A"]["interaction_Q"], f"I(Q) differs in {key}")
        if "shapley" in predicted["n_A"]:
            require(n_a["shapley"] == predicted["n_A"]["shapley"], f"Shapley values differ in {key}")
        if "goal" in predicted:
            g = value["goal"]
            require(g["dividends"] == predicted["goal"]["dividends"], f"goal dividends differ in {key}")
            require(g["interaction_Q"] == predicted["goal"]["interaction_Q"], f"goal I(Q) differs in {key}")
            require(g["shapley"] == predicted["goal"]["shapley"], f"goal Shapley values differ in {key}")


def evaluate():
    require(__debug__, "Run without -O. ZTES verification uses assertions.")
    problems = System(HERE).check(log=quiet) + System(HERE / "synergy").check(log=quiet)
    require(not problems, str(problems))
    inputs = json.loads((HERE / "inputs.json").read_text(encoding="utf-8"))
    universe = list(permutations(BASE["constants"]["ACTIONS"]))
    report, traces, deviations = {"runs": {}}, {}, []

    rows, t = h1(inputs, universe)
    traces.update(t)
    e_end = sum(not r["E"]["goal"] and not r["E"]["governing"] for r in rows)
    m_go = sum(r["M"]["goal"] for r in rows)
    report["H1"] = {"E_in_P_without_governing": e_end, "M_reach_goal": m_go, "pairs": len(rows),
                    "E_acts": sorted({tuple(r["E"]["acts"]) for r in rows})}
    report["runs"]["H1"] = 2 * len(rows)
    if e_end != 48 or m_go != 48:
        deviations.append({"H1": report["H1"]})

    system = variant()
    rows2, runs2 = lattice(inputs, system, "H2")
    report["H2"] = {"goal_runs": sum(r["goal"] for r in rows2), "rows": rows2}
    report["runs"]["H2"] = len(rows2)
    measured2, events2 = synergy(runs2, members(system), segment(system))
    traces["synergy-H2"] = events2
    report["H2"]["synergy"] = measured2
    if report["H2"]["goal_runs"] != 2:
        deviations.append({"H2": "goal runs"})
    compare_synergy(measured2, PREDICTED["H2"], members(system))

    merged = variant(merged=True)
    rows3, runs3 = lattice(inputs, merged, "H3")
    report["H3"] = {"goal_runs": sum(r["goal"] for r in rows3), "rows": rows3}
    report["runs"]["H3"] = len(rows3)
    measured3, events3 = synergy(runs3, members(merged), segment(merged))
    traces["synergy-H3"] = events3
    report["H3"]["synergy"] = measured3
    if report["H3"]["goal_runs"] != 2:
        deviations.append({"H3": "goal runs"})
    compare_synergy(measured3, PREDICTED["H3"], members(merged))

    rows4, t = h4(inputs, universe)
    traces.update(t)
    report["H4"] = {"pairs": len(rows4), "same_outputs": sum(r["same_outputs"] for r in rows4),
                    "same_rule_address": sum(r["same_rule_address"] for r in rows4),
                    "G_only": sorted({tuple(r["G_only"]) for r in rows4}),
                    "P_only_specs": sorted({tuple(r["P_only_specs"]) for r in rows4}),
                    "P_only_exec": sorted({r["P_only_exec"] for r in rows4})}
    report["runs"]["H4"] = 2 * len(rows4)
    if report["H4"]["same_rule_address"] == report["H4"]["pairs"]:
        deviations.append({"H4": "Registered: the chapter events of arms G and P refer to different specification "
                                 "addresses. Observed: identical addresses in all 48 pairs. Specifications are "
                                 "content-addressed, so G and P execute the same rule; they differ only in its "
                                 "provenance (seven exec events in G, two specification events in P)."})

    rows5, t = h5(inputs)
    traces.update(t)
    report["H5"] = {"rows": rows5,
                    "admitted": sum(r["governing"] for r in rows5),
                    "refused": sum(not r["governing"] for r in rows5)}
    report["runs"]["H5"] = len(rows5)
    if report["H5"]["admitted"] != 2 or any(r["goal"] for r in rows5):
        deviations.append({"H5": "admissions"})

    rows6, t = h6(inputs)
    traces.update(t)
    report["H6"] = {"rows": rows6, "goal_runs": sum(r["goal"] for r in rows6)}
    report["runs"]["H6"] = len(rows6)
    if report["H6"]["goal_runs"] != 2:
        deviations.append({"H6": "goal runs"})

    report["table5"] = table5(report, rows, rows4)
    report["total_runs"] = sum(report["runs"].values())
    report["replay"] = "judgments and full derivation passed for every run and both aggregate executions"
    report["deviations"] = deviations
    return traces, report


def table5(report, rows1, rows4):
    """Configuration -> outcome, for the paper (Table 5)."""
    def count(rows, test):
        return sum(1 for r in rows if test(r))
    h2, h3, h5, h6 = report["H2"]["rows"], report["H3"]["rows"], report["H5"]["rows"], report["H6"]["rows"]
    s2, s3 = report["H2"]["synergy"]["A"], report["H3"]["synergy"]["A"]
    out = [
        {"id": "H1-E", "configuration": "Agathon silent; all four present", "runs": len(rows1),
         "governing": count(rows1, lambda r: r["E"]["governing"]), "goal": count(rows1, lambda r: r["E"]["goal"]),
         "class": "end: P for G*"},
        {"id": "H1-M", "configuration": "line recorded; all four present", "runs": len(rows1),
         "governing": count(rows1, lambda r: r["M"]["governing"]), "goal": count(rows1, lambda r: r["M"]["goal"]),
         "class": "migration"},
        {"id": "H2", "configuration": "16 coalitions of the quadrangle x 2 histories", "runs": len(h2),
         "governing": count(h2, lambda r: "governing" in r["acts"]), "goal": count(h2, lambda r: r["goal"]),
         "synergy": {"v_Q": max(s2["n_A"]["v"].values()), "I_Q": s2["n_A"]["interaction_Q"],
                     "goal_I_Q": s2["goal"]["interaction_Q"]}},
        {"id": "H3", "configuration": "one agent with both authorities; 8 coalitions x 2", "runs": len(h3),
         "governing": count(h3, lambda r: "governing" in r["acts"]), "goal": count(h3, lambda r: r["goal"]),
         "synergy": {"v_Q": max(s3["n_A"]["v"].values()), "I_Q": s3["n_A"]["interaction_Q"]}},
        {"id": "H4", "configuration": "governed (G) vs installed (P) rule, 24 priorities x 2", "pairs": len(rows4),
         "same_outputs": count(rows4, lambda r: r["same_outputs"]),
         "same_rule_address": count(rows4, lambda r: r["same_rule_address"]),
         "record_difference": {"G": list(rows4[0]["G_only"]), "P": list(rows4[0]["P_only_specs"])}},
        {"id": "H5-consent", "configuration": "destructive proposal under consensus", "runs": 2,
         "governing": count(h5, lambda r: r["arm"] == "consent" and r["governing"]),
         "goal": count(h5, lambda r: r["arm"] == "consent" and r["goal"])},
        {"id": "H5-coercion", "configuration": "destructive proposal without consent", "runs": 2,
         "governing": count(h5, lambda r: r["arm"] == "coercion" and r["governing"]),
         "goal": count(h5, lambda r: r["arm"] == "coercion" and r["goal"]), "class": "governed passage into P"},
    ]
    for case in ("S1", "S2", "S3", "S4"):
        mine = [r for r in h6 if r["case"] == case]
        out.append({"id": "H6-" + case, "runs": len(mine), "governing": count(mine, lambda r: r["governing"]),
                    "goal": count(mine, lambda r: r["goal"]),
                    "all_present_somewhere": count(mine, lambda r: r["all_present_somewhere"])})
    return out


def evidence(traces, report, write, directory=HERE / "results"):
    if write:
        directory.mkdir(exist_ok=True)
    for name, events in traces.items():
        path = directory / (name + ".jsonl")
        if write:
            lines = [json.dumps(e, ensure_ascii=False, separators=(",", ":")) for e in events]
            path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        saved = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        require(saved == json.loads(json.dumps(events, ensure_ascii=False)), f"Record differs from {path.name}")
        check_replay(saved)
    summary = directory / "summary.json"
    text = json.dumps(report, ensure_ascii=False, indent=1) + "\n"
    if write:
        summary.write_text(text, encoding="utf-8", newline="\n")
    require(json.loads(summary.read_text(encoding="utf-8")) == json.loads(text), "Summary differs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate the focal traces and the summary")
    args = parser.parse_args()
    traces, report = evaluate()
    evidence(traces, report, args.write)
    print("H1: E in P without governing", report["H1"]["E_in_P_without_governing"], "/ 48;",
          "M reaches G*", report["H1"]["M_reach_goal"], "/ 48")
    for h in ("H2", "H3"):
        s = report[h]["synergy"]["A"]["n_A"]
        print(f"{h}: G* in {report[h]['goal_runs']} runs; I(Q) =", "/".join(map(str, s["interaction_Q"])),
              "of v(Q) =", max(s["v"].values()))
    print("H4: same outputs", report["H4"]["same_outputs"], "/", report["H4"]["pairs"])
    print("H5: admitted", report["H5"]["admitted"], "refused", report["H5"]["refused"])
    print("H6: G* in", report["H6"]["goal_runs"], "of", len(report["H6"]["rows"]))
    print("Deviations:", report["deviations"] or "none")
    print("OK:", report["total_runs"], "ZTES runs and 2 aggregate executions, both replays")


if __name__ == "__main__":
    main()
