# INTERFACE — Entry 49: the brief's per-agent logging items -> exact ledger rows

Every row named below EXISTS in the committed run dirs
(evidence/cells/ for the cited ones; all 24 dirs live in the grid
logs + cert manifest). `tools/e49_trace.py` prints these per cell
with per-cell ASSERTS, and `check.check_authority` re-scores them
from the dump — nothing here is prose about behavior.

| brief §4 item | exact rows (files: decisions.jsonl / comms.jsonl / energy.jsonl / scenario.json) |
|---|---|
| decisions made independently by each agent | `self_task:<site>:delegated` with `basis:"grant"` (x49_*_C carry 2, both t=1.0: rover_a crash_n, rover_b crash_t); the joule-instant belt re-decides at `work_start` time — refusal rows `refused_delegated:<site>` / `refused_grant_expired:<site>` (klass work, basis own, latched once) are the independent NOs. The delegated leg emits NO `pursue:` row: the record IS the decision (measured census). |
| grants received and their source | `scenario.json -> authority.agent_grants`: `{id, agent, issuer, klass, sites, window_s}` (dumped from the loaded scenario; exactly the 6 delegated members carry them — A/B cells carry ZERO end to end). Source = `issuer`, and the DUMP re-proves the issuer was seated for that klass at the window open (check.py issuer-seat law). |
| grant scope and validity conditions | `sites` + half-open `window_s:[t0,t1)` in the record; trace §A prints, per granted agent, EVERY decision row inside each window and marks GRANT-basis rows; trace assert (g) re-checks every basis=="grant" row's t against the dumped windows. `release_grant:<site>` (klass assignment, basis own) marks the delegation dying: e_C/p_exp/p_batt carry `rover_b@400.0` (window edge = mission end). |
| actions accepted/rejected under grants | accepted: `work_start:push_debris:crash_n` / `work_done:...` with `basis:"grant"` and `enabled_by:null` (a grant cites the RECORD, never a mid — a mid beside basis grant FAILS the gate); the act's effect is the `world_edits.jsonl` row (1 slab removal in e_C/l_C/n_C/p_cap). Rejected: the two refusal row kinds above, plus the notes (instrument=True): rule `rover.delegated_joule_check` with `physics` / `capset` / `armed` / `gauge_wh` / `bill_wh` / `why` — p_cap's note says `no:no_cap` with the grant LIVE; p_batt's says `physics:"ok"` with `gauge_wh < bill_wh`. |
| permission requests and escalations | NONE NEW SHIPPED, NONE USED: ask/answer rows = 0 across all 12 cells (entry 48's ask rung stays dark; grace_proceed exists nowhere in the family). Escalation-shaped rows that DO exist: refusals (the hand says no and the ledger shows WHY) and `release_grant` (authority lapsing is a row, not an assumption). |
| messages exchanged, bytes, drops | `comms.jsonl` per row (`t_sent/ev/kind/frm/to/bytes`, `t_queued` rides DELIVER rows); the tables' T4 prints totals / non-HELLO bytes / sends / drops / backlog rows (t_queued - t_sent > 1 s — entry-48 law) / decision rows inside the declared outage. Trace prints the same per cell and cross-checks backlog against the cert facts EXACTLY (HELLO beacons never queue — the comms.py law, measured family-wide). |
| energy movement/sensing/work/radio | `energy.jsonl` rows BY MODE — T5 prints drive / push_debris / hover / idle + tx per agent + final wh_left. Labeled SIM-MODELED Wh. |
| mission success and time | `goal_met` rows (T1 prints t or NEVER); the pair law is visible as >=2 distinct `confirmed:crash_n` agents per succeeding cell (trace assert (f)). |
| robotic vs computational energy | robotic: T5 only. computational: ZERO rows anywhere — ZERO inferences ran (CPU deterministic policies; entry 46/47 seams dark). No token/latency/compute-Wh number in this package may be mixed with T5 columns; none exists to mix. |

Grant-vs-order coexistence, the brief's distinction made readable:
in x49_e_C rover_a carries `self_task ... basis:"grant"` (t=1.0)
and `accept_task ... basis:"order", enabled_by:["m000103"]`
(t=103.0) in the SAME ledger — which regime authorized which act
is a per-row field the gate re-scores, not a narrative.
