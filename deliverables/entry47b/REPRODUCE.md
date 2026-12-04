# Entry 47B — REPRODUCE

Execution order AS RUN 2026-12-04 (system python3 -I for gate tools;
.venv-rl python never -I with CUDA_VISIBLE_DEVICES="" for mission
replays/pytest; Strata NEVER touched, no local GPU used at any point;
all HPC work through SLURM).

## 0. Precondition (brief §1) — one bounded check

```
ssh -o BatchMode=yes -o ConnectTimeout=8 usu-hpc 'squeue -u mgrajera'
# must print an EMPTY queue; 2026-12-04: empty, first probe. NO
# recovery loop (outage had ended); entry-47 close-out law.
```

## 1. The live stage — the committed one-command resume, UNMODIFIED

```
E47_HOLD_MIN=75 bash tools/e47_hpc_llm.sh
# 2026-12-04 = HOLD_JOB 1887 on adrian (debug partition), hold log
# head shows THREE_SERVERS_UP + nvidia-smi (RTX 5090, three pids x
# 4170 MiB); model = ~/e42/model/Qwen3-4B-Instruct-2507-Q4_K_M.gguf
# (unchanged since entries 42/46 — see evidence/hpc/
# e47b_hpc_model_and_serverlogs.txt); host key pinned THROUGH the
# jump; tunnel :8001-8003 (:8001 runs but is NOT_EXERCISED in this
# family); 4 x E47_RUN_OK + participation lines (selects==calls,
# fallback=0, EXERCISED); scancel; squeue EMPTY; trap cleanup.
# -> out/e47_hpc_evidence_20261204_114725.txt (+ .holdlog)
# -> out/e47run_x47_{sn,sf,c,f}_llmC/ + .log beside each
```

## 2. Offline re-score (no network; replay rows in scenario.json)

```
CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 -c "import sys;
  sys.path.insert(0,'src'); import check;
  print(check.score('out/e47run_x47_c_llmC', quiet=True))"   # for each
# of the four dirs -> every line DETERMINISM_OK/COMMS_AUDIT_OK/
# AUTHORITY_OK/CONFIRM_LAW_OK/ENERGY_OK, SCORE_OK x4
# (evidence/e47b_rescore_all.log)
```

## 3. T3/T4 tables — CORRECTED command form

NOTE (self-caught): entry-47's committed REPRODUCE §3 printed
`--llmrun DIR DIR ...` — the flag is `action="append"`, EVERY dir
needs its own `--llmrun`:

```
python3 -I tools/e47_tables.py --llmrun out/e47run_x47_sn_llmC \
    --llmrun out/e47run_x47_sf_llmC --llmrun out/e47run_x47_c_llmC \
    --llmrun out/e47run_x47_f_llmC
# E47_TABLES_OK -> out/e47_results_tables.md (T1-T4) + e47_telem.json
python3 -I tools/e47_traces.py out/e47run_x47_sn_llmC \
    out/e47run_x47_sf_llmC out/e47run_x47_c_llmC \
    out/e47run_x47_f_llmC                      # TRACE_OK x4 (trace.md
                                               # INSIDE each run dir)
```

## 4. Entry 47B tools (new; tools-only, no src/)

```
CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/e47b_prompts.py
# E47B_PROMPTS_OK — 12 prompts preserved verbatim (llm_prompts.jsonl
# inside each run dir); per-call obs_sha/mask/ledger identity +
# digest identity vs the live dump ASSERTED; zero network (shimmed
# client, live code path).
python3 -I tools/e47b_compare.py
# E47B_COMPARE_OK — T5/T6/T7 (out/e47b_tables.md) +
# out/e47b_compare_facts.json from RAW ledgers; asserts per C run:
# consult pairing (report=>1 send, hold=>ZERO bytes), enabled_by
# delivery law mirrored from rollout.py, crash_t task-after-relay,
# C==auto digest identity 4/4, C!=B130/silent, isolation.
python3 -I tools/e47b_audit.py deliverables/entry47b
# E47B_AUDIT_OK (N claims re-derived from raw ledgers + package
# evidence; every numeric claim in RESULTS.md/CONCLUSIONS.md must
# appear AND match a second derivation).
```

## 5. Gates + regressions (logs in evidence/gates/, evidence/*.log)

```
python3 -I src/{policy,agent,uav,c2,comms,rollout,run_mission,check,
    authority,capability}.py        # all RC=0: POLICY_CHECK_OK 76,
    # AGENT/UAV/C2/COMMS/ROLLOUT_CHECK_OK, RUN_MISSION_CHECK_OK 55,
    # CHECK_CHECK_OK (26 checks/23 tamper catches),
    # AUTHORITY_CHECK_OK 44, CAPABILITY_CHECK_OK 11
CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 -m pytest -q
    # evidence/e47b_pytest_venv_full.log (see log for the count line)
python3 -I -m pytest -q $(ls tests/test_*.py | head -19)   # 37 test
python3 -I -m pytest -q $(ls tests/test_*.py | tail -18)   # files
    # evidence/e47b_pytest_halves.log (rc 0+0; "| tail" NEVER used
    # bare — PIPESTATUS law from entry 48)
python3 -I -m py_compile tools/e47b_*.py
git diff --name-only fdca3be -- src/ scenarios/   # EMPTY: laws,
    # stage yamls, checkpoints, final_20261207/ ALL unmoved
```

## 6. What did NOT move / not needed

Nothing in src/ or scenarios/; entry-47's committed package
(byte-identical, this one supersedes only its open gap); entry-49's
authority mechanism; PPO checkpoints (never retrained, never read
for anything but the dark-seam isolation law — no RL row in this
package); final_20261207/ + submission/; entries 41-49 packages. No
model substitution; no new model; no Isaac; NO entry 50.
