# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-11-27, closing entry 30: STAGE B CLOSED HONESTLY (not
"validated" — closed with its one gap NAMED), the rule-based
research BASELINE recorded, and STAGE C — the first RL coordination
EXPERIMENT — designed, built, measured with its baseline arms, and
its training gate proven GREEN. No GPU ran this session; Strata was
never touched; no pinned scenario, digest, threshold or isaac
evidence check moved.

WHAT THE 220543 BATCH SAID (author-run window, then this session's
reading): ten live dirs re-rendered through the warm law. NINE audit
GREEN with the cross-arm probe at ZERO verdict flips (blob jitter
REPORTED as evidence: rover_b@245 147 vs 135 px etc. — entry 28's
law). The tenth, cam2_blind_u, carries ONE named UNRESOLVED capture
(rover_b/crash_w_t00243.00.png): the DEAD render feed RECURRED, and
this time entry 29's ONE wake EXECUTED — the ledger shows steps 1-2
fresh, 3-6 identical, step 6 `feed_rebuilt`, steps 7-11 STILL the
same frozen bytes. The measured honest limit: the wake restored the
render product but NOT the writes; the shipped PNG is the all-zero
never-written buffer (mean 0.0000 uniq 1, sha 4d8482cc…). The dead-
feed class is BOUNDED and NAMED, not eliminated (1 capture in ~240;
the same dir solo-rendered CLEAN 26 min earlier). Per the author's
order the renderer debugging cycle STOPPED there; the evidence is
PRESERVED; the limitation is DOCUMENTED (DESIGN §12.6 entry-30
addendum).

WHAT CLOSED ON CPU (allowed, no GPU): isaac_observations on all TEN
live dirs — 22/23/23/12/11/0/23/12/24/23 captures, nine
ISAAC_DETECTIONS_OK; cam2_blind_u prints FAILED for its ONE
unconverged capture and KEEPS the `render_unconverged` REFUSE row
inside observations.jsonl — failing observations are never silently
excluded from certified artifacts. experiment_package exit 0 ×10.
batch_check latest STILL BATCH_CHECK FAILED — by design: the Stage-B
GPU evidence matrix is NOT declared validated; nine dirs fully
certified, the tenth certified EXCEPT one capture; re-verification
of that capture is owed to a future author GPU window. NO
belief/REPORT/accept/goal row rides the unconverged capture; the
baseline numbers (goal 290×6 / 300 / 310 / never×2 for the two-
camera + verification family; Rule-Based Baseline on every decision
engine) stand EXACTLY as entry 26/29 measured them.

THE STAGE-C BUILD (DESIGN §12.9; all new, all CPU): src/policy.py —
the REPLACEABLE task-selection seam: rule_based (the shipped law,
digest-identical), random (seeded null arm), weights (the checkpoint
SHAPE an RL arm arrives in; today's checkpoint is HAND-SET and its
origin string says VERBATIM "NOT reinforcement learning"). The MASK
IS THE SHIPPED LEGALITY (never-heard / outdated-refused / cap-absent
/ banned hands are never offered; `wait` always legal, rows
`hold:<site>`, site stays queued; a masked choice RAISES). The
OBSERVATION is field-exact lawful-channels-only — rover battery,
work state, ARMEDNESS, energy, link state ABSENT BY CONSTRUCTION,
so no learned arm can out-know the rule with hidden simulator
truth. Five unpinned stages scenarios/rl_coord_{a,b,c,h1,h2}.yaml:
a the nearest-fix double-tasking trap; b the rovers swapped (the
near hand is UNARMED — one visible reject, rule recovers 190 s
EARLIER there — the stage PUNISHES the naive heuristic); c uplink
cut 0-75 + stale fixes (mixed-grade decisions); h1 capability axis
(cap filter masks a hand for EVERY arm); h2 the full x-mirror
(C2 must mirror too — an uplink needs BOTH radios; the half-mirror
stranded the ORDER and was CAUGHT, not shipped). tools/
rl_experiment.py runs 5 stages × 6 arms, every row through the
SAME FIVE check.py gates + decision-surface audit + engine labels +
MEASURED inference cost + policy/checkpoint sha256s.

