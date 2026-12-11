# Multiagent Direction Project — PPO implementation submission (ECE 5510)

This package contains the working reinforcement-learning part of the
Multiagent Direction Project: a custom Gymnasium environment built on a
deterministic multiagent mission simulator, MaskablePPO training, a
rule-baseline evaluation harness with five independent scoring gates,
the trained checkpoints and their raw diagnostics, the class figures,
and one demonstration video. Everything here is CPU-only and runs from
this directory; nothing calls a GPU, a renderer, or Isaac Sim.

Research question (as recorded in the experiment metadata): *can an
RL-based UAV coordination policy outperform the rule-based UAV
task-delegation policy under communication failures, varying agent
availability, and limited resources?* PPO is the submitted RL answer;
the evaluation measures it against rule-based, hand-set, random,
Q-learning and SARSA arms rather than assuming it wins.

## Layout

```
README.md                 this file
requirements.txt          pinned dependencies
video/ppo_decision_demo.mp4     demonstration video (see §8)
video/video_sources.md          provenance: what the video draws, event by event
figures/                  the six class figures (PNG, built from committed data)
evidence/                 the evaluation this package reproduces (see §5):
                          results.json, summary.txt, uncertainty.json,
                          experiment_meta.json, logs/, and the full ledgers
                          of 11 run directories (rule-based vs PPO per stage)
code/                     the working code, run from this directory:
    src/                  simulator core (world, rollout, comms, c2, policy seam,
                          check.py = the five scoring gates)
    scenarios/            mission definitions (YAML), including rl_coord_a/b/c/h1/h2
    data/                 two real-map assets (npy/npz) the s1/s2/x1 scenario
                          family loads; PPO stages run on World.empty()
    tools/rl_ppo.py       Gymnasium env + MaskablePPO training + diagnostics
    tools/rl_train.py     reward constants + the linear Q-learning/SARSA arms
    tools/rl_experiment.py  the evaluation grid (arms x stages x gates)
    tools/ppo_demo.py     ledger-replay video tool (see §8 note)
    tools/checkpoints/    trained checkpoints + per-run diagnostics/episodes CSVs
    viz/ppo_charts.py     the figures, drawn only from committed artifacts
    tests/                12 test files + conftest (~125 tests) covering the
                          env, the checkpoint seam, the gates, and the
                          determinism law
```

Every command below is run from `code/` unless stated otherwise.

## 1. Requirements and installation

CPU-only. Python >= 3.10 (the work was verified on 3.14). Install into
a fresh venv:

```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt          # from the package root
# without a CUDA toolkit, prefer CPU wheels first:
#   .venv/bin/pip install torch==2.14.0 --index-url https://download.pytorch.org/whl/cpu
```

Pins: numpy 2.5.3, gymnasium 1.4.0, stable-baselines3 2.9.2,
sb3-contrib 2.9.2, torch 2.14.0, matplotlib 3.11.2, PyYAML 6.0.3,
pytest 9.1.1. Every tool that imports torch sets
`CUDA_VISIBLE_DEVICES=""` before the import; the whole chain is CPU by
construction. No other system dependency is required (an optional
ffprobe is used only to inspect the video).

## 2. Environment conformance smoke test

```
python3 tools/rl_ppo.py --self-check
# expected banner:  PPO_TRAIN_CHECK_OK (20 items)
```

One episode is one full 300 s simulated mission. The simulator runs on
a worker thread that **blocks at every policy consult**; `reset()`
starts a real rollout, `step(action)` hands the action to the paused
simulation and returns only at the next consult (or the terminal). The
self-check pins, among 20 items:

- sequential equivalence (the anti-wrapper proof): replaying a
  scripted action sequence through the env gives a six-ledger digest
  byte-identical to the synchronous simulator run, consult times
  match one-for-one, and the per-step rewards sum exactly to an
  independent ledger re-derivation;
- `observation_space` / `action_space` conformance and the
  field-exact lawful observation at every consult;
- the mask law at both ends: a step outside the shipped legality mask
  raises at the env, MaskablePPO's sampler only ever sees masked
  slots, and a masked `predict` cannot reach a dead slot;
