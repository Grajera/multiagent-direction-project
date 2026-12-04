# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-12-04, closing entry 49 (BOUNDED DELEGATION MADE
REAL, DESIGN §12.17; deliverables/entry49/ committed on
research-improvements). NOTE THE DATE: 2026-12-07 is the day the
class-submission package (deliverables/final_20261207/, entry 44)
was named for. That package is COMPLETE and was NOT touched by
entries 45-49 (nor the submission/ fallback); if the hand-in has
not happened, that is an author action, not a repo task.

WHAT IS VERIFIED COMPLETE (all CPU, all gate-proven):
- the delegation MECHANISM (the brief's §1, shipped):
  authority.agent_grants — six-key named records
  {id,agent,issuer,klass,sites,window_s}, laws enforced at PARSE
  (no self-grants, issuer seated at the window open, rover-tier
  grantees only, DELEGABLE={assignment,work_action}, half-open
  never-overlapping windows, trigger keys UNBUILDABLE), at LOAD
  (fleet + declared-site validation), at RUN (the agent's
  delegated rung + the joule-instant belt: window, capability,
  own gauge vs own datasheet), and from the DUMP (check.py
  re-scores records, seats, every delegated row, and joule
  payability from the energy ledger). Backward compatibility is
  a LAW (holds() never reads grants; map_at identical) and a
  MEASUREMENT: x49 A/B digests == the committed entry-48 twins,
  x49_e_B == the pinned x47_c row, delegated census ZERO across
  all six grant-free cells;
- the x49 stage family (12 yamls, built from x48 bytes, flat-diff
  + parsed guards re-proved at cert): 3 comms conditions x 3
  arms + 3 single-knob probes; 24 grid rows, run-2 = digest-
  identity apparatus proof (labelled as such everywhere);
  E49_SCAN_OK measures the premises (slab-hidden crash_n
  unresolvable from every spawn eye pre-edit — the t=1 delegated
  walk is lawful on DECLARED position, the same source an order
  payload uses; rover_b's 111.8 m eye with margin 108.1 m; the
  planted radio shadow; the rover<->uav legs TRUE through the
  e-cut — comms NEVER suppressed);
- the deterministic ANSWER (CONCLUSIONS.md): BOUNDED DELEGATION
  WINS THE CLOCK IN EVERY CONDITION — goals e/l/n: C
  150/100/100 vs A 200/270/200 vs B 290/270/200 — and pays where
  the ledger shows it: 306 drops (the hangar watch), +80.00 Wh
  duplicate ORDERED shove on an already-cleared site (the
  dispatch law does not retract), rover_a down to 62.01 Wh —
  NOT in bytes (2210 < 2241 non-HELLO);
- the DUTY LAW, measured before it was designed: a work_action
  grant buys the shovel and nothing else (the agent gate's pair:
  shove completes, ZERO confirm rows); an assignment grant keeps
  the dwell/CONFIRM chain — e_C's 89 s confirmer is the very
  rover that shoved; shipped C grants come in PAIRS for that
  reason;
- the probes' honest negatives: a live grant buys neither
  capability (p_cap: refused@46, mission STILL closes 150) nor
  joules (p_batt: gauge 65 < bill 80 at 9.0); a window shorter
  than the leg dies at the shovel point (p_exp@9.0); and the
  predicted entry-45-style battery death NEVER happened — the
  uav's replace law starves even the ACCEPTED ordered push
  (accept@103, re-task@121): p_exp/p_batt NEVER with ZERO
  shutdowns, priced at mission level, headers rewritten to
  ledger truth before commit;
- ENFORCEMENT, three layers, each proven to bite: runtime
  refusal at the act; check.check_authority + tests/test_x49.py
  forging FIVE dump attacks (deleted paper, self-grant relabel,
  self_task into the grant-free twin, phantom release_grant,
  mid-dressed basis) all REFUSED while clean dumps pass; parse-
  side refusal matrix (9 cases) + 4 per-cell cert forgeries;
- observability: TRACE_ALL_OK (12 per-cell trace.md with
  per-cell ASSERTS — every grant-basis row re-checked against
  the dumped windows, backlog/energy cross-checked against the
  cert facts EXACTLY); E49_AUDIT_OK (296 claims re-derived from
  RAW ledgers + committed entry-48/47 facts);
- gates: AUTHORITY_CHECK_OK 44, POLICY 76, ROLLOUT/COMMS/UAV/C2
  OK, AGENT (73 ok lines), CAPABILITY 11, RUN_MISSION 55,
  CHECK_CHECK 26 checks/23 tamper catches; tests/test_x49.py 7
  passed (family law, grant semantics, parse matrix, runtime
  pair + two expiry shapes, 5 dump forgeries, in-process anchor
  digests, comms-blind records); venv pytest FULL 376 passed
  rc=0; system halves 222+7 skipped / 135+1 skipped rc 0+0.

THE OPEN GAPS (loud, not papered over):
- the LLM/RL-directed GRANT CHOOSER was NOT built (the brief
  asked only that the architecture stay compatible — records are
  six-key config data, and every law above binds whatever a
  chooser emits). Zero inferences ran in entry 49; zero
  computational-energy rows exist.
- the hybrid DISPATCH cost is REPORTED, not optimized: the
  replace law re-charges a shove on a cleared site (+80 Wh in
  l_C/n_C); retracting it would move a shipped law this entry
  was bounded not to touch.
- entry 47's arm C (selective LLM) is STILL unrun: usu-hpc was
  unreachable 2026-12-03/04; NO HPC job was ever submitted; the
  one-command resume stands (deliverables/entry47/REPRODUCE.md
  §3). No model substitution, ever.
- the delegation RUNG matches agent+site+window with no klass
  filter (record licenses the LEG, klass licenses the ACT) —
  documented law (trace-tool anomaly on record), first target
  for any future grant-shape review.

AUTHOR DEBTS (unchanged since entry 45): the entry-41/45 visual
eyeball lists (clips/stills/figures) and the cine/GPU window —
none are entry-49 items (nothing visual ships here: HUMAN VISUAL
INSPECTION: nothing owed). 2026-12-07 class-package hand-in: an
author action; the repo did everything asked of it.
