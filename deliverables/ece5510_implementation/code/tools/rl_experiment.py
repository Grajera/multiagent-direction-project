#!/usr/bin/env python3
"""tools/rl_experiment.py — the FIRST RL COORDINATION EXPERIMENT's
runner (DESIGN §12.9, entry 30, 2026-11-27). CPU-ONLY: this drives the
deterministic python sim (src/rollout.py); it touches NO isaac, NO
GPU, NO renderer, NO pinned scenario and NO pinned digest.

what one row of the experiment is:
    row = scenario x arm x eval-seed, ONE Rollout, dumped like every
    other run (six ledgers + scenario.json + the instrumented notes
    ledger), then scored by the SAME five named gates check.py ships
    (DETERMINISM / COMMS_AUDIT_OK / AUTHORITY_OK / CONFIRM_LAW_OK /
    ENERGY_HONEST) — an RL arm answers the SAME judges the shipped
    arms answered (§12.8's law), and check.py's DETERMINISM replay
    re-runs the arm from scenario.json alone, because the policy is
    built from the fleet spec (name + params + checkpoint file), not
    from anything in-process.

arms (decision-engine labels ride EVERY artifact, honesty law):
    inline       — NO knob: the shipped inline _pick_rover law (the
                   Rule-Based Baseline exactly as every pinned
                   digest measured it).
    rule_based   — the same law through the policy seam
                   (src/policy.py). The runner compares inline vs
                   rule_based digests: equality is the proof the
                   seam cannot move the baseline on a REAL yaml.
    weights      — the checkpoint arm with the HAND-SET
                   parallel-dispatch heuristic (origin in the
                   checkpoint itself says NOT RL). The hand-set arm
                   and the trained arm live in the SAME 8-parameter
                   linear class, so the comparison isolates LEARNING,
                   not representation. Label: "Hand-Set Weighted
                   Heuristic — NOT RL".
    random:<k>   — uniform over the legal mask, the arm's OWN seeded
                   stream (the sim's seed stays null by law). The
                   null hypothesis: what does the stage say about a
                   policy with NO knowledge at all?
    rl:<k>       — entry 31: the TRAINED arm. masked Q-learning
                   (tools/rl_train.py) produced the checkpoint
                   tools/checkpoints/qlearn_v1_s<k>.json; it runs
                   through the SAME WeightsPolicy seam (the format
                   check: the learned mapping is representable in
                   the shipped checkpoint — proven by the digest
                   identity pin). k = the TRAINING seed; eval is
                   deterministic (greedy), so the paired uncertainty
                   comes across training seeds, never eval seeds.
                   Label: "Trained RL — masked Q-learning (…)" — the
                   Rule-Based Baseline label NEVER moves onto it.
    ctrl_shuf:<k>  /  ctrl_init:<k> — the learning controls
                   (requirement 12): shuffled terminal outcome term
                   (learning decoupled from mission success) and the
                   untrained random-init checkpoint of the same
                   class. Labels name them as CONTROLS.
    rl_sarsa:<k> / ctrl_shuf_sarsa:<k> / ctrl_init_sarsa:<k> —
                   entry 32 (DESIGN §12.9.10): the SAME pipeline
                   re-trained with the ON-POLICY SARSA target
                   (r + gamma*Q(s', a_executed) — it STILL
                   bootstraps; the only change is dropping the
                   off-policy max), checkpoints
                   tools/checkpoints/sarsa[_shuf|_init]_v1_s<k>.json.
                   The paired-init fact: the init theta draw is
                   algo-free, so ctrl_init_sarsa weights are BYTE-
                   IDENTICAL to ctrl_init (qlearn) for the same seed
                   — pinned in the train gate; both labels say so.
                   Labels name the algorithm honestly (never
                   implying the max survived).
    ppo:<k>        — entry 34 (DESIGN §12.9.12): the PPO arm. An SB3
                   MaskablePPO checkpoint (tools/checkpoints/
                   ppo_v1_s<k>.zip + .stats.json sidecar: VecNorm
                   stats as PLAIN arithmetic + identity/origin/hyper),
                   loaded through the SAME policy seam (policy.py
                   ppo arm). HONEST, STATED IN THE LABEL: unlike the
                   entry-31/32 linear arms this arm changes the
                   LEARNER AND the function class TOGETHER (8-param
                   linear -> MLP[64,64]) — what is fixed is the
                   observation, mask, reward constants, stages,
                   seeds and gates. Eval is deterministic (masked
                   argmax), so uncertainty is across TRAINING seeds.
    ppo_g99:<k> / ppo_l100:<k> — entry 34's PRE-DECLARED delayed-
                   credit ABLATIONS (the b fork's consequence lands
                   ~40-150 sim-seconds later): identical pipeline,
                   ONE knob moved (gamma 1.0 -> 0.99, or gae_lambda
                   0.95 -> 1.00). Labels name them as ablations.
    ppo_init:<k>   — NO-LEARNING CONTROL of the MLP class: an
                   untrained (ZERO-episode) PPO checkpoint with an
                   IDENTITY normalization sidecar (nothing was
                   collected, so no statistics exist); the class's
                   behavioral null, alongside the random arm.
    ppo_ra:<k>     — entry 35 (DESIGN §12.9.13): the RESOURCE-AWARE
                   PPO arm. IDENTICAL to ppo:<k> in everything except
                   the reward constants (energy priced -0.02 -> -0.05
                   per Wh, rl_train.REWARD_RA, PRE-DECLARED before
                   any run — the sole variable). Same stages a/b/c,
                   same blind §12.9.3 observation: it tests whether
                   PRICING energy changes behavior.
    ppo_ev:<k>     — entry 35: the ENERGY-VISIBLE PPO arm. Trained on
                   the ra_* stages (hello_battery beacons; candidate
                   field battery_wh read through the sidecar-
                   recorded cand_extra channel); reward = the entry-
                   31 law VERBATIM: it tests whether SEEING battery
                   changes behavior. STAGE GUARD: run_row REFUSES a
                   battery-demanding checkpoint on a stage that never
                   broadcasts (half-knob law, before the rollout).
    ppo_bc:<k>     — entry 37 (DESIGN §12.9.15): the BATTERY-
                   CROSSOVER PPO arm. Trained on rl_coord_e2 — the
                   certified mandatory-push stage where EITHER hand
                   can be the pack-risky one — with the rover packs
                   drawn PER EPISODE from the declared 12-pair
                   E2_DRAWS list (battery the ONLY mutated field,
                   cycled by episode index: the sim stays zero-RNG
                   by law) and the lawful battery_wh channel read
                   (cand_extra). Objective, net, mask, budget and
                   seam IDENTICAL to ppo_v1 — the entry-35 PRICING
                   knob is NOT moved; the training DISTRIBUTION plus
                   the channel are the entire treatment. Held-out
                   battery PAIRS and the committed e1 pack grid
                   NEVER saw a training episode. Label names the
                   distribution honestly.
    ppo_bh:<k>     — entry 37: the BATTERY-HIDDEN PPO control. The
                   ppo_bc twin trained on rl_coord_e2h (hello_
                   battery OFF — the pack genuinely NOT on the air,
                   no battery field in the vector) under the SAME
                   per-episode draw list: the packs vary, but
                   INVISIBLY. Whatever ppo_bh does on the crossover
                   grid is what a constant or a distance cue CAN do
                   without the number — the pre-registered null arm.
    fixed_a / fixed_b — hand-set FIXED-ROVER constants (NOT RL, NOT
                   learned): always task rover_a (resp. rover_b) if
                   legal, else wait. The brief's anti-shortcut test
                   made concrete: an arm that always selects one
                   rover must not be CREDITED with resource
                   awareness, so it gets MEASURED on every pair.
    feas           — hand-set BATTERY-FEASIBILITY heuristic (NOT RL):
                   reads ONLY the lawfully visible candidate
                   battery_wh, tasks a hand only when level > the
                   declared bill (rl_train.FEAS_BILL = 85.0, the
                   certified mandatory-push cost), nearest hand when
                   both feasible, HOLD when none is. No battery key
                   in the observation -> RAISES (never falls back to
                   a constant). This is the bar the brief demands:
                   does PPO beat a straightforward rule that just
                   READS the number?
    PAIRING LAW (recorded so no row is read twice): ppo_ra vs ppo on
    the ORIGINAL stages isolates the objective; ppo_ev vs ppo on the
    ra_* stages isolates the observation. ppo_ev on a/b/c or ppo on
    ra_* as a "same-policy pair" would mix the broadcast's beacon-
    byte airtime into the comparison — the ra digests differ from
    their parents BY DESIGN, and the guard makes mixing LOUD.
    Entry-37 pairing: ppo_bc vs ppo_bh isolates the OBSERVATION on
    the crossover stage itself (e2 vs the e2h mirror: one knob, the
    beacon, whose byte cost is measured separately); ppo_bc vs fixed_a
    / fixed_b isolates CONDITIONING (a constant rover is right on
    exactly half the pairs; a reader is right on all of them); and
    ppo_bc vs feas asks the brief's real question — does LEARNING
    beat the straightforward rule that READS the number? ppo_bc on
    e2h (or ppo_bh on e2) is a GUARDED mismatch: a battery-reading
    net on a battery-less stage raises BEFORE the rollout, and a
    blind net on e2 is not a "same-policy pair" (the beacon bytes
    differ BY DESIGN).

metrics per row (DESIGN §12.9.6 — success, completion time, energy,
communications, authority compliance):
    success           goal_met latch present?
    completion_s      t of that latch (None = never)
    energy_wh         per-agent Wh actually spent (energy ledger —
                      the same honest accounting ENERGY_HONEST scores)
    comms_sends       send rows in the comms ledger
    rejects / holds   decision rows naming them (retry pressure and
                      policy deferrals stay VISIBLE)
    gates             the five check.py verdicts, VERBATIM strings
    policy identity   kind + spec + checkpoint sha256 + measured
                      select-ms (inference cost MEASURED, never
                      claimed)

decision-surface audit (the TRAINING GATE of §12.9.8): from the notes
ledger, every policy decision names its LEGAL mask. The audit
reports, per scenario: decisions counted, the distribution of lawful
hand-counts (mask size minus `wait`), and how many decisions offered
>= 2 real hands (and >= 2 with MIXED fix grades — the stale-vs-
current tradeoff). Training may not START until every train scenario
shows real alternatives — a stage where every decision has one legal
action has nothing to learn.

run `python3 -I tools/rl_experiment.py --self-check` for
RL_EXPERIMENT_CHECK_OK (the small end-to-end pin); without it, pass
--scenarios/--arms/--seeds to produce a real experiment dir under
out/ and print RL_EXPERIMENT_OK.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, HERE)                   # sibling trainers (constants)

import run_mission                       # the loader; registers brains
import check                             # the five gates, the law
import policy as policy_mod              # identity: the arm's code sha
import rl_train                          # entry-37 constants (FEAS_BILL)

DEFAULT_ARMS = ["inline", "rule_based", "weights",
                "random:0", "random:1", "random:2"]
TRAIN = ["rl_coord_a", "rl_coord_b", "rl_coord_c"]
HELDOUT = ["rl_coord_h1", "rl_coord_h2"]
# entry 35 (DESIGN §12.9.13): the pre-declared grid stages ride
# these lists — g_* generalize the BLIND observation (GRID-1),
# ra_* carry the energy-VISIBLE broadcast (GRID-2); g4b is g4 with
# hello_battery (the battery-visible budget stage).
GENERALIZATION = ["rl_coord_g1", "rl_coord_g2", "rl_coord_g3",
                  "rl_coord_g4", "rl_coord_g5"]
RA_STAGES = ["rl_coord_ra_a", "rl_coord_ra_b", "rl_coord_ra_c"]
RA_HELDOUT = ["rl_coord_ra_h1", "rl_coord_ra_h2"]
RA_ALL = RA_STAGES + RA_HELDOUT + ["rl_coord_g4b"]
CKPT = os.path.join(ROOT, "tools", "rl_weights_parallel_v0.json")
CK_DIR = os.path.join(ROOT, "tools", "checkpoints")
TRAINER = os.path.join(ROOT, "tools", "rl_train.py")

# trained/ctrl arm name -> checkpoint file stem (entry 31; the seeds
# are TRAINING seeds — the eval trajectory of a learned arm is
# deterministic, its uncertainty lives ACROSS training runs)
TRAINED_FAMILIES = {"rl": "qlearn", "ctrl_shuf": "qlearn_shuf",
                    "ctrl_init": "qlearn_init",
                    # entry 32 (§12.9.10): the SARSA family — same seam,
                    # same checkpoint format; ONLY the TD target that
                    # trained them differs
                    "rl_sarsa": "sarsa",
                    "ctrl_shuf_sarsa": "sarsa_shuf",
                    "ctrl_init_sarsa": "sarsa_init",
                    # entry 34 (§12.9.12): PPO families — the
                    # checkpoint is an SB3 .zip + a .stats.json
                    # sidecar (norm stats as arithmetic + identity),
                    # not a weights dict; loaded through the ppo arm
                    "ppo": "ppo", "ppo_g99": "ppo_g99",
                    "ppo_l100": "ppo_l100", "ppo_init": "ppo_init",
                    # entry 35 (§12.9.13): the resource-aware pair —
                    # ppo_ra moves ONLY the reward constants, ppo_ev
                    # ONLY the observation (stages + cand_extra)
                    "ppo_ra": "ppo_ra", "ppo_ev": "ppo_ev",
                    # entry 37 (§12.9.15): the BATTERY-CROSSOVER pair
                    # — ppo_bc trains on e2 with the per-episode pack
                    # draw AND reads the battery channel; ppo_bh is
                    # its hidden twin (e2h, same draw, no channel).
                    "ppo_bc": "ppo_bc", "ppo_bh": "ppo_bh"}
PPO_FAMILIES = ("ppo", "ppo_g99", "ppo_l100", "ppo_init",
                "ppo_ra", "ppo_ev", "ppo_bc", "ppo_bh")
PPO_TRAINER = os.path.join(ROOT, "tools", "rl_ppo.py")

ENGINE_LABELS = {
    "inline": "Rule-Based Baseline (shipped inline law)",
    "rule_based": "Rule-Based Baseline (rule_based arm of the "
                  "policy seam)",
    "weights": "Hand-Set Weighted Heuristic — NOT RL (checkpoint "
               "origin recorded VERBATIM; no learning produced THIS "
               "weight vector — entry-34 WORDING fix: learning HAS since "
               "run in this repo, so the old unscoped parenthetical "
               "would read false next to the trained arms)",
    # entry 37 (DESIGN §12.9.15 part 4): the hand-set control arms.
    "fixed_a": "Fixed-Rover Constant (hand-set, NOT RL, entry 37 "
               "§12.9.15): always tasks rover_a whenever the mask "
               "offers it, else waits — the arm that measures "
               "success-by-constant HEAD-ON: right exactly as often "
               "as the named hand happens to be the feasible one, "
               "and never more",
    "fixed_b": "Fixed-Rover Constant (hand-set, NOT RL, entry 37 "
               "§12.9.15): always tasks rover_b whenever the mask "
               "offers it, else waits — the mirror constant "
               "(entry 36's surviving PPO families were this arm in "
               "disguise; now it is explicit and labeled)",
    "feas": "Battery-Feasibility Heuristic (hand-set, NOT RL, entry "
            "37 §12.9.15): names ONLY the hand whose lawfully "
            "visible (beacon-stamped, fix-age-lawed) battery_wh "
            "exceeds the DECLARED 85.0 Wh mandatory bill (rl_train."
            "FEAS_BILL — the entry-36 measured bracket); nearest if "
            "both clear it, the honest HOLD if neither does; "
            "REFUSES a stage that never broadcast the number. This "
            "arm is the comparison the research question needs: "
            "does a LEARNED policy beat a rule that simply READS "
            "the observable resource?",
}
def engine_label(arm):
    if arm in ENGINE_LABELS:
        return ENGINE_LABELS[arm]
    if arm.startswith("random:"):
        return (f"Random legal-action arm (null hypothesis, seed "
                f"{arm.split(':', 1)[1]})")
    fam, sep, k = arm.partition(":")
    if sep and fam in TRAINED_FAMILIES:
        if not k.isdigit():
            raise ValueError(f"arm {arm!r}: trained arms carry a "
                             "training-seed integer after the colon")
        if fam == "rl":
            return ("Trained RL — masked Q-learning over the shipped "
                    "linear candidate-Q class (train stages a/b/c "
                    "ONLY; training seed "
                    f"{k}; checkpoint origin VERBATIM in the row)")
        if fam == "rl_sarsa":
            return ("Trained RL — masked SARSA over the SAME shipped "
                    "linear candidate-Q class (ON-POLICY TD target: "
                    "it bootstraps Q(s', the action ACTUALLY "
                    "EXECUTED — it STILL bootstraps; only the off-"
                    "policy max was dropped; train stages a/b/c "
                    "ONLY; training seed "
                    f"{k}; checkpoint origin VERBATIM in the row)")
        if fam == "ppo":
            return ("Trained RL — PPO (clipped on-policy policy "
                    "gradient via SB3 MaskablePPO; MLP[64,64] over "
                    "the SHIPPED observation fields (lawful channels "
                    "only — the MLP adds capacity, never "
                    "information), masked sampling + the shipped "
                    "choose() mask law; STATED: this arm changes "
                    "LEARNER AND REPRESENTATION together (the "
                    "linear-class entries 31/32 isolated learning "
                    "alone); reward/mask/observation/stages/budget "
                    "scale identical; train stages a/b/c ONLY; "
                    "training seed "
                    f"{k}; checkpoint origin VERBATIM in the row)")
        if fam == "ppo_g99":
            return ("DELAYED-CREDIT ABLATION — identical PPO "
                    "pipeline, the ONLY change gamma 1.0 -> 0.99 "
                    "(does discounting per-decision hide the "
                    "fork's late consequence?); train stages a/b/c "
                    f"ONLY; training seed {k}")
        if fam == "ppo_l100":
            return ("DELAYED-CREDIT ABLATION — identical PPO "
                    "pipeline, the ONLY change gae_lambda 0.95 -> "
                    "1.00 (full MC mixing for credit); train "
                    f"stages a/b/c ONLY; training seed {k}")
        if fam == "ppo_init":
            return ("NO-LEARNING CONTROL — untrained random-init "
                    "MLP checkpoint of the PPO class (ZERO episodes "
                    "collected; normalization sidecar IDENTITY — no "
                    "statistics exist because nothing was seen); "
                    f"the class's behavioral null; seed {k}")
        if fam == "ppo_ra":
            return ("Trained RL — PPO, RESOURCE-AWARE OBJECTIVE "
                    "(entry 35 §12.9.13): IDENTICAL to the committed "
                    "ppo family in EVERYTHING except the reward "
                    "constants — energy priced -0.02 -> -0.05 per Wh "
                    "(rl_train.REWARD_RA, PRE-DECLARED before any "
                    "run, the SOLE variable; the objective tests "
                    "PRICING energy); same blind §12.9.3 "
                    "observation, mask, net, stages a/b/c ONLY, "
                    f"budget; training seed {k}")
        if fam == "ppo_ev":
            return ("Trained RL — PPO, ENERGY-VISIBLE OBSERVATION "
                    "(entry 35 §12.9.13): trained on the ra_* stages "
                    "(hello_battery beacons; candidate field "
                    "battery_wh read via the sidecar-recorded "
                    "cand_extra channel); the reward is the entry-31 "
                    "law VERBATIM — this arm tests SEEING energy, "
                    "never PRICING it; train stages ra_a/ra_b/ra_c "
                    "ONLY (held-out ra_h1/ra_h2 never); training "
                    f"seed {k}")
        if fam == "ppo_bc":
            return ("Trained RL — PPO, BATTERY-CROSSOVER DISTRIBUTION "
                    "(entry 37 §12.9.15): trained on rl_coord_e2 — "
                    "the certified mandatory-push stage where EITHER "
                    "hand can be the pack-risky one — with the "
                    "packs drawn PER EPISODE from the declared "
                    "E2_DRAWS list (battery the ONLY mutated field, "
                    "cycled by episode index; the sim stays zero-"
                    "RNG) and the lawful battery_wh channel read; "
                    "objective/net/mask/budget/seam IDENTICAL to "
                    "ppo_v1 (the entry-35 PRICING is NOT moved — the "
                    "distribution + channel are the whole "
                    "treatment); held-out battery PAIRS (E37_HELDOUT_"
                    "PAIRS) and the committed e1 grid NEVER trained "
                    f"on; training seed {k}; checkpoint origin "
                    "VERBATIM in the row)")
        if fam == "ppo_bh":
            return ("Trained RL — PPO, BATTERY-HIDDEN CONTROL "
                    "(entry 37 §12.9.15): the ppo_bc twin with the "
                    "resource genuinely ABSENT — trained on "
                    "rl_coord_e2h (hello_battery OFF: the pack not "
                    "on the air, no battery field in the vector) "
                    "under the SAME per-episode draw list (the packs "
                    "vary, but INVISIBLY); everything else identical "
                    "to ppo_bc; this family cannot READ the fork, so "
                    "whatever it does is what a constant or a cue "
                    f"can do, measured; training seed {k})")
        if fam == "ctrl_shuf":
            return ("Learning CONTROL — masked Q-learning ran but the "
                    "terminal success/fail term was PERMUTED across "
                    "episode blocks (learning decoupled from mission "
                    f"outcomes); training seed {k}")
        if fam == "ctrl_shuf_sarsa":
            return ("Learning CONTROL — masked SARSA ran but the "
                    "terminal success/fail term was PERMUTED across "
                    "episode blocks (learning decoupled from mission "
                    f"outcomes); training seed {k}")
        if fam == "ctrl_init":
            return ("NO-LEARNING CONTROL — untrained random-init "
                    "checkpoint of the RL class (NO learning process "
                    f"touched it); seed {k}")
        return ("NO-LEARNING CONTROL — untrained random-init "
                "checkpoint of the RL class (NO learning process "
                "touched it; theta BYTE-IDENTICAL to the Q-learning "
                f"init control of the same seed — the init draw is "
                f"algo-free); seed {k}")
    raise ValueError(f"arm {arm!r} has no decision-engine label — "
                     "every arm must say HONESTLY what it is (entry "
                     "26 honesty law: no unlabeled arm, no implied RL)")


def trained_ckpt_path(arm: str) -> str | None:
    """rl:<k>/ctrl_*:<k> -> the committed checkpoint path, or None.
    A missing trained checkpoint is REFUSED HERE, loudly, naming the
    path — never silently downgraded to another arm."""
    fam, sep, k = arm.partition(":")
    if not sep or fam not in TRAINED_FAMILIES:
        return None
    if not k.isdigit():
        raise ValueError(f"arm {arm!r}: trained arms carry a training-"
                         "seed integer after the colon")
    if fam in PPO_FAMILIES:
        path = os.path.join(CK_DIR, f"{TRAINED_FAMILIES[fam]}_v1_s{k}.zip")
        stats = path[:-4] + ".stats.json"
        if not os.path.exists(path) or not os.path.exists(stats):
            raise FileNotFoundError(
                f"arm {arm!r}: no PPO checkpoint+stats at {path} / "
                f"{stats} — run "
                f"`.venv-rl/bin/python3 tools/rl_ppo.py --seed {k} "
                f"--algo {{ppo|ppo_g99|ppo_l100}}` first; a trained "
                "arm without its files is REFUSED, never run as a "
                "mystery policy")
        return path
    path = os.path.join(CK_DIR, f"{TRAINED_FAMILIES[fam]}_v1_s{k}.json")
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"arm {arm!r}: no learned checkpoint at {path} — run "
            "tools/rl_train.py --seed "
            f"{k} --algo {{qlearn|sarsa}} --control "
            "{none|shuffled|init} first; a trained "
            "arm without its checkpoint is REFUSED, never run as a "
            "mystery policy")
    return path


def trained_stats_path(arm: str) -> str | None:
    """ppo families' .stats.json sidecar path (or None)."""
    p = trained_ckpt_path(arm)
    return p[:-4] + ".stats.json" if p and p.endswith(".zip") else None