- hold-loop pressure: all-wait fails at the mission clock and scores
  strictly below tasking (no farmed return);
- training determinism (same seed twice -> identical episode digest
  streams), checkpoint load through the shipped seam, and byte-
  identical replay of the loaded model — the same path `check.py`'s
  DETERMINISM gate walks at evaluation.

The harness itself:

```
python3 tools/rl_experiment.py --self-check
# expected banner:  RL_EXPERIMENT_CHECK_OK (18 items)
```

The test battery (optional, a few minutes):

```
python3 -m pytest tests/ -q
# verified here: 125 passed (venv interpreter); 113 passed + 1 skipped
# (system interpreter without sb3: the PPO module skips by design)
```

## 3. Model loading and evaluation against the rule-based controller

The trained checkpoints are `tools/checkpoints/ppo_v1_s<seed>.zip`
(SB3 MaskablePPO saves) plus `.stats.json` sidecars (observation
normalization statistics exported as plain arithmetic, full hyper
block, identity/origin). `src/policy.py`'s `ppo` arm refuses loudly,
before importing torch, if a zip/sidecar is missing or mismatched, and
evaluates deterministically (masked argmax) — so replay from
`scenario.json` + checkpoint alone rebuilds the trace byte-identically.

Run the class grid (20 arms x 5 stages; the PPO rows are the point,
the rest are the baselines required for a fair comparison):

```
python3 tools/rl_experiment.py \
  --scenarios rl_coord_a,rl_coord_b,rl_coord_c,rl_coord_h1,rl_coord_h2 \
  --arms "inline,rule_based,weights,random:0,random:1,random:2,rl:0,rl:1,rl:2,rl_sarsa:0,rl_sarsa:1,rl_sarsa:2,ppo_init:0,ppo:0,ppo:1,ppo:2,ppo_g99:0,ppo_g99:1,ppo_l100:0,ppo_l100:1" \
  --seeds 0,1,2 --out out/ece5510_eval
# expected banner:  RL_EXPERIMENT_OK (100 rows -> out/ece5510_eval)
```

Every row is scored by the five gates check.py ships (DETERMINISM /
COMMS_AUDIT_OK / AUTHORITY_OK / CONFIRM_LAW_OK / ENERGY_HONEST) and
re-run once for the determinism replay, so the full grid costs tens of
minutes of single-thread CPU on a typical laptop (the fast path is the
checkpoint load + a 5-stage PPO-vs-rule subset via
`--arms rule_based,ppo_init:0,ppo:0,ppo:1,ppo:2`) and writes ~260 MB
of ledgers under `out/` (not needed afterwards; `evidence/` carries
the summary plus the 11 run directories behind the headline claims).

The simulator is zero-RNG by law and the trained arms evaluate
deterministically, so this grid is **reproducible exactly, not
statistically**. A run of the command above reproduces
`evidence/results.json` row-for-row. Verified here on 2026-12-10:
100/100 rows identical in digest, completion, success, energy, sends
and gate flags against the recorded 2026-11-27 PPO evaluation
(`evidence/logs/eval_compare_recorded.log`). Headline completion
times (seconds; full table in `evidence/summary.txt`):

| arm | a | b | c | h1 (held-out) | h2 (held-out) | stage sum |
|---|---|---|---|---|---|---|
| rule-based baseline | 80 | 80 | 140 | 80 | 80 | 460 |
| hand-set heuristic (not RL) | 60 | **270** | 120 | 60 | 60 | 570 |
| **PPO seeds 0/1/2** | 60 | 60 | 120 | 60 | 60 | 360 |
| PPO untrained-MLP control | 190 | 80 | 140 | 80 | 190 | 680 |

All three PPO seeds are digest-identical on every stage (zero eval
variance across the trained family); the paired delta against the
rule baseline is −20 s at every stage including both held-outs. The
hand-set parallel law falls into a 270 s trap at stage b (it
double-tasks a hand that must hold); PPO closes b at 60 s by tasking
the farther rover at t = 12 s. The untrained same-class MLP still
finishes 5/5 but costs +320 s and 269 hold rows — learning buys time
and decisiveness, not bare success.

