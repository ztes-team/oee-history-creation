"""S-A on ZTES: gapped replay of an inherited record, with and without the skeleton.

Runs on the copy of ZTES Minimal 0.1.4 in online-resource-1/vendor. A verifier receives only what
an inheritance gives it:

    skeleton verifier   the coordinates of all events (Σ), the hash of the last one, and the
                        payloads of S; a read that Σ shows to exist but S lacks is a rejection
    naive verifier      the events of S only; it follows the reads it can see
    recomputation       with Σ, the payloads of derived events are computed again with realize and
                        carry, and authenticated by the hash links of Σ

Every event a verifier reaches is checked by gapped replay: the checks of substrate/replay.py
except the position and the hash link (theory/migrations.md, M4). Specifications are loaded only
from events the verifier holds.
"""
import sys

import corpus

sys.path.insert(0, str(corpus.OR1 / "vendor" / "ztes-minimal"))
from ztes.model import judge, realize, types  # noqa: E402
from ztes.model.epistemic import prepared  # noqa: E402
from ztes.model.language import evaluate  # noqa: E402
from ztes.model.view import Index, Record  # noqa: E402
from ztes.substrate import events as zevents  # noqa: E402
from ztes.substrate import lookups  # noqa: E402
from ztes.substrate.governance import carry, refusal  # noqa: E402
from ztes.substrate.replay import verify as full_verify  # noqa: E402

ERRORS = (AssertionError, KeyError, TypeError, ValueError, IndexError, AttributeError)


class Fail(Exception):
    pass


def check_event(R, e):
    """The checks of replay.check except the position and the hash link."""
    c, payload = e["coord"], e["payload"]
    if c["kind"] == "genesis":
        if e != zevents.genesis():
            raise AssertionError("genesis differs")
        return
    if c["kind"] == "spec":
        expected = zevents.spec_event(R, payload, prev=c["prev"])["coord"]
        if c["addr"] != expected["addr"] or types.canon(c) != types.canon(expected):
            raise AssertionError("S1.3 specification address")
        why = refusal(R, payload)
        if why is not None:
            raise AssertionError(f"S1.3 specification not admissible: {why}")
        return
    a = c["abstraction"]
    if c["ontology"] != lookups.active(R, a, "ontology"):
        raise AssertionError("S1.3 ontology version not active")
    if c["criterion"] != lookups.active(R, a, "criterion"):
        raise AssertionError("S1.3 criterion version not active")
    o = lookups.load(R, c["ontology"])
    if o.get("boundary"):
        w = realize(R, o, types.decode(o["returns"], payload))
        if types.canon(w) != types.canon(payload):
            raise AssertionError("S1.4 boundary type")
    else:
        w = realize(R, o)
        if w is not None:
            w = carry(R, o, w)[0]
        if w is None or types.canon(w) != types.canon(payload):
            raise AssertionError("S1.2/S1.4 realization differs")
    if not judge(R, lookups.load(R, c["criterion"]), w):
        raise AssertionError("S1.2 criterion is false on replay")
    _, carries, why = carry(R, o, payload, bind=False)
    if why is not None:
        raise AssertionError("S1.3 carried specification refused")
    expected = zevents.exec_event(R, a, c["ontology"], c["criterion"], payload, c["prev"], carries)["coord"]
    if types.canon(c) != types.canon(expected):
        raise AssertionError("S1.3 coordinate")


