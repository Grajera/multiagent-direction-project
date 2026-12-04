# Entry 50 — INTERFACE: every brief §4 record item -> the exact ledger rows that carry it

Nothing here is a new interface: each item maps to a row type the
simulator ALREADY writes (entry-42/46/47 ledgers). The only new
surface is the NAMED spec key report_prompt and two llm artifacts
inside live run dirs (llm_decisions.jsonl, llm_prompts.jsonl — the
entry-47B preservation route, reused).

| brief §4 item | where it lives (exact rows) |
|---|---|
| the model's decisions | decisions.jsonl: chosen report:contact:<site> / hold_report:contact:<site> (the ARM's law applied); llm_decisions.jsonl (live runs only): per call (t, agent, site-in-sight, role, legal mask, obs_sha, parsed_ok, fallback, action, confidence, reason) — the decision AS THE MODEL ANSWERED IT |
| the local observations available to it | llm_prompts.jsonl: the EXACT reconstructed message stream (system = the frozen variant; user = simulator lines: sight site/dist/seen_s, battery_wh, task=, beliefs=, confirmed=, comms_recent=, recent_own_radio_traffic, "your recent decisions", legal-mask line, JSON contract) + obs_sha pinned per call in llm_decisions (a digest of (obs, mask) — equal obs_sha across arms is the matched-observation PROOF, not a claim) |
| the alternatives it could have chosen | the legal-mask line inside every preserved prompt (["report","hold"] every consult; also asserted equal across C/D per call by tools/e50_compare.py) |
| the resulting transmission | comms.jsonl: ev=send kind=REPORT payload{note:contact, site} (+ the uav's mandatory upward contact reports, which have NO seam decision behind them — the tables separate "seam rep/hold" from "wire contact"); ev=deliver / ev=drop with mid, t_sent/t_delivered |
| how the UAV's belief or assignment changed | coordinator decisions.jsonl rows task:<agent>:<site>:<why> / replace / stale markers + c2 relay sends (payload{relays,site}); per-cell knowledge chain in each trace.md (earliest c2-side landing of a crash_t relay vs FIRST task row naming crash_t — the tool ASSERTS task-after-knowledge in every cited cell) |
| mission success / mission time | decisions.jsonl chosen == goal_met (t); E50_RUN_OK prints goal_met=('c2', 290.0) per live run; T5 goal_t column |
| communication bytes and drops | comms.jsonl payload bytes (T5: sends/delivered/dropped, non-HELLO payload bytes) — no protocol overhead ever added; drops counted by the shipped law |
| simulated energy | energy.jsonl by MODE (drive, push_debris, hover, tx) + wh_left (T6). LABELLED SIMULATED — never "measured" |
| model calls, tokens and latency | llm_decisions.jsonl tok_in/tok_out/latency_ms per call + the participation census printed live (selects == calls, fallbacks, retries) — T8. Measured AT THE SERVER, kept separate from simulated energy |
| decision + event traces (brief §4: model text is NOT proof of reasoning) | trace.md inside every cited dir (seam timeline with distances from the preserved prompts, wire timeline, knowledge chain, ASSERTS inside the tool: decision<->send pairing both directions, enabled_by delivered-before-decision, knowledge-before-task); the pairing law is ALSO re-scored from the dump by check.py (a forged hold next to a real send REFUSES — cert x4, tests/test_x50.py) |

The identity block (scenario.json -> scen.e50) inside each live run
carries {arm, git_sha, goal_met, digest, report_prompt per rover,
sysm_sha per rover, policy_stats, participation, host, python} —
the audit's anchors and the offline-replay target.
