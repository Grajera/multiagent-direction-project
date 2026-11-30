# Reproduction — how every number in the report was produced
Short menu; the AUTHORITATIVE inventory (all gates, all flags) is
`RUN.md` STAGE-C block of the repo (git: direction-2-agent-sim).

## Environment (CPU-only; GPU never used)
Python 3.14; venv `.venv-rl` created WITH system site-packages and
run BARE (never `-I` — `-I` kills --system-site-packages and
torch/sb3 vanish; proven by ImportError mid-replay, entry-38 audit).
PINNED: stable-baselines3 + sb3-contrib 2.9.2, gymnasium 1.4.0,
numpy 2.5.3, matplotlib 3.11.2, imageio-ffmpeg 0.8.2, torch 2.14.0
(system-site); `CUDA_VISIBLE_DEVICES=""` set before torch imports.

## Train / eval / figures / video (report §4, §5, §7)
$ .venv-rl/bin/python3 tools/rl_ppo.py --self-check    # PPO_TRAIN_CHECK_OK (20)
$ .venv-rl/bin/python3 tools/rl_ppo.py --seed K [--algo ppo_g99|ppo_l100|ppo_init]
$ .venv-rl/bin/python3 tools/rl_experiment.py --arms <§5 arms> --seeds 0,1,2
$ .venv-rl/bin/python3 viz/ppo_charts.py --eval out/<dir>   # §7 figures
$ .venv-rl/bin/python3 tools/ppo_demo.py --eval out/<dir>   # §7 video

The trained models in this package (checkpoints/ppo_v1_s{0,1,2}.zip
+ .stats.json) are EXACTLY the committed repo files (byte-checked
at packaging; sha256 in CHECKSUMS.sha256). `rl_experiment --arms
ppo:0/1/2` loads them through src/policy.py, which REFUSES loudly
BEFORE any torch import if a file is missing or mismatched. The
.stats.json sidecar carries the normalization stats as plain JSON
arithmetic + the FULL hyper/origin record (machine-checkable
against report §4).

## This package's PDF
$ python3 tools/e39_render_report.py --font 11 --margin 1.0
(system python: markdown + weasyprint 70.0; asserts the 3–5 page
bound; page count measured by TWO independent counters)

## Baselines needing no training
rule_based/weights/random/ppo_init arms run inside the same
rl_experiment command; qlearn/SARSA checkpoints are the committed
entry-31/32 families (repo tools/checkpoints/).
