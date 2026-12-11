#!/usr/bin/env python3
"""tools/rl_b_probe.py — the B-STAGE OBSERVABILITY vs REPRESENTATION
audit (DESIGN §12.9.11, entry 33, 2026-11-27). READ-ONLY by design:
it re-runs the committed rl_coord arms on rl_coord_b (and rl_coord_a
for the mirror table) through the SHIPPED loader and the SHIPPED
policy seam, and mines what each policy was actually LOOKING AT at
every decision. It retrains NOTHING, adds NO feature, moves NO law,
NO scenario, NO digest, NO threshold, NO checkpoint.

the research question it answers (the author's, after entry 32 — the
b-stage said competence, not stability, is the remaining gap):

  Can the existing UAV observation space distinguish a SUITABLE rover
  from an UNSUITABLE NEARBY rover BEFORE delegation — or is the
  information needed for the correct choice unavailable?

what it produces (all under one fresh out/ dir; runs dumped exactly
like every other run so the six ledgers + notes ride as evidence):

  decisions   for every policy-seam decision: t, site, the EXACT obs
              dict handed to choose() (captured by a transparent spy —
              gate-proven to digest byte-identical), the candidate
              feature rows, the legal mask, the chosen action, and for
              every weights-family arm the RECOMPUTED per-action
              scores from the COMMITTED checkpoint (strict-> argmax
              reproduced == recorded choice, gate item: the margins in
              this report are the arithmetic that actually ran).
  fork        the one decision that decides stage b: crash_w after
              rover_a's REJECT — the legal mask is [rover_b, wait] and
              rover_b is already tasked (crash_y holds it). TASK =
              divert rover_b off the cheap survey site; HOLD = leave
              it dwelling. Measured per arm: chosen action + the exact
              score margin under that arm's theta.
  distinguishability
              the candidate-table diff at the pre-reject crash_w
              decision: which observable keys separate rover_a (no
              lane armed — simulator truth) from rover_b (lane armed).
              Plus the stage-a mirror: the SAME multiset of candidate
              feature rows at the same t, with the armedness truth on
              the opposite name.
  timeline    the reject->ANSWER->ban->retry round trip in comms
              seconds, per (rover, site): TASK send/deliver, the
              rover's ANSWER with its why, the uav's task_rejected +
              ban, the retry — and the confirm/goal_met chain that
              makes completion what it is (the FIRST crash confirm
              accepted by C2 — which on b is crash_y, the survey
              site, NOT the buried crash_w).

run `python3 -I tools/rl_b_probe.py` — writes out/rl_b_probe_<stamp>/
and prints the fork table. `--self-check` runs RL_BPROBE_CHECK_OK
(a few arms, zero dependence on any prior out/ dir): spy transparency,
observation honesty scanned field-by-field on REAL b decisions, the
pre-reject non-distinguishability EXECUTED (visible fields equal,
hidden judge note differs), the greedy score reproduction from the
committed checkpoints, and the "b-optimal HOLD is inside the shipped
8-parameter class" fact measured on rl:2's own committed checkpoint.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, HERE)

import run_mission                       # the loader; registers brains
import policy as policy_mod              # the seam: load_policy + score
import rl_experiment                     # arm specs + committed grid


# the committed eval grid: every arm entries 31/32 evaluated, so the
# probe compares the rule, the hand-set heuristic, all three
# Q-learning thetas, all three SARSA thetas, their controls, and the
# null arms on the SAME stage. (inline has no seam decisions — its
# picks come from the uav._pick_rover considered-notes + the task:
# rows; fork_from_decisions reads them.)
GRID = ["inline", "rule_based", "weights",
        "random:0", "random:1", "random:2",
        "rl:0", "rl:1", "rl:2",
        "ctrl_shuf:0", "ctrl_shuf:1", "ctrl_shuf:2",
        "ctrl_init:0", "ctrl_init:1", "ctrl_init:2",
        "rl_sarsa:0", "rl_sarsa:1", "rl_sarsa:2",
        "ctrl_shuf_sarsa:0", "ctrl_shuf_sarsa:1", "ctrl_shuf_sarsa:2",
        "ctrl_init_sarsa:0", "ctrl_init_sarsa:1", "ctrl_init_sarsa:2"]

OBS_KEYS = {"t", "agent", "site", "task_cap", "goal_in_hand",
            "beliefs_unconfirmed", "dispatched", "ineligible",
            "candidates"}
CAND_KEYS = {"rover", "grade", "fix_age_s", "dist_m", "site_dist_m",
             "cap_declared", "banned", "already_tasked"}
# words a hidden-simulator-truth field would contain if it ever
# leaked into the observation (battery/wh, work state, armedness/
# lane, link quality, energy): the scan names them on KEY NAMES.
HIDDEN_WORDS = ("battery", "wh", "work", "lane", "arm", "health",
                "energy", "link", "r_m", "signal", "charge", "load")


def _walk_keys(o):
    if isinstance(o, dict):
        for k, v in o.items():
            yield k
            yield from _walk_keys(v)
    elif isinstance(o, list):
        for v in o:
            yield from _walk_keys(v)


def spy_runs(scen: dict):
    """run the scenario with every loaded task_policy wrapped by a
    TRANSPARENT spy that deep-copies the obs handed to choose().
    The spy adds no RNG, writes no ledger row, and delegates the
    choice itself — the gate pins the digest byte-identical to the
    unwrapped run (the entry-30 transparent-spy law, reused)."""
    rec: list[dict] = []
    orig = policy_mod.load_policy

    def patched(spec):
        p = orig(spec)
        if p is None:
            return None

        class Spy(policy_mod.Policy):
            kind = p.kind

            def select(self, obs, legal):
                rec.append({"t": obs["t"], "site": obs["site"],
                            "obs": copy.deepcopy(obs)})
                return p.select(obs, legal)

            def stats(self):
                return p.stats()
        return Spy(spec)

    policy_mod.load_policy = patched
    try:
        ro = run_mission.Rollout(scen).run()
    finally:
        policy_mod.load_policy = orig
    return ro, rec


def run_one(scenario_name, arm, out_root):
    src = run_mission.scenario_path(scenario_name)
    scen = run_mission.load_scenario(src)
    spec = rl_experiment.arm_spec(arm)
    if spec is not None:
        scen["fleet"]["uav"]["task_policy"] = spec
    else:
        scen["fleet"]["uav"].pop("task_policy", None)
    ro, obs_rec = spy_runs(scen)
    d = os.path.join(out_root, "runs", scenario_name, arm.replace(":", "_"))
    os.makedirs(d, exist_ok=True)
    ro.dump(d)
    with open(os.path.join(d, "scenario.json"), "w") as f:
        json.dump({"source_path": src, "scen": scen}, f,
                  sort_keys=True, indent=1)
    ag, t = run_mission.goal_met(ro)
    return ro, obs_rec, {"arm": arm, "scenario": scenario_name,
                         "digest": ro.digest(), "success": t is not None,
                         "completion_s": t}


def scorer_for(arm):
    """a scoring-only WeightsPolicy from the SAME committed checkpoint
    the arm evaluates with (no rollout, no RNG) — or None for arms
    that are not the checkpoint class."""
    spec = rl_experiment.arm_spec(arm)
    if spec is None or spec.get("name") != "weights":
        return None
    return policy_mod.load_policy(spec)


def decision_table(ro, obs_rec, scorer):
    """one row per task_policy.select decision: the seam's own note
    (candidates / legal / chosen) + the spy's EXACT obs + recomputed
    scores under the arm's committed checkpoint (weights family)."""
    notes = [n for n in ro.notes if n.get("rule") == "uav.task_policy.select"]
    rows = []
    for i, n in enumerate(notes):
        cands = {c["rover"]: c for c in n["candidates"]}
        row = {"t": n["t"], "site": n["site"], "chosen": n["chosen"],
               "legal": list(n["legal"]), "candidates": n["candidates"],
               "obs": obs_rec[i]["obs"] if i < len(obs_rec) else None}
        if scorer is not None:
            sc = {}
            for act in n["legal"]:
                sc[act] = (scorer.w.get("wait", 0.0) if act == "wait"
                           else scorer.score(cands[act]))
            others = [v for k, v in sc.items() if k != n["chosen"]]
            row["scores"] = {k: round(v, 6) for k, v in sc.items()}
            row["margin_vs_runner_up"] = round(
                sc[n["chosen"]] - (max(others) if others else float("-inf")),
                6)
        rows.append(row)
    return rows


