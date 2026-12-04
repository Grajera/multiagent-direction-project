# Entry 48 — CHECKLIST (brief deliverables 1-8 -> this package)

1. mission + authority configs ............... configs/ (18 yamls,
   built by tools/e48_build.py from x47_c bytes; build log
   evidence/e48_build.log shows E48_BUILD_OK + the full flat-diff
   and arm-contrast tables). Parent x47_c NOT modified.
2. matched comparison results ................ RESULTS.md + evidence/
   e48_results_tables.md (verbatim generated; T1-T5; 18 cells x 2
   runs, run-2 = digest identity, said in those words) + evidence/
   e48_grid_run.log (the grid-runner console: E48_GRID_OK 36 rows +
   E48_CERT_OK; the whole grid re-run once with the console captured
   and every prior artifact byte-identical — determinism again).
3. authority and communication timelines ..... evidence/traces/*/
   trace.md (18; per-cell wire+decision interleaves, seat-window
   lines, HELLO/drop/backlog background, relay-geometry lines for l)
   + tool log evidence/e48_trace.log (TRACE_ALL_OK 18, per-cell
   ASSERTS inside the tool).
4. per-agent cost accounting ................. T4 (by ledger mode:
   drive / push_debris / hover / tx; idle rows in facts json);
   per-cell raw energy ledgers for the 7 cited runs under
   evidence/runs/*/energy.jsonl; NO inference/hardware cost rows
   (zero inferences run — stated, not mixed).
5. exact laws/permissions exercised .......... BRIEFING (authority
   maps + adaptive grant window + roe ladder + revoke_on_unseat +
   joule issuer check + rule-4 target scoping + two_agents confirm
   INVARIANT + comms queueing/LOS laws) + scan claims (evidence/
   e48_scan.log: blindness, radio-shadow, link margins, relay
   horizon — E48_SCAN_OK with LOUD margins printed).
6. negative findings and limitations ......... RESULTS "Costs,
   denials..." + l/n D2-heal NEGATIVE + C-e UNMET + A protocol-spam
   + n-cell post-goal queues + margin law paragraph + APPARATUS
   honesty list; CONCLUSIONS 2-4,6.
7. reproduction instructions ................. REPRODUCE.md (exact
   commands, expected banners, artifact map).
8. verified test results ..................... evidence/e48_cert.log
   (E48_CERT_OK 36 rows: family law, digest identity, check.py
   gates per run, per-cell authority laws, x47_c digest ANCHOR
   compared), evidence/e48_cert_selfcheck.log, evidence/e48_audit.log
   (E48_AUDIT_OK 116 claims re-derived from raw), evidence/
   e48_gates_full.log (all *_CHECK_OK + RUN_MISSION/CHECK_CHECK_OK,
   RC=0 each), evidence/e48_pytest_venv.log (FULL suite rc 0),
   evidence/e48_pytest_system.log (halves rc 0+0), and the entry's
   laws as pytests tests/test_x48.py (4 passed: family law,
   grant-window replay comms-blind, IN-PROCESS x47_c anchor digest
   equality, three tamper forgeries REFUSED by check.check_authority
   + clean dump PASSES).

Brief-constraint audit: CPU-only (no GPU/HPC/LLM/Isaac anywhere —
CUDA_VISIBLE_DEVICES="" in the grid runner); prior results and the
class package UNTOUCHED (git status proves: final_20261207/ +
submission/ + entry-41..47 packages untouched; all prior pinned
digests unchanged — the e_B anchor equality is the proof the stage
physics never moved); no new robots/models/HPC/viz; the ONE missing
capability (agent-tier assignment/work_action ownership) DOCUMENTED
(BRIEFING §gap), smallest shipped mechanisms used, ZERO new
permission frameworks; configs matched by construction (flat-diff +
parsed guards per run); the arm that "requires a new authority
mechanism" (true rover delegation) was identified, not faked.

HUMAN VISUAL INSPECTION: nothing owed — no figure, clip, or PDF
ships in entry 48; every claim is tables/ledgers/prose.

CHECKSUMS.sha256: generated NUL-safe (find -print0 | xargs -0
sha256sum), verified with sha256sum -c (count-checked; the entry-44
xargs-space lesson stays honored).
