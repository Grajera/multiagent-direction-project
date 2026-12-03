#!/bin/bash
#SBATCH -J e42-hold
#SBATCH -p debug
#SBATCH -N 1
#SBATCH -n 8
#SBATCH --gres=gpu:1
#SBATCH --mem=16G
#SBATCH -t 04:00:00
#SBATCH -o /home/mgrajera/e42_logs/hold_%x_%j.out
# entry 42 HOLD job: keep THREE independent llama-server instances up
# for E42_HOLD_MIN minutes so the SIM can run LOCALLY on PhDMachine
# against them (the brief's "sim runs locally OR within one HPC
# allocation" — local won because the sim core needs the class terrain
# snapshot (world.py np.load of environment_snapshot/terrain_heights
# .npy) which lives on PhDMachine; job 1800 PROVED this yaml body runs
# on the compute node except that one asset. "Local vs allocation" is
# the ENDPOINT SWITCH the design promised: same x42 yamls, endpoint
# 127.0.0.1:800X, reached through `ssh -L 8001:NODE:8001 ...`.)
# Prints HOLD_NODE/HOLD_PORTS lines; kills every server on exit/trap.
set -u
E42=/home/mgrajera/e42
M=$E42/model/Qwen3-4B-Instruct-2507-Q4_K_M.gguf
HOLD=${E42_HOLD_MIN:-150}
STAMP=$(date +%Y%m%d_%H%M%S)
LOGD=$E42/hold/$STAMP
mkdir -p "$LOGD"
source /home/software/miniforge3/etc/profile.d/conda.sh
set +u
conda activate "$E42/env"
set -u

PIDS=""
cleanup() { for p in $PIDS; do kill $p 2>/dev/null; done; }
trap cleanup EXIT

for port in 8001 8002 8003; do
  "$E42/llama.cpp/build/bin/llama-server" -m "$M" --port $port \
      --ctx-size 8192 --n-gpu-layers 99 -np 4 \
      > "$LOGD/server_$port.log" 2>&1 &
  PIDS="$PIDS $!"
done
for port in 8001 8002 8003; do
  ready=0
  for i in $(seq 1 90); do
    curl -sf http://127.0.0.1:$port/health >/dev/null && { ready=1; break; }
    sleep 2
  done
  [ $ready -eq 1 ] || { echo "E42_HOLD_FAILED: :$port never healthy"; exit 1; }
  echo "server :$port healthy pid $(pgrep -f "port $port" | head -1)"
done
echo "HOLD_NODE $(hostname)"
echo "HOLD_JOB $SLURM_JOB_ID"
echo "HOLD_PORTS 8001 8002 8003"
echo "THREE_SERVERS_UP"
# RUNTIME GPU EVIDENCE inside the allocation (the accounting audit:
# this cluster's sacct TRES columns never show gres — proof must ride
# the job's own samples; see deliverables/entry42_hpc/audit_20261203.md)
nvidia-smi --query-gpu=name,memory.used,memory.total,utilization.gpu --format=csv
nvidia-smi --query-compute-apps=pid,used_gpu_memory --format=csv
echo "holding $HOLD minutes — from PhDMachine: ssh -f -N -L 8001:$(hostname):8001 -L 8002:$(hostname):8002 -L 8003:$(hostname):8003 usu-hpc"
sleep $((HOLD * 60))
echo "HOLD_WINDOW_DONE"