def fork_row(dtable):
    """the decision that decides stage b: the first crash_w decision
    whose legal mask has LOST rover_a (the reject ban) — a single-hand
    [rover_b, wait] choice where rover_b may already hold crash_y.
    TASK = divert it off the cheap survey site; HOLD = leave it."""
    if not any(r["site"] == "crash_w" and "rover_a" in r["legal"]
               for r in dtable):
        return None
    for r in dtable:
        if r["site"] == "crash_w" and "rover_a" not in r["legal"]:
            hand = next((c for c in r["candidates"]
                         if c["rover"] in r["legal"]), None)
            scores = r.get("scores")
            margin = None
            if scores is not None:
                hand_scores = [v for k, v in scores.items() if k != "wait"]
                margin = round((max(hand_scores) if hand_scores
                                else float("nan")) - scores.get("wait", 0.0),
                               6)
            return {"t": r["t"], "legal": r["legal"], "chosen": r["chosen"],
                    "action": ("HOLD" if r["chosen"] == "wait" else "TASK"),
                    "already_tasked_of_only_hand": (hand or {}).get(
                        "already_tasked"),
                    "candidates": r["candidates"], "scores": scores,
                    "margin_task_minus_wait": margin}
    return None


def fork_from_decisions(ro):
    """the inline arm has no seam decisions: read the same fork from
    the uav's first crash_w task: row that landed AFTER
    task_rejected:rover_a:crash_w (the shipped law's answer to the
    single-hand question is always TASK — the rule has no wait)."""
    rej = next((d for d in ro.decisions
                if d["chosen"] == "task_rejected:rover_a:crash_w"), None)
    if rej is None:
        return None
    # position in the decision list, NOT t: the retry task row lands
    # at the SAME uav act as the reject row (one act answers the
    # ANSWER and re-points the site in the same breath).
    i = ro.decisions.index(rej)
    after = [d for d in ro.decisions[i + 1:]
             if d["agent"] == "uav" and d["klass"] == "assignment"
             and d["chosen"].startswith("task:")]
    # same act: any crash_w task from the reject onward counts
    nxt = next((d for d in after if d["chosen"].endswith(":crash_w")), None)
    return {"t": rej["t"] + 0.0, "legal": ["rover_b", "wait"],
            "action": "TASK" if nxt else "HOLD",
            "chosen": nxt["chosen"] if nxt else "no task row",
            "already_tasked_of_only_hand": None,
            "candidates": None, "scores": None,
            "margin_task_minus_wait": None}


