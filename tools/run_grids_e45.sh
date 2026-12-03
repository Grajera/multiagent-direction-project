#!/bin/bash
# entry-45 PPO-generalization grid (DESIGN §12.13).
# The held-out SAR stage (rl_coord_e45) + its two ONE-KNOB pack twins
# (la: near hand 65 Wh; lb: far hand 65 Wh) x the matched arm set:
#   inline       the shipped in-sim uav law (the rule the sim itself runs)
#   rule_based   hand-held replay of that law (entry-35 apparatus)
#   feas         hand-held feasibility heuristic (FEAS_BILL 85.0,
#                the committed §12.9.15 number)
#   fixed_a/fixed_b  literal-always-pick arms: the bracket that
#                attributes outcome to the CHOICE, not to the policy
#   ppo:0..9     the frozen standard family (blind: battery channel
#                changes none of its numbers)
#   ppo_bc:0..9  the frozen battery-conditioned family
# NOTHING here retrains anything: the checkpoints are FIXED files read
# from tools/checkpoints/; seeds are TRAINING seeds, matched across
# families; zero-RNG sim. Every grid run TWICE (run-1 feeds the stats,
# run-2 is the digest-identity apparatus proof, row-for-row).
# BARE .venv-rl python (never -I: matplotlib/torch live there),
# CUDA_VISIBLE_DEVICES="" before any torch import, CPU-only.
cd "$(dirname "$0")/.."
MAN=out/e45_grid_dirs.txt
: > "$MAN"

ARMS="inline,rule_based,feas,fixed_a,fixed_b,\
ppo:0,ppo:1,ppo:2,ppo:3,ppo:4,ppo:5,ppo:6,ppo:7,ppo:8,ppo:9,\
ppo_bc:0,ppo_bc:1,ppo_bc:2,ppo_bc:3,ppo_bc:4,ppo_bc:5,ppo_bc:6,ppo_bc:7,ppo_bc:8,ppo_bc:9"

fails=0
runexp () {           # $1 tag  $2 scenarios  $3 arms
  local tag=$1; shift
  CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/rl_experiment.py \
    --scenarios "$1" --arms "$2" --seeds 0 --out "out/${tag}" \
    > "out/${tag}.log" 2>&1
  local rc=$?
  echo "$tag out/$tag" >> "$MAN"
  if [ "$rc" -ne 0 ]; then echo "grid $tag FAILED rc=$rc (log out/${tag}.log)"; fails=$((fails+1)); fi
  echo "grid $tag rc=$rc (dir out/$tag)"
}

for k in 1 2; do
  # THE generalization grid: benchmark geometry + near-hand-low twin +
  # far-hand-low twin, same 25 arms, same seeds, run twice.
  runexp "e45_g1_run$k" "rl_coord_e45,rl_coord_e45_la,rl_coord_e45_lb" "$ARMS"
done
cat "$MAN"
if [ "$fails" -ne 0 ]; then
  echo "GRID_RUNS_FAILED ($fails grid command(s) errored)"
  exit 1
fi
echo "GRID_RUNS_DONE -> manifest out/e45_grid_dirs.txt"
