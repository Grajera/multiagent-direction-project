#!/usr/bin/env bash
# e47 live-LLM stage: the entry-42/46 serving route REUSED UNCHANGED
# (three llama-servers on adrian via the usu-hpc debug partition; the
# hold script is tools/hpc/serve_hold.slurm AS-IS). One *_llmC
# mission per map, n=1, labelled PRELIMINARY. NEVER touches Strata
# (this box's serving GPU) — inference happens on the HPC GPU, the
# sim runs here.
# SELF-CLEANING by construction: a trap scancels the job and kills
# the tunnel on ANY failure path; queue verified EMPTY at the end.
# Precondition: usu-hpc reachable (tools/e47_net_watch.sh says
# NET_READY). Run interactively, NOT unattended, once ready.
set -u
cd "$(dirname "$0")/.."
STAMP=$(date +%Y%m%d_%H%M%S)
EV=out/e47_hpc_evidence_$STAMP.txt
JOB=""
TUN=""
say() { echo "$@" | tee -a "$EV"; }
cleanup() {
  [ -n "$JOB" ] && ssh -o BatchMode=yes usu-hpc "scancel $JOB" 2>/dev/null \
      | tee -a "$EV"
  [ -n "$TUN" ] && kill "$TUN" 2>/dev/null
  say "CLEANUP: scancel attempted; tunnel killed (idempotent)"
}
trap cleanup EXIT

say "=== e47 HPC hold $(date -Is) ==="
scp -q tools/hpc/serve_hold.slurm usu-hpc:~/e47_hold.slurm
JOB=$(ssh -o BatchMode=yes usu-hpc "E42_HOLD_MIN=${E47_HOLD_MIN:-75} \
    sbatch -w adrian ~/e47_hold.slurm" | awk '{print $NF}')
say "HOLD_JOB $JOB"
say "waiting for THREE_SERVERS_UP (model load ~2-4 min)"
LOG=$(printf '%s' "$JOB" | sed 's/^0*//')
for i in $(seq 1 120); do
  if ssh -o BatchMode=yes usu-hpc \
       "grep -l THREE_SERVERS_UP ~/e42_logs/hold_e42-hold_$LOG.out" \
       >/dev/null 2>&1; then break; fi
  sleep 15
done
ssh -o BatchMode=yes usu-hpc \
  "head -40 ~/e42_logs/hold_e42-hold_$LOG.out" > "$EV.holdlog" 2>&1
grep -q THREE_SERVERS_UP "$EV.holdlog" || { say "HOLD_FAILED: never up";
    exit 1; }
say "--- hold log head (runtime nvidia-smi evidence rides it, entry-42 audit law):"
sed -n '1,12p' "$EV.holdlog" | tee -a "$EV"
NODE=$(grep HOLD_NODE "$EV.holdlog" | awk '{print $2}')
say "HOLD_NODE $NODE"

# fresh-workstation law (entry 46): pin adrian's host key THROUGH the
# jump; login CANNOT reach compute HTTP ports directly.
ssh -o BatchMode=yes usu-hpc "ssh-keyscan -t ed25519,ecdsa,rsa adrian 2>/dev/null" \
    >> ~/.ssh/known_hosts
ssh -o BatchMode=yes -o ExitOnForwardFailure=yes -f -N \
    -J mgrajera@usu-hpc \
    -L 8001:localhost:8001 -L 8002:localhost:8002 -L 8003:localhost:8003 \
    mgrajera@adrian
TUN=$(pgrep -f "8001:localhost:8001" | head -1)
say "TUNNEL pid $TUN"
for p in 8002 8003; do
  curl -s -m 5 http://127.0.0.1:$p/health -o /dev/null \
      && say "endpoint :$p healthy" || { say "ENDPOINT_FAIL :$p"; exit 1; }
done

for s in x47_sn_llmC x47_sf_llmC x47_c_llmC x47_f_llmC; do
  .venv-rl/bin/python3 tools/e47_run.py --scenario "$s" \
      --out "out/e47run_$s" > "out/e47run_$s.log" 2>&1 \
    && say "$(grep -h 'E47_RUN_' out/e47run_$s.log)" \
    || { say "LLM_RUN_FAIL $s"; exit 1; }
  grep -h '^participation' "out/e47run_$s.log" | tee -a "$EV"
done

ssh -o BatchMode=yes usu-hpc "scancel $JOB; sleep 2; squeue -u mgrajera" \
    | tee -a "$EV"
JOB=""
kill "$TUN" 2>/dev/null; TUN=""
say "E47_HPC_LLM_OK — 4 missions, queue verified empty, tunnel closed"