def outcome(ro):
    """what completion IS on b: the FIRST crash confirm C2 accepts
    (accept:<site>) — plus every confirmed: row and the goal_met
    latch (the mission is done on the first accepted confirm of ANY
    crash site — crash_y, the survey site, wins b, not the buried
    crash_w)."""
    confs = [d for d in ro.decisions
             if d["klass"] == "local_distinction"
             and d["chosen"].startswith("confirmed:")]
    acc = [d for d in ro.decisions if d["klass"] == "confirm_accept"]
    ag, t = run_mission.goal_met(ro)
    return {"accepted_site": acc[0]["chosen"].split(":", 1)[1] if acc
            else None,
            "goal_met_t": t,
            "confirms": [{"agent": d["agent"], "t": d["t"],
                          "site": d["chosen"][10:]} for d in confs]}


def comms_round_trip(ro, rover, site):
    """the reject round trip in comms seconds for one (rover, site):
    TASK send/deliver, the ANSWER with its why, and the uav's verdict
    rows — the physical cost of learning a hand is unsuitable."""
    mid = None
    out = {}
    for e in ro.net.ledger:
        p = e.get("payload") or {}
        if (e["ev"] == "send" and e["kind"] == "TASK" and e["to"] == rover
                and p.get("site") == site):
            out["task_send_t"] = e["t_sent"]
            out["task_mid"] = e["mid"]
            mid = e["mid"]
        elif e["ev"] == "deliver" and e["kind"] == "TASK" and e.get("mid") == mid:
            out["task_deliver_t"] = e["t_delivered"]
        elif (e["ev"] == "send" and e["kind"] == "ANSWER"
                and e["frm"] == rover and p.get("q_mid") == mid):
            out["answer_t"] = e["t_sent"]
            out["answer_yes"] = p.get("yes")
            out["answer_why"] = p.get("why")
            out["answer_mid"] = e["mid"]
        elif (e["ev"] == "deliver" and e["kind"] == "ANSWER"
                and e.get("mid") == out.get("answer_mid")):
            out["answer_deliver_t"] = e["t_delivered"]
    for d in ro.decisions:
        if d["agent"] == "uav" and d["klass"] == "assignment":
            if d["chosen"] == f"task_rejected:{rover}:{site}":
                out["uav_reject_row_t"] = d["t"]
            elif d["chosen"] == f"task_accepted:{rover}:{site}":
                out["uav_accept_row_t"] = d["t"]
    if "task_send_t" in out and "uav_reject_row_t" in out:
        out["round_trip_s"] = round(out["uav_reject_row_t"]
                                    - out["task_send_t"], 4)
    return out


