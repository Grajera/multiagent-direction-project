# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-12-04, closing entry 50 (THE COST-AWARE PROMPT MEASURED
ZERO — the always-report pattern at the report seam is PROMPT-
INVARIANT, DESIGN §12.19; deliverables/entry50/ committed on
research-improvements). NOTE THE DATE: 2026-12-07 is the day the
class-submission package (deliverables/final_20261207/, entry 44)
was named for. That package is COMPLETE and was NOT touched by
entries 45-50 (nor the submission/ fallback); if the hand-in has
not happened, that is an author action, not a repo task.

WHAT IS VERIFIED COMPLETE (entry 50):
- the four-condition stage: x50 family = 24 yamls built from the
  committed x47 bytes (flat VALUE-diff guard: variant; plus for
  llmD ONLY the two report_policy.report_prompt keys — re-proved
  at cert from every dumped scenario.json); 16 deterministic cells
  digest-anchor to entry-47's committed facts (the stage never
  moved); grid 16 cells x 2 runs = 32 manifest rows, run-2 =
  digest-identity apparatus proof (labelled as such in the tables);
- the ONE src/ change (policy.py): NAMED spec key report_prompt ∈
  {standard, cost_aware}, default keeps the 47B bytes, refused on
  non-llm wearers; BOTH prompts frozen at pinned sha256 IN THE
  POLICY GATE, and the pins proved equal to the PRESERVED live
  prompt streams (C = the committed 47B stream; D = every
  preserved prompt in the 4 live runs) — the brief §5 one-shot /
  no-re-tune law is machine-checkable, not prose;
- the LIVE D arm: entry-42 serving route AS-IS, one bounded queue
  probe (empty), ONE hold job (1889, adrian RTX 5090), the SAME
  2497280448-byte Qwen3-4B gguf (no substitution), :8002/:8003
  exercised / :8001 NOT_EXERCISED labelled, participation census
  selects==calls 12/12, 0 fallbacks 0 retries, scancel + queue
  verified empty, ports :8001-8003 free-checked ON the record,
  Strata :8080 NEVER touched; the 4 live dirs RE-SCORED offline +
  offline-replayed from their own scenario.json to their stated
  digests (DETERMINISM by replay, never re-authoring);
- the MEASUREMENT (census law: n=1/map, temp 0, no significance
  statistics): the cost-aware prompt changed ZERO decisions — 12/12
  reports, 0/12 holds; matched-channel law proved per consult
  (identical obs_sha + mask; simulator user-channel bytes
  identical; the arm's self-replayed-reason channel counted:
  8/12 raw-identical, 4/12 self-text-only — flipped ZERO);
  digest(D) == digest(C) == digest(auto) on all four maps,
  distinct from B130/silent/base; goal_t 290.0 in all 24 cells;
  ablation: D's report-all pattern == the auto arm's own law
  (T9 identity 4/4) — attribution law now PROMPT-INVARIANT; costs
  vs the UNCHANGED B130 identical for D and C (bytes +226/+705/
  +226/+653 non-HELLO; sf drops 57 vs 9; rover_a drive SIMULATED
  5.96 vs 0.00, 6.58 vs 5.54 Wh); what the prompt DID change:
  uniform 0.95 confidence (was 0.95-0.99), cost vocabulary in the
  reasons, and its OWN price at the server: prompt tokens
  5246 -> 8198 (+56.3%), completion 732 -> 813, latency band
  252.445-430.255 -> 305.274-486.816 ms;
- two APPARATUS laws kept loud: belief contamination (the sighted
  site is already in beliefs with seen_s == t at 12/12 consults —
  the duplication cue is unactionable, and the D reasons assert
  "no prior belief" against the shown line: a flaw of the authored
  prompt, NOT re-tuned away per the one-shot law), and the
  SELECTION effect (policies build their own menus; sf/f B130
  gains (245.0/195.0) events and loses (187.0/205.0) — cross-
  policy per-event tables must carry "NO EVENT" rows; B130 held
  6 of its own 12 events and won the far-map costs);
- enforcement proven to BITE at three layers: runtime pairing
  (report => exactly one send; hold => zero bytes) re-scored from
  every dump; forged report->hold beside its send REFUSED (cert
  x4, test_x50 tmp copy); cert self-check catches a 150->140
  battery knob as undeclared. tests/test_x50.py 15 passed; gates
  battery 10/10 RC=0 (POLICY_CHECK_OK 88 items); venv FULL pytest
  391 passed RC=0; system halves 222 passed+7 skipped RC1=0 /
  150 passed+1 skipped RC2=0; E50_AUDIT_OK (88 claims re-derived
  by an independent path — its first run caught FOUR of its own
  mirroring bugs before it ever said OK);
- the package deliverables/entry50/: BRIEFING (both prompts
  verbatim + model config), INTERFACE (brief §4 item -> exact
  ledger row), RESULTS (tables GENERATED from raw ledgers;
  negatives LOUD), CONCLUSIONS (6 findings + limitations),
  REPRODUCE (every command as run + expected banners), CHECKLIST
  (brief §1-§6 + constraint audit), configs/ 24 yamls, evidence/
  (HPC console + holdlog, 4 live D run dirs, 4 B130 dirs, facts +
  all tool logs, gates, 3 pytest logs); CHECKSUMS.sha256
  sha256sum -c CLEAN. NO figures/clips/PDF (HUMAN VISUAL
  INSPECTION: nothing owed).

OPEN QUESTIONS (author's call, NOT started):
- the seam gap NARROWED, it did not close: stating cost LAWS moved
  nothing; what a chooser would need is a USABLE LOCAL consequence
  signal the observation actually carries — who reported what
  (contact-report ACKs / "known to command via REPORT, not via my
  eyes"), and an estimate of what THIS message would move. That is
  an OBSERVATION-side change; entry-46/47/47B/50 together show the
  deterministic B130 is the only working chooser precisely because
  distance is in the observation;
- B130's own threshold is STILL author-calibrated (entry-47's
  confound untouched) — an un-calibrated deterministic chooser is
  open;
- entry-49's grant-chooser idea stays weakened: both seam families
  measured NO at temperature 0; records still chooser-shaped;
- the C-vs-D menu identity is a property of SAME-policy streams;
  any future cross-arm per-event design must handle the selection
  effect by construction.

UNTOUCHED (verified by git diff since 0038a3d): all src/ except
policy.py; every prior scenario; all pinned digests/ledgers/
checkpoints (READ-only); final_20261207/ + submission/ fallback;
entry-41..49 packages (the 47B C runs RE-SCORED in entry 50's
evidence, never rewritten); entry-49's authority implementation.

ONE-COMMAND REPRODUCE: see deliverables/entry50/REPRODUCE.md —
build -> grid (run_grids_e50.sh) -> cert -> [ONE probe, then
E50_HOLD_MIN=75 bash tools/e50_hpc_llm.sh — author-run,
interactive] -> prompts -> compare -> traces -> gates -> pytest
-> e50_audit. Expected banners: E50_BUILD_OK, E50_GRID_OK 32 rows,
E50_CERT_SELFCHECK_OK + E50_CERT_OK, E50_HPC_LLM_OK,
E50_PROMPTS_OK, E50_COMPARE_OK, TRACE_OK x8, POLICY_CHECK_OK 88,
391 passed (venv FULL), E50_AUDIT_OK.