MEASURED (out/rl_experiment_20261127_003502 — run twice: the earlier
235220 predates the section-numbering rename, ALL 30 DIGESTS
IDENTICAL across both — 30 rows, FIVE GATES OK
on EVERY row): completion_s — rule_based 80/80/140/80/80
(a/b/c/h1/h2); hand-set parallel weights 60/270/120/60/60 — it
BEATS the rule on four stages and LOSES BADLY on b; random(0/1/2)
80-60 / 60-60-80 / 140-140-120 / 170-60-60 / 80-80-60 — a random
seed BEAT BOTH engineered arms on b. Energy is reported both ways:
on a the parallel arm closes 20 s earlier (60 vs 80) while SPENDING
MORE (99.6 vs 19.9 Wh) — it actually STARTS the 80 Wh push the rule
leaves unstarted (world edits 1 vs 0). inline == rule_based digest
BYTE-IDENTICAL on all five stages (the seam cannot move the
baseline); causal law pinned by pytest: the arms' scenario.json
files are EQUAL in EVERY field but fleet.uav.task_policy. Decision-
surface audit (the §12.9.8 training gate): a 2/2 two-hand decisions,
b 3 decisions 2 two-hand (+1 honest post-reject retry), c 2/2 AND
2/2 MIXED grades, h2 2/2, h1 2 decisions / 1 two-hand (held-out
capability axis) — TRAINING IS LICENSED BY THESE NUMBERS; it has
NOT STARTED; the RL arm's status is NOT RUN with its reason printed
in every artifact.

GATES MEASURED THIS ENTRY: POLICY_CHECK_OK (15) and
RL_EXPERIMENT_CHECK_OK (11) NEW; CHECK_CHECK_OK 18 -> 19 (the
entry-30 auditor bug: _world_from rebuilt terrain but NOT planted
world.boxes, so CONFIRM_LAW replay died on ANY planted-box scenario
— fixed per the entry-21 law, fix the AUDITOR never the world; no
pinned scenario has boxes, no pinned trace moved); UAV_CHECK_OK
51 -> 54 (seam laws EXECUTED in the gate); everything else
re-measured UNCHANGED (C2 27, AGENT 44, COMMS 11, CAPABILITY 11,
AUTHORITY 26, OBSERVE 21, RUN_MISSION 45, ROLLOUT 19, WORLD 17,
MANIFEST 15, PIXEL_AUDIT 18, ISAAC_DETECTIONS 25, BATCH_CHECK_CHECK
11, OFFLINE_BATCH 9, LAW_CHECK 16, LIVE_SEAM 29, REPLAY_LAW 30,
PRESENTATION 10, VISUAL_PLAYBACK 48, UI_COMPAT 20); pytest 232 ->
242 collected, 237 passed, 5 skipped (the SAME ffmpeg-under--I
probes) — tests/test_policy.py + tests/test_rl_experiment.py NEW.

bug hunt this entry (three REAL fixes, none of them the world):
the runner's hold_rows counted the ROVERS' roe-0 `hold:orders_only`
rows as policy deferrals — the metric now counts only uav rows;
rl_coord_h2 was half-mirrored (C2 left at −400: the uav sat 600 m
out, its own 450 m radio, and the ORDER NEVER landed — a stage bug
CAUGHT by the first experiment run, fixed by mirroring C2); and the
rover radios at 250 m let the stage TOPOLOGY strand confirm REPORTS
(the uav's own law parks it 300 m away; the confirm sits in the
link queue FOREVER — all arms "NEVER"), fixed by widening the NEW
family's radios to 500 m WITH the reason written in the yaml —
comms stress lives in stage c's declared fault, never silently in
geometry. (A fourth suspect — the missing `up:` key — was verified
NOT a bug: agent.py defaults up to uav; the digest proved it.)

NEXT (the author's decision points, exact commands ready):
$ python3 -I tools/rl_experiment.py --self-check   # RL_EXPERIMENT_CHECK_OK
$ python3 -I tools/rl_experiment.py                # the full table again, any time
Training decision (§12.9.8): the surface gate is GREEN, so the
first LEARNING run is licensed — algorithm + budget are the
author's call; a learned checkpoint lands under
tools/ as DATA with policy_id/origin, trains ONLY on
rl_coord_{a,b,c}, reports rl_coord_{h1,h2} + eval seeds, and its
first rows replace the weights arm under a NEW decision-engine
label (never "Rule-Based Baseline"), scored by the SAME five gates.
The ONE owed Stage-B GPU item stays: re-render/re-verify
cam2_blind_u's single capture in a future author window
(observations/packages for it rebuild byte-identically any time;
batch_check must flip that dir to 11/11 there, or the UNRESOLVED
row stays — and it changes NO conclusion meanwhile). Renderer
development is DONE at entry 30.
lesson (the guard series gains its SIXTEENTH rhyme — … 28 the AXIS,
29 the PULSE, 30 the WAKE): a wake that restores the OBJECT must be
measured against the BYTES, not the API — render_product +
annotator rebuilt LOUD and SUCCEEDED while the buffer stayed zero
forever; "the guard ran" is not "the feed is alive", and a fix is
only as honest as the number that follows it.
