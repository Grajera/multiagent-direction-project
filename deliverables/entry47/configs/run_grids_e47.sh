#!/usr/bin/env bash
# e47 grids: the matched communication-decision grid, run TWICE.
# 16 cells = 4 maps x {A(no knob), auto_report, selective_report 130,
# silent_report}; coordinator = the INLINE shipped law on every cell
# (one reasoning layer at a time — the ppo/feas coordinator arms are
# deliberately absent: they would stack a second decision-maker onto
# the entry-45/46 axis, and the deterministic report arms carry no
# seed variance to census).
# Run-2 is the DIGEST-IDENTITY apparatus proof (entry-44/46 law):
# identical rows re-prove the instrument, they are NOT an
# independent sample, and the tables say so in those words.
# CPU only (.venv-rl never -I; CUDA_VISIBLE_DEVICES="" so nothing can
# touch a GPU; Strata untouched).
set -u
cd "$(dirname "$0")/.."
export CUDA_VISIBLE_DEVICES=""
PY=.venv-rl/bin/python3

MAPS="x47_c x47_f x47_sn x47_sf"
# A = base map, NO knob. (First version used ARMS=" _auto ..." —
# word-splitting silently DROPPED the empty A arm and the first grid
# covered 24/32 cells; the manifest row-count below is now the guard
# against exactly that class of silent shrinkage.)
MAN=out/e47_grid_dirs.txt
: > "$MAN"

for RUN in 1 2; do
  for m in $MAPS; do
    for a in "" _auto _B130 _silent; do
      s="$m$a"
      out="out/e47_g1_run${RUN}/$s"
      $PY src/run_mission.py --scenario "$s" --out "$out" \
          > "out/e47_g1_run${RUN}_${s}.log" 2>&1 \
        || { echo "GRID_FAIL $s run$RUN"; exit 1; }
      echo "$out" >> "$MAN"
    done
  done
done
N=$(wc -l < "$MAN")
if [ "$N" -ne 32 ]; then
  echo "GRID_SHRANKAGE: manifest has $N rows, want 32 (16 cells x 2)"
  exit 1
fi
echo "E47_GRID_OK $N rows (16 cells x 2 runs)"
python3 -I tools/e47_cert.py --manifest "$MAN"