class Verifier:
    """One verification of one target from one inheritance."""

    def __init__(self, coords, payloads, N, head=None, sigma=True, recompute=False):
        # coords: position -> coordinate of every event the verifier knows of (Σ, or S alone)
        self.coords, self.payloads, self.N = coords, payloads, N
        self.head, self.sigma, self.recompute = head, sigma, recompute
        self.done, self.failed = {}, set()
        self.exec_pos, self.adm, self.versions = {}, {}, {}
        for n in sorted(coords):
            c = coords[n]
            if c["kind"] == "spec":
                self.adm[c["addr"]] = (n, None)
                self.versions.setdefault((c["abstraction"], c["role"]), []).append(n)
            elif c["kind"] == "exec":
                self.exec_pos.setdefault(c["abstraction"], []).append(n)
                for k, d in enumerate(c.get("carries", {}).get("specs", [])):
                    self.adm[d["addr"]] = (n, k)
                    self.versions.setdefault((d["abstraction"], d["role"]), []).append(n)

    # ---- the record the verifier holds ----

    def record(self, n):
        evs = [None] * self.N
        ix = Index()
        for k in sorted(self.done):
            if k < n:
                evs[k] = self.done[k]
                ix.add(k, self.done[k])
        return Record(evs, n, ix)

    def spec_payload(self, addr):
        if addr not in self.adm:
            raise Fail("specification unknown")
        pos, k = self.adm[addr]
        self.ensure(pos)
        e = self.done[pos]
        if k is None:
            return e["payload"]
        return e["payload"][e["coord"]["carries"]["field"]][k]

    def active(self, a, role, n):
        best = None
        for p in self.versions.get((a, role), ()):
            if p < n:
                best = p
        return best

    def reads(self, n):
        c = self.coords[n]
        mand, alts = set(), []
        if c["kind"] == "spec":
            mand |= {p for p in self.versions.get((c["abstraction"], c["role"]), ()) if p < n}
            if c["role"] == "ontology":
                p = self.active(c["abstraction"], "criterion", n)
                if p is not None:
                    mand.add(p)
            return mand, alts
        for addr in (c["ontology"], c["criterion"]):
            s = self.spec_payload(addr)
            for b in s["inputs"]["context"].values():
                src = [b["from"]] if isinstance(b["from"], str) else list(b["from"])
                P = sorted(p for a in src for p in self.exec_pos.get(a, ()) if p < n)
                if b["select"] == "all":
                    mand |= set(P)
                elif b["select"] == "last":
                    if P:
                        mand.add(P[-1])
                elif b["select"] == "exists":
                    if P:
                        alts.append(P)
                else:
                    raise Fail("select not used here")
        crit = set()
        for d in c.get("carries", {}).get("specs", []):
            mand |= {p for p in self.versions.get((d["abstraction"], d["role"]), ()) if p < n}
            if d["role"] == "ontology" and d["abstraction"] not in crit:
                p = self.active(d["abstraction"], "criterion", n)
                if p is not None:
                    mand.add(p)
            if d["role"] == "criterion":
                crit.add(d["abstraction"])
        mand.discard(n)
        return mand, alts

    def link(self, n):
        return self.coords[n + 1]["prev"] if n + 1 < self.N else self.head

    def ensure(self, n):
        """Make event n available and verified, or raise Fail."""
        if n in self.done:
            return
        if n in self.failed:
            raise Fail("failed before")
        try:
            if n not in self.coords:
                raise Fail("event unknown")
            c = self.coords[n]
            if c["kind"] == "genesis":
                if n not in self.payloads:
                    raise Fail("missing payload")
                self.done[n] = {"coord": c, "payload": self.payloads[n]}
                return
            mand, alts = self.reads(n)
            for r in sorted(mand):
                self.ensure(r)
            for A in alts:
                if any(x in self.done for x in A):
                    continue
                for x in A:
                    try:
                        self.ensure(x)
                        break
                    except Fail:
                        continue
                else:
                    raise Fail("no witness for an alternative read")
            if n in self.payloads:
                e = {"coord": c, "payload": self.payloads[n]}
            elif self.recompute and c["kind"] == "exec" and not self.spec_payload(c["ontology"]).get("boundary"):
                R = self.record(n)
                o = self.spec_payload(c["ontology"])
                w = realize(R, o)
                if w is None:
                    raise Fail("recomputation undefined")
                e = {"coord": c, "payload": carry(R, o, w)[0]}
            else:
                raise Fail("missing payload")
            if self.sigma and zevents.addr(e) != self.link(n):
                raise Fail("hash link")
            check_event(self.record(n), e)
            self.done[n] = e
        except Fail:
            self.failed.add(n)
            raise
        except ERRORS as x:
            self.failed.add(n)
            raise Fail(f"{type(x).__name__}: {x}")

    def verdict(self, t):
        try:
            self.ensure(t)
            return True
        except Fail:
            return False


def skeleton_verdict(K, S, t, recompute=False, payload_positions=None):
    P = S if payload_positions is None else payload_positions
    v = Verifier({n: e["coord"] for n, e in enumerate(K)}, {n: K[n]["payload"] for n in P}, len(K),
                 head=zevents.addr(K[-1]), sigma=True, recompute=recompute)
    return v.verdict(t), v


def naive_verdict(K, S, t):
    v = Verifier({n: K[n]["coord"] for n in S}, {n: K[n]["payload"] for n in S}, len(K), sigma=False)
    return v.verdict(t), v


def full_replay_errors(K):
    return full_verify(K)


def gapped_full(K):
    """Gapped replay of every event of the whole record (H0)."""
    v = Verifier({n: e["coord"] for n, e in enumerate(K)}, {n: e["payload"] for n, e in enumerate(K)},
                 len(K), head=zevents.addr(K[-1]), sigma=True)
    bad = []
    for n in range(len(K)):
        try:
            v.ensure(n)
        except Fail as x:
            bad.append((n, str(x)))
    return bad


# ---- the outputs of the rule, evaluated with ZTES's language ----

def rule_outputs(held, t1, actions):
    """The 24 outputs of the chapter rule admitted at t1, from the events `held` (position -> event).

    None if the rule or an event it reads is not held.
    """
    if t1 not in held:
        return None
    e = held[t1]
    c = e["coord"]
    if c["kind"] == "spec":
        s = e["payload"]
    else:
        k = next(i for i, d in enumerate(c["carries"]["specs"]) if d["abstraction"] == "chapter")
        s = e["payload"][c["carries"]["field"]][k]
    ending = None
    for n in sorted(held):
        if held[n]["coord"].get("abstraction") == "epilogue" and held[n]["coord"]["kind"] == "exec":
            ending = held[n]["payload"]
    out = []
    p = prepared(s)
    for pri in corpus.priorities(actions):
        played = []
        while len(played) < len(actions):
            env = dict(p.base)
            for name, b in s["inputs"]["context"].items():
                src = b["from"]
                t = b.get("type", "json")
                if src == "priority":
                    env[name] = types.decode(t, pri)
                elif src == "chapter":
                    env[name] = [types.decode(t, x) for x in played]
                elif src == "epilogue":
                    if ending is None:
                        return None
                    env[name] = types.decode(t, ending)
                else:
                    return None
            r = evaluate(s["body"], env, p.ns)
            if r is None:
                break
            played.append(r)
        out.append(played)
    return out
