# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-11-27, closing entry 33: THE B-STAGE OBSERVABILITY vs
REPRESENTATION AUDIT ANSWERED THE AUTHOR'S QUESTION — the UAV
observation CANNOT distinguish the suitable rover from the
unsuitable nearby one BEFORE delegation (the fact that matters,
installed armedness, is off the air BY LAW; the two candidate rows
are identical except the two distances, and the suitable hand is the
FARTHER one), AND the 190 s b-cliff is NOT that unobservable first
guess — it is the retry DIVERTING the hand that already holds the
cheap survey site, one decision whose facts (banned + already_tasked
+ wait) the observation ALREADY carries and only ONE of six trained
thetas acts on. No GPU ran; Strata untouched; no pinned scenario,
digest, threshold or evidence check moved; NOTHING retrained; NO
feature added; NO new learning algorithm; src/policy.py UNTOUCHED
(sha stays 7e55fe12faad…); entry 31/32 checkpoints, curves and eval
dirs UNTOUCHED — this entry ADDS an auditor and RE-VERIFIES
byte-identical evidence.

THE AUDIT (tools/rl_b_probe.py; DESIGN §12.9.11): re-runs the
committed 24-arm B grid (inline, rule, hand-set, random×3, rl×3,
ctrl×6, sarsa×3, ctrl_sarsa×6) on rl_coord_b + rl_coord_a through
the SHIPPED loader, wraps the seam with a TRANSPARENT obs-spy (deep-
copies every obs handed to choose(); gate-pinned digest-identical),
and recomputes each committed θ's scores per decision — strict->
argmax reproduces the RECORDED choice on every decision of rl:2 and
rl_sarsa:0 (gate + tests). PRESERVATION MEASURED: 24/24 B digests
byte-identical to the committed eval1 AND sarsa_eval1 rows.

MEASURED FACTS (out/rl_b_probe_20261127_112500/):
* OBSERVATION CONTENT: obs keys exactly {t,agent,site,task_cap,
  goal_in_hand,beliefs_unconfirmed,dispatched,ineligible,candidates};
  candidates exactly the declared eight; NO battery/Wh/work/lane/
  armedness/link/energy key anywhere (field-by-field scan).
* PRE-ORDER (t=12.00 crash_w, every arm): rover_a fix 104.4 m,
  site 156.2 m; rover_b fix 235.37 m, site 408.53 m; fix_age 2.0,
  current, cap_declared True, unbanned, un-tasked — BOTH. Differing
  observable keys: dist_m, site_dist_m ONLY. SIM truth (judge notes,
  auditor-side): rover_a capset {push_debris,survey} armed NONE →
  reject why='unarmed'; rover_b armed push_debris → accept. The
  suitable hand is strictly FARTHER on every visible axis → the
  pre-order distinction is UNAVAILABLE; armedness arrives ONLY as
  the post-order reject, a 2.00 s round trip (task 12.00 → deliver
  12.31 → ANSWER 13.00 → ban row 14.00) that lands as the mask:
  banned + ineligible + legal [rover_b, wait].
* STAGE-A MIRROR: the SAME feature multiset at the same t, rover
  NAMES swapped and the armedness truth swapped — rule/hand-set/
  sarsa all pick the 104.4/156.2 FEATURE ROW on both stages (right
  on a, wrong on b). No observation-only ranking can be right on
  both; no stage identity exists to condition on.
* COMPLETION SEMANTICS: mission done at the FIRST crash confirm C2
  accepts — crash_y (survey: drive+eyes) is the cheap site; the
  buried crash_w needs an armed hand (408 m + 40 s push + 40 s
  dwell: work_start 179.00, edit 219.00, confirm 259/260 — AFTER
  every 80 s close). The rule's WRONG pre-order pick costs 2 s and
  changes nothing: rover_a, banned at crash_w, still takes crash_y
  (comply 13.00, saw 31.00, confirmed 71.00 → accept+goal 80.00).