To rescore a shipped run directory offline (the PPO row needs the sb3
interpreter):

```
.venv/bin/python3 src/check.py ../evidence/runs/rl_coord_b/ppo_0
# expected tail:  DETERMINISM_OK  replay == trace (fe470b6a1873) … ENERGY_OK
```

## 4. Training (optional — the checkpoint loading above is sufficient)

Training entry point:

```
python3 tools/rl_ppo.py --seed 0                 # 6144 decisions (~25 min, CPU)
python3 tools/rl_ppo.py --seed 0 --timesteps 512 # ~1-2 min smoke
# banner:  TRAIN_PPO_OK (ppo seed 0 -> tools/checkpoints/ppo_v1_s0.zip)
```

Verified here with a 256-decision smoke (57 episodes, 45.9 s wall;
`evidence/logs/train_smoke.log`) — the committed checkpoints were NOT
regenerated or moved by this package.

Pre-declared configuration (recorded verbatim in each sidecar): MLP
[64,64] tanh over the shared lawful observation vector;
`MaskablePPO` with n_steps 256, batch 64, epochs 4, clip 0.2,
ent_coef 0, lr 3e-4 constant, gamma 1.0, gae_lambda 0.95; VecNormalize
with observation normalization ON and **reward normalization OFF**
(the undiscounted episode return stays identical to the mission
metric); 6144 decisions ≈ 1900 episodes ≈ 24 updates per run, measured
wall 1452–1677 s per run at one torch thread; three training stages
(a/b/c), held-out stages h1/h2 never trained on and never consulted
for any choice. Determinism: fixed seed, `torch.set_num_threads(1)`,
zero-RNG simulator. Why MaskablePPO: the legal action set is
candidate-indexed and dynamic (it shrinks mid-episode when a rover is
banned), so the sampler must be restricted to the shipped mask, which
the simulator then enforces again at execution.

Families present in `tools/checkpoints/`: `ppo` (10 seeds, the
submitted agent), `ppo_g99`/`ppo_l100` (delayed-credit ablations, 2
seeds each: gamma 0.99 / gae_lambda 1.00), `ppo_init` (no-learning
control), and the later research families `ppo_ra` / `ppo_ev` /
`ppo_bc` / `ppo_bh` (resource-aware pricing, energy-visible
observation, battery-crossover distribution and its hidden twin) —
these extend the study but are not needed to reproduce the class grid
above.

## 5. What is in evidence/

`evidence/` is a fresh run of §3's command (2026-12-10), kept so every
number in this README is backed by committed data:
`results.json` (per-row digests, completion, energy, sends, gate
verdicts), `summary.txt`, `uncertainty.json`, `experiment_meta.json`
(arm labels, checkpoint sha256s, trainer sha256), `logs/` (the console
logs quoted above), and `runs/` — the complete six-ledger dumps plus
`scenario.json` for rule-based and PPO seed 0 on all five stages
(plus the PPO untrained control on b).

## 6. Training diagnostics (raw logged data, not regenerated plots)

Per checkpoint (committed, produced during training):
`tools/checkpoints/<family>_v1_s<seed>.diagnostics.csv` — one row per
PPO update (24 rows for the 6144-decision budget): episode reward and
length vs timesteps (`rollout/ep_rew_mean`, `rollout/ep_len_mean`),
`train/approx_kl`, `train/clip_fraction`, `train/entropy_loss`, plus
`train/policy_gradient_loss`, `train/value_loss`,
`train/explained_variance`, n_updates, fps. `.episodes.csv` records
every collected episode (stage, success, completion, decisions, holds,
mission digest, energy, sends) straight from the simulator's ledgers.
Honest lag, as stated in the writer class: `train/*` columns carry the
values from the previous update (SB3 logs them during the train
phase); the `train/n_updates` column names which update a value
belongs to; the first row's `train/*` fields are empty.

