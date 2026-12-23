"""S-A oracle: read sets, witness sets and structural verifiability, in plain Python.

It does not import ZTES. It reads the coordinates of the events and the binding declarations of
the specification payloads (theory/migrations.md, M3), and nothing else.

    reads(n)            the mandatory reads of event n and its alternative reads (select "exists")
    witness(t)          a minimum witness set for t, the number of minimum sets, and their order
    verifiable(S, t)    some witness set for t lies in S                      (Proposition M1)
    verifiable_sigma(P, t)  with the skeleton, the payloads P suffice          (Corollary M2)
"""
import itertools
from functools import lru_cache

import corpus

ACTIONS = ("glas", "truba", "korak", "pljesak")


class Trace:
    def __init__(self, name, events):
        self.name, self.K, self.N = name, events, len(events)
        self.exec_pos, self.adm, self.spec, self.versions = {}, {}, {}, {}
        for n, e in enumerate(events):
            c = e["coord"]
            if c["kind"] == "spec":
                self.adm[c["addr"]] = n
                self.spec[c["addr"]] = e["payload"]
                self.versions.setdefault((c["abstraction"], c["role"]), []).append((n, c["addr"]))
            elif c["kind"] == "exec":
                self.exec_pos.setdefault(c["abstraction"], []).append(n)
                if "carries" in c:
                    field = c["carries"]["field"]
                    for d, s in zip(c["carries"]["specs"], e["payload"][field]):
                        self.adm[d["addr"]] = n
                        self.spec[d["addr"]] = s
                        self.versions.setdefault((d["abstraction"], d["role"]), []).append((n, d["addr"]))
        self.boundary = set()
        self.derived = set()
        for n, e in enumerate(events):
            c = e["coord"]
            if c["kind"] == "exec":
                if self.spec[c["ontology"]].get("boundary"):
                    self.boundary.add(n)
                else:
                    self.derived.add(n)
        self._reads = [self._compute_reads(n) for n in range(self.N)]

    # ---- the read sets (M3) ----

    def active(self, a, role, n):
        best = None
        for pos, addr in self.versions.get((a, role), ()):
            if pos < n:
                best = pos
        return best

    def lineage_positions(self, src, n):
        out = []
        for a in src:
            out += [p for p in self.exec_pos.get(a, ()) if p < n]
        return sorted(out)

    def _spec_reads(self, a, role, n, carried_before=()):
        mand = {pos for pos, _ in self.versions.get((a, role), ()) if pos < n}
        if role == "ontology" and a not in carried_before:
            p = self.active(a, "criterion", n)
            if p is not None:
                mand.add(p)
        return mand

    def _compute_reads(self, n):
        c = self.K[n]["coord"]
        if c["kind"] == "genesis":
            return frozenset(), ()
        if c["kind"] == "spec":
            return frozenset(self._spec_reads(c["abstraction"], c["role"], n)), ()
        mand, alts = {self.adm[c["ontology"]], self.adm[c["criterion"]]}, []
        for addr in (c["ontology"], c["criterion"]):
            s = self.spec[addr]
            if s.get("requires"):
                raise ValueError("requires is not used by these traces")
            for b in s["inputs"]["context"].values():
                if "where" in b or "window" in b or "frozen" in b:
                    raise ValueError("filters and windows are not used by these traces")
                src = [b["from"]] if isinstance(b["from"], str) else list(b["from"])
                P = self.lineage_positions(src, n)
                sel = b["select"]
                if sel == "all":
                    mand |= set(P)
                elif sel == "last":
                    if P:
                        mand.add(P[-1])
                elif sel == "exists":
                    if P:
                        alts.append(tuple(P))
                else:
                    raise ValueError(f"select {sel} is not used by these traces")
        if "carries" in c:
            crit = set()
            for d in c["carries"]["specs"]:
                mand |= self._spec_reads(d["abstraction"], d["role"], n, crit)
                if d["role"] == "criterion":
                    crit.add(d["abstraction"])
        mand.discard(n)
        return frozenset(mand), tuple(sorted(set(alts)))

    def reads(self, n):
        return self._reads[n]

    # ---- closures, witness sets, verifiability ----

    def mandatory_closure(self, start):
        W, stack = set(), list(start)
        while stack:
            k = stack.pop()
            if k in W:
                continue
            W.add(k)
            stack += [r for r in self._reads[k][0] if r not in W]
        return frozenset(W)

    def open_alternatives(self, W):
        """The alternative reads of events of W that W does not yet satisfy, in record order."""
        out = []
        for k in sorted(W):
            for A in self._reads[k][1]:
                if not any(x in W for x in A) and A not in out:
                    out.append(A)
        return out

    def witness_sets(self, t):
        """All minimal-by-construction witness sets reachable by resolving alternatives in order."""
        found = set()

        @lru_cache(maxsize=None)
        def go(W):
            W = self.mandatory_closure(W)
            opened = self.open_alternatives(W)
            if not opened:
                found.add(W)
                return
            for x in opened[0]:
                go(W | {x})

        go(frozenset([t]))
        return found

    def witness(self, t):
        sets = self.witness_sets(t)
        m = min(len(W) for W in sets)
        minimum = sorted(sorted(W) for W in sets if len(W) == m)
        return {"W": minimum[0], "count": len(minimum)}

    def verifiable(self, S, t):
        """Some witness set for t lies in S."""
        S = frozenset(S)
        if t not in S:
            return False

        @lru_cache(maxsize=None)
        def sat(W):
            W = self.mandatory_closure(W)
            if not W <= S:
                return False
            opened = self.open_alternatives(W)
            if not opened:
                return True
            return any(sat(W | {x}) for x in opened[0] if x in S)

        return sat(frozenset([t]))

    def verifiable_sigma(self, P, t):
        """With the skeleton: payloads P inherited, every derived payload recomputable."""
        return self.verifiable(frozenset(P) | self.derived, t)

    def earliest_max(self, t):
        """m: the largest earliest position over the witness sets of t."""
        return max(min(W) for W in self.witness_sets(t))

    # ---- the targets, the route and the rule ----

    def seal(self):
        return self.exec_pos["seal"][-1]

    def rule_address(self):
        chapters = self.exec_pos.get("chapter", [])
        return self.K[chapters[-1]]["coord"]["ontology"]

    def targets(self):
        return {"T1": self.adm[self.rule_address()], "T2": self.seal()}

    def route(self):
        t1 = self.targets()["T1"]
        c = self.K[t1]["coord"]
        if c["kind"] == "spec":
            return "initial"
        learn_onto = self.adm[c["ontology"]]
        lc = self.K[learn_onto]["coord"]
        if lc["kind"] == "spec":
            return "supplied"
        return {"choose": "selected", "invent": "constructed"}[lc["abstraction"]]

    def repertoire(self):
        """The repertoire of the rule as the record states it (not by evaluating the rule)."""
        t1 = self.targets()["T1"]
        c = self.K[t1]["coord"]
        if c["kind"] == "spec":
            ending = self.K[self.exec_pos["epilogue"][-1]]["payload"]
            return [list(ending["last_order"])]
        p = self.K[t1]["payload"]
        if p.get("precedence"):
            pairs = [tuple(x) for x in p["precedence"]]
            return [list(s) for s in itertools.permutations(ACTIONS)
                    if all(s.index(a) < s.index(b) for a, b in pairs)]
        return [list(s) for s in p["words"]]

    def outputs(self):
        rep = self.repertoire()
        return [corpus.execute(rep, p) for p in corpus.priorities(ACTIONS)]

    def focal(self):
        pri = self.K[self.exec_pos["priority"][-1]]["payload"]
        seal = self.K[self.seal()]["payload"]
        return list(pri), list(seal["order"])

    # ---- the inheritances of Part A ----

    def speech(self):
        return self.exec_pos["speech"][-1]

    def inheritances(self, target):
        t = self.targets()[target]
        w = self.witness(t)["W"]
        return {
            "full": list(range(self.N)),
            "outcome": sorted({self.targets()["T1"], self.targets()["T2"]}),
            "anticipation": [self.speech()],
            "witness": w,
        }

    def evidence_payloads(self, W):
        return sorted(k for k in W if k not in self.derived)

    def kind_of(self, n):
        c = self.K[n]["coord"]
        if c["kind"] != "exec":
            return c["kind"]
        return "observation" if n in self.boundary else "derived"


