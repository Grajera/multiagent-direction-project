# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-11-28, closing entry 35: THE PPO WIN WAS AUDITED,
STRESSED ON NEW FACTORS, AND PRICED — AND THE ENTRY ANSWERS THE
BRIEF'S REAL QUESTION WITH A SPLIT VERDICT. PPO's −20 s is REAL
WORK ON THE SAME MANDATORY OBJECTIVE (every successful arm latches
EXACTLY ONE site-confirm by c2 — audit gate), and its energy
invoice is OPTIONAL POST-GOAL WORK (stage a: −1.7 Wh before the
latch, +81.4 Wh after; stage b it is faster AND −89 Wh). The −20 s
TRANSFERS to new factors (g3 120v140, g4 60v80) and g2 is the
strongest positive in the RL thread — **rule NEVER vs all three PPO
seeds at 200** (the rule's own parking law strands the survey
confirm out of every radio). But the FAILURE transfers too: g5
INVERTS stage b's wait-vs-divert polarity and ppo seed 0 pays 270 s
— the b lesson arrives with NO polarity metadata. Resource-awareness
came apart into TWO answers because the entry moved the objective
and the observation SEPARATELY: PRICING energy (ppo_ra, −0.02→
−0.05/Wh, nothing else) moved the g5 fork 3/3 vs 2/3 — **n=3,
SUGGESTIVE NOT ESTABLISHED** — while legally SEEING energy (ppo_ev,
the hello_battery beacon channel, minimum lawful resource obs, at
REAL beacon-byte cost) changed BEHAVIOR ZERO TIMES: 18/18 stage×seed
pairs DIGEST-IDENTICAL to the blind nets. The budget axis is FLAT:
{600..100} zero deaths; the pre-declared addendum {80,60,40} kills
rover_b mid-push AFTER the latch yet success STAYS 1.0 at 60 s —
SHUTDOWN degrades optional work, so this family ranks policies by
OPTIONAL WORK BOUGHT, never by resource reliability. NOTHING
historical moved: entry 34's 100 eval rows re-ran BYTE-IDENTICAL
inside the audit before any decomposition was trusted; no pinned
scenario/digest/threshold/evidence-check touched; the ra_*/g*
stages are NEW and unpinned; GPU NEVER touched, Strata untouched.

WHAT LANDED (all CPU-only; five gates on every row; 392 grid rows
× 2 runs digest-identical, ZERO authority failures):
* sim: src/comms.py hello_battery knob (rover Wh rides its HELLO
  beacon — REAL serialized bytes, ~+12% airtime on ra_* vs parents)
  + src/uav.py battery_watch pairing (loader arms every uav; BOTH
  half-knob directions REFUSE loudly) + src/policy.py cand_extra
  channel (base vector BIT-IDENTICAL when off; demanded-absent and
  unknown-extra RAISE). COMMS 11→14, UAV 54→57, POLICY 21→25.
* tools/rl_train.py: REWARD_RA (ONE-key diff, −0.05/Wh) + the
  ra_* train/held-out lists. tools/rl_ppo.py: ppo_ra (objective-
  only) + ppo_ev (observation-only) families, per-family reward/
  stages/cand_extra profiles written into the sidecars, origin
  strings NAME the one variable; PPO_TRAIN_CHECK_OK 11→16 — incl.
  the DUAL-REWARD replay (same digests, different return: the
  objective moves the OBJECTIVE) and the ppo_ev checkpoint that
  replays ra_b byte-identically and RAISES by name on blind b.
* tools/rl_experiment.py: ppo_ra/ppo_ev arms + honest labels + the
  structural PAIRING GUARD (a battery-demanding net on a battery-
  less stage REFUSES BEFORE the rollout); row metrics gained
  comms_bytes / non-HELLO sends+bytes / shutdown_rows;
  RL_EXPERIMENT_CHECK_OK 11→15.
