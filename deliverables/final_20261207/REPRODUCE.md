# REPRODUCE — every number in this package, from a fresh clone

Repo: direction-2-agent-sim, branch research-improvements (the
commit that ADDED this package carries the full evidence tree:
out/ grids, deliverables/ records, DESIGN §12.9–§12.12).
This package is a SELF-CONTAINED VIEW of that tree: package file
sha256s in CHECKSUMS.sha256; claim->source map in
CITED_ARTIFACTS.md; the two e44 grids' row files ride here under
evidence/grids/. Nothing below retrains anything for a "result":
retraining reproduces checkpoints; the REPORTED numbers come from
the committed checkpoints + committed grid rows.

## 0. Environments (pinned; RUN.md STAGE-C is the authority)
RL venv (Python 3.14): sb3/sb3-contrib 2.9.2, gymnasium 1.4.0,
numpy 2.5.3, matplotlib 3.11.2, imageio-ffmpeg 0.8.2; torch 2.14.0
via system-site-packages. THE BARE-VENV LAW: ppo-arm commands run
.venv-rl/bin/python3 WITHOUT -I — bare `-I` kills
--system-site-packages and torch/sb3 vanish mid-run. ALWAYS set
CUDA_VISIBLE_DEVICES="" before any torch import (CPU-only chain;
determinism is contention-invariant, cost is not).
Report renderer: SYSTEM python3 WITHOUT -I (markdown +
weasyprint 70 are user-site packages — `-I` strips user-site and
the renderer dies ModuleNotFoundError; the executed fix, 2026-12-07).
e44_figures.py imports matplotlib, so it runs in the .venv-rl
interpreter (BARE), NOT system python — an early packaging
attempt with `-I tools/e44_figures.py` died exactly this way and
was fixed, not hidden.

## 1. The env + training (class req #1/#2/#5)
$ .venv-rl/bin/python3 tools/rl_ppo.py --self-check   # PPO_TRAIN_CHECK_OK (20 items)
$ CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/rl_ppo.py --seed K
      # family knob: [--algo ppo_g99|ppo_l100|ppo_init|ppo_ra|ppo_ev|ppo_bc]
      # writes tools/checkpoints/<fam>_v1_sK.{zip,stats.json,
      # diagnostics.csv,episodes.csv}; determinism pin: same seed
      # twice -> byte-identical artifacts (PPO_TRAIN_CHECK items).
LOADING (class req #2): the ppo:K / ppo_bc:K / ppo_ra:K arms of
tools/rl_experiment.py load package checkpoints/{fam}_v1_sK.zip +
.stats.json via src/policy.py, which REFUSES loudly BEFORE any
torch import on a missing/mismatched file (POLICY gate item).
The hyper record inside every .stats.json IS the documentation
(net [64,64] tanh; n_steps 256, batch 64, epochs 4, clip 0.2,
ent_coef 0, lr 3e-4, gamma 1.0, gae_lambda 0.95, 6144 decisions)
— verified identical to report §3.

## 2. The evaluation grids (class req #3/#7 numbers)
Entry-34 headline grid (report §5) — 20 arms x 5 stages x 2 runs,
100 rows/run (dirs out/rl_experiment_20261127_ppo_eval1/_2):
$ CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/rl_experiment.py \
    --arms inline,rule_based,weights,random:0,random:1,random:2,rl:0,rl:1,rl:2,\
rl_sarsa:0,rl_sarsa:1,rl_sarsa:2,ppo_init:0,ppo:0,ppo:1,ppo:2,ppo_g99:0,ppo_g99:1,ppo_l100:0,ppo_l100:1 \
    --seeds 0 --out out/<tag>
Entry-40 certified robustness grids + verdicts (report §6a–c):
$ bash tools/run_gates_e40.sh   # self-checks only
$ bash tools/run_grids_e40.sh   # g1-g5, e1/e2 pairs, e2v four; EACH grid TWICE
$ .venv-rl/bin/python3 tools/rl_e40_cert.py    # truth brackets BEFORE learned arms
$ .venv-rl/bin/python3 tools/rl_e40_report.py  # out/e40_report.json (H1-H4, honesty ceilings)
Entry-44 gap-fill grids (report §6a ra_c/g4b, §6d dwell):
$ bash tools/run_grids_e44.sh   # 44+16 rows per run, run twice, manifest out/e44_grid_dirs.txt
$ python3 -I tools/e44_report.py               # -> RESULTS_TABLES.md (pkg copy)

## 3. Figures (class req #3)
$ CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 viz/ppo_charts.py --eval out/<eval-dir>
      # ppo_training_reward.png, ppo_training_diagnostics.png,
      # ppo_eval_completion.png, ppo_hold_divert_b.png,
      # ppo_ablation_delayed_credit.png, ppo_resources.png
$ CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/e44_figures.py
      # e44_reward_ablation.png + e44_robustness.png (pkg copies;
      # --into defaults to this figures/ dir; RE-RENDERED for this
      # package and sha256-BYTE-IDENTICAL to the copies shipped:
      # c9f91a85…, 695761b8…)
Figures are VIEWS: every point is re-read from committed
CSV/JSON; an arm with no rows prints SKIPPED, never a drawn zero.

## 4. Report + page bound (class req #7)
$ python3 tools/e39_render_report.py --md deliverables/final_20261207/class_rl_report.md \
      --out deliverables/final_20261207/class_rl_report.pdf --font 11 --margin 1.0
# prints E39_RENDER_OK (5 pages @ 11.0pt / 1.00in, Letter) and
# ASSERTS 3-5 with TWO independent counters (weasyprint + pdfinfo).

## 5. Demonstration (class req #6) — playback, not control
The package demo/ dir carries the six accepted clips + stills +
source_manifest.json/md (every fact re-derived from ledger rows at
build time; every sha256 pinned). RE-VERIFY anywhere:
$ python3 -I tools/e41_demo_manifest.py --verify   # re-reads ledgers, re-hashes
Rebuild the abstract clips from committed run dirs (CPU):
$ CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/ppo_demo.py --eval out/<eval-dir>
The Isaac Sim clip plays the 2026-11-23 author-window recording;
re-rendering 3-D frames needs an Isaac GPU window (isaac/ scripts;
NOT re-run for this package — the clip + its caption-law audit
(HUD_AUDIT_OK 366) are the accepted artifacts). Every clip is
LEVEL-2 LEDGER-DRIVEN PLAYBACK; no artifact claims closed-loop.

## 6. Gates to run at final packaging (all re-executed 2026-12-07;
see DESIGN §12.12 for the battery + any SKIP-with-reason):
src/check.py, src/observe.py, src/run_mission.py, src/policy.py,
src/agent.py, src/uav.py, src/c2.py, src/comms.py, src/rollout.py,
src/llm_client.py, src/capability.py (-I system python, no args) +
tools/rl_experiment.py --self-check + tools/rl_train_check +
tools/rl_ppo.py --self-check (bare venv) +
pytest tests/ (system AND .venv-rl interpreters) +
tools/e40_* self-checks + tools/e44_report/e44_figures.
Every gate prints *_CHECK_OK with its item count or FAILS loudly;
the battery log lives at out/e44_gates_<stamp>.log in the repo.
