# Entry 48 — REPRODUCE (exact commands, in order; CPU only)

Repo root = the direction-2-agent-sim checkout (branch
research-improvements). `.venv-rl` = the repo's training venv (only
run_mission needs it; every gate tool runs on system python3 with
-I). Every command below was executed; logs are under evidence/.

```
# 0. nothing to build; stage is configs. NEVER touch a GPU here:
export CUDA_VISIBLE_DEVICES=""

# 1. build the 18 scenarios from x47_c bytes (flat-diff + parsed
#    guards print inline):                     E48_BUILD_OK
python3 -I tools/e48_build.py

# 2. MEASURE the stage laws on the planted maps (blindness,
#    radio-shadow, link margins, relay horizon): E48_SCAN_OK
python3 -I tools/e48_scan.py

# 3. self-check the family guard (a fourth knob and an undeclared
#    window move must BOTH be detected):        E48_CERT_SELFCHECK
python3 -I tools/e48_cert.py --self-check

# 4. the grid: 18 cells x 2 runs, then the cert
#    (36-row manifest guard, twin law, digest identity, check.py
#    gates per run, per-cell authority laws):   E48_GRID_OK, E48_CERT_OK
bash tools/run_grids_e48.sh

# 5. tables (generated):                        E48_TABLES_OK
python3 -I tools/e48_tables.py

# 6. per-cell timelines + per-cell asserts:     TRACE_ALL_OK (18)
python3 -I tools/e48_trace.py

# 7. re-derive every RESULTS claim from raw ledgers: E48_AUDIT_OK
python3 -I tools/e48_audit.py

# 8. the entry's pytests (family law, grant-window replay,
#    x47_c anchor digest EQUALITY run in-process twice, and the
#    three tamper-forgeries the AUTHORITY gate must refuse):
python3 -m pytest tests/test_x48.py -q

# 9. gate battery for every touched law + the repo suites:
for g in src/authority.py src/policy.py src/rollout.py src/comms.py \
         src/uav.py src/c2.py src/agent.py src/capability.py; do
  python3 -I "$g"                        # *_CHECK_OK
done
python3 -I src/run_mission.py            # RUN_MISSION_CHECK_OK
python3 -I src/check.py                  # CHECK_CHECK_OK (22)
CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 -m pytest -q   # FULL suite on the venv
# system-python halves (36 test files now):
python3 -I -m pytest -q $(ls tests/test_*.py | head -18)
python3 -I -m pytest -q $(ls tests/test_*.py | tail -18)
```

Artifacts: out/e48_g1_run{1,2}/<cell>/ (6 ledgers + notes +
scenario.json each), out/e48_cert_facts.json (the only per-cell
number source the tables/audit cite), out/e48_results_tables.md,
out/e48_traces/<cell>/trace.md. Commit copies: configs/ (18 yamls),
evidence/ (build/scan/cert/trace/tables/audit/gates/pytest logs,
the grid-runner console log e48_grid_run.log (E48_GRID_OK 36 rows +
E48_CERT_OK; the command was re-run once with the console captured
and EVERY prior artifact — 36 grid logs, manifest, cert facts,
tables — came back byte-identical, said out loud: determinism
again, not an independent sample),
manifest, cert facts, tables verbatim, the 18 trace.md, 7 cited run
dirs), CHECKSUMS.sha256 (sha256sum -c must print clean; NUL-safe
listing was used because cell names carry no spaces but the habit
survives the entry-44 xargs bite).

Determinism: zero RNG on this path (deterministic arms; run-2
digests are identical row-for-row — E48_CERT_OK). No seed, no GPU,
no network, no HPC, no model.