def judge_truth(ro):
    """the auditor-side HIDDEN facts — the judge note's armed/capset
    beside every accept/reject verdict (the inert seventh ledger).
    These are the facts the observation CANNOT carry (the honesty
    scan proves it); this tool reads them as EVIDENCE only, never as
    input to any decision."""
    return [{"t": n["t"], "rover": n.get("agent"), "issuer": n.get("issuer"),
             "cap": n.get("cap"),
             "capset": n.get("capset"), "armed": n.get("armed"),
             "busy": n.get("busy"), "work_required": n.get("work_required"),
             "chosen": n.get("chosen"),
             "verdict_yes": n.get("verdict_yes"),
             "verdict_why": n.get("verdict_why")}
            for n in ro.notes if n.get("rule") == "rover.capability.judge"]


def first_crash_w_multihand(dtable):
    for r in dtable:
        if r["site"] == "crash_w" and len(r["legal"]) >= 3:
            return r
    return None


def cand_diff(row):
    """which OBSERVABLE keys differ between the two candidate rows at
    a two-hand decision (the rover NAME excluded: identity, not a
    fact about the rover's fitness for the job)."""
    a, b = row["candidates"][0], row["candidates"][1]
    diff = {k: [a[k], b[k]] for k in a if a[k] != b[k] and k != "rover"}
    same = sorted(k for k in a if k != "rover" and a[k] == b[k])
    return {"pair": [a["rover"], b["rover"]], "differing_keys": diff,
            "identical_keys": same}


def scan_honesty(all_obs):
    """field-by-field scan of every captured observation + candidate:
    exact key sets, and no KEY NAME containing a hidden-truth word
    (entry-30 law: a hidden field added later must break LOUDLY —
    here the scan audits what IS there)."""
    viol = []
    for o in all_obs:
        if set(o) - OBS_KEYS:
            viol.append(f"obs has undeclared keys {sorted(set(o) - OBS_KEYS)}")
        for c in o.get("candidates", []):
            if set(c) != CAND_KEYS:
                viol.append(f"candidate keys differ from the declared "
                            f"eight: {sorted(set(c) ^ CAND_KEYS)}")
        hit = sorted({w for w in HIDDEN_WORDS
                      if any(w in k.lower() for k in _walk_keys(o))})
        if hit:
            viol.append(f"hidden-truth word(s) {hit} in an obs KEY")
    return viol


def fmt_done(row):
    return f"{row['completion_s']:.0f}" if row["success"] else "NEVER"


