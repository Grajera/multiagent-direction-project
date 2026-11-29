#!/bin/bash
# entry-37 figures + auditor, with the committed grid dirs pinned in
# out/e37_grid_dirs.txt (the six run dirs, in A1 A2 B1 B2 C1 C2
# order). CPU-only.
cd "$(dirname "$0")/.."
A1=$(sed -n 1p out/e37_grid_dirs.txt | cut -d' ' -f2)
A2=$(sed -n 2p out/e37_grid_dirs.txt | cut -d' ' -f2)
B1=$(sed -n 3p out/e37_grid_dirs.txt | cut -d' ' -f2)
B2=$(sed -n 4p out/e37_grid_dirs.txt | cut -d' ' -f2)
C1=$(sed -n 5p out/e37_grid_dirs.txt | cut -d' ' -f2)
C2=$(sed -n 6p out/e37_grid_dirs.txt | cut -d' ' -f2)
OLD1=out/rl_budget_sweep_b150_120_100_90_86_84_82_80_78_75_70_60_40_20261128_181319
OLD2=out/rl_budget_sweep_b150_120_100_90_86_84_82_80_78_75_70_60_40_20261128_181556
CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/rl_e37_figures.py \
  --gridA "$A1" "$A2" --gridB "$B1" "$B2" --gridC "$C1" "$C2" \
  --old "$OLD1" "$OLD2"
echo "--- figcheck"
CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/rl_e37_figcheck.py \
  --gridA "$A1" "$A2" --gridB "$B1" "$B2" --gridC "$C1" "$C2" \
  --old "$OLD1" "$OLD2"
