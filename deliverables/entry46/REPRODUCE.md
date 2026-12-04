# Entry 46 — REPRODUCE

Everything below was executed as written (CPU parts) or is the exact
HPC recipe executed 2026-12-03 (hold job 1853). Bare system python3
with -I for gate tools; .venv-rl (never -I: torch/sb3 live there)
with CUDA_VISIBLE_DEVICES="" for grids/pytest; Strata (this box's
serving GPU) never touched.

## 0. Family + self-checks (offline, seconds)

```
python3 -I tools/e46_build.py                 # E46_BUILD_OK (refuses hand-edits)
python3 -I tools/e46_cert.py --self-check     # E46_CERT_SELFCHECK
```

## 1. CPU grids, each run TWICE (plus the honest 3rd pass, below)

```
bash tools/run_grids_e46.sh                   # out/e46_g{1,2}_run{1,2}, 42 rows each
python3 -I tools/e46_cert.py --manifest out/e46_grid_dirs.txt   # E46_CERT_OK
python3 -I tools/e46_telem.py --manifest out/e46_grid_dirs.txt
python3 -I tools/e46_tables.py                # out/e46_results_tables.md
```

APPARATUS TIMING (honest record): the cert above first ran against
run-1/2; a uav.py line was then fixed (getattr for duck-typed
policies without .kind — full-suite test caught it). After the fix:
a spot cell was re-run and digest-matched the cert facts; then BOTH
grids ran a THIRD pass and the cert re-executed over the 6-run
manifest (each cell identical run-for-run), and the full venv pytest
re-ran (see §4). No result number in this package changed.

## 2. LLM serving (entry-42 route; reused scripts UNCHANGED)

```
scp tools/hpc/serve_hold.slurm usu-hpc:~/e46_hold.slurm
ssh usu-hpc 'E42_HOLD_MIN=60 sbatch -w adrian ~/e46_hold.slurm'
# wait for THREE_SERVERS_UP in ~/e42_logs/hold_e42-hold_<id>.out
# (runtime nvidia-smi lines ride the same log — committed as
#  evidence/e46_hpc_hold_1853_evidence.txt; queue verified EMPTY
#  after scancel; sacct CANCELLED+ 0:0 main / 0:15 .batch = the
#  script's own trap-killed servers, entry-42 audit precedent)
```

First use from a new workstation pins adrian's host key THROUGH the
jump (login CANNOT reach compute HTTP ports directly — audit law):

```
ssh usu-hpc 'ssh-keyscan -t ed25519,ecdsa,rsa adrian 2>/dev/null' >> ~/.ssh/known_hosts
ssh -o BatchMode=yes -o ExitOnForwardFailure=yes -f -N \
    -J mgrajera@usu-hpc \
    -L 8001:localhost:8001 -L 8002:localhost:8002 -L 8003:localhost:8003 \
    mgrajera@adrian
curl -s http://127.0.0.1:8001/health   # 200 x3
```

## 3. The seven live LLM missions (n=1 each; live inference)

```
for s in x46_lb_llmB x46_lb_llmC x46_llmB x46_llmC \
         x46_la_llmB x46_la_llmC x46_lb_llmBt; do
  .venv-rl/bin/python3 tools/e46_run.py --scenario $s --out out/e46run_$s
done    # each prints E46_RUN_OK + participation matrix
# THEN RELEASE:  ssh usu-hpc 'scancel <jobid>'   (queue verified empty)
# llm runs rescore OFFLINE any time (scenario.json carries the
# REPLAY-SWAPPED llm specs — masks + obs_sha re-verified, no network):
.venv-rl/bin/python3 -c "import sys; sys.path.insert(0,'src'); \
  import check; print(check.score('out/e46run_x46_lb_llmB', quiet=True)[0])"
```

Then fold into telemetry + tables:

```
python3 -I tools/e46_telem.py --manifest out/e46_grid_dirs.txt \
  --llmrun out/e46run_x46_lb_llmB --llmrun out/e46run_x46_lb_llmC \
  --llmrun out/e46run_x46_llmB  --llmrun out/e46run_x46_llmC \
  --llmrun out/e46run_x46_la_llmB --llmrun out/e46run_x46_la_llmC \
  --llmrun out/e46run_x46_lb_llmBt
python3 -I tools/e46_tables.py
```

## 4. Gates re-executed for this entry (logs in evidence/)

```
python3 -I src/{policy,agent,uav,c2,comms,rollout,check,run_mission}.py
  # POLICY_CHECK_OK 66 · AGENT_CHECK_OK 59 · UAV_CHECK_OK 60 ·
  # C2_CHECK_OK · COMMS_CHECK_OK · ROLLOUT_CHECK_OK ·
  # CHECK_CHECK_OK 22 · RUN_MISSION_CHECK_OK
python3 -I tools/e46_cert.py --manifest out/e46_grid_dirs.txt   # 6 runs
CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 -m pytest -q
  # REAL 2026-12-03 (post-uav-fix re-run): 365 passed, 0 failed.
# system python, HALVES (41c law, Strata running):
python3 -I -m pytest -q $(ls tests/test_*.py | head -17)   # 204 passed, 6 skipped
python3 -I -m pytest -q $(ls tests/test_*.py | tail -18)   # 142 passed, 2 skipped
  # totals 346 passed, 8 skipped, rc 0+0 (evidence/e46_pytest_system_halves.log)
```

## 5. What was NOT re-run, and why

E40_FIGCHECK (audits e40 research figures, none in this package);
no visual artifact exists here at all (HUMAN VISUAL INSPECTION:
nothing to inspect — no figures/clips ship in entry 46); pinned
e45/e44 digests (no src path they test changed — the uav getattr
fix re-proved by grid run-3 digest identity + llm replay rescore).
