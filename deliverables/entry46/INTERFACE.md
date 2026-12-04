# Entry 46 — decision-interface documentation

Every interface here is DEFAULT-OFF: a scenario without the knob
runs the shipped laws byte-identically (the entry-30 law; re-proven
this entry: the x46 grid and the e46_run x46_fa cross-run share
digests with the grid rows exactly).

## 1. task_answer_policy (src/agent.py Rover + src/policy.py)

The hand's voice on its OWN task. Consulted ONLY after the shipped
capability.judge answers on PHYSICS:

* physics NO (no_cap / unarmed / busy) → the shipped ANSWER is sent
  VERBATIM and the arm is NEVER consulted — proven by the ABSENCE
  of a select note (agent gate item C; also visible in the llm runs:
  the t=121 `why:"busy"` ANSWER on air has no model call behind it);
* physics YES → mask = [accept, reject] (+ [ask] until spent),
  arm selects, `rover.task_answer_policy.select` note records
  trigger / arm / obs_sha / legal / gauge_wh / why.

Observation (channels-only + the entry-46 FUEL-GAUGE amendment):
own battery gauge (Ctx.battery_left — takes NO name argument, so an
agent structurally cannot read another agent's pack), own position/
distance (no position known → NO distance claimed), own work
datasheet, belief ages, the TASK payload, any coordinator ANSWER to
a prior ask, comms tail. NO authority map, NO other agent's state.

Reject vocabulary: why ∈ {energy, judgment}; an arm-supplied why
lands on the ANSWER wire, a physics why stays shipped. check.py
REFUSES a dump carrying an executor why without the knob (and a
forged battery-bearing ANSWER without a judged energy reject).

FeasAnswerPolicy (the deterministic ablation every llm arm is
measured against) prices its own bill from its OWN datasheet:
drive(dist/speed·drive_w) + work_wh + (work_secs+lock_secs)·idle_w;
a missing gauge/dist/speed/draw RAISES — "a claim without a
mechanism is never a 0". reserve_wh is a declared margin.

## 2. report_policy — the OPTIONAL-voice seam (llm arm only)

Two consultable roles, one mask each:

* contact_report: own new sight → [report, hold]. Sent: REPORT +
  `report:contact:<site>` decision row. Held: `hold_report:
  contact:<site>` row — the brief's NEVER-SENT record, counted
  apart from dropped sends;
* status_disclosure: consulted ONLY after the hand REJECTED with
  why=energy → [state, withhold]. Stated: the gauge rides the
  ANSWER (battery_wh) + `report:status:<site>`; withheld: gauge
  stays home + `hold_report:status:<site>`.

MANDATORY comms are not in any mask: the TASK/ANSWER handshake,
CONFIRM reports (entry-26 rule 3 evidence), HELLO beacons, relays.
Arm B (no report_policy) = automatic reporting BY DEFINITION: an
energy-reject ANSWER carries battery_wh automatically — the knob's
absence is the record. check.py pairs every disclosure row both
directions (battery on air ⇔ status row; level-less reject ⇔
hold row).

## 3. The ask protocol (ONE QUERY per site)

ask spends a once-per-site budget: QUERY {site, asked_s,
q_task=<TASK mid>} then exactly one of four re-decision triggers —
coordinator_answered (ANSWER matching the pending query mid),
task_retry_arrived (already-accepted-unstarted re-send answers
WITHOUT re-consult = script-consumption proof), ask_grace_elapsed
(task_answer_grace_s, default max(grace_s,20)), fresh_task. The
mask loses ask after the spend. Measured cost (unit gate D2):
mission 95 s vs 90 s. NEVER exercised live in this entry's 91
missions (no model chose ask; no tasker re-sent an unstarted
accept) — law-tested at unit gates only; labelled in T4.

## 4. rejected_whys (uav coordinator, consumer law)

Every ANSWER-NO payload with a `why` is kept per (site, rover).
The key enters a coordinator observation ONLY when non-empty AND
the task_policy.kind == "llm" (getattr-guarded: kind is metadata;
a duck-typed spy without it means NOT-llm, never a crash — the
full pytest suite caught exactly that assumption). Two pinned
lessons enforce this (both recorded in the code comment): the
§12.9.3 field-exact training-vector law, and the LLMPolicy
obs_sha replay guard that REFUSED the x42 committed traces when an
always-key version "drifted" their observation law. uav.py
refuses a task_policy {name: feas_answer} at load (the tasker has
no gauge and must not gain one).

## 5. llm role contracts (src/policy.py LLMPolicy)

role = task_answer / contact_report / status_disclosure / tasker,
derived from the observation shape (never from a flag the model
could ignore). STRICT-JSON contracts; task_answer adds
why ∈ {energy, judgment}; malformed → ONE content retry (REMINDER
line) then the SHIPPED-law fallback, ledgered (fallback + retry
counters in stats). Replay mode: recorded legal-mask equality AND
obs_sha equality or the run REFUSES — old answers never replay
onto new questions.

## 6. Gates this entry added

policy 66 · agent 59 (+14 entry-46 items A–H) · uav 60 (rejected_
whys consumer law + theatre guard) · check 22 (forgery laws both
directions + 3 new tamper catches: forged exec why, forged hold
row, forged battery ANSWER) · e46_build (E46_BUILD_OK: every map
from parent bytes, anchor-counted) · e46_cert (E46_CERT_OK +
E46_CERT_SELFCHECK: twin/chain flat diffs, run-pair digest
identity, per-cell physics laws, hidden-channel wire scan,
contrast + negative-control existence) · e46_run (E46_RUN_OK:
participation law from select-notes × calls, replay swap, identity
block) · e46_telem / e46_tables (counted facts only).
