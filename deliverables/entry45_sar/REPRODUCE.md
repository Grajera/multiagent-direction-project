# Entry 45 — reproduction commands (every one executed once in-commit; the tokens it prints)

All from the repo root. The venv `.venv-rl` holds torch/matplotlib/
sb3 — tools that import them MUST run with BARE venv python, NEVER
`python3 -I` (the `-I` strips venv site — entry 44's phantom-
interpreter law). Pure-stdlib tools (`rl_e45_cert.py`,
`rl_e45_timeline.py`, `rl_e45_tables.py`) run under `python3 -I`.
Every learned arm is CPU-only (`CUDA_VISIBLE_DEVICES=""` before any
torch import). No command here trains anything.

```bash
# 0) bracket scan — the fixed-arm control rows on the parent
#    (measures the near/far hand bills BEFORE any learned arm runs)
CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/rl_experiment.py \
  --scenarios rl_coord_e45 --arms fixed_a,fixed_b --seeds 0 \
  --out out/e45_scan1                      # -> RL_EXPERIMENT_OK

# 1) the benchmark grid, TWICE (run-2 = digest-identity apparatus)
bash tools/run_grids_e45.sh                # -> GRID_RUNS_DONE,
                                           # RL_EXPERIMENT_OK x2 (75 rows each)

# 2) certification (twin law + identity + gates + bills + physics law)
python3 -I tools/rl_e45_cert.py --self-check      # -> E45_CERT_SELFCHECK
python3 -I tools/rl_e45_cert.py \
  --manifest out/e45_grid_dirs.txt        # -> E45_TWIN_OK, E45_GRID_IDENTITY,
                                          #    E45_CERT_OK, writes out/e45_cert_facts.json

# 3) the report tables (reads run1+run2+cert facts; deterministic)
python3 -I tools/rl_e45_tables.py out/e45_g1_run1 out/e45_g1_run2 \
  > deliverables/entry45_sar/tables.md

# 4) decision timelines (ledgers only, no re-simulation)
for r in rl_coord_e45/rule_based rl_coord_e45/ppo_0 \
     rl_coord_e45_la/rule_based rl_coord_e45_la/ppo_0 \
     rl_coord_e45_lb/rule_based rl_coord_e45_lb/feas; do
  python3 -I tools/rl_e45_timeline.py \
    out/e45_g1_run1/runs/$r \
    > deliverables/entry45_sar/timelines/timeline_${r//\//_}.md
done

# 5) figures (venv bare python; re-render once and sha256-compare —
#    committed: e45_1 6089401d.., e45_2 efb728d8.., byte-identical
#    across re-renders)
CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/e45_figures.py

# 6) replay demo clips + stills (CPU; ppo_demo.py = entry-34 pipeline)
CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/ppo_demo.py \
  --rule out/e45_g1_run1/runs/rl_coord_e45/rule_based \
  --ppo  out/e45_g1_run1/runs/rl_coord_e45/ppo_0 \
  --stage rl_coord_e45 \
  --out deliverables/entry45_sar/demo/e45_parent_rule_vs_ppo0.mp4
CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/ppo_demo.py \
  --rule out/e45_g1_run1/runs/rl_coord_e45_la/rule_based \
  --ppo  out/e45_g1_run1/runs/rl_coord_e45_la/ppo_0 \
  --stage rl_coord_e45_la \
  --out deliverables/entry45_sar/demo/e45_la_rule_vs_ppo0.mp4
#   (both print PPO_DEMO_OK; demo/manifest.json pins every sha256)

# 7) apparatus regression gates
python3 -I tools/rl_experiment.py --self-check   # -> RL_EXPERIMENT_CHECK_OK
python3 -I isaac/replay_law.py --self-check      # -> REPLAY_LAW_CHECK_OK
.venv-rl/bin/python3 -m pytest tests/ -q         # -> full suite green
```

Interpreting: the grid's per-row `gates` block (5 sim gates + policy
identity + the DETERMINISM re-run) is re-read from the committed
`results.json` by `rl_e45_cert.py`; the cert tool ALSO re-derives the
twin flat-value diff from the YAMLs, so a silently-edited twin fails
the gate, not the reader.

Pinned numbers a re-run must reproduce (run-1 == run-2 row digests):
near bill 81.70 Wh, far bill 87.66 Wh; `la/fixed_a` death at push
billed 64.14/80 (SHUTDOWN t=143); `lb/fixed_b` death at 58.45/80
(SHUTDOWN t=233); completions 200.0 (near pick) / 290.0 (far pick);
ORDER flush t=100.0, deliver 100.517; `ppo` pick = rover_a on all 30
cells; `ppo_bc` parent split 4@200/6@290.
