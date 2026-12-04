# Entry 47 — INTERFACE (what the seams promise, and what changed)

## Reused UNCHANGED (the brief: "do not build a second simulator")

- the entry-46 report seam in src/agent.py: consulted ONLY at a fresh
  own-eye sight, mask {report, hold}; decision rows
  `report:contact:<site>` / `hold_report:contact:<site>`; the note
  `rover.report_policy.select` carries the observation the arm saw
  (obs_sha256) and its own reason. Knob ABSENT = shipped auto-send,
  zero rows; check.py's tamper gate refuses rows-without-knob AND
  knob-without-rows, both directions.
- mandatory channels untouched: CONFIRM REPORTs (never maskable),
  the ORDER, HELLO (never carries site beliefs — so report/hold is a
  true information gate), c2 rule 3 two_agents counting.
- the store-and-forward law (comms.py): a REPORT raised during the
  uplink cut QUEUES and delivers at 100.22 s — measured again here
  (the uav's upward relay of the hangar-site contact reaches c2 at
  exactly that instant: the coordinator knows from t~2, c2 from 100.2).
- the x46 stage bytes, the three llama-server endpoints/model,
  tools/hpc/serve_hold.slurm, the participation law, the replay-swap
  rescore — all reused verbatim.

## Added (policy arms only, default OFF everywhere else)

src/policy.py, three new deterministic report arms (POLICY_CHECK_OK
now 76 items, incl. 10 new entry-47 conditions):
- `auto_report` — always report / always state (wire-identical to the
  no-knob default by law, plus decision rows);
- `silent_report` — always hold/withhold (negative control);
- `selective_report` — report iff `sight.site_dist_m <=
  spec.select_dist_m`; RAISES at load without the knob and at any
  disclosure mask (no criterion there = apparatus bug, never 0).
The `llm` arm is the entry-46 one, unchanged; it is the ONLY live
seam in this family (task_answer_policy and uav task_policy are
ABSENT from every x47 config — the runner fails a run that finds
them armed: one reasoning layer at a time).

## Loader fixes the family REQUIRED (src/run_mission.py, gated)

1. `_wreck_check` now builds the world the way rollout.py does —
   `World.empty()` for `empty: true` planted stages — and injects the
   scenario's OWN `world.boxes` before verifying a `rover_only_lock`
   claim. (My own scan's first version used a bare `World()` and
   inherited the REAL wrecked-site terrain: every ground ray
   "failed". That is the phantom-world costume in the tooling, and it
   is exactly why the loader must check blindness against the boxes
   the mission actually runs on — no shipped scenario is affected:
   the wrecked-site set is all real-map, and only the x47 family
   puts blindness claims on planted maps.) RUN_MISSION_CHECK_OK now
   47 items: the new pair plants an honest hangar at the real map's
   verified box-free corner and REFUSES when it is removed.
2. numpy import at module top (the injection needs it).

## Observability contract the brief demanded (brief §4) — where each
required item lives, per cell

| required | evidence |
|---|---|
| the local observation available | note ledger: select note + obs_sha256 + sight distance inside the arm's own reason string |
| the options the agent could choose | the mask (law): {report, hold} at the contact consult |
| the actual decision | decisions.jsonl `report:`/`hold_report:` rows |
| message content, recipient, delivery | comms.jsonl send/deliver rows (mid, frm, to, bytes, t_sent/t_queued/t_delivered) |
| whether the UAV knew the information before and after | first `forward:REPORT:*` (belief seeded t~2) vs the relay delivery into c2 at 100.22; trace.md prints both |
| resulting assignment and task | `task:rover_a:crash_t:stale` decision + TASK payload (stale_s rides the air) |
| withheld message = decision not transmitted data | hold rows + the trace tool's ASSERTION that no contact send exists for that (agent, site) |
| LLM response counts only with an observable action | llm_decisions.jsonl beside the row it chose; participation law from select-notes x calls |
