#!/usr/bin/env bash
# e50 grid: the entry-50 matched communication-decision grid, run
# TWICE. 16 offline cells = 4 maps x {A(no knob = automatic),
# auto_report, selective_report 130 (UNCHANGED B130 baseline),
# silent_report}; the llm arms (C reused, D live) NEVER appear here —
# a live-endpoint config offline would crash at the first consult,
# and a REPLAY config would silently re-author history (entry-46
# law: replay confirms a run, never authors one).
# Coordinator = the INLINE shipped law on every cell; deterministic
# report arms carry no seed variance (entry-47 stage law inherited).
# Run-2 is the DIGEST-IDENTITY apparatus proof (entry-44/46 law):
# identical rows re-prove the instrument, they are NOT an
# independent sample, and the tables say so in those words.
# CPU only (.venv-rl never -I; CUDA_VISIBLE_DEVICES="" so nothing can
# touch a GPU; Strata — this box's serving GPU — NEVER touched).
set -u
cd "$(dirname "$0")/.."
export CUDA_VISIBLE_DEVICES=""
PY=.venv-rl/bin/python3

MAPS="x50_c x50_f x50_sn x50_sf"
MAN=out/e50_grid_dirs.txt
: > "$MAN"

for RUN in 1 2; do
  for m in $MAPS; do
    for a in "" _auto _B130 _silent; do
      s="$m$a"
      out="out/e50_g1_run${RUN}/$s"
      $PY src/run_mission.py --scenario "$s" --out "$out" \
          > "out/e50_g1_run${RUN}_${s}.log" 2>&1 \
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
echo "E50_GRID_OK $N rows (16 cells x 2 runs)"
