# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-11-28, closing entry 34: THE FIRST PPO RUN IS REAL AND
IT IS THE FIRST LEARNER IN THIS REPO THAT WINS — but the win is
TIME-ONLY, it arrived with an invoice, and the entry's own
pre-declared hypothesis about WHY b is hard (credit horizon) was
REFUTED by the entry's own pre-declared ablation. The env is the
SIMULATOR PAUSED at every consult (byte-identical replay pins prove
it is not a wrapper); the mask is law at SAMPLING and EXECUTION;
seven PPO-family runs (3 seeds + γ0.99×2 + λ1.00×2) are DIGEST-
IDENTICAL per stage, 15/15 incl. both held-outs, stage sums 360 vs
rule_based 460 — PAIRED −20 s at EVERY stage — and the hand-set
arm's 270 s stage-b trap CLOSES to 60 on every trained seed. GPU
NEVER touched (CUDA hidden before torch; venv CPU-only); no pinned
scenario, digest, threshold or evidence-check moved; entry 31/32/33
checkpoints, curves, probe outputs and eval dirs UNTOUCHED and
RE-VERIFIED unchanged (the 20-arm grid reproduces their digests
byte-identically inside the new runs — rl/rl_sarsa/rule/weights
rows in ppo_eval1 EQUAL entries 31/32 committed digests — 60/60
shared arms between sarsa_eval1 and ppo_eval1 BYTE-IDENTICAL, zero
mismatches: the moved policy.py did not shift a single committed
digest).

WHAT LANDED (all CPU-only, six ledgers + five gates on every row):
* src/policy.py sha MOVED 7e55fe12faad… -> 48d8730271b5…: the ppo
  arm (MaskablePPO load; norm stats as plain-JSON arithmetic —
  which is what lets a TRAINED net pass the DETERMINISM gate) +
  pure ppo_obs_vector/ppo_action_mask/ppo_index_name (refusals run
  BEFORE any torch import; hidden-key invariance pinned).
* tools/rl_ppo.py (NEW): CoordEnv (paused-sim five-tuples),
  MaskablePPO + ppo_g99/ppo_l100/ppo_init families, DiagnosticsCSV
  + episodes CSV, stats sidecar (FULL training record).
  PPO_TRAIN_CHECK_OK (11) NEW — incl. SEQUENCE-REPLAY EQUIVALENCE
  (Σr == raw-ledger re-derivation to 1e-6; the b t=12.0 same-tick
  pair) and the hold-loop CANNOT-farm-return pin (−16.1 vs +8.1).
* tools/rl_experiment.py: ppo families + labels + trainer-identity
  meta; smoke eval CAUGHT a real bug (json.loads on a .zip — the
  sidecar now supplies policy_id/origin, the zip carries the sha);
  the weights label's "(no learning has run)" SCOPED to this
  weight vector (learning HAS run since 31 — label text only).
* 9 checkpoints + curves COMMITTED under tools/checkpoints/
  (ppo_v1_s0/1/2, ppo_g99_v1_s0/1, ppo_l100_v1_s0/1,
  ppo_init_v1_s0; .zip/.stats.json/.diagnostics.csv/.episodes.csv).
* tools/ppo_demo.py + viz/ppo_charts.py: the replay video
  (deliverables/ppo_b_hold_divert.mp4, honesty line on every frame)
  and six committed-data figures (deliverables/figures/).
* deliverables/: class_rl_report.md + research_paper_draft.md +
  figures + video — SEPARATE per the brief; ROADMAP.md at root
  (the PhD arc, DOC ONLY).
* tests/test_rl_ppo.py (10, run under .venv-rl), test_policy +3,
  test_rl_experiment +1. pytest FINAL: see RUN.md block; system
  python skips test_rl_ppo with a printed reason; .venv-rl runs it.

MEASURED TRAINING HONESTIES: success SATURATED 1.00 from the FIRST
50 episodes (a random MLP closes a/b/c — success measures NOTHING
here); explained variance ends NEGATIVE on all seeds (near-
deterministic returns -> ratio unstable; value-loss residual is the
real read); wall 1343–1677 s (3-way contention vs solo ~18 min at
the chosen 6144-decision budget — the budget cut from 12288 was
justified by MEASURED wall-clock arithmetic ONLY, BEFORE any run).

MEASURED EVAL HONESTIES: superiority is TIME-ONLY — 82.4 vs 36.4
Wh mean (the fast missions PUSH the buried crash chain the rule
skips; at b the ppo row is CHEAPER), select_ms 0.40–0.56 vs 0.014
(~100× inference); the random null's lucky draw ALSO closes b at
60 — PPO's claim is "every time, digest-stable", not "finds what
no one else can"; qlearn's diverged seeds (1/5, 0/5) STAY in the
grid as committed evidence.

NEXT (the author's decision points — NOT pre-committed): the RL
thread's honest next question is no longer "can a learner beat the
rule" (it can, at time, in this class, on these five stages) but
HOW FAR THE RESULT TRAVELS: more stage families (the five rl_coord
stages are a small world), budget sweeps at 6144 (the budget is
small and honestly flagged), and the ROADMAP §2–§6 ladder —
authority-as-treatment, capability matrices, verification-as-
resource, comms mesh — each scored by the same five gates. The
video + figures + report are ready for the class submission as
committed. The Stage-B GPU debt (cam2_blind_u ONE capture) stays
owed to an author window; renderer stays DONE.