def arm_spec(arm: str) -> dict | None:
    """fleet-spec task_policy per arm; inline = no knob at all.
    Trained arms ARE the weights class (the format check, entry 31):
    a learned checkpoint is DATA the shipped seam already loads."""
    if arm == "inline":
        return None
    if arm == "rule_based":
        return {"name": "rule_based"}
    if arm == "weights":
        return {"name": "weights", "checkpoint": CKPT}
    if arm.startswith("random:"):
        return {"name": "random", "seed": int(arm.split(":", 1)[1])}
    if arm in ("fixed_a", "fixed_b"):
        # entry 37: hand-set constants (labels name them NOT RL)
        return {"name": "fixed",
                "rover": "rover_" + arm.split("_", 1)[1]}
    if arm == "feas":
        # entry 37: the feasibility heuristic; bill rides the DECLARED
        # constant (single source: rl_train.FEAS_BILL, fixed in
        # §12.9.15 before any row, never tuned after)
        return {"name": "feas", "bill_wh": rl_train.FEAS_BILL}
    path = trained_ckpt_path(arm)
    if path is not None:
        if path.endswith(".zip"):
            return {"name": "ppo", "checkpoint": path,
                    "stats": trained_stats_path(arm)}
        return {"name": "weights", "checkpoint": path}
    raise ValueError(f"arm {arm!r} unknown (inline|rule_based|weights|"
                     "random:<seed>|rl:<seed>|ctrl_shuf:<seed>|"
                     "ctrl_init:<seed>|rl_sarsa:<seed>|"
                     "ctrl_shuf_sarsa:<seed>|ctrl_init_sarsa:<seed>|"
                     "ppo:<seed>|ppo_g99:<seed>|ppo_l100:<seed>|"
                     "ppo_init:<seed>|ppo_ra:<seed>|ppo_ev:<seed>|"
                     "ppo_bc:<seed>|ppo_bh:<seed>|fixed_a|fixed_b|"
                     "feas)")


