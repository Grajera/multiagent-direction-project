"""capability.py — WHO CAN EXECUTE WHAT, as a small derived fact (the
other side of authority.py's seam; DESIGN §12.5 step 3, landed
2026-11-20 the day after the map became behaviour).

authority.py answers MAY-DECIDE and deliberately never names an
executor ("the seam between the two questions is the whole design").
This file is the other half: it answers CAN-EXECUTE and never rules
on permission. It imports no Policy and no method even accepts a
comms/authority argument (gate-proven by signature, the same
law-by-construction trick as authority.py's comms law). The two
questions stay separate in the ACT, not just on paper: a rover with
every capability still REFUSES to shove when the map unseats the
issuer of its order (agent.py's ctx.holds check at the park
instant), and a fully authorized request can still be REJECTED
because the hand cannot do it (judge below). Being capable of
moving debris does not mean being authorized to order it.

NO DISCOVERY SERVICE (the directive's own words: "a simple
capability registry"): the registry is DERIVED from what each
scenario ALREADY declares —

  * the raw `work:` block keys  = what the robot is BUILT to do, and
  * the armed `work_action.kind` = the one lane installed RIGHT NOW.

so there is ONE source of truth and no new yaml key: s1/s2 needed
nothing added, and a claim of capability that the equipment
declarations do not carry simply never enters the registry. Agents
that declare nothing (c2, the UAV) get an EMPTY set — the eye that
SPOTS the debris cannot move it. That fact is the whole s2 story and
the reason x1 needs delegation at all.

three pure functions — data in, answer out, reusable by ANY
requester/executor pair; the debris-clearing sequence is NOT baked
in here:

  registry(fleet)                          {name: frozenset(caps)}
  pick(candidates, cap, declares, banned)  the REQUESTER's law:
      capability-aware nearest. With cap None it reproduces the
      shipped strict-< nearest rule EXACTLY, which is why the s1/s2
      digests survive this file existing.
  judge(caps, work_action, busy, cap)      the EXECUTOR's accept/
      reject law: (yes, why), why in "" | "no_cap" | "unarmed" |
      "busy". Declared-but-unarmed is an honest "unarmed" REJECT —
      never a fake accept that would shove with no lane installed.

run `python3 -I src/capability.py` for CAPABILITY_CHECK_OK.
"""
from __future__ import annotations

import inspect
import sys


def registry(fleet: dict) -> dict:
    """{agent name: frozenset(capability names)} — DERIVED, never
    declared separately. caps = the keys of the raw `work:` block
    (what the robot is BUILT to do) union the armed `work_action`'s
    kind (what it can do RIGHT NOW). An agent with no declarations
    (c2, a UAV) gets the empty set: spotting debris is not moving
    it. A spec whose work block is malformed raises — the loader's
    law already checks the shape upstream; this is the same
    refusal restated where the fact is read."""
    caps = {}
    for name, spec in fleet.items():
        have = set()
        w = spec.get("work")
        if w is not None:
            if not isinstance(w, dict):
                raise ValueError(
                    f"capability: fleet.{name}.work must map action -> "
                    f"{{secs, wh[, lane_r_m]}}, got {w!r}")
            have.update(w.keys())
        wa = spec.get("work_action")
        if wa:
            have.add(wa["kind"])
        caps[name] = frozenset(have)
    return caps


def pick(candidates, cap, declares, banned=()):
    """capability-aware nearest selection — the SELECTION half only:
    the caller keeps its own fresh-fix/comms law and builds
    candidates itself (this function never looks at the network,
    same structural law as authority.py). candidates: [(name,
    dist_m)] in the caller's iteration order; declares: the
    registry; cap: the required capability or None; banned: names
    the caller already got a REJECT from (the retry law lives in the
    caller, the memory here is a parameter).

    cap is None -> the shipped strict-< nearest rule VERBATIM
    (s1/s2 byte-identical). cap set -> the nearest candidate that
    DECLARES cap and is not banned; None when nobody qualifies — and
    NO fallback to an incapable hand, because sending an order a
    robot must reject is not a graceful degradation, it is
    fiction."""
    best, bd = None, None
    for name, d in candidates:
        if name in banned:
            continue
        if cap is not None and cap not in declares.get(name, ()):
            continue
        if bd is None or d < bd:
            best, bd = name, d
    return best


