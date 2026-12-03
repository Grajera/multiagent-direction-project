#!/bin/bash
#SBATCH -J e42-arms
#SBATCH -p debug
#SBATCH -N 1
#SBATCH -n 12
#SBATCH --gres=gpu:1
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

# ---- benchmark: one, then two, then three instances (brief order) ----
run_step bench_1_2_3 BENCH_OK python3 -I "$REPO/tools/hpc/bench.py" \
  --out "$ART/bench.json"
cp "$ART/bench.json" "$REPO/bench.json" 2>/dev/null

# ---- the real missions, sim unchanged, endpoints from the yaml ----
cd "$REPO"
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
