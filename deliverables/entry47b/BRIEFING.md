# Entry 47B — BRIEFING: the live-LLM communication arm, run and measured

Entry 47 (commit 7ca94d9) shipped the hangar stage where the OPTIONAL
contact REPORT is the only lawful knowledge path, certified the
deterministic arms (A automatic / B130 criterion / silent), and left
arm C — a LIVE small model at the same selective seam — at ZERO live
evaluations because the usu-hpc cluster was unreachable (close-out
law: bounded retries, partial preserved honestly, one-command resume —
memory entry47-hpc-outage-closeout-law). This addendum EXECUTES that
resume the day connectivity returned, completes T3 (measured inference
cost) + T4 (fixed-pattern ablation), and adds the matched A/B/C
comparison (T5/T6/T7) the brief asked for. The committed
deliverables/entry47/ package is UNTOUCHED; this package is
separately committed and SUPERSEDES only its open gap.

THE QUESTION (brief): do independent LLM agents make USEFUL
selective-communication decisions — better than a deterministic local
policy, at measurable cost? THE MEASURED ANSWER, in one line: **NO on
this family — the live 4B model reported at all 12 of 12 consults
(0 holds), a fixed always-report pattern reproduces its decisions
cell-for-cell on all 4 maps, and its missions are DIGEST-IDENTICAL to
the deterministic auto-report arm; the selective deterministic arm
B130 stayed strictly ahead on the far maps and the model paid the
auto arm's cost.** Full findings in CONCLUSIONS.md.

WHAT RAN (route UNCHANGED from the entry-42/46 law — nothing rebuilt):
  * precondition: `ssh usu-hpc 'squeue -u mgrajera'` → EMPTY queue;
  * `E47_HOLD_MIN=75 bash tools/e47_hpc_llm.sh` — ONE command, the
    committed self-cleaning script UNMODIFIED: hold job 1887 (debug
    partition, node adrian, RTX 5090), THREE llama-servers UP serving
    the SAME model file as entries 42/46
    (~/e42/model/Qwen3-4B-Instruct-2507-Q4_K_M.gguf, 2497280448
    bytes, unchanged since Dec 2 — evidence/e47b_hpc_model_and_
    serverlogs.txt), one instance PER AGENT (:8002 rover_a, :8003
    rover_b; :8001 serves the entry-42 script and is NOT_EXERCISED —
    no uav seam in this family, labelled, never counted), host-key
    pinning THROUGH the jump, four missions, scancel, queue verified
    EMPTY, tunnel killed;
  * the four x47 {sn,sf,c,f}_llmC missions via the committed
    tools/e47_run.py — E47_RUN_OK x4, participation law (selects ==
    calls, every seam EXERCISED), isolation law (zero
    task_answer_policy/task_policy armed), replay-swap into
    scenario.json, then re-scored OFFLINE (check.score green x4, no
    network — evidence/e47b_rescore_all.log);
  * tools/e47_tables.py --llmrun x4 → T3/T4 (E47_TABLES_OK);
  * tools/e47b_prompts.py → the EXACT prompts each server received,
    reconstructed zero-network with per-call obs_sha/mask/ledger
    identity + digest identity proven (E47B_PROMPTS_OK, 12 prompts);
  * tools/e47b_compare.py → the matched A/B/C tables + the brief §2
    laws asserted per run (E47B_COMPARE_OK);
  * tools/e47b_audit.py → every RESULTS/CONCLUSIONS number re-derived
    from RAW ledgers by an independent code path (E47B_AUDIT_OK).

WHAT THIS PACKAGE DOES NOT DO:
  * src/ and scenarios/ are UNCHANGED (git diff HEAD: only the three
    new tools/e47b_*.py tools + this package + the house logs; entry
    49's authority mechanism and every simulator law untouched — the
    gate battery in
    evidence/gates/ re-passes them: POLICY_CHECK_OK (76 items),
    AGENT_CHECK_OK, UAV_CHECK_OK, C2_CHECK_OK, COMMS_CHECK_OK,
    ROLLOUT_CHECK_OK, RUN_MISSION_CHECK_OK (55 items),
    CHECK_CHECK_OK (26 checks/23 tamper catches), AUTHORITY_CHECK_OK
    (44 items), CAPABILITY_CHECK_OK (11 items) — all RC=0);
  * NO PPO checkpoint touched or retrained; final_20261207/ +
    submission/ UNTOUCHED; entry-41..49 packages UNTOUCHED;
  * NO model substitution and NO second model anywhere (brief §1
    honored — the queue check, the hold, the four missions all used
    the same Qwen3-4B-Instruct-2507-Q4_K_M.gguf);
  * Strata (this box's serving GPU, port 8080, this very session)
    NEVER touched — the tunnel used local :8001-8003 only, which were
    verified free BEFORE opening; GPU compute happened only on the
    HPC GPU via SLURM;
  * no Entry 50 started;
  * NO visual artifact ships, so NO visual claim is made anywhere:
    HUMAN VISUAL INSPECTION: nothing owed.