def main() -> int:
    ap = argparse.ArgumentParser(
        description="B-stage observability vs representation audit "
                    "(DESIGN §12.9.11; read-only; zero retraining)")
    ap.add_argument("--self-check", action="store_true",
                    help="the small executed pin (RL_BPROBE_CHECK_OK)")
    ap.add_argument("--scenarios", default="rl_coord_b,rl_coord_a",
                    help="stages to replay (default b + the a mirror)")
    ap.add_argument("--arms", default=",".join(GRID))
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    if a.self_check:
        return _self_check()

    stamp = time.strftime("%Y%m%d_%H%M%S")
    out_root = a.out or os.path.join(ROOT, "out", f"rl_b_probe_{stamp}")
    os.makedirs(out_root, exist_ok=True)
    scen_list = [s for s in a.scenarios.split(",") if s]
    arms = [s for s in a.arms.split(",") if s]

    per = {}      # (scenario, arm) -> analysis bundle
    for sn in scen_list:
        for arm in arms:
            ro, obs_rec, row = run_one(sn, arm, out_root)
            sc = scorer_for(arm)
            dt = decision_table(ro, obs_rec, sc)
            frk = fork_row(dt) or fork_from_decisions(ro)
            per[(sn, arm)] = {"row": row, "decisions": dt, "fork": frk,
                              "outcome": outcome(ro),
                              "judge_truth": judge_truth(ro),
                              "first_crash_w": first_crash_w_multihand(dt),
                              "reject_round_trip":
                                  comms_round_trip(ro, "rover_a", "crash_w")
                                  if sn == "rl_coord_b" else None}

    all_obs = [d["obs"] for v in per.values() for d in v["decisions"]
               if d["obs"] is not None]
    viol = scan_honesty(all_obs)
    if viol:
        print("HONESTY VIOLATIONS (the observation leaked a hidden "
              "field — this audit REFUSES to report):")
        for m in viol:
            print("  ", m)
        return 1

    lines = []
    lines.append(f"{'arm':<20} {'done_s':>7} {'fork@t':>7} {'fork':>5} "
                 f"{'task-wait':>10} {'y-confirmer':>16} "
                 f"{'accepted':>9}  digest")
    for arm in arms:
        v = per[("rl_coord_b", arm)]
        o, frk = v["outcome"], v["fork"]
        confirmer = next((f'{c["agent"]}@{c["t"]:g}' for c in o["confirms"]
                          if c["site"] == "crash_y"), "-")
        done = fmt_done(v["row"])
        ft = f"{frk['t']:g}" if frk else "-"
        fa = frk["action"] if frk else "-"
        mm = (f"{frk['margin_task_minus_wait']:+.4f}"
              if frk and frk["margin_task_minus_wait"] is not None else "-")
        lines.append(f"{arm:<20} {done:>7} {ft:>7} {fa:>5} {mm:>10} "
                     f"{confirmer:>16} {str(o['accepted_site']):>9}  "
                     f"{v['row']['digest'][:12]}")

    for sn in scen_list:
        v = per[(sn, "weights")]
        r = v["first_crash_w"]
        if r is None:
            continue
        cd = cand_diff(r)
        lines.append(f"\n== {sn} t={r['t']:g} crash_w pre-reject "
                     "candidate table:")
        for c in r["candidates"]:
            lines.append("   " + json.dumps(c, sort_keys=True))
        lines.append("   differing keys: "
                     + json.dumps(cd["differing_keys"], sort_keys=True))
        lines.append("   identical keys: "
                     + json.dumps(cd["identical_keys"]))

    facts = {
        "honesty_scan": {"observations_scanned": len(all_obs),
                         "violations": viol},
        "b_fork": {arm: per[("rl_coord_b", arm)]["fork"] for arm in arms},
        "b_outcomes": {arm: per[("rl_coord_b", arm)]["outcome"]
                       for arm in arms},
        "b_rows": {arm: per[("rl_coord_b", arm)]["row"] for arm in arms},
        "a_first_choices": {
            arm: (next((d["chosen"] for d in
                        per[("rl_coord_a", arm)]["decisions"]
                        if d["site"] == "crash_w"), None))
            for arm in arms},
        "reject_round_trip_rover_a_crash_w":
            per[("rl_coord_b", "rule_based")]["reject_round_trip"],
        "judge_truth_b_push_debris": [
            j for j in per[("rl_coord_b", "rule_based")]["judge_truth"]
            if j["cap"] == "push_debris"],
        "first_crash_w_candidates": {
            sn: per[(sn, "weights")]["first_crash_w"]["candidates"]
            for sn in scen_list if per[(sn, "weights")]["first_crash_w"]},
    }
    with open(os.path.join(out_root, "probe_facts.json"), "w") as f:
        json.dump(facts, f, sort_keys=True, indent=1)
    with open(os.path.join(out_root, "probe_decisions.json"), "w") as f:
        json.dump({f"{sn}|{arm}": per[(sn, arm)]["decisions"]
                   for (sn, arm) in per}, f, sort_keys=True, indent=1)
    txt = "\n".join(lines) + "\n"
    with open(os.path.join(out_root, "summary.txt"), "w") as f:
        f.write(txt)
    print(txt, end="")
    print(f"RL_B_PROBE_OK ({len(per)} scenario x arm replays -> {out_root})")
    return 0