def judge(caps, work_action, busy, cap, work_required=True):
    """the EXECUTOR's reusable accept/reject law — three facts the
    agent already has, zero new state:

      caps           the executor's declared capabilities (registry);
      work_action    its installed lane, or None (armed == has kind);
      busy           a work is already running (one hand, one job);
      cap            what the request asks for;
      work_required  whether the TASK ORDERS the work (the payload's
                     work_ok flag, s4). A CAP-tagged TASK with
                     work_ok False asks the hand to GO LOOK (a
                     survey): the cap says WHO can do the kind, but
                     no joule is ordered, so no lane needs to be
                     INSTALLED — cap and availability still judge.

    -> (yes, why) with why in "" | "no_cap" | "unarmed" | "busy".
    "no_cap": this robot was BUILT without the capability — the
    request itself was capability-blind. "unarmed": it COULD carry
    the lane but has not installed it (s2's rover_a: the work block
    declares push_debris, no lane_r_m armed it) — an honest reject,
    never an accept that shoves with no lane. Checked ONLY when work
    is ordered (s4): demanding an installed lane for a look-around
    task would reject a hand perfectly able to go and see. "busy":
    capable and available-but-working — unconditional either way,
    one hand one job. This same judge serves any future specialized
    task — the decision logic is reusable, the debris sequence is
    not hardcoded. work_required DEFAULTS True: every shipped trace
    (step 3) rides work_ok True, so s1/s2 and the step-3 digests
    judge byte-identically."""
    if cap not in caps:
        return False, "no_cap"
    if work_required and (not work_action
                          or work_action.get("kind") != cap):
        return False, "unarmed"
    if busy:
        return False, "busy"
    return True, ""


# ------------------------------------------------------------------- gate

