#!/bin/bash
# entry-37 grids (DESIGN §12.9.15 part 5 — PRE-DECLARED; every grid
# runs TWICE, digest-identity law; five gates every row; the battery
# PAIR is the only mutated field, pinned per row from the dumped
# scenario.json). CPU-only: CUDA_VISIBLE_DEVICES="" before the venv
# python imports torch.
cd "$(dirname "$0")/.."
ARMS_A="inline,rule_based,weights,random:0,random:1,random:2,fixed_a,fixed_b,feas,ppo:0,ppo:1,ppo:2,ppo_ra:0,ppo_ra:1,ppo_ra:2,ppo_ev:0,ppo_ev:1,ppo_ev:2,ppo_init:0,ppo_bc:0,ppo_bc:1,ppo_bc:2,ppo_bh:0,ppo_bh:1,ppo_bh:2"
PAIRS_A="55_135,135_55,72_110,110_72,150_150,60_70"
ARMS_B="ppo_bc:0,ppo_bc:1,ppo_bc:2,ppo_bh:0,ppo_bh:1,ppo_bh:2,feas,fixed_a,fixed_b"
PACKS_B="150,120,100,90,86,84,82,80,78,75,70,60,40"
ARMS_C="inline,random:0,ppo_bh:0,ppo_bh:1,ppo_bh:2,fixed_a,fixed_b"
PAIRS_C="55_135,135_55,60_70"
MAN=out/e37_grid_dirs.txt
: > "$MAN"
runcmd () {
  local run=$1; shift
  CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 \
    tools/rl_budget_sweep.py "$@" 2>&1 \
    | tee "out/e37_grid_${run}.log"
  # the tool prints its out dir on the OK line; capture it
  dir=$(grep -oE "out/rl_budget_sweep_[^ ]+" "out/e37_grid_${run}.log" \
        | tail -1)
  echo "$run $dir" >> "$MAN"
}
runcmd A1 --stages rl_coord_e2  --pairs "$PAIRS_A" --arms "$ARMS_A"
runcmd A2 --stages rl_coord_e2  --pairs "$PAIRS_A" --arms "$ARMS_A"
runcmd B1 --stages rl_coord_e1  --agent rover_a --budgets "$PACKS_B" --arms "$ARMS_B"
runcmd B2 --stages rl_coord_e1  --agent rover_a --budgets "$PACKS_B" --arms "$ARMS_B"
runcmd C1 --stages rl_coord_e2h --pairs "$PAIRS_C" --arms "$ARMS_C"
runcmd C2 --stages rl_coord_e2h --pairs "$PAIRS_C" --arms "$ARMS_C"
cat "$MAN"
