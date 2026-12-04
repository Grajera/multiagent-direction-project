#!/usr/bin/env bash
# e48 grid: the matched AUTHORITY grid, run TWICE.
# 18 cells = 3 comms conditions (e deep-outage-at-tasking / l late
# window / n NO outage) x 6 authority arrangements (A centralized +
# ask rung, A0 centralized + orders-only fallback, B the shipped
# delegated map, C = B's map with rover leeway rung 2, D bounded
# delegation window, D2 = D + revoke law). No report/answer seams
# (entry-47/46 keep those axes; the parser guard refuses them), the
# coordinator is the INLINE shipped law everywhere, zero seeds
# (deterministic arms carry no seed variance to census — no
# significance statistics anywhere).
# Run-2 is the DIGEST-IDENTITY apparatus proof (entry-44/46/47 law):
# identical rows re-prove the instrument, they are NOT an
# independent sample, and the tables say so in those words.
# CPU only: CUDA_VISIBLE_DEVICES="" so nothing can touch a GPU;
# .venv-rl interpreter (matplotlib/torch home; run_mission needs no
# GPU anyway); Strata untouched.
set -u
cd "$(dirname "$0")/.."
export CUDA_VISIBLE_DEVICES=""
PY=.venv-rl/bin/python3

MAN=out/e48_grid_dirs.txt
: > "$MAN"
CELLS="x48_e_A x48_e_A0 x48_e_B x48_e_C x48_e_D x48_e_D2 \
x48_l_A x48_l_A0 x48_l_B x48_l_C x48_l_D x48_l_D2 \
x48_n_A x48_n_A0 x48_n_B x48_n_C x48_n_D x48_n_D2"

for RUN in 1 2; do
  for s in $CELLS; do
    out="out/e48_g1_run${RUN}/$s"
    $PY src/run_mission.py --scenario "$s" --out "$out" \
        > "out/e48_g1_run${RUN}_${s}.log" 2>&1 \
      || { echo "GRID_FAIL $s run$RUN"; exit 1; }
    echo "$out" >> "$MAN"
  done
done
N=$(wc -l < "$MAN")
if [ "$N" -ne 36 ]; then
  echo "GRID_SHRANKAGE: manifest has $N rows, want 36 (18 cells x 2)"
  exit 1
fi
echo "E48_GRID_OK $N rows (18 cells x 2 runs)"
python3 -I tools/e48_cert.py --manifest "$MAN"