# ------------------------------------------------------------------ gate

def _self_check() -> int:
    """RL_BPROBE_CHECK_OK — executed on a FEW arms of rl_coord_b from
    the committed checkpoints only; never depends on any prior out/."""
    ok, bad = [], []

    def cond(msg, b):
        (ok if b else bad).append(msg)

    with tempfile.TemporaryDirectory() as td:
        # 1) the spy is TRANSPARENT: wrapped vs unwrapped digests equal
        scen = run_mission.load_scenario(
            run_mission.scenario_path("rl_coord_b"))
        scen["fleet"]["uav"]["task_policy"] = {"name": "rule_based"}
        ro_plain = run_mission.Rollout(scen).run()
        ro_spy, rec = spy_runs(scen)
        cond("the obs-spy consumes no RNG and writes no ledger row: the "
             "wrapped run digests BYTE-IDENTICAL to the unwrapped run "
             f"(both {ro_plain.digest()[:12]}…) and the spy captured "
             f"{len(rec)} decisions",
             ro_plain.digest() == ro_spy.digest() and len(rec) > 0)

        # 2) honesty: every captured obs + candidate carries ONLY the
        #    declared lawful-channel keys; no hidden-truth word names
        #    any key at any depth.
        cand_rows = [c for r in rec for c in r["obs"]["candidates"]]
        viol = scan_honesty([r["obs"] for r in rec])
        cond(f"observation honesty scanned field-by-field on {len(rec)} "
             f"REAL b decisions / {len(cand_rows)} candidate rows: exact "
             "key sets, zero battery/wh/work/lane/armedness/link/energy "
             "keys ANYWHERE in the structure",
             not viol and len(cand_rows) > 0)

        # 3) the pre-reject crash_w decision: the two hands look
        #    IDENTICAL except distance — and the hidden judge note
        #    says otherwise. The observability gap is EXECUTED here,
        #    not asserted.
        dt = decision_table(ro_spy, rec, scorer_for("weights"))
        r0 = first_crash_w_multihand(dt)
        cd = cand_diff(r0)
        setcd = set(cd["differing_keys"])
        jt = judge_truth(ro_spy)
        cond("at the first crash_w decision rover_a and rover_b share "
             "cap_declared(True)/grade/banned/already_tasked/fix_age_s "
             f"and differ ONLY in {sorted(setcd)} — while the SAME run's "
             "judge note answers rover_a's crash_w TASK with "
             "why='unarmed' (armed None) and rover_b's crash_w accept "
             "with armed 'push_debris': the distinguishing fact exists "
             "ONLY in the executor, never on the air",
             setcd <= {"dist_m", "site_dist_m"}
             and cd["identical_keys"] == ["already_tasked", "banned",
                                          "cap_declared", "fix_age_s",
                                          "grade"]
             and any(j["verdict_why"] == "unarmed" and j["armed"] is None
                     for j in jt)
             and any(j["armed"] == "push_debris" and j["verdict_yes"]
                     for j in jt))

        # 4) greedy reproduction from the COMMITTED checkpoints: the
        #    recorded choice == strict-> argmax of the recomputed
        #    scores on EVERY b decision of rl:2 and rl_sarsa:0 — the
        #    margins this entry prints are the arithmetic that ran.
        repl = {}
        for arm in ("rl:2", "rl_sarsa:0"):
            scen2 = run_mission.load_scenario(
                run_mission.scenario_path("rl_coord_b"))
            scen2["fleet"]["uav"]["task_policy"] = rl_experiment.arm_spec(arm)
            ro2, rec2 = spy_runs(scen2)
            dt2 = decision_table(ro2, rec2, scorer_for(arm))
            good = True
            for rx in dt2:
                best, bv = "wait", rx["scores"]["wait"]
                for c in rx["candidates"]:
                    s = rx["scores"][c["rover"]]
                    if s > bv:
                        best, bv = c["rover"], s
                good = good and best == rx["chosen"]
            repl[arm] = {"dt": dt2, "all_ok": good, "ro": ro2}
        cond("recomputed theta.phi + wait reproduces the RECORDED choice "
             "on EVERY b decision of rl:2 and rl_sarsa:0 (scores/margins "
             "in this entry's tables come from the committed "
             "checkpoints, not a new fit)",
             repl["rl:2"]["all_ok"] and repl["rl_sarsa:0"]["all_ok"])
        f2, f0 = fork_row(repl["rl:2"]["dt"]), fork_row(repl["rl_sarsa:0"]["dt"])
        cond("the b fork (first crash_w decision after rover_a's ban) "
             "faces rl:2 and rl_sarsa:0 with the SAME legal mask "
             "[rover_b, wait] and an already_tasked rover_b; the two "
             "checkpoints' arithmetic ALONE flips the action (rl:2 "
             "HOLD, rl_sarsa:0 TASK): the information is IN the "
             "observation — already_tasked is a feature — and the "
             "difference is learned credit assignment",
             f2["action"] == "HOLD" and f0["action"] == "TASK"
             and sorted(f2["legal"]) == sorted(f0["legal"])
             == ["rover_b", "wait"]
             and f2["already_tasked_of_only_hand"] is True
             and f0["already_tasked_of_only_hand"] is True)

        # 5) the b-optimal answer is INSIDE the shipped 8-parameter
        #    class and a COMMITTED trained checkpoint executes it:
        #    rover_b spawns ON crash_y; rl:2 holds crash_w, leaves
        #    rover_b dwelling, and the goal arrives on the cheap site.
        ro2 = repl["rl:2"]["ro"]
        o2 = outcome(ro2)
        ag, t2 = run_mission.goal_met(ro2)
        holds = [d for d in ro2.decisions
                 if d["agent"] == "uav" and d["chosen"] == "hold:crash_w"]
        pos_rb = next(r for r in ro2.positions
                      if r["name"] == "rover_b" and r["t"] <= 0.11)
        scen_b = run_mission.load_scenario(
            run_mission.scenario_path("rl_coord_b"))
        sy = next(s["pos"] for s in scen_b["sites"] if s["name"] == "crash_y")
        cond("the class CAN express the right b answer and rl:2 DOES: "
             f"rover_b SPAWNS on crash_y (measured pos == site pos), the "
             f"policy HOLDS crash_w {len(holds)} times, the first "
             f"accepted confirm is {o2['accepted_site']}, goal_met at "
             f"{t2:g} s — the 8-parameter linear class is NOT the "
             "representation bottleneck on b",
             [round(pos_rb["x"], 1), round(pos_rb["y"], 1)]
             == [round(v, 1) for v in sy]
             and len(holds) >= 1 and o2["accepted_site"] == "crash_y"
             and t2 is not None and t2 < 70.0)

        # 6) the seam cannot move the baseline: inline == rule_based on
        #    b, so the fork table's rule rows ARE the shipped law.
        scen3 = run_mission.load_scenario(
            run_mission.scenario_path("rl_coord_b"))
        ro_in = run_mission.Rollout(scen3).run()
        cond("inline == rule_based digest on b (the probe's rule rows "
             "are the shipped inline law byte-for-byte)",
             ro_in.digest() == ro_plain.digest())

    if bad:
        print("RL_BPROBE_CHECK_FAILED")
        for m in bad:
            print("  FAIL", m)
        return 1
    print(f"RL_BPROBE_CHECK_OK ({len(ok)} items)")
    for m in ok:
        print("  ok", m)
    return 0


if __name__ == "__main__":
    sys.exit(main())