def run_row(scenario_name, arm, out_root):
    """one scenario x arm, one rollout, one dump, five gates."""
    src = run_mission.scenario_path(scenario_name)
    scen = run_mission.load_scenario(src)
    spec = arm_spec(arm)
    if spec is not None and spec.get("name") == "ppo":
        # entry-35 pairing-law GUARD, structural (DESIGN §12.9.13):
        # a sidecar that declares cand_extra (the energy-visible net)
        # requires a scenario that broadcasts battery. The ppo
        # vectorizer REFUSES at consult time anyway (pinned in the
        # POLICY + PPO_TRAIN gates); this names the mismatched PAIR
        # before the rollout burns seconds and the grid half-fills.
        with open(spec["stats"]) as f:
            wants = bool(json.load(f).get("cand_extra"))
        has = bool(scen.get("hello_battery"))
        if wants and not has:
            raise ValueError(
                f"arm {arm!r} on scenario {scenario_name!r}: the "
                "checkpoint demands the battery_wh channel but the "
                "scenario never broadcasts it (hello_battery) — "
                "half-knob REFUSED: stage and checkpoint must agree "
                "on the observation law (see the PAIRING LAW in "
                "this file's header)")
    if spec is not None:
        scen["fleet"]["uav"]["task_policy"] = spec
    else:
        scen["fleet"]["uav"].pop("task_policy", None)
    ro = run_mission.Rollout(scen).run()
    d = os.path.join(out_root, "runs", scenario_name, arm.replace(":", "_"))
    ro.dump(d)
    with open(os.path.join(d, "scenario.json"), "w") as f:
        json.dump({"source_path": src, "scen": scen}, f,
                  sort_keys=True, indent=1)

    gates = {}
    dd = check.load_run(d)
    for name, fn in (("DETERMINISM", check.check_determinism),
                     ("COMMS_AUDIT_OK", check.check_comms_audit),
                     ("AUTHORITY_OK", check.check_authority),
                     ("CONFIRM_LAW_OK", check.check_confirm_law),
                     ("ENERGY_HONEST", check.check_energy)):
        ok, msg = fn(dd)
        gates[name] = {"ok": bool(ok), "msg": msg}

    ag, t = run_mission.goal_met(ro)
    energy = {}
    for r in ro.energy:
        energy[r["name"]] = round(energy.get(r["name"], 0.0)
                                  + r["wh_move"] + r["wh_tx"], 6)
    pol = getattr(ro.agents["uav"], "task_policy", None)
    pstats = pol.stats() if pol is not None else None
    if pstats is not None and hasattr(pol, "checkpoint_sha256"):
        # identity, attribute-honest (weights checkpoint OR PPO
        # zip + stats sidecar — whichever arm class executed)
        pstats["checkpoint_sha256"] = pol.checkpoint_sha256
        if hasattr(pol, "stats_sha256"):
            pstats["stats_sha256"] = pol.stats_sha256
        pstats["policy_id"] = pol.policy_id
        pstats["origin"] = pol.origin
    ch = {d["chosen"] for d in ro.decisions}
    row = {
        "scenario": scenario_name, "arm": arm,
        "decision_engine": engine_label(arm),
        "digest": ro.digest(),
        "success": t is not None, "goal_met_agent": ag,
        "completion_s": t,
        "energy_wh": energy,
        "energy_wh_total": round(sum(energy.values()), 6),
        "comms_sends": sum(1 for e in ro.net.ledger
                           if e.get("ev") == "send"),
        # entry 35 (brief: "communication messages and BYTES where
        # modeled"): the ledger's send rows carry real serialized
        # sizes (Msg.bytes = len(json payload)) and the hello_battery
        # knob makes bytes a MEASURED cost (airtime), so both counts
        # and bytes are reported, HELLO and task traffic separated
        "comms_bytes": sum(e.get("bytes", 0) for e in ro.net.ledger
                           if e.get("ev") == "send"),
        "comms_sends_non_hello": sum(
            1 for e in ro.net.ledger
            if e.get("ev") == "send" and e.get("kind") != "HELLO"),
        "comms_bytes_non_hello": sum(
            e.get("bytes", 0) for e in ro.net.ledger
            if e.get("ev") == "send" and e.get("kind") != "HELLO"),
        # entry 35: battery DEATH rows (the budget axis — a run that
        # killed a rover says so in its own row, never in prose)
        "shutdown_rows": len(ro.shutdowns),
        "reject_rows": sum(1 for d0 in ro.decisions
                           if d0["chosen"].startswith("reject_task:")),
        "hold_rows": sum(1 for d0 in ro.decisions
                         if d0["chosen"].startswith("hold:")
                         and d0["agent"] == "uav"),
        # (agent.py's roe-0 rovers row `hold:orders_only` themselves —
        # that is the LEEWAY ledger, not a policy deferral; the policy
        # seam's `hold:<site>` belongs to the uav and is counted there)
        "world_edits": len(ro.world_edits),
        "gates_all_ok": all(g["ok"] for g in gates.values()),
        "gates": gates,
        "policy": pstats,
    }
    return row, ro


