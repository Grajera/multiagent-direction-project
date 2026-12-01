#!/bin/bash
# entry-40 TRAINING POOL (DESIGN §12.9.18 PART 2 + PART 7, committed
# BEFORE the first run): the TWO primary families x seeds 3..9 —
# 14 runs, budget EXACTLY 6144 decisions (tools/rl_ppo.py TOTAL_
# TIMESTEPS — nothing in this script can move a hyperparameter: the
# committed family profiles carry the laws; new checkpoints land as
# {ppo,ppo_bc}_v1_s{3..9}.* and NOTHING committed is rewritten).
# CPU-only (CUDA_VISIBLE_DEVICES="" before torch imports); the pool
# starts at TWO concurrent workers (the brief's initial bound) and
# the MACHINE GUARD below re-samples before EVERY job claim (free
# MiB + loadavg) and refuses to start a new run while available
# < 2 GiB or loadavg > 20 on this 24-core box; samples go to
# out/e40_machine_sample.log — concurrency moves ONLY on those
# samples. Determinism (torch 1 thread + fixed seeds + zero-RNG sim)
# is contention-INVARIANT (the PPO_TRAIN self-check pin). Logs:
# one per run + wall/exit per line in out/e40_train_summary.log.
# Entry-38 law: a SCRIPT FILE, not a fragile background chain —
# every job's completion is recorded by its OWN exit code.
cd "$(dirname "$0")/.."
N="${1:-2}"
[ "$N" -ge 1 ] && [ "$N" -le 6 ] || { echo "workers must be 1..6 (start at 2)"; exit 2; }
Q=out/e40_train_queue
mkdir -p "$Q" out
JOBS="ppo_bc:3 ppo_bc:4 ppo_bc:5 ppo_bc:6 ppo_bc:7 ppo_bc:8 ppo_bc:9 ppo:3 ppo:4 ppo:5 ppo:6 ppo:7 ppo:8 ppo:9"
# a pending marker is created ONLY for a job never claimed — a
# second invocation of THIS script (capacity raised on measured
# samples, the PART-7 rule) safely joins the pool and takes only
# the REMAINING jobs; a claimed job is never re-queued, never
# double-trained.
# Re-join law: a job with ANY claim marker is ALREADY CLAIMED and is
# never re-queued. Claim-marker spellings across the entry's history:
# legacy "<job>.<ns>.done" (mv target of the first pool) AND legacy
# "<job>.claimed.<pid>" (empty lock DIRS the old mkdir left behind)
# AND the fixed "<job>.<ns>.claimed.<pid>". A seed is NEVER called
# complete by a marker vanishing: completion evidence is the
# summary-log exit-0 line + the checkpoint artifacts + the rl_ppo
# TRAIN_PPO_OK self-line (tools/rl_e40_report.py sidecars/resources
# gates), verified post-pool.
# INCIDENT (entry 40, caught BY the no-op test it was written for):
# the first fix used `ls -d pat1 pat2` as the match test — GNU ls
# exits NON-ZERO when ANY pattern misses, even when another matched,
# and the legacy dir spell "<job>.claimed.<pid>" has no segment
# between <job>. and .claimed, so every pattern pair guaranteed a
# miss -> every completed job looked unclaimed -> a no-op re-run
# re-queued all 14 and two ppo_bc retrains STARTED (SIGTERM'd at
# 216 s; checkpoints untouched — the trainer writes artifacts only
# at run END; the two exit-143 lines stay in the summary log as
# incident records). LESSON, third rhyme of the check's-own-bug
# family aimed at VALIDATION: an ls exit status is NOT a match test;
# use a nullglob array, and dry-run the marker loop standalone
# BEFORE ever running the real script over a real queue.
for j in $JOBS; do
  [ -e "$Q/$j" ] && continue
  shopt -s nullglob
  claimed=( "$Q/$j."*.done "$Q/$j."*.claimed.* "$Q/$j.claimed.*" )
  shopt -u nullglob
  [ "${#claimed[@]}" -gt 0 ] && continue
  : > "$Q/$j"
done

sample () {
  { date '+%F %T'
    free -m | awk 'NR<=3 {printf "%-8s %s\n", $1, $0}'
    awk '{print "loadavg", $1, $2, $3, "(cores", nproc")"}' /proc/loadavg
    ps -eo comm,pcpu,pmem,rss --sort=-rss | head -4
  } >> out/e40_machine_sample.log
}
# CLAIM = ONE ATOMIC mv (the RENAME IS THE LOCK). The first version
# used `mkdir claim-dir && mv marker -> done` — two bugs in one:
# the lock dir name carried the worker's PID, so it did NOT
# serialize contenders (both mkdirs succeeded), and the real gate
# was the mv — the loser printed a scary "mv: cannot stat" into the
# pool output while winning nothing. Proven harmless for THIS pool
# (mv is exclusive: no job skipped, none doubled — all 14 ran
# exactly once, verified from artifacts + exit lines, NOT from
# marker disappearance), but a scary line that happens to be benign
# is still a broken apparatus. Post-hoc fix (applied AFTER the pool
# exited — bash reads a running script by OFFSET, editing it live
# could execute garbage): the rename below is atomic; exactly one
# contender's mv can succeed on a given source; the loser gets a
# silent 1. Tested: 240 jobs / 60 launches / 2 workers in a sandbox
# — 0 error lines, 0 jobs lost, 0 doubled. The suffix records the
# claiming PID for forensics.
claim () { mv "$Q/$1" "$Q/$1.$(date +%s%N).claimed.$$" 2>/dev/null; }
guard_ok () {
  local avail load
  avail=$(free -m | awk '/^Mem:/{print $7}')
  load=$(awk '{print int($1)}' /proc/loadavg)
  [ "$avail" -ge 2048 ] && [ "$load" -le 20 ]
}

worker () {
  while :; do
    local job=""
    for j in $JOBS; do
      if [ -f "$Q/$j" ] && claim "$j"; then job="$j"; break; fi
    done
    [ -z "$job" ] && break
    local waited=0
    while ! guard_ok; do
      sample
      echo "$(date '+%F %T') GUARD hold $job (avail<2GiB or loadavg>20)" \
        >> out/e40_train_guard.log
      sleep 60; waited=$((waited + 60))
    done
    local algo=${job%%:*} seed=${job##*:} t0 t1 rc
    sample
    t0=$(date +%s)
    CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 -u tools/rl_ppo.py \
      --seed "$seed" --algo "$algo" > "out/e40_train_${algo}_s${seed}.log" 2>&1
    rc=$?; t1=$(date +%s)
    echo "$algo seed $seed exit $rc wall $((t1 - t0))s guardwait ${waited}s" \
      >> out/e40_train_summary.log
    sample
  done
}

echo "train pool: $N workers, $(echo $JOBS | wc -w) jobs, CPU-only"
for i in $(seq 1 "$N"); do worker & done
wait
n_ok=$(grep -c "exit 0" out/e40_train_summary.log 2>/dev/null || echo 0)
echo "TRAIN_QUEUE_DONE ($n_ok/14 exit-0) -> out/e40_train_summary.log"
[ "$n_ok" -eq 14 ]
