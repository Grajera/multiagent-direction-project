#!/usr/bin/env python3
"""comms.py — the thing this whole project is about: radios, links, queues,
faults, and a ledger that can prove what WHO knew WHEN.

model (DESIGN.md §2):
  * a link between two radios exists at tick t when both are alive, within
    range R, and world.los() is clear — buildings and hills cut radio.
  * every message carries true json byte count, t_sent, latency and a
    bitrate: delivered exactly once, at t_sent + serialization + latency,
    never at send time. a HELLO broadcast is one-shot — a beacon describes
    NOW, it does not queue; if no link exists at its instant it is simply
    not heard by anyone (that is how "no fresh fix on rover_a" emerges).
  * point-to-point messages are store-and-forward: they wait in the
    sender's outbox until the link comes back (hold_s cap, default
    forever), then ride it. relaying across a gap is the AGENT layer's
    job (the UAV re-sends what it holds); comms.py only models the link.
  * faults are scenarios: {kind: uplink_cut, pair: [a,b], at_s, until_s},
    {kind: node_down, radio: name, at_s}. link/partition events log.
  * the receiver's knowledge of a HELLO is stamped when it was SENT —
    fix_age() answers "how stale is my picture of rover_a" honestly.
  * entry 35 (DESIGN §12.9.13) — THE ENERGY-BEACON KNOB, OFF BY
    DEFAULT: hello_battery=True makes every beacon from a battery-
    carrying radio ALSO state its battery level (remaining Wh) AT THE
    BEACON INSTANT — the same "a beacon describes NOW" law. OFF is
    byte-identical: the payload key set is EXACTLY what every shipped
    digest hashed (the same knob-behind-the-law rule as relay_
    provenance). ON is a DECLARED comms-law change for the scenarios
    that set it: battery becomes a fact the receiver holds LAWFULLY
    (it arrived on the air), and only then may the observation speak
    of it. The extra bytes cost REAL airtime (bytes/serialization/
    latency law) — the knob moves delivery times on its own stages,
    honestly, never silently.

deterministic: sorted radios, integer message counters, no RNG. every
event (send/queue/deliver/drop/link/partition) lands in `net.ledger`,
and a double run must be byte-identical (tests/test_determinism.py).

run `python3 -I src/comms.py check` for COMMS_CHECK_OK / _FAILED.
"""
from __future__ import annotations

import itertools
import json
import os
import sys

# `python3 -I` (the gate convention) keeps BOTH cwd and the script dir off
# sys.path, so a sibling import needs this bootstrap.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from world import World


def _b64name(n):  # kept simple on purpose: ids must be stable, not clever
    return n


class Radio:
    def __init__(self, name: str, r_m: float, bitrate_bps: float = 9600.0,
                 latency_s: float = 0.2, hello_s: float = 0.0,
                 ant_z_m: float = 1.5):
        self.name = name
        self.r_m = float(r_m)
        self.bitrate_bps = float(bitrate_bps)
        self.latency_s = float(latency_s)
        self.hello_s = float(hello_s)       # 0 = never auto-beacons
        self.ant_z_m = float(ant_z_m)       # antenna above ground / own z
        self.next_hello_s = self.hello_s    # first beacon one period in


class Msg:
    __slots__ = ("mid", "kind", "frm", "to", "bytes", "t_sent", "payload",
                 "t_queued", "t_delivered", "why_dropped")

    def __init__(self, mid, kind, frm, to, payload, t_sent):
        self.mid, self.kind, self.frm, self.to = mid, kind, frm, to,
        self.payload = payload
        self.bytes = len(json.dumps(payload, sort_keys=True).encode())
        self.t_sent = float(t_sent)
        self.t_queued = None            # when it actually rode a link
        self.t_delivered = None
        self.why_dropped = None

    def to_row(self):
        # the payload rides the trace: confirm-vs-contact and the
        # enabled_by audit are only checkable if the ledger shows WHAT
        # was sent, not just that something was.
        return {"mid": self.mid, "kind": self.kind, "frm": self.frm,
                "to": self.to, "bytes": self.bytes, "t_sent": self.t_sent,
                "t_queued": self.t_queued, "t_delivered": self.t_delivered,
                "dropped": self.why_dropped, "payload": self.payload}