def _check():
    """the capability gate: derivation from the shipped declarations,
    the selection law (incl. its cap-None identity with the shipped
    nearest rule), the judge matrix, and the structural law that
    capability NEVER touches comms or authority (signature grep, the
    authority.py trick). zero sim runs — this file is pure fact."""
    ok: list[str] = []
    bad: list[str] = []

    def cond(msg, b):
        (ok if b else bad).append(msg)

    fleet = {
        # s2-shaped: a declared-but-UNARMED rover, an armed rover,
        # and eyes with no hands at all.
        "rover_a": {"kind": "rover",
                    "work": {"push_debris": {"secs": 40.0, "wh": 80.0},
                             "enter_gap": {"secs": 10.0, "wh": 5.0}}},
        "rover_b": {"kind": "rover",
                    "work": {"push_debris": {"secs": 40.0, "wh": 80.0,
                                             "lane_r_m": 12.0}},
                    "work_action": {"kind": "push_debris", "secs": 40.0,
                                    "lane_r_m": 12.0}},
        "rover_c": {"kind": "rover"},   # a plain wheeled robot: no hands
        "uav": {"kind": "uav"},
        "c2": {"kind": "c2"},
    }
    caps = registry(fleet)
    cond("registry is DERIVED from existing declarations: work-block keys "
         "union the armed work_action kind — s2's rover_a gets "
         "{push_debris, enter_gap}, rover_b {push_debris} (gate-shaped "
         "rover with work_action but NO work block also lands right: "
         "checked below)",
         caps["rover_a"] == frozenset({"push_debris", "enter_gap"})
         and caps["rover_b"] == frozenset({"push_debris"}))
    cond("agents that declare nothing are CAPABILITY-BLIND, not "
         "generally able: the UAV and c2 hold the empty set — the eye "
         "that spots debris cannot move it (the fact every delegation "
         "story needs)",
         caps["uav"] == frozenset() and caps["c2"] == frozenset())
    cond("work_action-only spec (gate stages arm without a work block) "
         "still registers its kind",
         registry({"x": {"kind": "rover", "work_action": {"kind": "dig"}}})
         ["x"] == frozenset({"dig"}))
    cond("pick with cap None is the shipped strict-< nearest law "
         "VERBATIM — ties keep the FIRST candidate (same `d < bd`), "
         "so s1/s2 selection cannot move a byte",
         pick([("a", 10.0), ("b", 5.0), ("c", 5.0)], None, caps) == "b"
         and pick([("a", 10.0)], None, caps) == "a")
    cond("pick with cap set SKIPS the nearer candidate that was NOT "
         "BUILT for the job: the enter_gap hand 100 m away beats the "
         "push_debris-only hand 10 m away — requirement 5 (selection "
         "is capability-aware, not just nearest). NOTE the deliberate "
         "split: pick filters DECLARED caps only; armed-vs-unarmed is "
         "the executor's availability fact and judge's answer — the "
         "requester cannot know a lane is uninstalled, it learns by "
         "reject (that is the retry loop, not selection lying)",
         pick([("rover_b", 10.0), ("rover_a", 100.0)], "enter_gap",
              caps) == "rover_a"
         and pick([("rover_c", 10.0), ("rover_b", 100.0)], "push_debris",
                  caps) == "rover_b")
    cond("pick honours banned (the caller's reject-and-retry memory) "
         "and returns None when NO eligible candidate declares the cap "
         "— never a silent fallback to an incapable hand (sending a "
         "doomed order is not graceful, it is fiction)",
         pick([("rover_b", 5.0), ("rover_c", 50.0)], "push_debris", caps,
              banned={"rover_b"}) is None
         and pick([("uav", 5.0), ("c2", 1.0)], "push_debris", caps) is None)
    cond("judge: capability NOT declared -> reject 'no_cap' (the "
         "request itself was capability-blind — the executor says so, "
         "loudly, in a ledger row)",
         judge(caps["uav"], {"kind": "push_debris"}, False,
               "push_debris") == (False, "no_cap"))
    cond("judge: declared but NO lane installed -> reject 'unarmed' "
         "(s2's rover_a is the real shape: work block declares "
         "push_debris, no lane_r_m armed it — an honest reject, never "
         "a shove with no lane)",
         judge(caps["rover_a"], None, False, "push_debris")
         == (False, "unarmed")
         and judge(caps["rover_b"], {"kind": "enter_gap"}, False,
                   "push_debris") == (False, "unarmed"))
    cond("judge: armed but already working -> reject 'busy' (one "
         "hand, one job); armed+free+capable -> accept, why ''",
         judge(caps["rover_b"], {"kind": "push_debris", "secs": 40.0,
                                 "lane_r_m": 12.0}, True, "push_debris")
         == (False, "busy")
         and judge(caps["rover_b"], {"kind": "push_debris", "secs": 40.0,
                                     "lane_r_m": 12.0}, False,
                   "push_debris") == (True, ""))
    _params = [p for fn in (registry, pick, judge)
               for p in inspect.signature(fn).parameters]
    cond("capability NEVER answers authority or comms: no signature in "
         "this module even names policy/authority/comms/link/holds — "
         "being capable does not make anyone authorized (the seam "
         "authority.py named is preserved by CONSTRUCTION, gate-proven "
         "the same way as the comms law)",
         not any(w in p for p in _params for w in
                 ("policy", "authority", "comms", "link", "holds")))
    try:
        registry({"x": {"kind": "rover", "work": ["push_debris"]}})
        cond("malformed work block at the fact site -> ValueError "
             "(the same refusal the loader makes, restated where the "
             "registry is built)", False)
    except ValueError:
        cond("malformed work block at the fact site -> ValueError "
             "(the same refusal the loader makes, restated where the "
             "registry is built)", True)

    if bad:
        print("CAPABILITY_CHECK_FAILED")
        for m in bad:
            print("  FAIL", m)
        return []
    print(f"CAPABILITY_CHECK_OK ({len(ok)} items)")
    for m in ok:
        print("  ok", m)
    return ok


if __name__ == "__main__":
    sys.exit(0 if _check() else 1)
