#!/bin/bash
# entry-40 grids (DESIGN §12.9.18 PART 4 — PRE-DECLARED, frozen;
# every grid runs TWICE, digest-identity law — RUN-1 feeds the
# stats, RUN-2 is the apparatus proof and NEVER a replicate; FIVE
# GATES every row; battery pair/knob is the ONLY mutated field,
# pinned per row from the DUMPED scenario.json — the entry-35/36/37
# apparatus). CPU-only: CUDA_VISIBLE_DEVICES="" before the venv
# python imports torch; BARE .venv-rl python (the ppo arms import
# torch lazily — entry-38's reproduce-law correction stands: bare
# python CANNOT replay ppo arms). Pair grids and counts come from
# tools/rl_e40_cert.py's registry so design and run cannot drift;
# the report tool RE-DERIVES every count from the committed rows
# (the entry-37 label-vs-enumeration lesson).
cd "$(dirname "$0")/.."
MAN=out/e40_grid_dirs.txt
: > "$MAN"

G12_ARMS="inline,rule_based,weights,random:0,ppo_init:0,ppo:0,ppo:1,ppo:2,ppo:3,ppo:4,ppo:5,ppo:6,ppo:7,ppo:8,ppo:9"
X_ARMS="feas,fixed_a,fixed_b,rule_based,random:0,ppo_init:0,ppo:0,ppo:1,ppo:2,ppo:3,ppo:4,ppo:5,ppo:6,ppo:7,ppo:8,ppo:9,ppo_bc:0,ppo_bc:1,ppo_bc:2,ppo_bc:3,ppo_bc:4,ppo_bc:5,ppo_bc:6,ppo_bc:7,ppo_bc:8,ppo_bc:9,ppo_bh:0,ppo_bh:1,ppo_bh:2"
G4_ARMS="feas,fixed_a,fixed_b,ppo:0,ppo:1,ppo:2,ppo:3,ppo:4,ppo:5,ppo:6,ppo:7,ppo:8,ppo:9,ppo_bc:0,ppo_bc:1,ppo_bc:2,ppo_bc:3,ppo_bc:4,ppo_bc:5,ppo_bc:6,ppo_bc:7,ppo_bc:8,ppo_bc:9,ppo_bh:0,ppo_bh:1,ppo_bh:2"
E2_PAIRS=$(python3 -I -c "import sys; sys.path.insert(0,'tools'); import rl_e40_cert as C; print(C.pair_list(C.E2_PAIRS))")
E1_PACKS=$(python3 -I -c "import sys; sys.path.insert(0,'tools'); import rl_e40_cert as C; print(','.join(map(str,C.E1_PACKS)))")

fails=0
runexp () {           # $1 tag  $2 scenarios
  local tag=$1; shift
  CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/rl_experiment.py \
    --scenarios "$1" --arms "$2" --seeds 0 --out "out/${tag}" \
    > "out/${tag}.log" 2>&1
  local rc=$?
  echo "$tag out/$tag" >> "$MAN"
  if [ "$rc" -ne 0 ]; then echo "grid $tag FAILED rc=$rc"; fails=$((fails+1)); fi
  echo "grid $tag rc=$rc (dir out/$tag)"
}
runsweep () {         # $1 tag; rest = sweep args
  local tag=$1; shift
  CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/rl_budget_sweep.py \
    "$@" > "out/${tag}.log" 2>&1
  local rc=$? dir
  dir=$(grep -oE "out/rl_budget_sweep_[^ ]+" "out/${tag}.log" | tail -1)
  if [ "$rc" -ne 0 ] || [ -z "$dir" ]; then
    echo "grid $tag FAILED rc=$rc (log out/${tag}.log)"; fails=$((fails+1)); return
  fi
  echo "$tag $dir" >> "$MAN"
  echo "grid $tag OK -> $dir"
}

for k in 1 2; do
  # GRID-1 the original benchmark (H1 pairing) + GRID-2 transfer
  runexp "e40_g1_run$k" "rl_coord_a,rl_coord_b,rl_coord_c,rl_coord_h1,rl_coord_h2" "$G12_ARMS"
  runexp "e40_g2_run$k" "rl_coord_g1,rl_coord_g2,rl_coord_g3,rl_coord_g4,rl_coord_g5" "$G12_ARMS"
  # GRID-3 the committed crossover numerals at ten seeds (H2/H4)
  runsweep "e40_g3_run$k" --stages rl_coord_e2 --pairs "$E2_PAIRS" --arms "$X_ARMS"
  # GRID-4 the e1 cliff choice columns for the NEW seeds (old rows ride committed evidence)
  runsweep "e40_g4_run$k" --stages rl_coord_e1 --agent rover_a --budgets "$E1_PACKS" --arms "$G4_ARMS"
  # GRID-5 GENERALIZATION — the e2v family (the new primary)
  for s in rl_coord_e2v_e60 rl_coord_e2v_e100 rl_coord_e2v_d180 rl_coord_e2v_d300; do
    PS=$(python3 -I -c "import sys; sys.path.insert(0,'tools'); import rl_e40_cert as C; print(C.pair_list(C.E2V_PAIRS['$s']))")
    runsweep "e40_g5_${s#rl_coord_}_run$k" --stages "$s" --pairs "$PS" --arms "$X_ARMS"
  done
done
cat "$MAN"
if [ "$fails" -ne 0 ]; then
  echo "GRID_RUNS_FAILED ($fails grid command(s) errored)"
  exit 1
fi
echo "GRID_RUNS_DONE -> manifest out/e40_grid_dirs.txt"
