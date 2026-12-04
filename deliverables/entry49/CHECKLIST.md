# CHECKLIST — Entry 49 vs the brief

| brief item | status | where proven |
|---|---|---|
| §1 close the entry-48 gap with the smallest backward-compatible extension; grants issued by an authorized superior; specify agent/action/scope/validity; no self-grants; cannot exceed the superior's permissions; out-of-grant rejected; expired/revoked rejected; nondelegated scenarios identical; NO elaborate framework | DONE | authority.py agent_grants (6 keys, GRANT_ISSUERS, DELEGABLE, seat-at-window-open, overlap/dupe/window laws); agent.py belt + refusal rows; identity three ways: builder byte-identity, cert anchors vs COMMITTED entry-48 facts (A/B digests equal x48 twins; x49_e_B = pinned x47_c row), T2 census (delegated rows = 0 in all 6 grant-free cells); CHECK_CHECK_OK 26/23; test_x49 parse matrix (9 refusals) + 5 dump forgeries REFUSED, clean dumps PASS |
| §1 agents cannot grant themselves authority | DONE | issuer law (self-grant refused at parse: gate item + test + cert per-cell forgery; dump-side relabel-to-grantee forgery REFUSED by check.py) |
| §2 camera rover bounded LOCAL investigation decisions | DONE | rover_b watch_t: self_task@1.0 -> walk -> confirmed:crash_t@41.0 in every C cell + p_cap (no mission-level control: mission_goal/confirm_accept non-delegable by law; c2's latch identical in all arms) |
| §2 work rover evaluates feasibility and declines, using ONLY explicitly authorized permissions | DONE | rover_a clear_n grant -> shove 9.0-49.0 (basis grant); refusals refused_delegated / refused_grant_expired carry the failing belt's note (physics/capset/armed/gauge_wh/bill_wh); p_cap/p_exp/p_batt = one refusal each |
| §2 physical capability + battery checks INDEPENDENT of authority | DONE | capability gate ("NEVER answers authority or comms" item, unchanged); joule belt re-runs capability + own-gauge-vs-datasheet at the joule instant; check.py joule_payable re-derives from fleet data + energy ledger; probes measure live-grant-vs-physics NO (p_cap) and live-grant-vs-pack NO (p_batt) |
| §2 every autonomous action has verified sim effect + traceable authority basis | DONE | world_edits rows ONLY for granted acts (e_C/l_C/n_C/p_cap: 1 edit; ungranted twin: zero decisions/joules/edits — agent gate pair); basis:"grant" rows re-scored against dumped records (trace assert (g); check.py row laws; forgery (a) — record deleted behind a real grant-basis work_start — REFUSED) |
| §2 no unrestricted mission-level control | DONE | DELEGABLE = {assignment, work_action} ONLY; mission_goal/confirm_accept stay c2's in EVERY cell (cert law; T1 confirmers + goal rows) |
| §3 arms A (centralized) / B (UAV-level delegation) / C (explicit bounded rover delegation), matched comms (esp. C2 uplink loss with local UAV-to-rover comms available), identical physics/sensing/energy/objectives, change ONLY authority/delegation | DONE | x49_{e,l,n}_{A,B,C}: A = x48_A0 bytes, B = x48_B bytes, C = B BYTE-IDENTICAL + 3 records; builder flat-diff + parsed guards re-proved at cert from the DUMPS; scan claim 2 (stage identity across all 12); scan claim 7: rover<->uav legs TRUE (margins 151.2/190.0 m) through the e-cut pair [c2,uav] — comms NEVER suppressed to make delegation look necessary |
| §4 log independent decisions / grants+source / scope+validity / accepted+rejected actions / requests+escalations / messages+bytes+drops / energy by kind / success+time; robotic vs computational energy separate | DONE | INTERFACE.md maps every item to exact rows; T4 (comms incl. backlog law + in-outage decision counts), T5 (energy BY MODE, labeled MODELED); computational energy: ZERO rows — ZERO inferences run, stated not hidden |
| §5 prove nondelegated behavior unchanged | DONE | three ways (above) |
| §5 authorized rover action succeeds under a valid grant | DONE | e_C: self_task@1.0 (grant) -> work_start 9.0 (grant) -> world edit -> confirmed@89.0 (duty law) -> goal 150.0 |
| §5 same action rejected without a grant | DONE | agent-gate ungranted twin: EMPTY decision list, zero wheels/joules/edits; A/B census zero delegated rows; forgery (c): self_task forged into the GRANT-FREE B dump -> gate REFUSES |
| §5 out-of-scope / forged / invalid grants cannot authorize | DONE | parse matrix (undeclared site, empty scope, overlap, dupe id, reversed window, trigger key, tier grantee, mission_goal klass, self-grant) all refuse; per-cell cert forgeries; dump forgeries refused; scope measured live: p_cap's grant to a task_cap:survey site REFUSES the act at the belt |
| §5 capability/energy limits still apply | DONE | probes + belt + notes; p_batt ZERO shutdowns because the uav's replace law starves the ordered shove FIRST (measured; probe headers rewritten to ledger truth) |
| §5 a real mission outcome changes | DONE | C goal 150.0/100.0/100.0 vs A 200.0/270.0/200.0 vs B 290.0/270.0/200.0; probes flip C's chain to NEVER with a single refusal row |
| §5 run authority/policy/agent/C2/communication/rollout tests + full regression | DONE | gate battery (10 banners, all RC=0) + test_x49 7 passed + test_x48 4 passed + system halves 222+7skipped / 135+1skipped RC 0+0 + venv FULL 376 passed rc 0 |
| §5 several matched scenario conditions, not duplicate reruns | DONE | e/l/n matched fault-twins (only the [c2,uav] cut window moves; scan claim 2) + 3 single-knob probes; run-2 exists ONLY as digest-identity apparatus proof and the tables say so |
| §6 separate Entry 49 package; commit WITHOUT modifying Entry 44 submission or Entry 45-48 results | DONE | this directory, committed separately; final_20261207/, submission/, deliverables/entry45..48/, every pinned digest/ledger/checkpoint UNTOUCHED (git diff shows src/+tools+scenarios+tests+docs+this package only) |

CONSTRAINT AUDIT: no new robot types; NO new simulator physics —
src/ changes are the authority RECORD mechanism + the agent's
delegated rung + the dump gate (entry 48's documented gap was a
CAPABILITY gap; closing it REQUIRED an authority.py change, which
the brief §1 itself asked for — "smallest backward-compatible
extension", and the anchors + census bound that extension); no
RL training framework, no new Isaac/camera system, no HPC infra;
grid CPU-only (CUDA_VISIBLE_DEVICES=""); CPU deterministic policies
for every arm; LLM/RL-directed delegation stays COMPATIBLE by
construction (records are six-key config data; every law binds
whatever a chooser emits) and was NOT built this entry; entry-47
arm C stays UNRUN, no HPC connection attempted at any point;
Strata NEVER touched; no GPU used anywhere.

HUMAN VISUAL INSPECTION: nothing owed — no figures, clips or PDFs
ship in Entry 49, and no visual claim is made anywhere in the
package.
