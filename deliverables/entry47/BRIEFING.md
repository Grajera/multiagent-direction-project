# Entry 47 — BRIEFING

## The question (from the author's brief, 2026-12-03)

Whether AUTONOMOUS COMMUNICATION CHOICES — an agent deciding for
itself WHETHER and WHAT to report — give a measurable advantage over
simple deterministic reporting, and what that advantage costs.
The entry-46 open item this entry attacks: "selective reporting never
went selective: 4 contact-report consults, all REPORT, 0 withholds."

## What was built (scenario + policy arms ONLY, plus two loader fixes)

One new stage family (x47, generated from the x46 bytes by
tools/e47_build.py — every diff flat-proved at build AND at cert
time): a fourth site **crash_t planted under a 50x50 m "hangar"** —
a roof band z 3..10 that makes the site AERIAL-BLIND (loader-verified
`rover_only_lock`, re-swept at 5 m by tools/e47_scan.py) while every
GROUND eye sees under it. The only lawful path from "a hand knows" to
"the fleet acts" is the OPTIONAL contact REPORT — exactly the channel
the report_policy seam gates. Mandatory channels (confirm REPORTs,
the ORDER, HELLO, the c2 goal chain) are untouched by construction.

Four maps x four arms = 16 matched cells, run TWICE (run-2 =
digest-identity apparatus proof, NOT an independent sample):

| axis | values |
|---|---|
| geometry | crash_t NEAR rover_b's spawn eye (111.8 m) or FAR (200.2 m) |
| site set | CONTESTED (crash_s keeps its uav-arrives-at-120 survey claim on the hands) or SOLO |
| arm A | no knob — the shipped auto-send (every fresh own-eye sight reports) |
| arm auto | explicit always-report policy (control for "the knob itself") |
| arm B130 | selective rule: report iff sight distance <= 130 m (the criterion lives in the config, stated in every decision row) |
| arm silent | always-hold — the negative control |

The coordinator is the INLINE shipped law in EVERY cell (no tasker
seam, no answer seam — one reasoning layer at a time, per the brief).
The live LLM arm (C: llm report_policy, the SAME three Qwen3-4B
endpoints and HPC route as entry 46) rides the same maps.

## What is claimed vs measured (entry-43/45 culture)

MEASURED with world.py's own laws before any mission ran
(E47_SCAN_OK): hangar blindness on a 5 m aerial grid; rover_b spawn
eye resolves crash_t at 111.8 m (near) / 200.2 m (far, 19.7 m of
margin inside its 219.9 m eye); rover_a never resolves crash_t
untasked (355.1 / 428.6 m — >= eye+20 m); the decision-critical radio
legs never cross the roof band (antenna z 3.5 IS inside the roof
band's z range — any radio leg THROUGH the hangar footprint dies, and
the scan proves none are needed); the hangar interferes with no other
goal-critical ray.

PRE-REGISTERED expectations (stated BEFORE the live stage; the
deterministic side is already reported in RESULTS.md):
1. A/auto report identical physics (the wire cannot tell the
   always-report policy from the shipped default);
2. on SOLO maps the report buys the whole chain: crash_t believed,
   tasked (:stale), walked, and walking-dwell-CONFIRMED — while the
   goal chain (290.0 s) never moves in ANY cell;
3. on CONTESTED maps the report is PRE-EMPTED: the hand walks toward
   crash_t until the uav's own-eye crash_s at 120 re-tasks it (the
   shipped replace law) — a wasted leg and a ~10-12 s later survey
   closure; the report still has an observable consequence (a TASK
   on the wire), it is simply the wrong one;
4. HOLD cells carry ZERO crash_t wire — the withheld report is a
   decision row, never transmitted data;
5. expected, and stated up front: the deterministic patterns will
   probably reproduce the LLM's decisions cell-for-cell — the entry-46
   attribution law ("the seam, not model reasoning") tested again on
   the communication axis. If all policies behave identically, THIS
   ENTRY REPORTS THAT OUTCOME; if not, the deviation is reported
   verbatim.

## Explicit boundaries

NO new robots/world laws/RL training/Isaac infra; NO MAPPO/QMIX/C2
protocol changes; checkpoints untouched (none used); the two_agents
law CANNOT fire for crash_t by construction (a hangar site has one
lawful ground eye) — stated as a limitation, not an evasion;
no scripted winner: each arm wins different cells; energy packs
150/150 everywhere and NO shutdown exists in any cell — energy is
not this entry's axis; deliverables/final_20261207/ + submission/
UNTOUCHED.
