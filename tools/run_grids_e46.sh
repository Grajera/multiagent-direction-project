#!/bin/bash
# entry-46 independent-specialist grid (DESIGN §12.14).
# THE PHYSICS LEG of the entry-46 comparison matrix: the x46 hidden-
# channel family (coordinator has NO battery beacon) x its three
# executor-seam twins. Arms, and the exclusion law honored:
#   inline         the shipped in-sim uav tasker (constant behaviour)
#   rule_based     hand-held replay of that law (entry-35 apparatus)
#   fixed_a/fixed_b  literal-always-pick brackets: attribute outcome
#                  to the CHOICE, not to the policy
#   ppo:0..9       the frozen blind family (its vector never carried
#                  the battery number anyway — e45 law; UNAFFECTED by
#                  the channel going dark, re-confirmed here)
#   feas / ppo_bc  EXCLUDED from the WHOLE x46 family by law: these
#                  arms READ the HELLO battery level, and this map
#                  turns that channel OFF. An arm that reads a
#                  channel that does not exist is not a baseline, it
#                  is a phantom (entry-35 pair law; the exclusion is
#                  stated here AND in the report, never silent).
# NOTHING retrains: checkpoints are FIXED files read from
# tools/checkpoints/, seeds are TRAINING seeds, zero-RNG sim. Every
# grid runs TWICE (run-1 feeds the tables, run-2 is the digest-
# identity apparatus proof, row-for-row — NOT an independent sample).
# BARE .venv-rl python (never -I: torch lives there),
# CUDA_VISIBLE_DEVICES="" before any torch import, CPU-only; Strata
# (this session's own serving GPU) is NEVER touched.
cd "$(dirname "$0")/.."
MAN=out/e46_grid_dirs.txt
: > "$MAN"

BASE_ARMS="inline,rule_based,fixed_a,fixed_b"
PPO="ppo:0,ppo:1,ppo:2,ppo:3,ppo:4,ppo:5,ppo:6,ppo:7,ppo:8,ppo:9"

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
  # g1: hidden-channel physics family (no seam knob): does the e45
  #     measured death RE-DERIVE with the coordinator blind to packs?
  runexp "e46_g1_run$k" "x46,x46_la,x46_lb" "$BASE_ARMS,$PPO"
  # g2: same maps with the HAND'S OWN VOICE (feas_answer executor
  #     seam = the rule ablation every llm arm is measured against):
  #     does a hand refusing an unaffordable job replace the death?
  runexp "e46_g2_run$k" "x46_fa,x46_la_fa,x46_lb_fa" "$BASE_ARMS,$PPO"
done
cat "$MAN"
if [ "$fails" -ne 0 ]; then
  echo "GRID_RUNS_FAILED ($fails grid command(s) errored)"
  exit 1
fi
echo "GRID_RUNS_DONE -> manifest out/e46_grid_dirs.txt"
