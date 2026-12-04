# Entry 50 — CHECKLIST: the brief, item by item, plus the constraint audit

## §1 Preserve + reuse

* [x] Entry 47, 47B, 49 packages byte-identical (git diff at entry
  close: only src/policy.py + new x50 yamls + new tools/tests/
  deliverables); entry-47B live C runs REUSED as condition C,
  re-scored green x4, never rewritten; final_20261207/ +
  submission/ UNTOUCHED; all checkpoints/ledgers/digests read-only
  (git diff shows no touched pinned artifact).
* [x] Same scenario family (x50 = parsed-diff copies of x47, 16
  digest anchors to committed entry-47 facts), same roles, same
  comms/authority/confirm/energy laws (9 of 10 src modules
  byte-identical; gate battery green), same decision seam (entry-46
  report_policy), same Qwen3-4B inference infra (same gguf bytes,
  same hold script UNMODIFIED, no HPC rebuild).

## §2 Four conditions, same observations/actions

* [x] A auto (x50_*_auto, and the no-knob x50_* base row carried);
  B = x50_*_B130 UNCHANGED (select_dist_m 130.0, digest-equal to
  committed entry-47 B130); C = x50_*_llmC parsed-identical to
  x47_*_llmC, evidence = committed 47B live runs (labelled REUSED);
  D = x50_*_llmD = C bytes + ONLY report_prompt: cost_aware per
  rover (flat VALUE diff re-proved from every dumped
  scenario.json).
* [x] Same observations and actions except the documented
  consequence info: matched-channel law PROVED per consult — same
  obs_sha, same legal mask, byte-identical simulator user channels
  on 12/12; only the system message differs; the one legitimate
  second-order difference (the arm's self-replayed reason memory)
  is counted (8 raw-identical / 4 self-text-only) and confined by
  assertion to that block.
* [x] Identical mission/authority rules: single-variable family law
  + the stage never moved (anchors) + zero shutdowns per D cell.

## §3 What D may be told — and what it may NOT

* [x] Allowed facts all present and ONLY law-derived: report can
  lead to a fresh task and the replace law pulls a walking hand
  (mid-joule hands answer why=busy); premature reassignment wastes
  travel + new legs charged fresh; withholding can leave command
  ignorant (no one else may speak); sending costs ledgered bytes +
  battery draw + queue/drop behavior (recent_own_radio_traffic
  shows its own past sends). All from shipped sim laws + the
  agent's own observation fields.
* [x] Forbidden, verified absent (policy gate + test_x50.py assert
  the prompt contains no "130"/"B130"/"select_dist"/"threshold", no
  hidden outcomes, no future assignments, no other agent's state,
  no per-map hold instruction): the prompt is MAP-AGNOSTIC and
  identical on all 4 maps (single sysm sha across 12 calls).
* [x] Neutral presentation: both costs stated ("neither is safe by
  default" — asserted substring); holding's non-costs stated too
  (dwell/confirm/answers run regardless).

## §4 Record everything (see INTERFACE.md row-for-row)

* [x] decisions (decisions.jsonl + llm_decisions.jsonl), local
  observations + alternatives (llm_prompts.jsonl + obs_sha/mask),
  transmission (comms send/deliver/drop), belief/assignment changes
  (task rows + relays + knowledge-chain ASSERTS in trace.md),
  success/time (goal_met 290.0 x24 cells), bytes/drops (T5),
  simulated energy (T6, labelled), calls/tokens/latency (T8 +
  participation census).
* [x] "The model's text is not proof of its reasoning": decisions
  and event traces carry the claims; the reason strings are
  reported as TEXT ONLY (§3 of RESULTS) — and the belief-
  contamination case shows exactly why text alone would have
  misled.

## §5 Controls

* [x] Every D number compared against the UNCHANGED B130 cell (the
  B130 digests anchor to entry-47's committed facts — the criterion
  was never re-tuned for entry 50).
* [x] Deterministic policy matching the observed LLM decision
  pattern: report-all == the auto arm's own law; digest(D)==
  digest(auto) 4/4 (post-hoc pattern fit labelled; entry-46/47B
  law applied to the new arm).
* [x] Improvements AND harms reported: the improvement column is
  literally ZERO at decisions/physics; the costs the prompt itself
  added (+56.3% prompt tokens, +81 completion tokens, widened
  latency band, flattened confidence) are in T8/§3; B130's
  superiority restated with its numbers.
* [x] NO repeated tuning on the test maps: the prompt was authored
  once and ran once — machine-proven by the frozen sha pins
  (authored == shipped == preserved-on-the-wire 12/12; the policy
  gate would REFUSE any edited bytes). No new conditions were
  needed because no tuning happened; the package states these maps
  are NOT held out for future prompts (limitation, not gloss).

## §6 Deliverables + constraints

* [x] Separate package deliverables/entry50/: BRIEFING (exact D +
  C prompts verbatim, model config: gguf/Qwen3-4B-Instruct-2507-
  Q4, temp 0.0, max_tokens 120, timeout 60 s, llama-server ctx
  8192/n-gpu-layers 99/-np 4), INTERFACE (brief §4 -> rows),
  RESULTS + evidence/e50_tables.md (matched traces + results +
  cost tables), CONCLUSIONS (negative findings + limitations LOUD),
  REPRODUCE (commands + banners), CHECKLIST (this file), configs/
  (24 yamls), evidence/ (HPC console + holdlog, 4 live D run dirs
  with 6 ledgers + llm_decisions + llm_prompts + scenario.json +
  trace.md + run.log, 4 B130 grid dirs + grid_run.log, cert/
  compare/prompts facts + logs, rescore log, gates, pytest logs),
  CHECKSUMS.sha256.
* [x] Verified tests: tests/test_x50.py 15 passed (prompt-interface
  laws incl. frozen pins vs the committed 47B stream; evidence laws
  incl. per-map OFFLINE REPLAY determinism from the committed
  dumps; forginess: forged hold REFUSED); gate battery 10/10 RC=0
  (POLICY_CHECK_OK 88); venv FULL pytest green; system halves green
  (PIPESTATUS law).
* [x] Constraints: NO new robot types, NO RL training (no
  checkpoint read for training, none retrained), NO authority-law
  change (authority.py byte-identical; AUTHORITY_CHECK_OK 44), NO
  new visualization infrastructure (no figures/ clips/PDF in this
  package; HUMAN VISUAL INSPECTION: nothing owed), NO new scenario/
  site/fault, NO new LLM interface; previous packages and the class
  submission untouched; Strata :8080 NEVER touched; one hold job;
  queue verified empty; ports :8001-8003 free-checked ON the record;
  model never substituted.