Figures (`figures/`, regenerated here from this package's own
checkpoints and evaluation and pixel-identical to the committed ones —
see `evidence/logs/ppo_charts.log` and `evidence/logs/figmatch.log`):

| figure | content |
|---|---|
| ppo_training_reward.png | episode reward and training success vs timesteps |
| ppo_training_diagnostics.png | approx KL, clip fraction, entropy loss, policy/value loss, explained variance (six panels) |
| ppo_eval_completion.png | evaluation completion per arm/stage, NEVER rows hatched, never dropped |
| ppo_hold_divert_b.png | stage-b hold-vs-divert timing structure |
| ppo_ablation_delayed_credit.png | gamma/lambda ablation panels |
| ppo_resources.png | energy and comms per arm |

Regenerate all six from the shipped data:

```
python3 viz/ppo_charts.py --eval out/ece5510_eval --seeds 0,1,2 --into out/ece5510_figs
# expected banner:  PPO_CHARTS_OK (6 figures -> out/ece5510_figs)
```

What the diagnostics show: learning ran and stayed stable —
approx_kl ≈ 4e-4 → 2e-3 with clip_fraction ≈ 0 (never a trust-region
blow-up), value loss falls ≈ 45 → 2 within a run, entropy loss rises
−1.0 → −0.3 as the policy sharpens (no entropy bonus: ent_coef 0).
What they do NOT show: a dramatic reward climb. On the training
stages every trained run already reaches the +10 goal terminal on all
≈ 1900 collected episodes, so `ep_rew_mean` moves only 7.1 → 7.9 —
PPO's contribution is *which hand gets tasked at the decision forks*,
and that shows up in the evaluation table (60 vs 270 s at b) and in
zero digest variance across ten seeds, not in a steep training curve.
Explained variance is frequently negative in this short-episode
(≈ 4 decisions), γ = 1 regime; read the value head's quality from
value-loss trends, not from that column. Diagnostics establish that
the recorded runs were stable and deterministic; they do not
establish generalization — that claim belongs to the held-out stages
and the generalization study, and its limits are in §9.

## 7. Reward design (as implemented)

```
R = −0.02·Δt  −0.02·ΔWh  −0.05·N(non-HELLO sends)  +10·I(goal latch)  −10·I(deadline)
```

The constants are defined once in `tools/rl_train.py` (`REWARD`,
lines 147–157) and imported by the Gymnasium env and every learner —
Q-learning, SARSA and PPO train on the identical objective. Per
transition an action owns the simulated interval it opened
(`[t_i, t_{i+1})`, documented partition in `CoordEnv._interval`),
charged with simulated time, fleet energy (Wh moved + transmitted,
the same accounting the ENERGY_HONEST gate checks), and non-HELLO
radio sends; the terminal adds +10 if the C2 goal latch fired, −10 at
the mission deadline. The coefficients were sized to measured
magnitudes (energy 17–106 Wh/mission, completion 40–300 s): the ±10
terminal makes success the first-order objective, while time/energy/
comms costs rank solutions among successful missions. HELLO beacons
are excluded because their broadcast duty cycle is a fixed scenario
knob (≈ 450/mission for every arm) — counting them would add a
constant that teaches nothing; the reported comms metric still counts
every send. There is no violation term because a violation is
impossible: the legality mask is enforced at sampling and again at
execution (the shipped `Policy.choose` raises).

What PPO controls: only the UAV's task-assignment decision at each
consult — assign one of at most two surveyed rovers to a site, or
wait (Discrete(3), index law shared by training and evaluation).
Roughly 2–3 decisions per episode are the entire policy surface.
Everything else is simulator law: rover driving and work, the 40 s
confirm dwell, the 10 s C2 accept cycle, communication cuts and the
hierarchy's propagation delays, battery physics and energy accounting
— and even the action menu itself, which the simulator computes from
its own eligibility laws. PPO is therefore a coordination/
task-allocation policy, not a controller of vehicle motion.

## 8. Demonstration video

