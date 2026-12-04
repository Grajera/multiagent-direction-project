#!/usr/bin/env bash
# e49 grid: the matched BOUNDED-DELEGATION grid, run TWICE.
# 12 cells = 3 comms conditions (e deep-outage-at-tasking / l late
# window / n NO outage — all x48's windows VERBATIM) x 3 authority
# arms (A centralized roe0 = x48 A0 bytes, B uav-delegated map = x48
# B bytes, C = B bytes + THREE agent grant records, roe 0)
# + 3 probes (x49_e_C + one knob: a grant that cannot buy capability /
# an expired work window / a pack that cannot pay the bill). No
# report/answer seams, no revoke knob, no tier-level grants — entry
# 49 isolates AGENT-level delegation against the same maps. Zero
# seeds (deterministic arms; no significance statistics anywhere).
# Run-2 is the DIGEST-IDENTITY apparatus proof (entry-44/46/47/48
# law): identical rows re-prove the instrument, they are NOT an
# independent sample, and the tables say so in those words.
# CPU only: CUDA_VISIBLE_DEVICES="" so nothing can touch a GPU;
# .venv-rl interpreter (matplotlib/torch home; run_mission needs no
# GPU anyway); Strata untouched; no HPC connection attempted.
set -u
cd "$(dirname "$0")/.."
export CUDA_VISIBLE_DEVICES=""
PY=.venv-rl/bin/python3

MAN=out/e49_grid_dirs.txt
: > "$MAN"
CELLS="x49_e_A x49_e_B x49_e_C \
x49_l_A x49_l_B x49_l_C \
x49_n_A x49_n_B x49_n_C \
x49_p_cap x49_p_exp x49_p_batt"

for RUN in 1 2; do
  for s in $CELLS; do
    out="out/e49_g1_run${RUN}/$s"
    $PY src/run_mission.py --scenario "$s" --out "$out" \
        > "out/e49_g1_run${RUN}_${s}.log" 2>&1 \
      || { echo "GRID_FAIL $s run$RUN"; exit 1; }
    echo "$out" >> "$MAN"
  done
done
N=$(wc -l < "$MAN")
if [ "$N" -ne 24 ]; then
  echo "GRID_SHRANKAGE: manifest has $N rows, want 24 (12 cells x 2)"
  exit 1
fi
echo "E49_GRID_OK $N rows (12 cells x 2 runs)"
python3 -I tools/e49_cert.py --manifest "$MAN"
