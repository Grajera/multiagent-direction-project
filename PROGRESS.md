# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-11-27, closing entry 31: THE FIRST RL TRAINING RUN
RAN, and the research question got its first honest ANSWER — NO,
not supported by the held-out comparisons — plus a NAMED
ALGORITHMIC DISEASE (off-policy γ=1 max-bootstrap through the
hold loop diverges 5 of 6 seeds). No GPU ran; Strata untouched; no
pinned scenario, digest, threshold or evidence check moved;
src/policy.py UNTOUCHED (its code sha stays 7e55fe12faad…).

THE FORMAT CHECK FIRST (the author's order): can the shipped
checkpoint (WeightsPolicy {weights}+wait bias) represent a LEARNED
mapping? YES — WeightsPolicy.select IS argmax over the legal mask
of a linear candidate score, i.e. a masked linear candidate-Q
policy; Q-learning over THAT class outputs exactly a checkpoint.
No format surgery. Pinned twice: consult-by-consult action
identity (RL_TRAIN_CHECK), and DIGEST-BYTE-IDENTICAL traces of the
injected greedy training policy vs the checkpoint arm on ALL FIVE
stages (test_format_check_at_digest_level_every_stage). Tabular Q
rejected (continuous features; buckets would be an invented law; a
table doesn't fit the checkpoint); DQN rejected (heavier than an
8-parameter problem, opaque to the origin-string audit).

THE RUN (tools/rl_train.py; DESIGN §12.9.9): masked Q-learning,
off-policy TD, γ=1.0 (episodic — justified by the TERMINATION PIN:
exactly one terminal transition per episode, NEVER missions end at
the mission clock — never an invented completion time — return ==
outcome+coefficients re-derived INDEPENDENTLY from the raw ledgers,
no value leaks past the end); reward +10/−10 success/fail, −0.02/s,
−0.02/Wh, −0.05 per NON-HELLO send (HELLO beacons are a measured-
constant 450/mission duty cycle — counting them would teach
nothing; the REPORTED metric still counts every send); mask enforced
by the shipped seam — the reward has NO violation term BECAUSE
violations RAISE at choose. Train stages a/b/c ONLY (pinned from
every checkpoint's training block), 250 eps/stage, α 0.05, ε
0.30→0.02, 3 seeds + shuffled-terminal controls + untrained-init
controls; NO checkpoint selection (final θ ships). Nine checkpoints
+ curves COMMITTED under tools/checkpoints/ (shas in DESIGN
§12.9.9).

THE MEASURED TABLE (out/rl_experiment_20261127_eval1 + _eval2; 75
rows each, ALL FIVE GATES OK on ALL 150 rows, ALL 75 DIGESTS
IDENTICAL across the two runs, ZERO AUTHORITY_OK failures):
completion_s a/b/c | h1/h2 — rule_based 80/80/140 | 80/80 (5/5,
the ONLY 5/5 arm); hand-set weights 60/270/120 | 60/60; random
all succeed (b won by 60s); RL s0 NEVER/260/NEVER | NEVER/NEVER
(1/5), s1 NEVER×5, s2 60/60/120 | 60/60 (5/5); ctrl_shuf s0
NEVER/280/NEVER | NEVER/NEVER, s1/s2 NEVER×5; ctrl_init s0 60/60/
120 | 60/60, s1 60/280/120 | 60/60, s2 NEVER×5. Uncertainty: n=3
training seeds, 15 eval rows per family; paired deltas vs rule
carry NEVER honestly (never averaged away).

THE DOMINANT FINDING (measured, not interpreted): 5 of 6 learning
runs DIVERGED — |θ| to 1e1..1e21, greedy eval NEVER, ~290 hold
rows/mission (≈2 beliefs × 145 uav acts). The UPDATE COUNT is the
disease's signature: 41k–47k TD updates/run for diverged arms vs
3.6k for the stable seed-2 run — the stalling policy manufactures
~60× its own training data, each a fresh γ=1 max-bootstrap of the
same inflated θ. The SHUFFLED control diverged 3/3 too: the reward
is NOT the culprit; the bootstrap is. The stable seed-2 run's
curves IMPROVED over training (+8.2→+8.3 window returns at success
1.00) and its held-out evals matched its train-stage evals at
EVERY checkpoint (a:60 b:60 c:120 h1:60 h2:60 from ep125 on) —
learning HELPING is OBSERVED, and overfitting was NOT detected on
the one stable seed (h1's capability-mask collapse and h2 both
handled; honest caveat: h2 mirrors feature VALUES, so for a
feature policy it tests digest-level transfer, h1/b are the real
axes). PAIRED trained-vs-init per seed: s0 5/5→1/5 REGRESSED, s1
5/5→0/5 REGRESSED, s2 0/5→5/5 IMPROVED — this pipeline is a
VARIANCE source, not a reliable gain. Energy honesty stays visible:
NEVER arms spend LESS (13–17 Wh idling vs ~96–100 Wh for the push-
starting successes) — energy must stay a tiebreaker, never a goal.
Latency: trained select 0.0012–0.0024 ms ≈ the rule's — a real
benefit of the linear class, whose honest limit is that it cannot
represent history-dependent laws.

BOOKKEEPING KEPT HONEST (two incidents, both disclosed in DESIGN
§12.9.9): the first six training runs crashed at main()'s final
PRINT (KeyError after save_run popped "curves") AFTER checkpoint+
curves wrote COMPLETE — fixed print order, data kept, TRAIN_RL_OK
re-printed on audit. A gate-battery loop omitted --self-check and
accidentally RAN A FULL seed-0 RETRAIN, overwriting
qlearn_v1_s0.json: audited BYTE-IDENTICAL θ / updates (44854) /
sim-seconds (118540.0) vs the pre-overwrite audit — determinism
PROVEN under real machine contention; only recorded wall_s differs
(843.6 s contended → 730.5 s uncontended); new sha b15a368902db…
replaces 0d9192f4e581…; every eval digest stands.

GATES/TESTS THIS ENTRY: RL_TRAIN_CHECK_OK (11) NEW;
RL_EXPERIMENT_CHECK_OK (11) re-measured; POLICY_CHECK 15 / CHECK 19
/ UAV 54 / C2 27 / RUN_MISSION 45 / ROLLOUT 19 / WORLD 17 / COMMS
11 / AGENT 44 / CAPABILITY 11 / AUTHORITY 26 / OBSERVE 21
re-measured UNCHANGED; every isaac gate UNCHANGED (no isaac file
touched). pytest 242 -> 252 collected, 247 passed, 5 SAME ffmpeg
skips — tests/test_rl_train.py (7) + 3 new in test_rl_experiment.py
(trained-arm gates + causal law + missing-checkpoint refusal +
RUN-status honesty + label honesty + uncertainty arithmetic).

NEXT (author's decision points): the ONE most useful follow-up is
pre-declared in DESIGN §12.9.9: the SAME pipeline with the
ON-POLICY SARSA target (removes exactly the overestimate-through-
the-stall feedback this entry localized; |θ| growth and updates-
per-episode are the PRE-DECLARED divergence alarms). The Stage-B
GPU debt stays exactly as entry 30 left it: re-render/re-verify
cam2_blind_u's ONE capture in a future author window; batch_check
must flip that dir 11/11 there or the UNRESOLVED row stays — and
it changes NO conclusion meanwhile. Renderer development stays
DONE; no more simulation infrastructure per the author's order.
lesson (the guard series gains its SEVENTEENTH rhyme — … 29 the
PULSE, 30 the WAKE, 31 the SPIRAL): a stalling policy MANUFACTURES
its own training data — the diverged arms ran ~60× the TD updates
because they held nearly every site nearly every act, and every
hold fed the same inflated max back through an undiscounted target;
γ=1 made the OBJECTIVE honest (return == the mission metric) and
the FEEDBACK unbounded in the same breath. Count the updates per
episode, not just the return: the update count was the FIRST
number that named the disease, and the shuffled control named the
cause — a noise-terminal run diverged too, so the reward was never
the culprit, the bootstrap was.
