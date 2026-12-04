# Entry 47 — REPRODUCE

Everything in §0-§4 was executed AS WRITTEN (bare system python3 -I
for gate tools; .venv-rl never -I with CUDA_VISIBLE_DEVICES="" for
missions/pytest; Strata — this box's serving GPU — NEVER touched, no
local GPU used). §3 was NOT executed this window (cluster
unreachable); it is the exact resume path, written from the
entry-42/46 recipe those entries executed.

## 0. Family build + self-checks (offline, seconds)

```
python3 -I tools/e47_build.py              # E47_BUILD_OK  (20 yamls;
                                           # refuses hand-edits via
                                           # anchor counts + flat diff)
python3 -I tools/e47_scan.py               # E47_SCAN_OK   (blindness,
                                           # resolve margins, comms LOS,
                                           # hangar-only interference —
                                           # world.py's OWN laws, 5 m grid)
python3 -I tools/e47_cert.py --self-check  # E47_CERT_SELFCHECK
```

## 1. The matched grid — 16 cells x 2 runs

```
bash tools/run_grids_e47.sh    # E47_GRID_OK 32 rows then cert:
                               # out/e47_g1_run{1,2}/<cell>, manifest
                               # out/e47_grid_dirs.txt, and it ends by
                               # RUNNING the cert below
```

APPARATUS TIMING (honest): the FIRST grid pass silently covered
24/32 cells (word-splitting ate the empty A-arm suffix). The
manifest row-count guard caught it; the whole grid was RE-RUN and
this package contains ONLY the 32-row pass. All run dirs were
replaced; nothing from the shrunk pass survives.

## 2. Certification + audit + tables + traces

```
python3 -I tools/e47_cert.py --manifest out/e47_grid_dirs.txt
    # E47_CERT_OK: twin law from the DUMPED scenario.jsons, digest
    # identity run1==run2 per cell, per-cell laws (goal 290.0
    # everywhere, zero shutdowns, hold-wire-zero, relay at 100.22,
    # B130 criterion both directions, replace-law contest ledgered)
python3 -I tools/e47_audit.py                # E47_AUDIT_OK: every table
    # row + prose number re-derived from RAW ledgers (independent of
    # the facts file); zero llm-run-dir tolerance check
python3 -I tools/e47_tables.py               # E47_TABLES_OK ->
    # out/e47_results_tables.md + e47_telem.json (add --llmrun dirs
    # after §3 to emit T3/T4)
python3 -I tools/e47_traces.py $(ls -d out/e47_g1_run1/x47_*)
    # trace.md per cell (copied into evidence/traces/)
```

## 3. THE LIVE LLM STAGE — NOT RUN THIS WINDOW; exact resume

Why it is missing: from 2026-12-03 into 2026-12-04 the cluster login
host (usu-hpc, 129.123.61.22:4242 — and port 22) was
"Network unreachable" from the workstation with 100% packet loss;
probes over ~45+ min spaced across the window all failed; per the
author's close-out instruction the watcher was stopped rather than
consuming the window. NO HPC JOB WAS EVER SUBMITTED (nothing to
clean up; §3's first line checks the queue before submitting
anything). No model/endpoint substitution was performed, and none
may be mixed into this comparison.

Resume (one command; self-cleaning trap, entry-42/46 scripts
UNCHANGED):

```
ssh -o BatchMode=yes -o ConnectTimeout=8 usu-hpc 'squeue -u mgrajera'
    # must print an EMPTY queue (or your jobs) before continuing
E47_HOLD_MIN=75 bash tools/e47_hpc_llm.sh
    # scp serve_hold.slurm AS-IS -> sbatch -w adrian -> waits for
    # THREE_SERVERS_UP (runtime nvidia-smi evidence rides the hold
    # log; entry-42 audit law: sacct never shows gres here) -> pins
    # adrian's host key THROUGH the jump -> ssh -J tunnel :8001-3
    # (:8001 runs but is NOT_EXERCISED — no uav seam in this family)
    # -> 4 missions:
    #    .venv-rl/bin/python3 tools/e47_run.py --scenario x47_{sn,sf,c,f}_llmC \
    #        --out out/e47run_x47_{sn,sf,c,f}_llmC        # each prints
    #        E47_RUN_OK + participation matrix + isolation check
    # -> scancel, squeue verified EMPTY, tunnel killed; evidence ->
    #    out/e47_hpc_evidence_<stamp>.txt
python3 -I tools/e47_tables.py --llmrun out/e47run_x47_sn_llmC \
    out/e47run_x47_sf_llmC out/e47run_x47_c_llmC out/e47run_x47_f_llmC
    # emits T3 (calls/tokens/latency — inference cost MEASURED at the
    # server) and T4 (fixed-pattern ablation: does any deterministic
    # pattern reproduce the model's per-consult decisions? entry-46
    # attribution law)
python3 -I tools/e47_traces.py out/e47run_*   # llm rows beside the
    # observable action each chose (a response counts only then)
```

llm runs re-score OFFLINE any time after (scenario.json carries the
replay-swapped rows; masks + obs_sha re-verified, no network).

## 4. Gates re-executed for this entry (logs in evidence/gates/)

```
python3 -I src/{policy,agent,uav,c2,comms,rollout,check,run_mission}.py
  # POLICY_CHECK_OK (76 items — 10 new entry-47), AGENT_CHECK_OK,
  # UAV_CHECK_OK, C2_CHECK_OK, COMMS_CHECK_OK, ROLLOUT_CHECK_OK,
  # CHECK_CHECK_OK, RUN_MISSION_CHECK_OK (47 items — 2 new planted-
  # hangar loader conditions)
CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 -m pytest -q
  # REAL 2026-12-04: 365 passed, rc 0 (baseline held)
python3 -I -m pytest -q $(ls tests/test_*.py | head -17)  # 204 passed, 6 skipped, rc 0
python3 -I -m pytest -q $(ls tests/test_*.py | tail -18)  # 142 passed, 2 skipped, rc 0
bash -n tools/run_grids_e47.sh tools/e47_hpc_llm.sh; python3 -I -m py_compile tools/e47_*.py
```

## 5. What was NOT re-run, and why

e45/e46 pinned digests/ledgers/checkpoints (no src path they test
changed in a decision-affecting way — the two run_mission edits are
loader-side and the new x47-only gates prove both directions); the
e44/e45 class-package figures (none in this package); NO training,
NO GPU job (local or HPC), NO Strata window. Entry 44's final
submission and the entry-45/46 packages are UNTOUCHED (git diff
touches only: src/policy.py, src/run_mission.py, scenarios/x47_*,
tools/e47_*, deliverables/entry47/).
