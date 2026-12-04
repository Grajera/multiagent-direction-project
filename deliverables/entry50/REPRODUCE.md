# Entry 50 — REPRODUCE (the exact commands, in order, with the banners they print)

Everything offline first; the HPC stage is ONE bounded interactive
step. `.venv-rl` commands never run with -I (the venv needs its
site-packages); system-python tools use `python3 -I`.

## 1. Build the family (no network)

    python3 -I tools/e50_build.py

-> E50_BUILD_OK ... 24 yamls (x50_{sn,sf,c,f}{,_auto,_B130,_silent,
_llmC,_llmD}); the builder ABORTS on any undeclared flat VALUE diff
(declared: variant; plus for llmD exactly the two
report_policy.report_prompt keys).

## 2. Deterministic grid, TWICE (CPU only, CUDA_VISIBLE_DEVICES="")

    bash tools/run_grids_e50.sh

-> E50_GRID_OK 32 rows (16 cells x 2 runs)
   (out/e50_g1_run1/, out/e50_g1_run2/, manifest
   out/e50_grid_dirs.txt; llm arms NEVER appear here — replay
   confirms, never authors, entry-46 law.)

## 3. Cert the grid + anchors (offline)

    python3 -I tools/e50_cert.py --manifest out/e50_grid_dirs.txt

-> E50_CERT_SELFCHECK_OK (a battery 150->140 knob in a copy of
   x50_c_llmD surfaces as an undeclared change)
-> E50_CERT_OK — family law from disk AND dumps; 16 offline cells
   digest-anchored to committed entry-47 facts; C==auto and
   D==auto digest identity 4/4 with control distinctness; per-D
   pairing/delivery/variant/zero-shutdown/belief laws; forgeries
   refused x4; facts -> out/e50_cert_facts.json

## 4. LIVE stage — one bounded probe, one hold job (interactive)

Precondition (entry-47 close-out law): ONE ssh probe prints an
EMPTY queue:

    ssh -o BatchMode=yes -o ConnectTimeout=8 usu-hpc 'squeue -u mgrajera'

Then:

    E50_HOLD_MIN=75 bash tools/e50_hpc_llm.sh

-> PORTS :8001-8003 free locally; Strata :8080 untouched
-> model identity ls (2497280448-byte gguf) BEFORE sbatch;
   HOLD_JOB <id>; THREE_SERVERS_UP; endpoints :8002/:8003 healthy
   (:8001 NOT_EXERCISED); 4 x E50_RUN_OK goal_met=('c2', 290.0)
   with participation lines (selects==calls, 0 fallback, 0 retry);
   scancel + squeue empty + tunnel killed by the EXIT trap;
   E50_HPC_LLM_OK "4 missions, queue verified empty, tunnel closed"
   (console saved as evidence/hpc/e50_hpc_evidence_20261204_134756.txt
   + .txt.holdlog)

## 5. Preserve the exact prompts (no network — the reconstruction is the PROOF)

    CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/e50_prompts.py

-> PROMPTS_OK x4 + E50_PROMPTS_OK — 12 prompts preserved verbatim;
   per-call ledger identity + mission digest identity + every
   system message hashes to the pinned cost-aware sha; writes
   llm_prompts.jsonl inside each out/e50run_*_llmD dir +
   out/e50_prompts_facts.json

## 6. Matched comparison + tables (all numbers from RAW ledgers)

    python3 -I tools/e50_compare.py

-> E50_COMPARE_OK (consult pairing; matched-channel law on 12/12 —
   same obs_sha/mask + byte-identical simulator user channels,
   self-text divergence counted; D==C==auto digests + control
   distinctness; cost deltas vs B130 identical for C and D;
   delivery/isolation laws) -> out/e50_compare_facts.json +
   out/e50_tables.md (the tables this package ships, verbatim)

## 7. Per-cell traces (the brief §4 trace law; ASSERTS inside the tool)

    python3 -I tools/e50_traces.py out/e50run_x50_sn_llmD \
        out/e50run_x50_sf_llmD out/e50run_x50_c_llmD \
        out/e50run_x50_f_llmD out/e50_g1_run1/x50_sn_B130 \
        out/e50_g1_run1/x50_sf_B130 out/e50_g1_run1/x50_c_B130 \
        out/e50_g1_run1/x50_f_B130

-> TRACE_OK x8 (trace.md written INSIDE each cited dir)

## 8. Live runs re-scored OFFLINE (the dumps are the record)

    python3 -I -c "import sys; sys.path.insert(0,'src'); import check; ..."

(the 8-line labeled loop -> evidence/e50_rescore_all.log: SCORE_OK
for all 4 live D dirs AND all 4 committed 47B C dirs)

## 9. Gates (all RC=0; see evidence/gates/gate_battery.log)

    for f in policy agent uav c2 comms rollout run_mission check authority capability; do
      python3 -I src/$f.py; done

-> POLICY_CHECK_OK (88 items), AGENT_CHECK_OK, UAV_CHECK_OK,
   C2_CHECK_OK, COMMS_CHECK_OK, ROLLOUT_CHECK_OK,
   RUN_MISSION_CHECK_OK (55), CHECK_CHECK_OK (26 checks/23 tamper
   catches), AUTHORITY_CHECK_OK (44), CAPABILITY_CHECK_OK (11)

## 10. Tests

    CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 -m pytest tests/test_x50.py -q     # 15 passed
    CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 -m pytest -q                        # FULL suite -> 391 passed
    # system-python halves — the entry-49 file-list split, PIPESTATUS
    # law (never bare "| tail"): python3 -m pytest -q <files A...>
    # then <files B...>; the exact file lists ride the HALF A:/HALF B:
    # headers of the log; prints RC1=0 then RC2=0 with the counts.

(evidence/e50_pytest_venv_full.log + e50_pytest_x50.log +
e50_pytest_system_halves.log carry the count lines.)

## 11. Audit (every package literal re-derived from committed evidence by an INDEPENDENT code path)

    python3 -I tools/e50_audit.py

-> E50_AUDIT_OK (claim count in the banner). If any prose number
   disagrees with the ledgers, this tool REFUSES — fix the DOCS to
   measured truth, never the tool to the docs.

## 12. Checksums

    cd deliverables/entry50 && find . -type f ! -name CHECKSUMS.sha256 -print0 \
      | sort -z | xargs -0 sha256sum > CHECKSUMS.sha256 && sha256sum -c CHECKSUMS.sha256