* THE FORK that decides b: first crash_w decision after the ban —
  mask [rover_b, wait], rover_b already_tasked (holds crash_y).
  TASK = divert (a rover keeps ONE task; last accept wins) →
  crash_y never confirms → goal 270 (hand-set trap digest
  27d8a296ae32 = rl_sarsa:0 = rl_sarsa:1 chains). HOLD = rover_b
  dwells, confirms crash_y at 53.00 → goal 60.00 (b-optimal;
  random:0 + ctrl_init:0 reach it too, the latter by untrained
  luck). Recomputed margins (task − wait) at the fork:
  hand-set +935.90 (wait −1000: the law never waits); rl_sarsa:0
  +0.0901 (rover_b 3.3437 vs wait 3.2535 — HAIRLINE); rl_sarsa:1
  +1.0828; rl_sarsa:2 +2.1791 (rule-law, divert harmless); rl:2
  −0.3965 (4.2333 vs 4.6299) → HOLDS crash_w every act from t=14
  to 300 (144 hold rows) → GOAL 60, LEARNED. rl:2 and rl_sarsa:0
  face the IDENTICAL state; the checkpoints' arithmetic alone
  flips the action.
* REPRESENTATION: the 8-parameter class EXPRESSS the b-optimal
  answer (already_tasked is a feature, wait a parameter) and a
  committed trained θ EXECUTES it — representation is NOT the b
  bottleneck. Why 5/6 thetas sit wrong: the intercept (≈7.5–8.5)
  enters every hand's score but not the wait bias, so "task
  someone" is the default; the double-task penalty w_at
  (−0.66…−1.40) is the only lever, and only the qlearn seed-2
  combination cleared the line; the divert's ≈−4.2 reward units
  (≈210 mission s at −0.02/s) land ~40–150 sim-seconds after the
  fork — γ=1 credit assignment, not capacity.

VERDICT for the next experiment (the author's question): NOT
stability (entry 32 closed it: 5/6 → 0/6 diverged runs with the
target alone). NOT representation (this entry, both directions
proven on committed checkpoints). The two live gaps are (i)
INFORMATION AVAILABILITY for the pre-order choice — a SIM-LAW
question (broadcast installed-lane state, or accept the law's 2 s
retry tax), NEVER an observation patch (the honesty scan guards
the field set at gate level); and (ii) CREDIT ASSIGNMENT inside the
existing observation — the expensive decision's facts are already
visible and 1/6 trained thetas uses them. If the RL thread
continues: a learning experiment on the EXISTING features, same
class; no new features, no new capacity, no stability work.

GATES/TESTS: RL_BPROBE_CHECK_OK (7) NEW — spy transparency; field
scan on REAL b decisions; pre-order non-distinguishability
EXECUTED; greedy reproduction from committed θ; identical fork
state → opposite actions; the b-optimal HOLD measured on rl:2;
inline == rule_based on b. tests/test_rl_b_probe.py (10) NEW —
same laws as pytest failure modes + the a/b mirror + the reject
round-trip law (2.00 s; rule STILL closes 80). pytest 258 → 268
collected (263 passed, 5 SAME ffmpeg-under--I skips). RE-MEASURED
UNCHANGED: POLICY 15, CHECK 19, UAV 54, C2 27, RUN_MISSION 45,
ROLLOUT 19, WORLD 17, COMMS 11, AGENT 44, CAPABILITY 11, AUTHORITY
26, OBSERVE 21, RL_EXPERIMENT_CHECK 11, RL_TRAIN_CHECK 16, every
isaac pxr gate (no isaac file touched). SCENARIOS.md carries NO
change. NO new simulation infrastructure.

NEXT (author's decision points): (1) if the RL thread continues,
the experiment is LEARNING-side on the existing observation (the
fork margin is 0.09 wide — exploration/credit assignment for the
wait-vs-divert decision is the measurable target); (2) if the
author wants PRE-ORDER suitability discrimination, that is a LAW
change (lane/armedness visibility on the air) with its own gate +
the honesty scan moved LOUDLY and deliberately — measure its price
against the law's current 2.0 s absorption first; (3) the Stage-B
GPU debt (cam2_blind_u ONE capture) stays owed to an author window
(RUN.md's STAGE-B chain); renderer stays DONE.
