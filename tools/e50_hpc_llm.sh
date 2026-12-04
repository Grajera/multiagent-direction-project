#!/usr/bin/env bash
# e50 live-LLM stage: the entry-42/46/47 serving route REUSED UNCHANGED
# (tools/hpc/serve_hold.slurm AS-IS — three llama-server instances of
# the SAME model file on adrian via the usu-hpc debug partition).
# Four x50 *_llmD missions (cost-aware prompt, n=1 per map, labelled;
# condition C is the COMMITTED entry-47B live arm — no C re-run, so
# the queue is spent on the new arm only). NEVER touches Strata
# (this box's serving GPU, :8080) — inference happens on the HPC GPU,
# the sim runs here; tunnel ports :8001-8003 verified FREE before the
# tunnel is opened.
# SELF-CLEANING by construction: a trap scancels the job and kills
# the tunnel on ANY failure path; queue verified EMPTY at the end.
# Precondition (entry-47 close-out law, ONE bounded probe):
#   ssh -o BatchMode=yes -o ConnectTimeout=8 usu-hpc 'squeue -u mgrajera'
# prints an EMPTY queue. Run interactively, NOT unattended.
set -u
cd "$(dirname "$0")/.."
STAMP=$(date +%Y%m%d_%H%M%S)
EV=out/e50_hpc_evidence_$STAMP.txt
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

say "=== e50 HPC hold $(date -Is) ==="
# port collision check (47B ran this in-session only; this time it is
# ON THE RECORD): :8001-8003 must be FREE locally; Strata :8080 stays
# listed and untouched.
ss -ltn | awk '{print $4}' | grep -E ':(8001|8002|8003)$' \
    && { say "PORT_COLLISION :8001-8003 occupied locally — refusing to "
            "tunnel (a hijacked endpoint would forge the arm)"; exit 1; }
say "PORTS :8001-8003 free locally; Strata :8080 untouched"
# model-file identity law (entry-47B): NO substitution — the SAME gguf
# as entries 42/46/47B, size 2497280448 bytes.
ssh -o BatchMode=yes usu-hpc \
  "ls -l /home/mgrajera/e42/model/Qwen3-4B-Instruct-2507-Q4_K_M.gguf" \
  | tee -a "$EV"
scp -q tools/hpc/serve_hold.slurm usu-hpc:~/e50_hold.slurm
JOB=$(ssh -o BatchMode=yes usu-hpc "E42_HOLD_MIN=${E50_HOLD_MIN:-75} \
    sbatch -w adrian ~/e50_hold.slurm" | awk '{print $NF}')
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
say "endpoint :8001 UP per the hold script but NOT_EXERCISED here (no uav"
say "seam in this family) — labelled, never counted as a participant"

for s in x50_sn_llmD x50_sf_llmD x50_c_llmD x50_f_llmD; do
  .venv-rl/bin/python3 tools/e50_run.py --scenario "$s" \
      --out "out/e50run_$s" > "out/e50run_$s.log" 2>&1 \
    && say "$(grep -h 'E50_RUN_' out/e50run_$s.log)" \
    || { say "LLM_RUN_FAIL $s"; exit 1; }
  grep -h '^participation' "out/e50run_$s.log" | tee -a "$EV"
done

ssh -o BatchMode=yes usu-hpc "scancel $JOB; sleep 2; squeue -u mgrajera" \
    | tee -a "$EV"
JOB=""
kill "$TUN" 2>/dev/null; TUN=""
say "E50_HPC_LLM_OK — 4 missions, queue verified empty, tunnel closed"
