# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-11-27, closing entry 32: THE PRE-DECLARED SARSA
COMPARISON RAN END-TO-END, AND IT SETTLES entry 31'S DIAGNOSIS
CAUSALLY — THE OFF-POLICY **MAX** WAS THE AMPLIFIER, not the
bootstrap, not the reward, not the stages — WHILE REFUSING TO BUY
WINNING: every sarsa run now finishes its missions, and none beats
the Rule-Based Baseline stage-for-stage overall. No GPU ran;
Strata untouched; no pinned scenario, digest, threshold or evidence
check moved; src/policy.py UNTOUCHED (code sha stays 7e55fe12faad…);
entry 31's checkpoints/curves/eval dirs UNTOUCHED — this entry ADDS.

THE EXPERIMENT (tools/rl_train.py --algo sarsa; DESIGN §12.9.10):
the SAME pipeline as entry 31 — same five stages, same seeds 0/1/2
× {none, shuffled, init}, same 250 eps/stage, α .05, ε .30→.02,
γ 1.0, same reward terms, same mask/seam/observation, same 8-
parameter class, same flush schedule, same eval grid and five
gates. THE ONLY variable: td_target — qlearn reads r + γ·max_a
Q(s',·); sarsa reads r + γ·Q(s', a') where a' is the action the
BEHAVIOR POLICY ACTUALLY EXECUTED at s', recorded on the transition
at execution time, NEVER resampled (the (s,a,r,s',a') tuple is the
transition that really happened); terminal transitions bootstrap
under NEITHER algo. HONEST WORDING CARRIED EVERYWHERE: SARSA still
bootstraps — the experiment tests removing the MAX, not
bootstrapping. The init θ draw is ALGO-FREE: the paired no-learning
control is ONE byte-identical theta for both families (pinned at
gate AND artifact level; the two init families' eval digests match
15/15).

THE ALARMS WERE PRE-DECLARED BEFORE ANY SARSA RUN EXISTED
(DESIGN §12.9.10 + constants in tools/rl_train.py, thresholds from
entry 31's committed numbers ONLY): ‖θ‖₂ > 100 (γ=1 bounds returns
at |return|≲20; entry 31 stable ended 9.81, diverged 6e6..8e20),
or TD updates/episode > 25 as a 20-EPISODE ROLLING MEAN (updates ==
decisions == one per transition; entry 31 stable 4.8/ep, its max
window 18.8; diverged 53–63/ep). REPLAY PIN: the window rule
crosses at ep 239–372 on ALL FIVE diverged entry-31 runs and NEVER
on the stable one. Crossing = FLAG: loud print + training block +
origin string; the run CONTINUES to its fixed budget and its
checkpoint is KEPT — never stopped, never silently discarded; the
monitor is pure arithmetic (cannot steer θ). Even the tiny gate
diagnostic of a shuffled run trips it (seed 5, ep 20, window 108.8)
— the monitor fires on exactly the class entry 31 condemned.

MEASURED — TRAINING (9 new checkpoints + curves committed; shas in
DESIGN §12.9.10; uncontended wall_s 678–721 plain / 683–689
shuffled — same cost as entry 31):
  plain:  3/3 STABLE. ‖θ‖₂ 8.85/8.08/7.91; updates 3138/2755/2131
    (qlearn: 44854/40075 diverged, 3630 stable); TD |δ| mean
    ~1.7–2.0 → 0.8–1.3 late, max ≤14.0; holds/ep ≤1.6; no flag.
    150-ep returns: s0 +7.25→+7.94 IMPROVED; s1 +7.46→+6.52 and
    s2 +7.72→+6.82 DECLINED — reported, not smoothed.
  shuffled: 3/3 FLAGGED on the stall counter (ep 520/440/540,
    values 32.3/78.0/37.2) AND 3/3 BOUNDED (updates 8432/7627/
    5749, ‖θ‖₂ 6.2–7.9 — vs qlearn-shuf 41k–47k updates, 3.9e15–
    7.7e20). STALL ≠ DIVERGENCE: the hold tendency under noise
    terminals partly survives; the blow-up does not.
  HEADLINE: DIVERGED TRAINING RUNS 5/6 → 0/6 with ONLY td_target
  changed — causal support for entry 31's named mechanism.

MEASURED — EVAL (out/rl_experiment_20261127_sarsa_eval1 AND _eval2;
5 stages × 24 arms = 120 rows each; ALL FIVE GATES OK on ALL 240;
ALL 120 DIGESTS IDENTICAL across the two runs; entry 31's 75 arm-
digests RE-VERIFIED byte-identical inside the new run — the qlearn
refactor through feats_for_action/q_eval moved NOTHING):
  completion a/b/c | h1/h2 — rl_sarsa s0 AND s1: 60/270/120 |
  60/60, DIGEST-IDENTICAL to the hand-set parallel arm on ALL FIVE
  stages (two independently trained thetas re-learned the human
  law, b:270 hole included); s2: 80/80/230 | 80/80, DIGEST-
  IDENTICAL to the Rule-Based Baseline on a/b/h1/h2 (c is its own
  230 — a regression). rl_sarsa family 15/15 success;
  ctrl_shuf_sarsa ALSO 15/15 (qlearn-shuf was 1/5 0/5 0/5) — with
  a stable target, the noise-terminal control still learns working
  policies: the entry-31→32 gain is the TARGET, not the outcome
  signal. ctrl_init_sarsa digests == ctrl_init 15/15.
  Paired vs rule: a [−20,−20,0] b [+190,+190,0] c [−20,−20,+90]
  h1/h2 [−20,−20,0]; stage sums rule 460 vs sarsa 570/570/550 —
  RELIABILITY GAINED (success cliff gone: trained rows 6/15 →
  15/15; hold-rows/mission ~290 → 0), SUPERIORITY NOT (b
  dominates; random null still wins totals 380–530; rule stays the
  only no-pathology arm). Energy honesty unchanged (parallel-basin
  ~99–103 Wh, rule-basin 36–53); select_ms 0.0014–0.0043, same
  linear-class band.

GATES/TESTS THIS ENTRY: RL_TRAIN_CHECK_OK **11 → 16** (target law
EXECUTED on real transitions with non-vacuous strict suboptimality
+ terminal non-bootstrap; a′ executed-not-resampled + inside
next_legal; alarm pure-function EXECUTED both directions + origin-
stamp wiring + recorded-criteria == constants; sarsa≠qlearn θ with
field-for-field identical configs + sarsa determinism; ALGO-FREE
init control byte-identity). RL_EXPERIMENT_CHECK_OK (11) unchanged;
new arms rl_sarsa/ctrl_shuf_sarsa/ctrl_init_sarsa with honest
labels ("STILL bootstraps", "BYTE-IDENTICAL" paired-init wording);
one meta-NOTE WORDING fix (old note garbled train-vs-held-out stage
names — meta notes are not digested, no measured value moved).
Full battery re-measured UNCHANGED: POLICY 15, CHECK 19, UAV 54,
C2 27, RUN_MISSION 45, ROLLOUT 19, WORLD 17, COMMS 11, AGENT 44,
CAPABILITY 11, AUTHORITY 26, OBSERVE 21; every isaac CPU gate
unchanged (MANIFEST 15, PIXEL_AUDIT 18, ISAAC_DETECTIONS 25,
OFFLINE_BATCH 9, BATCH_CHECK_CHECK 11, LAW_CHECK 16 under the venv,
REPLAY_LAW 30, ENCODE 13, PRESENTATION 10, LIVE_SEAM 29,
VISUAL_PLAYBACK 48, UI_COMPAT 20, STREAM_COMPAT 16, VIEW_GFX 10).
pytest 252 → 258 collected, 253 passed, 5 SAME ffmpeg-under--I
skips — 5 new in test_rl_train.py + 1 in test_rl_experiment.py.
SCENARIOS.md carries NO change (no scenario touched); NO new sim
infrastructure; NO isaac file touched.

NEXT (author's decision points): the b-stage is now THE
discriminator and it says the remaining gap is COMPETENCE, not
stability: qlearn's one lucky stable seed fixed b (60 s), both
stable sarsa seeds fell into the parallel trap (270 s) — what ANY
law in this 8-parameter class can do about an unarmed near hand is
bounded by the OBSERVATION itself (armedness invisible by the
lawful-channels law), so more seeds of THIS learner cannot fix b.
If the RL thread continues, the honest next question is whether the
LAWFUL channels can carry a signal that distinguishes b's trap at
all — NOT new learner machinery. The Stage-B GPU debt stays as
entry 30/31 left it (cam2_blind_u's ONE capture, future author
window); renderer stays DONE.
lesson (the guard series gains its EIGHTEENTH rhyme — … 30 the
WAKE, 31 the SPIRAL, 32 the MAX): the MAX, not the bootstrap, was
the knife — with the only change being WHICH action's value the
target reads, 8e20 became 8 and the 60× data-manufacturing spiral
fell back to baseline, while the stall itself merely got BOUNDED
(the same counter flags it on 3/3 shuffled runs — a phenomenon
named at one scale is not the same disease at another: count the
updates AND the norm; they tell different stories). The measurement
that PROVED the diagnosis also refused to buy competence: the
stable learner faithfully re-learned the hand-written laws, holes
included, and the shuffled control TIED the trained one once the
target stopped exploding — stability and winning are different
questions, answer them in that order, and never call SARSA
bootstrapping-free: it bootstraps, it just bootstraps the truth
about what it actually did.
