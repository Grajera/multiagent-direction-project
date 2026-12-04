# Entry 47B — CHECKLIST (brief §1-§6 item by item + constraint audit)

## §1 Verify HPC
- [x] SSH + SLURM queue: first probe returned EMPTY queue
      (evidence/hpc/e47b_hpc_console_*.log).
- [x] Model files exist UNCHANGED: ~/e42/model/
      Qwen3-4B-Instruct-2507-Q4_K_M.gguf 2497280448 bytes, Dec 2
      (evidence/hpc/e47b_hpc_model_and_serverlogs.txt; three
      llama-server load lines point at exactly that path).
- [x] Working inference environment: THREE_SERVERS_UP, per-pid GPU
      memory trail (evidence/hpc/e47b_hold_1887.out); llama.cpp /
      entry-42 scripts NOT rebuilt (tools/hpc/serve_hold.slurm
      scp'd AS-IS — BRIEFING).
- [x] Reuse of the proven entry-42/46 three-endpoint Qwen3-4B setup:
      tools/e47_hpc_llm.sh executed UNMODIFIED (git diff empty for
      it).
- [x] SLURM allocations ONLY (job 1887, debug partition, sacct trail
      evidence/hpc/e47b_sacct_1887.txt; Elapsed-field quirk recorded
      RESULTS §0, not hidden).
- [x] Strata kept running and NEVER touched (port 8080 vs tunnel
      :8001-8003; free-port check before the tunnel; BRIEFING).

## §2 Complete arm C, with verification
- [x] Four prepared x47 *_llmC missions via the existing scripts:
      E47_RUN_OK x4 (evidence/runs/ + evidence/
      e47b_hpc_console_*.log lines).
- [x] Each model received ONLY its authorized agent-specific
      observations: per-agent endpoints pinned in the yamls (:8002
      rover_a, :8003 rover_b); every llm_decisions row's agent
      matches; contact_report prompt contents preserved (see next
      item) and contain only own sight/gauge/task/beliefs/radio;
      audit re-checks endpoint attribution per call.
- [x] Report AND hold decisions actually execute: consult-pairing
      law asserted (report => EXACTLY ONE matching wire send at the
      same t; a hold => ZERO sends — asserted per run; C produced 0
      holds, the zero-byte direction proven on the committed B130/
      silent cells and re-shown by e47b_compare pairing counts).
- [x] Optional withheld messages generate no transmitted bytes: law
      asserted; C measure: 0 withheld (labelled as measured absence;
      entry-47 committed cells prove the direction).
- [x] Reports affect UAV/hierarchy knowledge only after lawful
      delivery: t_delivered 100.220625 (relay of the t=1 report,
      queued behind the declared [c2,uav] cut) BEFORE the first
      crash_t task row t=102.0 on all four runs; rollout's shipped
      enabled_by audit law mirrored exactly (e47b_compare; C runs
      clean; shipped COMMS_AUDIT_OK in-run too).
- [x] Independent agent decisions recorded: llm_decisions.jsonl per
      run, per-agent, raw response verbatim; separate llama-server
      per agent (no shared decoder state).
- [x] No hidden fallback counted as an LLM decision: fallbacks 0,
      content retries 0, selects==calls 12/12 EXERCISED
      (participation law enforced in-run AND re-derived at audit).
- [x] Prompts/responses/actions/metadata preserved: responses+tokens+
      latency+confidence+obs_sha+mask in llm_decisions.jsonl; the
      EXACT prompt messages in llm_prompts.jsonl (E47B_PROMPTS_OK —
      reconstruction proof: per-call obs_sha/mask/ledger-row
      identity + digest equality vs the live dump; zero network).

## §3 Controlled comparison A/B/C
- [x] Matched configs: the four committed x47_{sn,sf,c,f} maps with
      arms _auto (A automatic), _B130 (B selective deterministic),
      _llmC (C selective LLM), silent as committed negative control;
      SAME inline coordinator tasker in every member (isolation law
      asserted per C dump). T5/T6/T7 (evidence/e47b_tables.md).
- [x] Deterministic ablation executed: T4 (committed generator,
      --llmrun) — fixed pattern A reproduces C's decisions 4/4; the
      stronger form: digest identity C==auto 4/4 (RESULTS §3).
- [x] Interface vs information vs model reasoning separated by
      evidence: committed entry-47 grid (A/auto vs silent = the
      interface/information axis; goal_t invariant 290.0), T4 +
      digest identity (model reasoning contribution = ZERO), C vs
      B130 deltas (bytes +226/+226/+705/+653, sf drops 57 vs 9,
      rover_a SIMULATED drive 5.96 vs 0.00 Wh = what the model's
      decision cost).
- [x] No scenario changed after seeing outcomes: git diff fdca3be --
      scenarios/ EMPTY; the four llmC yamls are the ones entry 47
      built and certified BEFORE any live call existed.

## §4 Costs from existing telemetry
- [x] Messages attempted/delivered/dropped/withheld: T5 (sends/
      delivered/dropped; seam rep/hold decisions; wire contact
      count incl. the uav's own mandatory upward reports — split in
      the T5 note).
- [x] Serialized payload bytes: bytes_total + bytes_non_hello (T5 +
      facts json).
- [x] Delivery latency: contact leg split rover->uav max vs
      uav->c2 max (98.220625 s store-and-forward on reporting arms
      vs ~0.3 s post-cut).
- [x] Per-agent simulated movement/sensing/work energy: T6 by-mode
      (drive/hover/push/idle/tx Wh + wh_left) — labeled SIMULATED,
      never "measured" (brief §4 law; energy wording audit-checked).
- [x] LLM calls/tokens/latency: T7 + RESULTS §2 totals (12 calls,
      5246/732 tok, 252.445-430.255 ms).
- [x] Mission completion + coordination failures: goal_met c2@290.0
      all 16 arm-cells; zero shutdowns; zero refusals.
- [x] Authority compliance: AUTHORITY_OK in-run x4 AND offline
      re-score x4 (evidence/e47b_rescore_all.log).

## §5 Preserve previous work
- [x] Entry 49 authority implementation + global simulator laws:
      git diff fdca3be -- src/ scenarios/ EMPTY; gate battery
      re-passes them (POLICY 76 / AUTHORITY 44 / CHECK 26+23 /
      RUN_MISSION 55 / CAPABILITY 11 / AGENT UAV C2 COMMS ROLLOUT,
      all RC=0 — evidence/gates/).
- [x] PPO checkpoints: unchanged, never retrained (nothing RL ran;
      no GPU job locally).
- [x] Entry 44 class submission (final_20261207/ + submission/)
      untouched; deliverables/entry47/ byte-identical; entries
      41-46, 48, 49 packages untouched.
- [x] HPC availability: never lost this session — the one bounded
      precondition check passed; no partial-run contingency needed
      (nothing to preserve partially: the stage completed).

## §6 Deliverables
- [x] Entry 47's T3/T4 completed: evidence/e47_results_tables.md
      (full T1-T4, generated) — this package commits them verbatim
      in RESULTS §2.
- [x] Separate Entry 47B addendum: deliverables/entry47b/, committed
      apart from everything else.
- [x] Actual decision traces: 12-call table (RESULTS §1) + trace.md
      inside each run dir (wire+decision timelines incl. the LLM
      call rows beside the action each chose) + raw texts + prompts
      on disk.
- [x] Measured comparison tables: T5/T6/T7 verbatim +
      e47b_compare_facts.json.
- [x] Deterministic ablation: T4 + digest identity.
- [x] Negative results: RESULTS §6 + CONCLUSIONS 1/2/5.
- [x] Reproducibility: REPRODUCE.md (incl. the corrected --llmrun
      form; the committed entry-47 §3 bug is LOUD in RESULTS §6 and
      BRIEFING, its file left byte-identical).
- [x] Targeted verification + regressions: e47b gates (prompts,
      compare, audit), offline re-score x4, gate battery, full venv
      pytest + system halves, py_compile (logs in evidence/).
- [x] Entry 50 NOT automatically begun.

## Constraint audit
- src/, scenarios/, checkpoints, class packages: MOVED NOTHING
  (git diff fdca3be: tools/e47b_prompts.py, tools/e47b_compare.py,
  tools/e47b_audit.py, this package).
- Strata NEVER touched; SLURM-only GPU use; tunnel cleaned; queue
  verified empty.
- No model substitution; one model, same as entries 42/46.
- Energy wording: every Wh figure SIMULATED; hardware trail =
  nvidia-smi + server tokens only, declared.
- Visual claims: NONE made. HUMAN VISUAL INSPECTION: nothing owed
  (no figures/clips/PDF in this package).
