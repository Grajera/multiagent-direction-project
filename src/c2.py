#!/usr/bin/env python3
"""c2.py — tier 1: the decision maker with NO eyes (DESIGN.md §1, §5).

C2 is off-map on purpose. it has no camera, no site geometry, no
ground truth — the ONLY thing it ever knows about the crash comes in
as REPORT messages over the radio. that is what makes this project's
authority question answerable at all: every belief C2 holds has a
msg mid behind it, and every action it takes cites one. its whole
brain is three rules:

1. ONE ORDER, once: the mission goal leaves C2 exactly once as an
   ORDER to its uplink node (the UAV). basis standing — the goal is
   C2's own standing intent, nobody ordered it. no nagging, no
   re-sending: authority that repeats itself is authority that
   contradicts itself. the ORDER may also name `target_site` (s2):
   the ONE site the order authorises WORK on (push debris to open a
   line of sight). the UAV relays work_ok only for that site — the
   tier with no eyes is the one that decides where shovels touch the
   world.

2. BELIEF IS A STAMP: a REPORT's knowledge is stored at the
   payload's `stamped_s` — the time the ROVER pressed send — not at
   C2's arrival time. two hops of latency must not age or de-age what
   the fleet saw. and the belief keeps the EARLIEST report of a site:
   "when did this network first learn crash_x exists" is the
   auditable question, last-write-wins would erase it.

3. CONFIRM LAW ENDS THE MISSION: a REPORT with note "confirm" — which
   only exists because SOME robot held a camera on the marker for 40
   s and can prove it (agent/uav Dwell) — flips goal_met. one accept
   decision per mission, citing the msg that carried it (basis own:
   C2's own judgment call, made on radio evidence it cannot re-check).

v1 honesty: C2 cannot order a SECOND confirm (accept_confirms knob
is there for the one-vs-two question, DESIGN §4 — default one); no
waypointing, no map, no re-tasking individual robots below the UAV
(that is the middle man's authority by design).

registers AGENT_KINDS["c2"] at import.
gate: python3 -I src/c2.py -> C2_CHECK_OK / _FAILED
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rollout import AGENT_KINDS, Rollout
from agent import Clocked          # noqa: E402
import agent as _agentmod          # gate partner "director" + rover kind


class C2(Clocked):
    def __init__(self, name, pos, spec, world):
        self.name, self.pos, self.world = str(name), tuple(pos), world
        self.tempo_s = float(spec.get("tempo_s", 10.0))
        self.next_due = self.tempo_s
        self.up_to = spec.get("uplink", {}).get("to", "uav")
        self.goal = spec.get("goal")
        self.target_site = spec.get("target_site")  # s2: ORDER work authorisation
        self.accept_confirms = bool(spec.get("accept_confirms", True))
        self.alive = True
        self.action: dict = {"tgt": None}   # immobile: c2 never moves
        self.order_mid: str | None = None
        self.goal_met = False
        self.goal_met_row = False
        self.belief: dict = {}              # site -> {seen_s, frm, arrived_s, note}

    def act(self, t, ctx):
        # ---- rule 2: knowledge arrives stamped, first report wins
        for m in ctx.inbox:
            if m.kind != "REPORT":
                continue
            p = m.payload
            site = p.get("site")
            if site is None:
                continue
            seen = float(p.get("stamped_s", t))
            b = self.belief.get(site)
            if b is None or seen < b["seen_s"]:
                self.belief[site] = {"seen_s": seen, "frm": m.frm,
                                     "arrived_s": round(t, 4),
                                     "note": p.get("note")}
            # ---- rule 3: the 40 s law, honored by the one who saw it,
            # ends the mission HERE, on the cite of a radio msg
            if (p.get("note") == "confirm" and self.accept_confirms
                    and not self.goal_met):
                self.goal_met = True
                ctx.decide(klass="confirm_accept", chosen=f"accept:{site}",
                           basis="own", enabled_by=[m.mid])

        # ---- rule 1: one order, once, before the mission is over
        if self.goal and self.order_mid is None and not self.goal_met:
            pay = {"goal": self.goal, "stamped_s": round(t, 4)}
            if self.target_site is not None:
                pay["target_site"] = self.target_site
            self.order_mid = ctx.send(self.up_to, "ORDER", pay, t)
            ctx.decide(klass="mission_goal", chosen=f"order:{self.goal}",
                       basis="standing", enabled_by=None)
        if self.goal_met and not self.goal_met_row:
            self.goal_met_row = True
            ctx.decide(klass="mission_goal", chosen="goal_met",
                       basis="standing", enabled_by=None)


AGENT_KINDS["c2"] = C2


# ------------------------------------------------------------------ gate

def _echo_scenario(mission_s=120.0) -> dict:
    """c2 + one stand-in "echo" (agent.py's gate-partner kind "director",
    here with a SCRIPT): the echo sends a note:confirm REPORT at t=30
    whose payload is stamped at SEND time 25.0 — c2 must believe the
    25.0 (the time the seeing happened) and NOT its own 30.x arrival.
    there is no site anywhere in c2's reach: the ONLY path to
    goal_met is the radio."""
    return {"mission_s": mission_s, "dt_s": 0.1, "world": {"empty": True},
            "sites": [], "faults": [],
            "fleet": {
                "c2": {"kind": "c2", "start": [0.0, 0.0], "z_m": 5.0,
                       "tempo_s": 10, "goal": "locate_and_confirm_crash",
                       "uplink": {"to": "echo"},
                       "radio": {"r_m": 500, "bitrate_bps": 4800,
                                 "latency_s": 0.5, "hello_s": 0}},
                "echo": {"kind": "director", "start": [100.0, 0.0], "z_m": 2.0,
                         "tempo_s": 1, "up": "c2",
                         "radio": {"r_m": 500, "hello_s": 0},
                         "battery_wh": 600,
                         "draw_w": {"idle": 15, "tx_wh_per_msg": 0.02},
                         "script": [{"at_s": 30, "to": "c2", "kind": "REPORT",
                                     "payload": {"note": "confirm",
                                                 "site": "crash_x",
                                                 "stamped_s": 25.0,
                                                 "lock_secs": 40.0}}]},
            }}


def _targeted_scenario() -> dict:
    """the s2 knob alone: c2 with target_site set. no confirm ever
    arrives — this scenario only proves WHAT rides in the ORDER."""
    sc = _echo_scenario(mission_s=40.0)
    sc["fleet"]["c2"]["target_site"] = "crash_w"
    sc["fleet"]["echo"]["script"] = []
    return sc


def _check() -> bool:
    ok = True

    def say(cond, what):
        nonlocal ok
        ok = ok and bool(cond)
        print(f"  {'ok ' if cond else 'FAIL'} {what}")

    ro = Rollout(_echo_scenario()).run()
    led = ro.net.ledger
    d_c2 = [d for d in ro.decisions if d["agent"] == "c2"]

    orders = [e for e in led if e["ev"] == "send" and e["frm"] == "c2"
              and e["kind"] == "ORDER"]
    say(len(orders) == 1 and orders[0]["to"] == "echo",
        "exactly ONE order ever leaves C2 — authority that repeats "
        "contradicts itself (mission ends at goal_met; t=%s)" % orders[0]["t_sent"])
    say([d for d in d_c2 if d["klass"] == "mission_goal"
         and d["chosen"].startswith("order:") and d["basis"] == "standing"],
        "the goal is C2's standing intent (basis standing) — nobody ordered it")

    accepts = [d for d in d_c2 if d["klass"] == "confirm_accept"]
    conf_deliver = [e for e in led if e["ev"] == "deliver" and e["to"] == "c2"
                    and (e.get("payload") or {}).get("note") == "confirm"]
    say(len(accepts) == 1 and accepts[0]["basis"] == "own",
        "exactly one CONFIRM accepted — C2's own judgment on radio evidence "
        "(basis own), and goal_met latches: no second accept decision ever")
    say(accepts and accepts[0]["enabled_by"]
        and accepts[0]["enabled_by"][0] == conf_deliver[0]["mid"]
        and conf_deliver[0]["t_delivered"] <= accepts[0]["t"] + 1e-9,
        "the accept cites the delivered REPORT mid, landed before the decision")
    say(len(conf_deliver) == 1,
        "one confirm REPORT ever reaches c2 in the whole run — nothing to "
        "re-litigate after goal_met")

    say(ro.agents["c2"].belief.get("crash_x", {}).get("seen_s") == 25.0,
        "belief stamped at the SEEING time (payload 25.0), not at c2's "
        "arrival (delivered ~30.7) — the stamp rides the hop, latency "
        "cannot re-age knowledge")
    say([d for d in d_c2 if d["chosen"] == "goal_met"],
        "mission_goal: goal_met recorded once, from that accept onward")
    say(len([d for d in d_c2 if d["klass"] == "mission_goal"]) == 2,
        "exactly two mission_goal rows (the order, the goal_met) — c2 is done "
        "and stays done")
    say(not [e for e in led if e["ev"] == "send" and e["frm"] == "c2"
             and e["t_sent"] > accepts[0]["t"]],
        "no sends from c2 after the mission is met — no nagging the middle man")

    say(ro.audit_decisions() == [],
        "audit clean — c2's one cite (confirm_accept -> mid) had that msg "
        "landed before the decision was made")
    say(Rollout(_echo_scenario()).run().digest() == ro.digest(),
        "double-run byte-identical (DETERMINISM)")

    t2 = Rollout(_targeted_scenario()).run()
    tord = [e for e in t2.net.ledger if e["ev"] == "send" and e["frm"] == "c2"
            and e["kind"] == "ORDER"]
    say(len(tord) == 1 and (tord[0].get("payload") or {}).get("target_site")
        == "crash_w",
        "the s2 ORDER carries target_site — the tier with NO eyes names the "
        "one site shovels may touch (payload rides the ledger, so check.py "
        "can re-detect it from the trace alone)")
    say((orders[0].get("payload") or {}).get("target_site") is None,
        "no target_site without the knob: s1's ORDER stays pure locate")
    say(Rollout(_targeted_scenario()).run().digest() == t2.digest(),
        "targeted scenario double-run byte-identical")

    print("C2_CHECK_OK" if ok else "C2_CHECK_FAILED")
    return ok


if __name__ == "__main__":
    sys.exit(0 if _check() else 1)