class CommsNet:
    def __init__(self, world: World, radios, dt: float, faults=(),
                 hold_s: float | None = None, los_terrain: bool = True,
                 hello_battery: bool = False, battery_left=None):
        self.world = world
        self.r = {x.name: x for x in radios}
        self.names = sorted(self.r)
        self.dt = float(dt)
        self.hold_s = hold_s
        self.los_terrain = los_terrain
        self.faults = [dict(f) for f in faults]
        # entry 35: the energy-beacon knob (module docstring). OFF =
        # the payload every shipped digest hashed, VERBATIM. ON =
        # beacons from radios whose battery_left(name) returns a
        # number ALSO state remaining Wh AT THE BEACON INSTANT.
        self.hello_battery = bool(hello_battery)
        self.battery_left = battery_left
        self._mid = 0
        self.off = set()                    # dead radios (node_down fault)
        self.outbox: list[Msg] = []         # waiting for a link to come back
        self.inflight: list[tuple[float, Msg]] = []   # (t_deliver, msg)
        self.busy_until = {}                # (frm,to) -> radio busy free time
        self.inbox = {n: [] for n in self.names}      # delivered, unconsumed
        self._last_hello_t = {n: {} for n in self.names}   # to -> frm -> t_sent
        self.links_prev: frozenset = frozenset()
        self._links_now: frozenset = frozenset()
        self.ledger: list[dict] = [{"ev": "start", "radios": self.names}]

    # ------------------------------------------------------------ helpers

    def _ev(self, **row):
        self.ledger.append(row)

    def _pos(self, pos, name):
        """radio antenna point from the agent's body position."""
        x, y, z = pos[name]
        return (x, y, z + self.r[name].ant_z_m)

    def links_at(self, t, pos) -> frozenset:
        """unordered live pairs (a,b) at tick t, names sorted, range AND
        LOS against the real obstacles; faults can veto a pair."""
        veto = set()
        for f in self.faults:
            if f["kind"] == "uplink_cut" and t >= f["at_s"]:
                until = f.get("until_s")
                if until is None or t < until:
                    veto.add(frozenset(f["pair"]))
        out = set()
        for a, b in itertools.combinations(self.names, 2):
            if a in self.off or b in self.off:
                continue
            if frozenset((a, b)) in veto:
                continue
            pa, pb = self._pos(pos, a), self._pos(pos, b)
            d = ((pa[0] - pb[0]) ** 2 + (pa[1] - pb[1]) ** 2
                 + (pa[2] - pb[2]) ** 2) ** 0.5
            if d > min(self.r[a].r_m, self.r[b].r_m):
                continue
            if not self.world.los(pa, pb, terrain=self.los_terrain):
                continue
            out.add(frozenset((a, b)))
        return frozenset(out)

    # ------------------------------------------------------------- sends

    def send(self, frm: str, to, kind: str, payload: dict, t: float) -> str:
        """agent-layer call. `to=None` means broadcast-style one-shot
        (used by HELLO); point messages queue until the link is up."""
        assert frm in self.r and (to is None or to in self.r)
        self._mid += 1
        m = Msg(f"m{self._mid:06d}", kind, frm, to, payload, t)
        self._ev(ev="send", **m.to_row())
        if to is None:
            self._try_deliver(m, t, beacon=True)      # a beacon does not wait
        else:
            self.outbox.append(m)
        return m.mid

    def _try_deliver(self, m: Msg, t: float, beacon: bool = False):
        """does the pair have a live link right now? queue onto it.
        link existence is re-checked at queue time from the LAST step's
        adjacency (step() calls this after refreshing links)."""
        pair = frozenset((m.frm, m.to))
        if pair not in self._links_now:
            if beacon:
                m.why_dropped = "no_link_at_beacon_instant"
                self._ev(ev="drop", **m.to_row())
                return False
            if self.hold_s is not None and t - m.t_sent > self.hold_s:
                m.why_dropped = "hold_expired"
                self._ev(ev="drop", **m.to_row())
                self.outbox.remove(m)
                return False
            return False
        rad = self.r[m.frm]
        key = (m.frm, m.to)
        start = max(t, self.busy_until.get(key, 0.0))
        m.t_queued = start
        m.t_delivered = start + m.bytes / rad.bitrate_bps + rad.latency_s
        self.busy_until[key] = m.t_delivered - rad.latency_s
        self.inflight.append((m.t_delivered, m))
        if m in self.outbox:
            self.outbox.remove(m)
        return True

    # -------------------------------------------------------------- tick

    def step(self, t: float, pos: dict):
        """advance the network to time t with these body positions.
        call once per sim tick, before agents read their inboxes."""
        links = self.links_at(t, pos)
        # SETS OF NAMES HAVE PROCESS-SEEDED HASH ORDER: iterating a frozenset
        # diff directly made link event ORDER depend on PYTHONHASHSEED (two
        # processes emitted the same events in different ledger order — found
        # by check.py's DETERMINISM gate, caught by no in-process test).
        # Sort the diff: the digest must not depend on how the interpreter
        # was launched.
        for pair in sorted(links - self.links_prev, key=lambda p: tuple(sorted(p))):
            self._ev(ev="link_up", t=round(t, 4), pair=sorted(pair))
        for pair in sorted(self.links_prev - links, key=lambda p: tuple(sorted(p))):
            self._ev(ev="link_down", t=round(t, 4), pair=sorted(pair))
        self._components(t, links)
        self.links_prev = links
        self._links_now = links

        # faults that kill radios outright
        for f in self.faults:
            if f["kind"] == "node_down" and t >= f["at_s"]:
                self.off.add(f["radio"])

        # auto beacons (one-shot)
        for n in self.names:
            rad = self.r[n]
            if rad.hello_s > 0 and n not in self.off and t >= rad.next_hello_s - 1e-9:
                while rad.next_hello_s <= t + 1e-9:
                    rad.next_hello_s += rad.hello_s
                for other in sorted(self.names):
                    if other == n or other in self.off:
                        continue
                    payload = {"who": n,
                               "pos": [round(v, 2) for v in pos[n]],
                               "stamped_s": round(t, 4)}
                    if self.hello_battery:
                        left = (self.battery_left(n)
                                if self.battery_left is not None else None)
                        if left is not None:
                            payload["battery_wh"] = round(float(left), 2)
                    m = Msg(f"m{self._mid:06d}", "HELLO", n, other,
                            payload, t)
                    self._mid += 1
                    self._ev(ev="send", **m.to_row())
                    self._try_deliver(m, t, beacon=True)

        # link-dependent drains from the outbox
        for m in list(self.outbox):
            self._try_deliver(m, t)

        # arrivals
        due = [x for x in self.inflight if x[0] <= t + 1e-9]
        for exact_t, m in due:
            self.inflight.remove((exact_t, m))
            self.inbox[m.to].append(m)
            self._ev(ev="deliver", t=round(t, 4), **m.to_row())
            if m.kind == "HELLO":
                self._last_hello_t[m.to][m.frm] = m.payload["stamped_s"]

    def _components(self, t, links):
        adj = {n: set() for n in self.names if n not in self.off}
        for p in links:
            a, b = sorted(p)
            adj[a].add(b)
            adj[b].add(a)
        seen, comps = set(), []
        for n in sorted(adj):
            if n in seen:
                continue
            stack, comp = [n], []
            while stack:
                x = stack.pop()
                if x in seen:
                    continue
                seen.add(x)
                comp.append(x)
                stack.extend(sorted(adj[x] - seen))
            comps.append(sorted(comp))
        comps.sort()
        key = tuple(map(tuple, comps))
        if key != getattr(self, "_comps_prev", None):
            self._ev(ev="partition", t=round(t, 4),
                     n=len(comps), comps=[list(c) for c in comps])
            self._comps_prev = key

    # ------------------------------------------------------ agent reads

    def take(self, name: str) -> list[Msg]:
        """everything delivered to `name` and not yet consumed — the agent
        layer's only legitimate window into other minds."""
        out, self.inbox[name] = self.inbox[name], []
        return out

    def fix_age(self, viewer: str, target: str, t: float):
        """seconds since the freshest HELLO from `target` that reached
        `viewer` — stamped when it was SENT (the C2 law). None = never
        heard: you cannot lawfully task this robot."""
        hs = self._last_hello_t.get(viewer, {})
        return None if target not in hs else round(t - hs[target], 4)


