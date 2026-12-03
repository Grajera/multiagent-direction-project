#!/bin/bash
#SBATCH -J e42-arms
#SBATCH -p debug
#SBATCH -N 1
#SBATCH -n 12
#SBATCH --gres=gpu:1
#SBATCH --mem=16G
#SBATCH -t 02:00:00
#SBATCH -o /home/mgrajera/e42_logs/arms_%x_%j.out
# entry 42 MISSION job: THREE independent llama-server processes (one
# per model worker — the brief's "three independently running
# instances"), then the real all-LLM SAR mission + the hybrid arm
# INSIDE this same allocation (the sim's endpoints are 127.0.0.1 in
# the yaml, so "runs within one HPC allocation" is the endpoint
# switch working as designed, zero code change).
# run_step gates EVERY step on its own rc AND verdict token — a dead
# server or a red gate can never be laundered into the artifact set
# (the 41c window law, ported to the HPC).
set -u
E42=/home/mgrajera/e42
REPO=$E42/repo
M=$E42/model/Qwen3-4B-Instruct-2507-Q4_K_M.gguf
STAMP=$(date +%Y%m%d_%H%M%S)
ART=$E42/runs/$STAMP
mkdir -p "$ART"
source /home/software/miniforge3/etc/profile.d/conda.sh
set +u          # conda's activate.d scripts violate set -u (job 1792)
conda activate "$E42/env"
set -u

PIDS=""
cleanup() { for p in $PIDS; do kill $p 2>/dev/null; done; }
trap cleanup EXIT

run_step() { name=$1; tok=$2; shift 2; "$@" >> "$ART/$name.log" 2>&1; rc=$?; echo "RC=$rc $name" | tee -a "$ART/$name.log"; if [ $rc -ne 0 ] || ! grep -q "$tok" "$ART/$name.log"; then echo "E42_ARMS_FAILED at $name (rc=$rc, token $tok)"; exit 1; fi; }

# ---- 3 independent servers: separate process, separate port, same
# verified GGUF; ctx 8192 > production prompts; full GPU offload ----
for port in 8001 8002 8003; do
  "$E42/llama.cpp/build/bin/llama-server" -m "$M" --port $port \
      --ctx-size 8192 --n-gpu-layers 99 -np 4 \
      > "$ART/server_$port.log" 2>&1 &
  PIDS="$PIDS $!"
done
for port in 8001 8002 8003; do
  ready=0
  for i in $(seq 1 90); do
    curl -sf http://127.0.0.1:$port/health >/dev/null && { ready=1; break; }
    sleep 2
  done
  [ $ready -eq 1 ] || { echo "E42_ARMS_FAILED: server :$port never healthy"; exit 1; }
  echo "server :$port healthy (pid alive: $(pgrep -fc "port $port"))"
done
echo "THREE_SERVERS_UP"
# RUNTIME GPU EVIDENCE printed INSIDE the allocation, every run — the
# accounting audit (2026-12-03, deliverables/entry42_hpc/audit_20261203.md)
# found THIS cluster's sacct ReqTRES/AllocTRES never show gres even
# when the request is tracked live (squeue %b shows gres/gpu:1), so
# GPU use can ONLY be proven by the job's own runtime samples:
# device state + which PIDs hold VRAM (the three servers' own).
nvidia-smi --query-gpu=name,memory.used,memory.total,utilization.gpu --format=csv
nvidia-smi --query-compute-apps=pid,used_gpu_memory --format=csv

# ---- benchmark: one, then two, then three instances (brief order) ----
run_step bench_1_2_3 BENCH_OK python3 -I "$REPO/tools/hpc/bench.py" \
  --out "$ART/bench.json"
cp "$ART/bench.json" "$REPO/bench.json" 2>/dev/null

# ---- the real missions, sim unchanged, endpoints from the yaml —
# GUARDED by the job-1802 lesson, READ from its run log not assumed:
# the x42 body is the CLASS terrain map and world.py's shipped default
# asset paths are PhDMachine-local (/home/michael/... — compute nodes
# have no such tree: FileNotFoundError on terrain_heights.npy).
# Re-running the arms here with the asset absent just re-pays a GPU
# allocation to die at a KNOWN landmine (the audit's "fix, don't
# retry"). The guard ASKS the loaded code where the world lives and
# checks those files EXIST here; if they do not, the job ENDS CLEAN
# after the bench (which is real GPU inference either way) and points
# at the measured green path: serve_hold.slurm + ssh tunnel, SAME
# x42 yamls, SAME 127.0.0.1:800X endpoints, zero sim-code change.
# (This guard names exactly the x42-class body it protects: the
# shipped default world IS what those arms load. A planted map sets
# world.empty: true — src/rollout.py takes World.empty() and never
# touches these assets — so a future x43 in-allocation job must check
# the SCENARIO's own world block instead, not these constants. An
# import failure counts as BLOCKED, never as "run and find out".)
cd "$REPO"
ASSETS=$(/home/mgrajera/e42/env/bin/python -c \
  "import sys; sys.path.insert(0,'src'); import world; print(world.TERRAIN_NPY, world.GEOM_NPZ)" \
  2>/dev/null)   # env python WITHOUT -I: trusted repo code (the documented split)
blocked=0
[ -n "$ASSETS" ] || blocked=1
for p in $ASSETS; do [ -f "$p" ] || blocked=1; done
if [ $blocked -eq 1 ]; then
  echo "E42_ARMS_SIM_BLOCKED on $(hostname): world.py's shipped world-asset paths are absent here (job-1802 class). The BENCH above ran real inference; run the x42 missions LOCALLY against servers held by serve_hold.slurm through the ssh tunnel (same yamls, same endpoints)."
  du -sh "$ART"
  echo "ARTIFACTS_AT $ART"
  exit 0
fi
# llm arm runs stdlib-only (the sim core's zero-dep law) under -I;
# the HYBRID arm imports torch+sb3 (conda env site-packages) — and
# today's local lesson says isolated mode can strip env
# site-packages (it did for the venv on PhDMachine), so the heavy
# arm runs WITHOUT -I. Trusted repo code either way.
run_step arm_x42_llm E42_RUN_OK python3 -I tools/e42_run.py --scenario x42_llm
run_step arm_x42_hybrid E42_RUN_OK python3 tools/e42_run.py --scenario x42_hybrid

# ---- artifact set: the FULL run dirs (six ledgers + scenario.json
# with replay rows + llm_decisions.jsonl + hybrid_rows.jsonl) ----
mkdir -p "$ART/runs"
cp -r "$REPO"/out/x42_llm_* "$REPO"/out/x42_hybrid_* "$ART/runs/"
du -sh "$ART"
nvidia-smi --query-gpu=name,memory.used --format=csv >> "$ART/final_state.txt"
echo "ARTIFACTS_AT $ART"
echo "E42_ARMS_OK"
