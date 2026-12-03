#!/bin/bash
# entry-44 FINAL robustness grids (DESIGN §12.12; class Task 2/3).
# The gap-fill cells the entry-35/36/37/40 certified grids never ran,
# in the entry-40 apparatus VERBATIM: BARE .venv-rl python (never -I),
# CUDA_VISIBLE_DEVICES="" before any torch import, CPU-only, every
# grid run TWICE (run-1 feeds the stats, run-2 is the digest-identity
# apparatus proof), zero-RNG sim, policy seeds named explicitly.
# NOTHING here retrains, mutates a battery pair, or touches a pinned
# scenario: the checkpoints are FIXED files; the probe scenarios are
# one-knob copies labeled NOT-benchmark.
cd "$(dirname "$0")/.."
MAN=out/e44_grid_dirs.txt
: > "$MAN"

FOUR_ARMS="rule_based,feas,ppo:0,ppo:1,ppo:2,ppo:3,ppo:4,ppo:5,ppo:6,ppo:7,ppo:8,ppo:9,ppo_bc:0,ppo_bc:1,ppo_bc:2,ppo_bc:3,ppo_bc:4,ppo_bc:5,ppo_bc:6,ppo_bc:7,ppo_bc:8,ppo_bc:9"
PROBE_ARMS="rule_based,feas,ppo:0,ppo:1,ppo:2,ppo_bc:0,ppo_bc:1,ppo_bc:2"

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
  # G-1 COMMS DISRUPTION x BATTERY-AWARE ARMS — the never-run cells:
  # ra_c = stage c (uplink_cut 0..75 + rover_a hello_s 40 = STALE fixes)
  #   with the battery channel ON (the only lawful home for feas/ppo_bc
  #   under a comms cut); g4b = battery-visible low-pack (140 Wh) twin
  #   of g4. rule/ppo rows ride e40_g1/g2 (blind twins); THIS grid is
  #   the matched 4-arm fill, same seeds 0-9.
  runexp "e44_g1_run$k" "rl_coord_ra_c,rl_coord_g4b" "$FOUR_ARMS"
  # G-2 CONFIRM-DWELL SENSITIVITY PROBE — one knob (lock_secs 40 ->
  # 20/60) from e2 baseline (150,150); answers the class question
  # "does the 40 s simulated law change the conclusions?" The lock-40
  # comparison rows ride e40_g3's committed (150,150) cells.
  runexp "e44_g2_run$k" "rl_coord_e2_l20,rl_coord_e2_l60" "$PROBE_ARMS"
done
cat "$MAN"
if [ "$fails" -ne 0 ]; then
  echo "GRID_RUNS_FAILED ($fails grid command(s) errored)"
  exit 1
fi
echo "GRID_RUNS_DONE -> manifest out/e44_grid_dirs.txt"