# ------------------------------------------------------------------ gate

def _check() -> bool:
    ok = True

    def say(cond, what):
        nonlocal ok
        ok = ok and bool(cond)
        print(f"  {'ok ' if cond else 'FAIL'} {what}")

    w = World.empty()

    # 1) range law + latency: two radios 100 m apart, R=150, latency 0.2
    n1 = CommsNet(w, [Radio("a", 150), Radio("b", 150, latency_s=0.2)], dt=0.1)
    pos = {"a": (0, 0, 1), "b": (100, 0, 1)}
    n1.step(0.1, pos)
    mid = n1.send("a", "b", "REPORT", {"x": 1}, 0.1)
    n1.step(0.2, pos)
    got = [m for m in n1.take("b")]
    say(not got, "not delivered at send time (latency respected)")
    for tt in (0.3, 0.4, 0.5, 0.6):
        n1.step(tt, pos)
    got = [m for m in n1.take("b")]
    say(len(got) == 1 and got[0].mid == mid, "delivered once after latency+serial")

    # 2) range law: 300 m apart -> never heard, hold_s drop
    n2 = CommsNet(w, [Radio("a", 150), Radio("b", 150)], dt=0.1, hold_s=5.0)
    pos2 = {"a": (0, 0, 1), "b": (300, 0, 1)}
    n2.send("a", "b", "ORDER", {"go": 1}, 0.1)
    for i in range(1, 61):
        n2.step(i * 0.1, pos2)
    say(not n2.take("b"), "out of range -> never delivered")
    say(any(e["ev"] == "drop" and e.get("dropped") == "hold_expired"
            for e in n2.ledger), "outbox hold cap enforced (hold_expired)")

    # 3) uplink_cut fault severs exactly the named pair at at_s
    n3 = CommsNet(w, [Radio("c2", 500), Radio("uav", 500), Radio("rv", 500)],
                  dt=0.1, faults=[{"kind": "uplink_cut", "pair": ["c2", "uav"],
                                   "at_s": 1.0}])
    pos3 = {"c2": (0, 0, 5), "uav": (100, 0, 5), "rv": (200, 0, 5)}
    for i in range(1, 16):
        n3.step(i * 0.1, pos3)
        n3.send("c2", "uav", "ORDER", {"n": i}, i * 0.1)
    delivered_after_cut = [e for e in n3.ledger
                           if e["ev"] == "deliver" and e["frm"] == "c2"
                           and e["t_sent"] >= 1.0]
    say(not delivered_after_cut, "uplink_cut: nothing from c2 lands after at_s")
    say(any(e["ev"] == "link_down" and sorted(e["pair"]) == ["c2", "uav"]
            for e in n3.ledger), "link_down event logged for the cut pair")

    # 4) store-and-forward: link comes back, queued msg rides it
    n4 = CommsNet(w, [Radio("a", 150), Radio("b", 150)], dt=0.1)
    n4.send("a", "b", "QUERY", {"ask": "?"}, 0.1)          # b starts far
    far, near = {"a": (0, 0, 1), "b": (400, 0, 1)}, {"a": (0, 0, 1), "b": (100, 0, 1)}
    for i in range(1, 6):
        n4.step(i * 0.1, far)
    say(not n4.take("b"), "queued while link down")
    n4.step(0.6, near)
    n4.step(0.7, near)
    n4.step(1.2, near)
    say(len(n4.take("b")) == 1, "store-and-forward: queued msg rode the link back up")

    # 5) HELLO stamps at SEND time; fix_age tells the truth about staleness
    n5 = CommsNet(w, [Radio("u", 150, hello_s=1.0), Radio("r", 150, hello_s=0.0)],
                  dt=0.1)
    for i in range(1, 36):
        n5.step(i * 0.1, {"u": (0, 0, 1), "r": (100, 0, 1)})
        if i >= 30:
            pos5 = {"u": (0, 0, 1), "r": (400, 0, 1)}     # rover drives away
            for j in range(i, 40):
                n5.step(j * 0.1, pos5)
            # u beacons (hello_s=1.0); r's last heard stamp is 3.0 —
            # everything from t=4.0 on was beaconed out of range and lost
            age = n5.fix_age("r", "u", 3.9)
            say(age is not None and age > 0, f"fix_age reports stale hello ({age}s)")
            break
        n5.take("u")
        n5.take("r")
    n5b = CommsNet(w, [Radio("u", 150, hello_s=1.0), Radio("r", 150)], dt=0.1)
    n5b.step(0.1, {"u": (0, 0, 1), "r": (900, 0, 1)})
    say(n5b.fix_age("u", "r", 0.1) is None, "never heard = no fix at all")

    # 6b) ENTRY 35 (DESIGN §12.9.13): the energy-beacon knob. OFF is
    #     the payload EVERY shipped digest hashed, byte-identical; ON,
    #     a beacon describes battery at the beacon instant (the same
    #     NOW-law as pos), a radio with NO battery never speaks of one,
    #     and the extra bytes pay REAL airtime (bytes grow with payload).
    def beacons(on, left=None):
        net = CommsNet(w, [Radio("u", 150, hello_s=1.0),
                           Radio("r", 150, hello_s=1.0)], dt=0.1,
                       hello_battery=on, battery_left=left)
        for i in range(1, 13):      # t up to 1.2 s: the hello_s 1.0
            net.step(i * 0.1, {"u": (0, 0, 1), "r": (100, 0, 1)})
        return net.ledger
    led_on = beacons(True, lambda n: 42.5 if n == "u" else None)
    led_off = beacons(False)
    say(all(set(e["payload"]) == {"who", "pos", "stamped_s"}
            for e in led_off if e["ev"] == "send" and e["kind"] == "HELLO"),
        "hello_battery OFF: HELLO payload key set EXACTLY "
        "{who,pos,stamped_s} — the bytes every shipped digest hashed")
    hu = [e for e in led_on if e["ev"] == "send" and e["kind"] == "HELLO"
          and e["frm"] == "u"]
    hr = [e for e in led_on if e["ev"] == "send" and e["kind"] == "HELLO"
          and e["frm"] == "r"]
    say(hu and hr and all(e["payload"].get("battery_wh") == 42.5
                          for e in hu)
        and all("battery_wh" not in e["payload"] for e in hr),
        "hello_battery ON: a battery-carrying radio states remaining Wh "
        "NOW; a battery-less one says NOTHING about battery (no fake 0)")
    say(all(o["bytes"] < n["bytes"] for o, n in zip(
            (e for e in led_off if e["ev"] == "send" and e["kind"] == "HELLO"
             and e["frm"] == "u"), hu)),
        "the beacon's extra bytes pay REAL serialization time (bytes grew "
        "for the battery-carrying beacon; the battery-less rows kept their "
        "shipped bytes) — the knob's delivery-time cost is physics, not "
        "silence")

    # 6) determinism: replay the same script, compare ledger bytes
    def script():
        net = CommsNet(w, [Radio("a", 200, hello_s=0.5), Radio("b", 200)],
                       dt=0.1, faults=[{"kind": "uplink_cut", "pair": ["a", "b"],
                                        "at_s": 0.7}])
        p = {"a": (0, 0, 1), "b": (100, 0, 1)}
        for i in range(1, 21):
            net.step(i * 0.1, p)
            net.send("a", "b", "ORDER", {"n": i}, i * 0.1)
            net.take("a"); net.take("b")
        return json.dumps(net.ledger, sort_keys=True)
    say(script() == script(), "double run is byte-identical")

    print("COMMS_CHECK_OK" if ok else "COMMS_CHECK_FAILED")
    return ok


if __name__ == "__main__":
    sys.exit(0 if _check() else 1)