def analyse(name, events):
    """Everything the oracle reports for one trace."""
    T = Trace(name, events)
    out = {"N": T.N, "route": T.route(), "targets": T.targets(), "outputs": T.outputs(),
           "focal": T.focal(), "speech": T.speech(),
           "entry_from_anticipation": T.verifiable({T.speech()}, T.speech()), "per_target": {}}
    for target in corpus.TARGETS:
        t = T.targets()[target]
        w = T.witness(t)
        W = w["W"]
        E = T.evidence_payloads(W)
        inh = T.inheritances(target)
        verdicts = {k: T.verifiable(S, t) for k, S in inh.items()}
        verdicts["evidence"] = T.verifiable_sigma(E, t)
        suffix = [T.verifiable(range(T.N - k, T.N), t) for k in range(1, T.N + 1)]
        kstar = next((k + 1 for k, ok in enumerate(suffix) if ok), None)
        minus_w = {str(u): T.verifiable(set(W) - {u}, t) for u in W}
        minus_e = {str(u): T.verifiable_sigma(set(E) - {u}, t) for u in E}
        composition = {}
        for k in W:
            composition[T.kind_of(k)] = composition.get(T.kind_of(k), 0) + 1
        out["per_target"][target] = {
            "t": t, "W": W, "minimum_sets": w["count"], "E": E, "composition": composition,
            "m": T.earliest_max(t), "kstar": kstar, "suffix": suffix, "verdicts": verdicts,
            "minus_witness": minus_w, "minus_evidence": minus_e,
            "bytes": {
                "full": sum(corpus.size(e["payload"]) for e in events),
                "witness": sum(corpus.size(events[k]["payload"]) for k in W),
                "evidence": sum(corpus.size(events[k]["payload"]) for k in E),
                "skeleton": sum(corpus.size(e["coord"]) for e in events) + 64,
            },
        }
    return out


def random_part(name, events, q, count):
    """Part C for one trace and q: the verdicts for both targets on `count` inheritances."""
    T = Trace(name, events)
    ts = T.targets()
    out = {target: [] for target in corpus.TARGETS}
    for i in range(count):
        S = corpus.random_inheritance(name, T.N, q, i)
        for target in corpus.TARGETS:
            out[target].append(T.verifiable(S, ts[target]))
    return out