def surface_audit(ro):
    """the §12.9.8 decision-surface audit, read OUT OF THE NOTES LEDGER
    ONLY (the seventh ledger is the observation of the seam; it never
    enters digest(), so the audit cannot move a measured result)."""
    rows = [n for n in ro.notes if n.get("rule") == "uav.task_policy.select"]
    hist, mixed = {}, 0
    for n in rows:
        hands = [c for c in n["legal"] if c != "wait"]
        hist[len(hands)] = hist.get(len(hands), 0) + 1
        if len(hands) >= 2 and any(
                c["grade"] == "outdated_ok" for c in n["candidates"]):
            mixed += 1
    return {"decisions": len(rows),
            "hand_count_histogram": hist,
            "decisions_with_2plus_hands": sum(v for k, v in hist.items()
                                              if k >= 2),
            "decisions_with_2plus_hands_mixed_grades": mixed,
            "sites": sorted({n["site"] for n in rows})}


def uncertainty(rows, arms):
    """requirement 11: TRAINED families carry INDEPENDENT training
    seeds; report spread + PAIRED per-stage deltas vs the
    Rule-Based Baseline row, never just the best draw. (A learned
    arm's eval trajectory is deterministic — its uncertainty is
    across TRAINING seeds; the random arm's uncertainty stays in its
    own seed list, already visible per row.)"""
    out = {}
    for fam in TRAINED_FAMILIES:
        fam_arms = [a for a in arms if a.startswith(fam + ":")]
        if not fam_arms:
            continue
        per_scen = {}
        for s in sorted({r["scenario"] for r in rows}):
            rs = sorted((r for r in rows if r["scenario"] == s
                         and r["arm"] in fam_arms), key=lambda r: r["arm"])
            if not rs:
                continue
            done = [r["completion_s"] for r in rs if r["success"]]
            rb = next((r for r in rows if r["scenario"] == s
                       and r["arm"] == "rule_based"), None)
            per_scen[s] = {
                "n_train_seeds": len(rs),
                "successes": sum(1 for r in rs if r["success"]),
                "completion_s_mean": (round(statistics.fmean(done), 4)
                                      if done else None),
                "completion_s_std": (round(statistics.pstdev(done), 4)
                                     if len(done) > 1 else None),
                "completion_s_min": min(done) if done else None,
                "completion_s_max": max(done) if done else None,
                "energy_wh_total_mean": round(statistics.fmean(
                    [r["energy_wh_total"] for r in rs]), 4),
                "comms_sends_mean": round(statistics.fmean(
                    [r["comms_sends"] for r in rs]), 4),
                "paired_delta_vs_rule_based": [
                    (round(r["completion_s"] - rb["completion_s"], 4)
                     if (r["success"] and rb and rb["success"])
                     else None) for r in rs],
            }
        out[fam] = per_scen
    return out


