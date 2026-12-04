# Entry 48 — INTERFACE: brief §5 measurement items -> exact ledger rows

All rows live in the run dumps: decisions.jsonl, comms.jsonl,
energy.jsonl, positions.jsonl, shutdowns.jsonl, world_edits.jsonl,
notes.jsonl (instrument on, all cells). "arm X cell Y" = out dirs
e48_g1_run{1,2}/x48_{cond}_{arm}/.

| brief item | exact rows |
|---|---|
| authorized independent actions taken | decisions: chosen "pursue:<site>" (rover self-tasking, arm C cells only — arm A/A0 cells have ZERO pursue rows, asserted); "accept_task:*" (order uptake); "work_start:<cap>:<site>" (a joule the issuer law permitted, basis=order) |
| permission requests made | decisions: chosen "ask:<site>" (roe-1 rung, A cells); wire: QUERY sends rover->c2 (DIRECT link — the [c2,uav] cut never touches them, cert-asserted lag < 1 s) |
| escalations and unanswered requests | wire: QUERY uav->c2 + "forward:QUERY" decision rows; unanswered = ask rows with no matching ANSWER (none in this family: asks 22/20/22 == c2 answers, audit claim 5); un-consumed = answer_yes:crash_t@110 with the asker's query already cleared by its comply@11 (trace e_A) |
| reassignments / reallocations | decisions: second "task:" row for the same site+rover with a different agent tier (e_D: uav task@102 then c2 task:rover_a:crash_n@110); "comply:*"/"accept_task:*" replace rows (crash_t->crash_s replace law at 120-121, e_C/e_B); "revoke_task:*" (D2, exactly one at 105.0) |
| rejections and prevented authority violations | decisions: "refused_work_ok:<site>" (e_D exactly one @204.0); "answer_no:<site>" (A cells: 21/20/22 — the refusal is a LAW (site in c2.tasked), not a mood); refused/revoke rows' seat arithmetic re-scored from the scenario's own grant window by tools/e48_trace.py |
| messages and serialized bytes | comms: ev=="send" rows (bytes field per row; kind != HELLO for the decision-relevant subset). T3 columns: sends / HELLO / bytes_total / bytes_non_hello |
| latency and drops | comms: t_sent/t_queued/t_delivered rows (backlog = t_queued - t_sent > 1 s; l-family held REPORTs + n-family post-goal range queues); ev=="drop" rows (T3 drops column; e_C 278 = the radio-shadow hand's dying retries) |
| movement / sensing / work / radio energy | energy.jsonl per agent per tick: wh_move split by MODE (drive / hover / push_debris(work) / idle) + wh_tx (radio). T4 by-mode table; push law ~80 Wh per hand's declared rate (rover_a 80.06, rover_b 80.48 — audit claim 14) |
| mission completion and delay | decisions: klass mission_goal, chosen "goal_met" (T1); UNMET = none by mission_s 400 (e_C only) |
| decisions made during the outage window | decisions with at_s <= t < until_s (fault block per condition): T3 last column (e: 4-9; l: 11-21; n: n/a, none exists) |
| authority vs communication separated | condition twins differ ONLY in the faults block (builder + cert flat-diff law); c2-direct TASK wires in A cells vs queued ORDER in e B cells (audit claim 16); l-family flush release times + uav-to-c2 distance from positions.jsonl (audit claim 12) |
| modeled physical vs measured inference/hardware | modeled: all energy rows above (sim laws). measured inference: NONE — zero LLM calls this entry (no token/latency row is claimed or claimed-absent-elsewhere); the entry-47 arm-C LLM gap is untouched |

Ledger row shapes (verified against these dumps): decision rows
{t, agent, klass, basis, chosen, decided_by, enabled_by(mid list),
comms(own mid)}; comms rows {ev send/deliver/drop/link_up/
link_down/partition, kind HELLO/ORDER/TASK/QUERY/ANSWER/REPORT,
frm, to, mid, payload{site,cap,work_ok,yes,q_mid,relays,...},
bytes, t_sent, t_queued(deliver), t_delivered(deliver)}; notes rows
{rule: c2.rule4_pick | ..., considered[...]} — the PICK notes are
the primary citation for every "why this hand" claim.
