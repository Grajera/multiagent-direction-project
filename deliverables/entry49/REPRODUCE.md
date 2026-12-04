# REPRODUCE — Entry 49, exact commands (repo root, Linux)

Everything below ran HERE on 2026-12-04; the expected banners are
printed by the tools themselves (no "expected" is hidden in a
config). CPU-only: the grid pins CUDA_VISIBLE_DEVICES="" and the
venv interpreter; Strata was never touched; no HPC connection
attempted.

1. BUILD the family (12 yamls from x48/x49 parents, byte-identity
   law + DECLARED flat-diff guard):
       python3 -I tools/e49_build.py
   -> E49_BUILD_OK (12 files; every diff inside the declared set)
   (refuses to overwrite if outputs moved without --force — do NOT
   --force unless the BUILDER changed.)

2. MEASURE the stage premises (loader acceptance, invisible-
   marker law before/after the ledgered edit, hangar blindness,
   the 108.1 m specialist margin, the radio-shadow law, the NOT-
   suppressed issuer links, the 15.4 m relay margin):
       python3 -I tools/e49_scan.py
   -> E49_SCAN_OK

3. GRID (12 cells x 2 runs + cert at the end; manifest count
   guard 24 — the entry-47 shrinkage law):
       bash tools/run_grids_e49.sh
   -> E49_GRID_OK 24 rows (12 cells x 2 runs)
   -> E49_CERT_OK (...) + facts -> out/e49_cert_facts.json
   (cert = family law from disk AND from the dumped scenario.jsons,
   per-cell gates + delegated census, anchors vs the COMMITTED
   entry-48/47 facts JSONs.)
   Cert self-check (the gate that gates the gate):
       python3 -I tools/e49_cert.py --self-check
   -> E49_CERT_SELFCHECK_OK

4. TABLES (generated; the ONLY number source is the facts JSON):
       python3 -I tools/e49_tables.py > out/e49_results_tables.md
   -> E49_TABLES_OK (... printed as the file's last line)

5. TRACES (per-cell grant table + wire + decision/energy
   timelines, with per-cell ASSERTS inside the tool — including
   every basis=="grant" row re-checked against the dumped windows):
       python3 -I tools/e49_trace.py
   -> TRACE_ALL_OK (12)

6. AUDIT (re-derives every RESULTS table AND prose claim from the
   RAW ledgers, not from the facts file alone):
       python3 -I tools/e49_audit.py
   -> E49_AUDIT_OK (N claims)

7. GATE BATTERY (every one executed; logs in evidence/gates/):
       for m in authority policy rollout comms uav c2 agent \
                capability run_mission check; do python3 -I src/$m.py; done
   -> AUTHORITY_CHECK_OK (44 items), POLICY_CHECK_OK (76),
      ROLLOUT_CHECK_OK, COMMS_CHECK_OK, UAV_CHECK_OK, C2_CHECK_OK,
      AGENT_CHECK_OK (73 "ok" lines), CAPABILITY_CHECK_OK (11),
      RUN_MISSION_CHECK_OK (55), CHECK_CHECK_OK (26 checks,
      23 tamper catches)

8. TESTS:
       python3 -I -m pytest tests/test_x49.py -q          # 7 passed
       python3 -m pytest tests/test_x48.py -q             # 4 passed
       # full suite in HALVES on system python (memory law),
       # PIPESTATUS recorded (the "| tail hides the rc" lesson):
       python3 -m pytest <first half> -q ; echo RC=${PIPESTATUS[0]}
       python3 -m pytest <second half> -q ; echo RC=${PIPESTATUS[0]}
       # -> 222 passed/7 skipped RC1=0 ; 135 passed/1 skipped RC2=0
       CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 -m pytest -q
       # -> 376 passed rc 0   (369 at entry-48 close + 7 new)
   test_x49 runs the anchor digests IN-PROCESS (x49_e_B==x48_e_B,
   x49_e_A==x48_e_A0, x49_l_B==x48_l_B, x49_n_A==x48_n_A0) and
   the five dump forgeries — a fresh clone proves enforcement
   without any out/ directory.

9. SHELL/PY hygiene: bash -n tools/run_grids_e49.sh; python3 -m
   py_compile on every tools/e49_*.py, tests/test_x49.py and the
   touched src/ files — all clean (log: evidence/e49_hygiene.log).

Evidence map: grid console + cert -> evidence/e49_grid_run.log +
evidence/grid_logs/ (24); build/scan/cert/selfcheck/trace ->
evidence/e49_pipeline.log; tables verbatim ->
evidence/e49_results_tables.md; traces -> evidence/traces/
(12 trace.md); cited run dirs -> evidence/cells/ {x49_e_A,
x49_e_B, x49_e_C, x49_l_C, x49_n_C, x49_p_cap, x49_p_exp,
x49_p_batt} (run-1); cert facts -> evidence/e49_cert_facts.json;
gates/pytest -> evidence/gates/ + evidence/pytest/.