def expand_arms(arms, seeds):
    """`random` expands over --seeds; every other arm is explicit
    (an eval seed moves the POLICY's draws, never the simulator)."""
    out = []
    for arm in arms:
        if arm == "random":
            out += [f"random:{k}" for k in seeds]
        else:
            out.append(arm)
    return out


def experiment(scenarios, arms, seeds, out_root):
    os.makedirs(out_root, exist_ok=True)
    rows, surfaces = [], {}
    for s in scenarios:
        for arm in expand_arms(arms, seeds):
            row, ro = run_row(s, arm, out_root)
            rows.append(row)
            if arm != "inline" and s not in surfaces:
                surfaces[s] = surface_audit(ro)
    # the RL arm's status is a FACT OF THE RUN, never a claim: RUN
    # exactly when the run evaluates trained checkpoints, with their
    # sha256/origin and the trainer code's sha256; NOT RUN with the
    # reason otherwise (honesty law: the label matches the rows).
    rl_arms = [a for a in arms if trained_ckpt_path(a)]
    if rl_arms:
        ck_ids = {}
        for a in rl_arms:
            p = trained_ckpt_path(a)
            raw = open(p, "rb").read()
            # linear families: the checkpoint IS json (identity is
            # in-file). PPO families: the checkpoint is an SB3 .zip —
            # the sha is OF THE ZIP (the artifact that ran), while
            # policy_id/origin ride the .stats.json sidecar (entry-34
            # smoke eval CAUGHT this: json.loads on zip bytes raises
            # UnicodeDecodeError — a real failure mode, executed).
            id_src = (trained_stats_path(a) if p.endswith(".zip") else p)
            ck_ids[a] = {"path": p,
                         "sha256": hashlib.sha256(raw).hexdigest(),
                         **{k: json.loads(open(id_src).read()).get(k)
                            for k in ("policy_id", "origin")}}
        tr_raw = open(TRAINER, "rb").read()
        rl_block = {
            "status": "RUN",
            "arms": rl_arms,
            "checkpoints": ck_ids,
            "trainer": {"path": TRAINER,
                        "sha256": hashlib.sha256(tr_raw).hexdigest()},
            # entry 34: when PPO arms run, the PPO trainer's identity
            # rides too (only tools/rl_ppo.py can produce .zip arms)
            **({"ppo_trainer": {
                   "path": PPO_TRAINER,
                   "sha256": hashlib.sha256(open(PPO_TRAINER, "rb")
                                            .read()).hexdigest()}}
               if any(a.split(":")[0] in PPO_FAMILIES for a in rl_arms)
               else {}),
            "note": "k in rl:<k>/ctrl_*:<k> (and the _sarsa and "
                    "ppo* families) "
                    "is a TRAINING seed (each a fully independent "
                    "learning run); the greedy eval trajectory is "
                    "deterministic, so spread comes across training "
                    "seeds (uncertainty.json); training stages are "
                    "per-FAMILY and ride each checkpoint's sidecar "
                    "VERBATIM: qlearn/sarsa/ppo/ppo_ra/ablations/"
                    "init trained on rl_coord_a/b/c ONLY; ppo_ev "
                    "(entry 35) trained on rl_coord_ra_a/b/c ONLY; "
                    "ppo_bc (entry 37) trained on rl_coord_e2 ONLY "
                    "with packs drawn per-episode from the declared "
                    "E2_DRAWS list (battery the ONLY mutated field, "
                    "cycled by episode index); ppo_bh trained on "
                    "rl_coord_e2h ONLY under the SAME draw list; "
                    "EVERY family's held-out stages (h1/h2 or "
                    "ra_h1/ra_h2) plus the g_* generalization "
                    "stages, entry 37's held-out battery PAIRS "
                    "(E37_HELDOUT_PAIRS) and the committed e1 pack "
                    "grid NEVER saw a training episode; fixed_a/"
                    "fixed_b/feas are HAND-SET (no training, no "
                    "checkpoint) "
                    "(entry 32 wording fix: the old note garbled "
                    "train vs held-out stage names; meta notes are "
                    "not digested, NO measured value moved)",
        }
    else:
        rl_block = {
            "status": "NOT RUN",
            "reason": "this run's arm list contains no trained RL "
                      "arm — learned checkpoints (entry 31, "
                      "tools/rl_train.py) are evaluated ONLY by the "
                      "rl:<seed> arms, and NO RL result is claimed by "
                      "any row here (the honesty law of entry 30 "
                      "still stands: no unlabeled arm, no implied RL)",
        }
    meta = {
        "kind": "first RL coordination experiment (DESIGN §12.9)",
        "stamp": os.path.basename(out_root),
        "research_question": "Can an RL-based UAV coordination policy "
                             "outperform the rule-based UAV task-"
                             "delegation policy under communication "
                             "failures, varying agent availability, "
                             "and limited resources?",
        # labels ride the EXPANDED list (random is shorthand for its
        # seed arms — an unexpanded shorthand would label a ghost arm)
        "engine_labels": {a: engine_label(a)
                          for a in expand_arms(arms, seeds)},
        "rl_arm": rl_block,
        "policy_code_sha256": policy_mod.code_sha256(),
        "checkpoint": None,
        "sim_rng": "zero-RNG by law (run_mission refuses a scenario "
                   "seed); stochastic POLICIES own their seeded "
                   "streams (fleet spec), and check.py's DETERMINISM "
                   "gate replays every arm byte-identically from "
                   "scenario.json",
        "isaac": "NONE — CPU-side deterministic sim only; no isaac "
                 "frames, no GPU, no renderer touched; pinned "
                 "scenarios/digests untouched",
        "train_scenarios": TRAIN, "heldout_scenarios": HELDOUT,
        "decision_surface_audit": surfaces,
    }
    if os.path.exists(CKPT):
        raw = open(CKPT, "rb").read()
        ck = json.loads(raw)
        meta["checkpoint"] = {"path": CKPT,
                              "sha256": hashlib.sha256(raw).hexdigest(),
                              "policy_id": ck.get("policy_id"),
                              "origin": ck.get("origin")}
    with open(os.path.join(out_root, "experiment_meta.json"), "w") as f:
        json.dump(meta, f, sort_keys=True, indent=1)
    with open(os.path.join(out_root, "results.json"), "w") as f:
        json.dump(rows, f, sort_keys=True, indent=1)
    with open(os.path.join(out_root, "decision_surface.json"), "w") as f:
        json.dump(surfaces, f, sort_keys=True, indent=1)
    unc = uncertainty(rows, arms)
    if unc:
        with open(os.path.join(out_root, "uncertainty.json"), "w") as f:
            json.dump(unc, f, sort_keys=True, indent=1)

    lines = []
    lines.append(f"{'scenario':<14} {'arm':<12} {'success':<8} "
                 f"{'done_s':>7} {'energyWh':>9} {'sends':>6} "
                 f"{'bytes':>7} {'rej':>4} {'hold':>5} {'sdn':>4} "
                 f"{'gates':>6}  digest")
    for r in rows:
        done = (f"{r['completion_s']:.1f}" if r["success"] else "NEVER")
        lines.append(f"{r['scenario']:<14} {r['arm']:<12} "
                     f"{('YES' if r['success'] else 'NO'):<8} "
                     f"{done:>7} "
                     f"{r['energy_wh_total']:>9.2f} {r['comms_sends']:>6} "
                     f"{r['comms_bytes']:>7} "
                     f"{r['reject_rows']:>4} {r['hold_rows']:>5} "
                     f"{r['shutdown_rows']:>4} "
                     f"{('OK' if r['gates_all_ok'] else 'FAIL'):>6}  "
                     f"{r['digest'][:12]}")
    lines.append("")
    for s, su in surfaces.items():
        lines.append(f"surface {s:<14} decisions={su['decisions']:>3}  "
                     f"2+-hand decisions={su['decisions_with_2plus_hands']:>3}"
                     f"  mixed-grade={su['decisions_with_2plus_hands_mixed_grades']:>3}"
                     f"  hist={su['hand_count_histogram']}")
    for fam, per in unc.items():
        for s, u in per.items():
            lines.append(
                f"unc {fam:<10} {s:<14} seeds={u['n_train_seeds']}  "
                f"succ={u['successes']}/{u['n_train_seeds']}  "
                f"done mean={u['completion_s_mean']} std={u['completion_s_std']}"
                f"  min={u['completion_s_min']}  max={u['completion_s_max']}  "
                f"energyMean={u['energy_wh_total_mean']}  "
                f"sendsMean={u['comms_sends_mean']}  "
                f"pairedDeltaVsRule={u['paired_delta_vs_rule_based']}")
    txt = "\n".join(lines) + "\n"
    with open(os.path.join(out_root, "summary.txt"), "w") as f:
        f.write(txt)
    print(txt, end="")
    return rows, meta