* NEW tools: rl_energy_audit.py (RL_ENERGY_AUDIT_OK 5 — partition
  pinned to the RAW ledger at 1e-9), rl_budget_sweep.py
  (RL_BUDGET_SWEEP_OK 3 per run; battery mutated IN MEMORY, the
  dumped scenario.json pins it per row; --budgets for the declared
  addendum), rl_e35_figures.py (E35_FIGURES_OK 6 → deliverables/
  figures/e35_*.png; palette through the dataviz validator — 5 hues
  ALL PASS, the CVD floor-band pair discharged by distinct markers
  + direct labels, the green contrast WARN by value labels on
  every mark; HONEST LIMIT: this session had no image encoder —
  inputs cross-checked numerically, the EYEBALL PASS IS OWED to
  the author).
* 11 NEW unpinned scenarios (scenarios/rl_coord_g{1..5}.yaml, g4b,
  ra_a/b/c/h1/h2) — SCENARIOS.md carries each with its FACTOR and
  the CERTIFICATION findings (g2 is TWO-factor distance×reachability
  — RECORDED, never sold as pure distance; g4's 140 Wh never
  bites; g5's polarity certified by the digest split).
* 6 NEW checkpoints + curves committed: ppo_ra_v1_s{0,1,2} and
  ppo_ev_v1_s{0,1,2} (.zip/.stats.json/.diagnostics.csv/.episodes.
  csv) — 6143 decisions each, 1830-1896 episodes, collected
  success 100%, ep_rew ~5.8-7.1→8.46-8.73, wall 1662-1714 s.
* deliverables UPDATED, body intact: class_rl_report.md §10
  appendix (audit / generalization table / the pair / the budget /
  the generalize-vs-doesn't verdict), research_paper_draft.md
  (entry-35 sections + the honest contribution paragraph + the
  threats list), figures + package index.
* tests: test_comms +2 (beacon key-set law off == shipped exactly;
  battery level MOVES and battery-less radios stay silent),
  test_run_mission +2 (loader pairing + the digest MOVES with the
  knob — recorded honestly), test_policy +1 (cand_extra channel),
  test_rl_ppo +2 (each family moves EXACTLY ONE variable),
  test_rl_experiment +2 (labels honest + the pairing guard REFUSES).
  pytest 280 collected / 274 passed / 6 skipped (5 ffmpeg-not-on-
  PATH + the sb3-only module honest skip). THE .venv-rl PAIR
  (test_rl_ppo + test_rl_experiment) RE-RUN AT CLOSE: 25 passed in
  136 s (a mid-entry run said 20 — 5 more pins landed after it; the
  CLOSE count is the one that rides the commit). Every isaac CPU
  gate re-run UNCHANGED — comms.py moved
  and every isaac digest is provably still byte-identical.

EVIDENCE DIRS (out/, gitignored, named in DESIGN):
rl_experiment_20261128_grid1a/1b (130×2), grid2a/2b (66×2);
rl_energy_audit_20261128_115709; rl_budget_sweep_20261128_120646 +
rl_budget_sweep_b80_60_40_20261128_122406; rl_e35_figs/; logs
rl_train_ppo_{ra,ev}_20261128_s{0,1,2}.log, rl_experiment_20261128
_*.log, rl_energy_audit_20261128_v3.log, rl_budget_sweep_20261128
{_addendum}.log, gate_battery_20261128.log; the numbers roll-up
e35_numbers_20261128.txt.

NEXT (the author's decision points — NOT pre-committed):
1. LOOK AT THE SIX e35 FIGURES (this session could not render
   images) and report any label collision.
2. THE g5 POLARITY EXPERIMENT is the one that would UPGRADE the
   entry's best hypothesis: train ON g5, test on b (polarity
   swapped) + 10+ seeds on the same fork — today's 3/3 vs 2/3 is
   n=3, and the honest framing "pricing energy helps at forks" is
   currently SUGGESTIVE ONLY.
3. A budget stage whose MANDATORY leg costs energy — today the
   SHUTDOWN law only ever bills optional work, so the resource
   axis cannot select through failure.
4. Seeds beyond n=3 + an intervals protocol for the paper
   (uncertainty.json already keeps NEVERs unaveraged).
5. The Stage-B GPU debt (cam2_blind_u ONE capture) stays owed to an
   author window; the renderer stays DONE.