`video/ppo_decision_demo.mp4` — 63 s, 1920x1080, 30 fps, H.264
(verified to decode: 1890 frames; `evidence/logs/video_probe.log`).
It is a four-section replay of the flat-grid evaluation on stage
`rl_coord_b`: the rule-based arm tasking the near rover (80 s goal)
versus PPO seed 0 tasking rover B, which spawns at the crash site
(60 s goal), with the decision events, confirmation dwells and the
20 s gap laid out against the ledgers.

Read this as **recorded simulation playback, not live control**: every
drawn marker position is a recorded `positions.jsonl` row, every
event label is asserted against a `decisions.jsonl` row at its exact
recorded time before any frame renders, and the on-screen clock is
simulated time (one section advances at ~2.7x). It is a 2-D overhead
replay from the position ledgers — there is no Isaac Sim footage and
no Isaac-controlled PPO navigation policy anywhere in this project;
PPO never drives a vehicle (see §7). `video/video_sources.md` is the
full provenance record; the two source run directories are included
in `evidence/runs/rl_coord_b/` and the video's ten asserted events
were re-verified against them by this package
(`evidence/logs/video_event_audit.log`, 10/10). (`tools/ppo_demo.py`
is the tool for a second, similar ledger-replay clip; the
`ppo_decision_demo` build script itself is not shipped — the mp4 plus
its sources file is the deliverable.)

## 9. Known limitations

- Sample sizes are deterministic censuses, not statistical samples:
  10 seeds per primary family, and ONE deterministic evaluation run
  per checkpoint (zero-RNG simulator). No significance testing was
  done and none is implied.
- The honest PPO advantage over the linear baselines is cross-seed
  CONSISTENCY (3/3 PPO seeds reach 360 s stage-sum; Q-learning spans
  0/5 to 5/5 at three seeds, and one seed ties 360 s). The full
  Q-learning spread is retained in the grid rather than edited out.
- The win is TIME only: PPO missions burn more energy than the rule
  arm (mean ≈ 82 Wh vs ≈ 36 Wh — it pushes chains the rule skips) and
  cost ~100x the rule arm's inference time. Both are reported, not
  hidden.
- "Held-out" means two never-trained stage names in the same law
  family, plus later generalization stages (g*/ra*/e*) — not a new
  environment distribution. The 6144-decision budget is small; no
  scaling claim is made.
- γ = 1 PPO shares the stall-amplification risk that broke two
  Q-learning runs; the committed diagnostics monitor it (the PPO
  family shows zero hold rows across all evaluation rows).
- The video is a 2-D ledger replay; no photoreal or Isaac capture of
  this stage exists, and no Isaac Sim window is required or used by
  anything in this package.
- Portability: two package-copy files (only; the repository's own
  `src/` is untouched) carry small documented path fallbacks.
  `code/src/world.py` redirects the two real-map assets to the
  byte-identical copies in `code/data/` when the recorded paths do not
  exist (asset sha256s logged in `evidence/logs/map_assets_sha256.log`;
  a `/nonexistent`-rewritten s2 replay yields an identical digest —
  MAP_FALLBACK_DIGEST_OK). `code/src/policy.py`'s PPO arm redirects a
  missing checkpoint/sidecar to the same-named committed file under
  `code/tools/checkpoints/`, because a run directory's scenario.json
  records the checkpoint path as the original evaluation wrote it:
  offline replay of the shipped evidence runs (`src/check.py`) then
  works no matter where that evaluation ran, and an unknown basename
  still raises the original loud refusal. With every author-machine
  path rewritten to `/nonexistent`, the shipped stage-b PPO run still
  replays `DETERMINISM_OK replay == trace (fe470b6a1873)`, all five
  gates green. The PPO stages themselves need no map at all.
- The wider project also studies LLM coordination and delegated
  authority on top of this PPO seam; those experiments are outside
  this implementation package by design.

## 10. Integrity

`CHECKSUMS.sha256` covers every shipped file
(`sha256sum -c CHECKSUMS.sha256` from this directory). Working output
lands under `code/out/` and is safe to delete; it is not part of the
checksummed set.
