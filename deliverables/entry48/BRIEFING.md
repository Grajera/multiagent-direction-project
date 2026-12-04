# Entry 48 — BRIEFING: rule of primacy and authority under comms failure

Question (brief): who is authorized to decide when higher command is
unreachable — and what does each authority arrangement cost?

## What was built

One stage (the x47_c hangar/SAR maps, physics/sensors/capabilities/
initial-info matched BY CONSTRUCTION — every member is x47_c bytes
plus counted anchor edits), 3 comms conditions (e: [c2,uav] cut
[0,100) over the tasking chain; l: the same mechanism moved to
[100,220) over the walk/work/confirm chain; n: no-outage
counterpart), 6 fixed authority arrangements (A/A0/B/C/D/D2),
18 cells x 2 runs (run-2 = digest-identity apparatus proof).
CPU only: no training, no LLM inference, no Isaac, no HPC
connection attempted (per the brief and the entry-47 open gap).

## The authority arrangements and the gap the brief anticipated

The brief: "if any arrangement requires a new authority mechanism,
identify the missing capability and implement only the smallest
auditable extension." FINDING: arm C as literally specced
("limited rover autonomy" = an authority map owning
assignment/work_action AT THE agent tier) is NOT representable:
src/authority.py's shipped policy layer accepts only c2/uav/agent
tiers for the six decision classes, and its ALLOWED_OWNERS law
REFUSES "agent" for assignment and work_action (the s3 stub that
would have opened it was never built — DESIGN records it). No
permission framework was added. Instead arm C uses the SHIPPED
agent-side leeway ladder (fleet roe 2: pursue own beliefs) on an
authority map BYTE-IDENTICAL to arm B — which is the honest
representation of "the hand acts on what it knows without being
told", and it makes B-vs-C a true counterfactual (one knob). The
simulator's authority layer is UNCHANGED in both: a work joule
still requires the seated issuer (agent.py's joule-instant issuer
check), so arm C could never execute a work action it was not
delegated — and at e it never executed the shovel at all.
Arms D/D2 use authority.py's shipped ADAPTIVE policy (base map +
scenario-declared time-window grants) — the smallest mechanism
that makes "bounded delegation" a CONFIG, not a policy habit. The
window is a scenario constant: comms can never open a grant
(the repo's comms/authority law), and tests replay the seat flip
as a function of t only.

## Enforcement law (the brief's central demand)

"The simulator must enforce authority independently of policy
outputs." Three independent layers, all certified from the LEDGERS,
never from a report: (1) uav.py's dispatcher and c2.py's tasking
rules consult ctx.holds at every tasking act (zero uav task rows
exist in any A/A0 run — measured); (2) agent.py re-checks the
ISSUER's seat at the work joule (the single e_D
refused_work_ok@204.0 row; the trace tool re-scores that instant
from the scenario's own grant window); (3) check.py's AUTHORITY
gate re-scores every task/answer/revoke seat from the dump — 36/36
runs pass it, and tests/test_x48.py PROVES it bites (a relabeled
task seat, a forged revoke row, and a flipped work basis each fail
the gate; the clean dump passes). The one class no arm moves,
confirm_accept=c2, is why the two_agents pair law holds in all 18
cells.

## What was deliberately NOT touched

Every src/ law, pinned digests/ledgers/checkpoints, the entry-44
class package (deliverables/final_20261207/) and submission/
fallback, entry-45/46/47 packages, the entry-46/47 decision seams
(report_policy/task_answer_policy stay DARK — the parsed guard
REFUSES them in this family), no new robot/world/RL/Isaac/HPC
infrastructure, no figures or clips (nothing visual is claimed;
HUMAN VISUAL INSPECTION: nothing owed).

## Measurement contract

Brief §5 items map to exact ledger rows in INTERFACE.md; all
tables are generated (tools/e48_tables.py), every RESULTS number is
re-derived by tools/e48_audit.py (116 claims) from the raw ledgers.
Modeled physical vs measured inference: this entry measured ZERO
inferences (none invoked), so NO inference/hardware cost number is
printed anywhere; the energy columns are sim-law Wh (drive /
push_debris / hover / tx by ledger mode), explicitly labeled as
modeled.