# ------------------------------------------------------------------ check

def _self_check() -> int:
    """the small end-to-end pin (no GPU, no isaac): one training
    scenario x five arms, executed, every law verified from the rows."""
    import tempfile
    ok, bad = [], []

    def cond(msg, b):
        (ok if b else bad).append(msg)

    with tempfile.TemporaryDirectory() as td:
        rows, meta = experiment(["rl_coord_a"], DEFAULT_ARMS, [0, 1], td)
        by = {r["arm"]: r for r in rows}
        cond("every arm re-runs byte-identical under check.py's "
             "DETERMINISM gate and passes ALL FIVE gates (an RL-shape "
             "arm answers the same judges the shipped arms answered)",
             all(r["gates_all_ok"] for r in rows))
        cond("inline == rule_based BYTE-IDENTICAL on the REAL yaml "
             "(the seam cannot move the Rule-Based Baseline — the "
             "gate proved it on gate dicts; here on the shipped "
             "loader + a real file)",
             by["inline"]["digest"] == by["rule_based"]["digest"])
        cond("weights arm != baseline digest — the SAME stage, the "
             "SAME mask, a different choice; the policy is the ONLY "
             "difference (causal lever, §12.9.8 test law)",
             by["weights"]["digest"] != by["rule_based"]["digest"])
        cond("on the training stage the parallel-dispatch choice "
             "COMPLETES STRICTLY EARLIER than the shipped rule "
             "(both succeed; the difference is measured, not "
             "asserted)",
             by["weights"]["success"] and by["rule_based"]["success"]
             and by["weights"]["completion_s"] < by["rule_based"]["completion_s"])
        cond("energy is REPORTED both ways (the earlier arm spends "
             "more on the push it actually starts — the comparison "
             "table shows the tradeoff, it does not hide it)",
             by["weights"]["energy_wh_total"] !=
             by["rule_based"]["energy_wh_total"])
        r0 = run_row("rl_coord_a", "random:0", td + "/x0")
        r1 = run_row("rl_coord_a", "random:0", td + "/x1")
        cond("same stochastic arm, same spec -> byte-identical "
             "(the seeded stream makes a random arm reproducible; "
             "the SIM itself stays zero-RNG)",
             r0[0]["digest"] == r1[0]["digest"])
        r2 = run_row("rl_coord_a", "random:1", td + "/x2")
        cond("different eval seed, different trajectory (the seed "
             "moves the POLICY's draws, never the simulator)",
             r2[0]["digest"] != r0[0]["digest"])
        su = meta["decision_surface_audit"]["rl_coord_a"]
        cond("decision-surface audit (read from the notes ledger): "
             "the stage offers REAL choices — >=2 lawful hands at "
             "multiple decisions across BOTH sites (a one-legal-"
             "action stage has nothing to learn; §12.9.8 gates "
             "training on exactly this measurement)",
             su["decisions"] > 0
             and su["decisions_with_2plus_hands"] >= 2
             and len(su["sites"]) == 2)
        cond("weights-arm inference cost MEASURED per select and "
             "recorded (mean ms is a number from the run, not a "
             "claim)",
             by["weights"]["policy"]["n_select"] > 0
             and by["weights"]["policy"]["select_ms_mean"] is not None)
        cond("identity law: experiment_meta carries the policy-code "
             "sha256 AND the checkpoint sha256 + policy_id + origin; "
             "the checkpoint says VERBATIM it is hand_set, not RL",
             len(meta["policy_code_sha256"]) == 64
             and len(meta["checkpoint"]["sha256"]) == 64
             and meta["checkpoint"]["origin"].startswith("hand_set"))
        cond("the RL arm is labeled NOT RUN with its reason — no "
             "reinforcement learning happened in ANY of these rows "
             "(honesty law: never fabricate an RL result)",
             meta["rl_arm"]["status"] == "NOT RUN"
             and meta["rl_arm"]["reason"])
        # entry 34 pins (pure python — no torch/sb3 needed: label
        # honesty, spec shape, refusal on missing files):
        lbl = engine_label("ppo:0")
        lbl_abl = engine_label("ppo_g99:0")
        cond("PPO families carry honest engine labels: the ppo label "
             "STATES the representation change (learner AND class "
             "together) and names the mask law; ablation labels name "
             "the ONE knob; the init control names itself "
             "NO-LEARNING",
             "LEARNER AND REPRESENTATION together" in lbl
             and "MaskablePPO" in lbl and "lawful channels" in lbl
             and "ONLY change gamma 1.0 -> 0.99" in lbl_abl
             and "ZERO episodes" in engine_label("ppo_init:0"))
        import tempfile as _tf
        with _tf.TemporaryDirectory() as tdd:
            old_ck = CK_DIR
            try:
                globals()["CK_DIR"] = tdd
                for suf in ("zip", "stats.json"):
                    open(os.path.join(tdd, f"ppo_v1_s3.{suf}"),
                         "w").write("x")
                sp = arm_spec("ppo:3")
                z = trained_ckpt_path("ppo:3")
                st_p = trained_stats_path("ppo:3")
            finally:
                globals()["CK_DIR"] = old_ck
        cond("ppo arm_spec carries checkpoint(.zip) + stats(.json) — "
             "the two-file identity the ppo loader demands (files "
             "staged in a TEMP ck dir; the REAL dir untouched)",
             sp["name"] == "ppo" and sp["checkpoint"].endswith(".zip")
             and sp["stats"].endswith(".stats.json")
             and st_p == z[:-4] + ".stats.json")
        missing_refused = False
        try:
            arm_spec("ppo:99")
        except FileNotFoundError as e:
            missing_refused = "rl_ppo.py" in str(e)
        cond("a ppo arm without its checkpoint+stats REFUSES loudly, "
             "naming the exact paths AND the trainer command that "
             "produces them (never a silent fall-through to another "
             "arm)", missing_refused)
        # entry 35 pairing-law guard, EXECUTED with a FAKE staged
        # checkpoint in a TEMP ck dir (the guard fires BEFORE any
        # rollout or torch import — it reads only the sidecar's
        # cand_extra against the scenario's hello_battery flag):
        with _tf.TemporaryDirectory() as tdd:
            old_ck = CK_DIR
            try:
                globals()["CK_DIR"] = tdd
                open(os.path.join(tdd, "ppo_ev_v1_s7.zip"),
                     "w").write("x")
                with open(os.path.join(tdd, "ppo_ev_v1_s7.stats.json"),
                          "w") as f:
                    json.dump({"cand_extra": ["battery_wh"]}, f)
                guard_raised = False
                try:
                    run_row("rl_coord_a", "ppo_ev:7",
                            os.path.join(tdd, "runs"))
                except ValueError as e:
                    guard_raised = "battery_wh" in str(e)
            finally:
                globals()["CK_DIR"] = old_ck
        cond("run_row REFUSES a battery-demanding checkpoint on a "
             "battery-less stage BEFORE the rollout, naming the "
             "channel — the ppo_ev pairing law is STRUCTURAL (the "
             "guard), not prose", guard_raised)
        # entry 37 pins (pure python: spec shape + label honesty;
        # the guard itself is the SAME guard the ppo_ev pin executed,
        # re-executed here on the ppo_bc family against e2h):
        fa, fb = arm_spec("fixed_a"), arm_spec("fixed_b")
        fsp = arm_spec("feas")
        cond("entry-37 HAND-SET arms build without any checkpoint: "
             "fixed_a/fixed_b carry the rover NAME (not a bare "
             "letter — a spec typo would silently task nothing), "
             "feas carries the declared bill read from rl_train."
             "FEAS_BILL (ONE source for the number the design "
             "pre-declared)",
             fa == {"name": "fixed", "rover": "rover_a"}
             and fb == {"name": "fixed", "rover": "rover_b"}
             and fsp["name"] == "feas"
             and fsp["bill_wh"] == rl_train.FEAS_BILL
             and rl_train.FEAS_BILL == 85.0)
        lbc, lbh = engine_label("ppo_bc:0"), engine_label("ppo_bh:0")
        cond("entry-37 labels are honest about what was and was NOT "
             "moved: ppo_bc names the e2 CROSSOVER distribution + "
             "per-episode draw + that the entry-35 PRICING knob was "
             "NOT touched; ppo_bh names itself the battery-HIDDEN "
             "control trained on the e2h mirror; the fixed/feas "
             "labels name themselves hand-set (NOT RL) and feas "
             "names its ONE key number",
             "CROSSOVER" in lbc and "PRICING" in lbc
             and "HIDDEN" in lbh and "e2h" in lbh
             and "Fixed-Rover Constant" in engine_label("fixed_a")
             and "NOT RL" in engine_label("fixed_a")
             and "85.0" in engine_label("feas")
             and "READS" in engine_label("feas"))
        with _tf.TemporaryDirectory() as tdd:
            old_ck = CK_DIR
            try:
                globals()["CK_DIR"] = tdd
                open(os.path.join(tdd, "ppo_bc_v1_s7.zip"),
                     "w").write("x")
                with open(os.path.join(tdd,
                                       "ppo_bc_v1_s7.stats.json"),
                          "w") as f:
                    json.dump({"cand_extra": ["battery_wh"]}, f)
                bc_guard = False
                try:
                    run_row("rl_coord_e2h", "ppo_bc:7",
                            os.path.join(tdd, "runs"))
                except ValueError as e:
                    bc_guard = "battery_wh" in str(e)
            finally:
                globals()["CK_DIR"] = old_ck
        cond("the ppo_bc checkpoint on the e2h MIRROR stage (a "
             "battery-demanding net on a battery-less stage) is "
             "REFUSED before the rollout — the entry-37 pairing law "
             "rides the SAME structural guard, not prose", bc_guard)
    if bad:
        print("RL_EXPERIMENT_CHECK_FAILED")
        for m in bad:
            print("  FAIL", m)
        return 1
    print(f"RL_EXPERIMENT_CHECK_OK ({len(ok)} items)")
    for m in ok:
        print("  ok", m)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(
        description="run the first RL coordination experiment "
                    "(CPU sim; DESIGN §12.9)")
    ap.add_argument("--self-check", action="store_true",
                    help="the small end-to-end pin (RL_EXPERIMENT_CHECK_OK)")
    ap.add_argument("--scenarios", default=",".join(TRAIN + HELDOUT))
    ap.add_argument("--arms", default=",".join(DEFAULT_ARMS))
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--out", default=None,
                    help="output dir (default out/rl_experiment_<stamp>/)")
    a = ap.parse_args()
    if a.self_check:
        return _self_check()
    stamp = time.strftime("%Y%m%d_%H%M%S")
    out_root = a.out or os.path.join(ROOT, "out", f"rl_experiment_{stamp}")
    rows, _ = experiment([s for s in a.scenarios.split(",") if s],
                         [s for s in a.arms.split(",") if s],
                         [int(s) for s in a.seeds.split(",") if s != ""],
                         out_root)
    if not all(r["gates_all_ok"] for r in rows):
        print("FAIL: a gate failed on a row — see that run's package "
              "under the out dir; the experiment REFUSES a row whose "
              "law gates disagree")
        return 1
    print(f"RL_EXPERIMENT_OK ({len(rows)} rows -> {out_root})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
