# SCENARIOS.md — the few different test cases we can run

five scenarios, one yaml each in `scenarios/`. **s1 and s2 are REAL
and shipped** — their sections carry the MEASURED truth, and the runs
corrected some kickoff hypotheses (noted inline). s3–s5 are PLANNED
config — the knob names are still the contract the sim is being built
against. every scenario states its hypothesis honestly: the run is
allowed to disprove it.

added by the **2026-11-20 research realignment**: **x1** (section
below) — the first INTEGRATED experiment, three policy arms on one
world. **RAN + MEASURED 2026-11-22** (three yamls
`x1_centralized` / `x1_delegated` / `x1_adaptive`; the section
below is measured truth). DESIGN §12 is its map.

build order agreed at kickoff: **s1 → s2 → s4 → s3 → s5** — s1 and s2
shipped on 2026-11-09, so the front of that line is history. REVISED
**2026-11-20** by the realignment: **s4 → authority.py + s3 → x1 →
s5** — s4 first (a pure discovery mechanism: the stale-fix decision
law + time_to_first_command, no authority change); then authority.py,
because x1's arms ARE the variant machinery re-aimed (three
authority/ROE configs over ONE world) and s3's variants are where
each map gets debugged one at a time; then x1 stacks discovery +
s2's work law + faults + the three arms into the measured
experiment; s5's hider — its own module — stays last. the kickoff
rationale survives intact: control first, confirm law + work before
any scoring, everything stacked last. **authority.py LANDED later on
2026-11-20** (DESIGN §12.5 step 1) and the brains started EXECUTING
its maps **THE SAME EVENING** (step 2): all three named policies RUN
— delegated is byte-identical to control by definition, centralized
genuinely moves the order leg to c2 (and honest-STALLS on the
shipped s1/s2 radios, where no c2<->rover link can form), and
adaptive grant windows move the issuer mid-run. what still gates
s3/x1 is therefore NOT "brains for a non-control map" anymore — it
is each scenario's own missing machinery: s4's discovery law, s3's
`auto`/`vote` owners, x1's capability registry + fault injection +
scoreboard. **2026-11-21: s4 LANDED** — the discovery-response law
+ `time_to_first_command` RUN on the REAL map (its section below is
now measured truth, not stub-era plan), and the capability registry
landed alongside §12.5 step 3 the same realignment day. **2026-11-22:
x1 RAN** — its three arms shipped, its faults injected for the first
time in a real scenario, and the ANSWER timeout (`answer_timeout_s`)
landed as the last missing leg (§12.5 entry 6). What remains on the
old list: s3's own mechanisms. x1's PARAMETER SWEEP is DONE and
EXTENDED — entry 14 ran the comms-condition grid, and 2026-11-23
added three PARAMETER AXES (comms interval, fix freshness, ANSWER
timeout) + the three §10 charts: see the sweep subsection below.

---

## s1 — `hier_control` — the control run

the plain hierarchy working right: C2 sets the goal ("locate and
confirm the crash site"), the UAV relays + dispatches, rovers obey
(rung 0/1 mix), 40 s confirm law, no faults. this is the CONTROL every
other scenario is scored against, and the first thing that must run
end-to-end.

hypothesis to beat: the fleet confirms crash_a within ~8 min sim time
with the UAV finding it from the air and a rover finishing the lock
after a push. if plain hierarchy can't confirm at all, §7's geometry
story is wrong and everything downstream changes.

measured (shipped): hypothesis BEATEN early — goal_met at t=60, won
by the UAV's own AERIAL confirm. the correction: crash_a sits in the
OPEN, so no push was needed (it is s2's crash_w that is buried); and
rover_a was radio-isolated from tick 0.1 — never heard, never tasked:
the discovery law refusing to task a robot it never met.

## s2 — `confirm40` — the WRECK: the confirm law needs a shovel (Q2) — SHIPPED

C2 issues ONE order that NAMES `target_site: crash_w` — tier-1 work
authorisation: the eyeless tier decides where shovels touch the
world. the UAV relays `work_ok` on the TASK, inventing neither site
nor permission. rover_b (rung 2 — its site BELIEVED FROM THE ORDER,
never from its own lens: while the pile stands NOTHING resolves the
marker, verified twice at load from the real cache) drives to the
marker, parks on it and pushes debris 40 s. the edit is ledgered
(world_edits.jsonl) BEFORE the world changes and PAIRED with its
work_done decision row. then the distinctions: both eyes reopen at
their OWN tempos — the shovel (1 s) resolves AT the edit instant, the
hovering UAV (2 s) at its very NEXT poll (the edit lands between its
polls) — and each holds its OWN 40 s lock from its OWN saw. c2
accepts the FIRST confirm to land. knobs: continuous-vs-cumulative
and one-vs-two are REAL loader knobs now; s2 ships continuous + one.

measured on the REAL map (400 s sim, CPU): order t10 -> rover_b
drives 178.7 m (~72 s) -> work_start t85.0 -> 40 s push -> ONE world
edit t125.0 (4 real boxes: House_6 + roof + chimney + pad) ->
rover_b saw t125.0 / confirmed t165.0; uav saw t126.0 / confirmed
t166.0 -> goal_met by c2. energy: yaml states 80 Wh over 40 s, the
loader derives 7200 W, the ledger bills 400 rows summing to EXACTLY
80.0 Wh — no free shovelling. counterfactual: delete rover_b's work
block, keep every spawn/radio/order identical — NOTHING in the world
ever moves (zero edits, zero confirms, goal NO).

the law that corrected the first layout: a rover drives ON its sensor
plane (ground+z_m — the mast never sinks to marker center), so an
armed shovel may only spawn where its plane clears the marker by
> 1 m, and its drive path may never rise over that plane. s2's first
spawn sat 12.8 m UNDER the marker: the shove would have happened with
a BURIED camera and "the eye reopens" would have been fiction. the
test caught it, the loader refuses it by name, and
`tools/find_wreck_site.py` searches lawful ground (the tool is the
search, the loader is the law).

readout: the decision ledger's per-eye saw/confirmed pairs under one
identical `basis: order` head — the ORDER is one line, the OUTCOMES
are two eyes' separate clocks. (`msg_flow` chart still PLANNED.)

## s3 — `uplink_cut` — no C2, mesh alive, two candidate sites (Q3)

fleet has SEEN two crash-looking sites (crash_a real, crash_b decoy,
aerial appearance identical). uplink cuts at t≈120 s, mesh stays up.
run the SAME world under four authority variants (`--variant`):

    all_respond    everyone converges on the first report
    nearest_n      nearest two go, rest hold
    vote           mesh vote, majority takes it, dissent stays in ledger
    uav_commands   the UAV decides by fiat (C2 tier effectively gone)

hypothesis: all_respond burns more Wh on the decoy and confirms later
than nearest_n/vote; whether it actually does is what the scoreboard
plots — a WRONG site confirmed is scored as a false confirm, not
hidden. this scenario also carries the user's line "at that point
would it be good to have a system to guide it a bit": a fifth variant
`uav_late_guidance` re-introduces a guidance nudge after 60 s blind,
and the delta is the price of guidance.

status 2026-11-20: s3's stub still refuses to load — honestly, and
now EARLIER: authority.py resolves the variant maps (owners like
`auto`/`vote` are refused as not-even-tiers before a single act).
the refusal's REASON changed though: the generic brains now RUN
every named tier — the three policies EXECUTED the same day §12.5
step 2 landed — so what s3 still lacks is exactly s3's OWN
mechanisms: a mesh `vote`, an `auto` that decides for itself, and
the comms-loss HOLD behavior on a cut. no config can wish those
into existence, and the loader won't pretend otherwise. the map
machinery is done; s3's variants still need s3.

## s4 — `adhoc_tasking` — "what does the fleet do with a discovery
nobody was tasked to make?" — REAL 2026-11-21

the stub-era note above (a gap that only `enter_gap` unlocks, hello_s
tuned so the UAV "sometimes" holds a 45 s stale fix) describes a
scenario that was NEVER loadable — and `enter_gap` still has no code,
and no sweep has ever run. what the 2026-11-21 s4 directive actually
asked — agents RESPONDING to an unexpected discovery mid-mission —
is what now runs, and this section describes the shipped law.

scenario (`scenarios/s4_adhoc_tasking.yaml`, digest 8d73528fa79d…,
double-run identical; the old stub's `inherit:`/`overrides:`/
`tasking_law:`/`sweep:` keys were never loader contract — this file
IS the law): a crash sits OUTSIDE every assigned area
(`task_cap: survey`). rover_a is 210.7 m from the marker and
RESOLVES it (px 2.09, LOS clear — cache-measured); it SEES the crash
at t~1 and REPORTs contact. the UAV is blind from home BY PINHOLE
(455.5 m → px 1.93 < min_px 2.0): the discovery reaches the UAV
over the radio or not at all. c2 is LOS-deaf to the rover (the map's
own occluders) AND uplink-cut to the UAV until t=110: the discovery
reaches a NEARBY agent and the UAV but NOT C2 (requirement 6), and
the UAV's relay queue delivers it to c2 exactly when the cut ENDS
(t=110.3). c2's t=0-queued ORDER lands 110.6; the UAV's dispatcher —
already seated by step 2 and capability-filtered by step 3 — then
GRADES the fix it would act on: rover_a's freshest HELLO fix is
32 s old, OUTSIDE max_fix_age_s 30, INSIDE stale_task_ok_s 60, so
the TASK rides `task:rover_a:crash_y:stale` with stale_s 32.0 in
the payload. rover_b is HELLOed, nearer the UAV at one point, but
declares push_debris/enter_gap and NO survey — never tasked
(capability, not availability). the order's work_ok is False: a
LOOK ordered, not a joule — ZERO world edits, ZERO work energy.
rover_a accepts (citing the delivered TASK), walks, holds a 40 s
lock, confirms; the UAV relays both confirms; c2 accepts; goal
~t160; the whole out dir scores CLEAN incl. the stale-flag law.

the law (uav.py `_pick_rover` + dispatcher): CURRENT (fix age <=
max_fix_age_s — the s1 law VERBATIM, cap-free sites unchanged) /
OUTDATED (only when the scenario SETS stale_task_ok_s: the age
rides the TASK, the decision row says `:stale`, never silently
fresh) / INSUFFICIENT (no fix, or older than the knob: the site
WAITS — exactly one none_fix/none_eligible row, zero doomed
orders). RESPOND stays SEPARATE from WHO: the map seats the
tasker, capability+availability answer, and a hand already working
gets a clear redirect rule — its honest busy NO -> the requester's
task_rejected cites the delivered ANSWER -> ban + re-pick the same
tick (measured arm in the uav gate + pytest).

metric: `time_to_first_command` (uav.time_to_first_command) —
{site, contact_s, command_s, ttf_s, stale, wait} — INCLUDING the
no-command cases: command_s None with the wait row naming WHY.
measured on the twin arms: knob-set commands ON the stale fix
(ttf ~110.7 s); knob-off WAITS once and commands ~10 s later on a
fresh fix; never-HELLOed never commands at all. pairwise-distinct
digests, every arm double-run byte-identical. the honest
sub-question the stub asked — stale-tasking vs waiting, swept over
hello_s and R — now has the LAW but no SWEEP: deferred with the
gap/enter_gap variant to s4's own follow-up (and s5/x1 territory).

## s5 — `hider` — something that does not want to be found

the beacon site is a Hider: beaconing with a dying battery, EVADING
on camera lock (moves under wreckage / powers off), plus one decoy.
the fleet must confirm before the beacon dies and while it runs.

hypothesis: beacon-only pulls waste energy after the battery dies
(the last-heard wedge lures a rover to empty ground) and confirming a
runner needs the hierarchy working — UAV marks, rover chases, C2
re-tasks from reports. the primacy chart here should show WHEN the
hider's behavior changes who's in charge of the decision.

## x1 — the FIRST RESEARCH COMPARISON — three ARMS on ONE map
(SHIPPED + MEASURED 2026-11-22; DESIGN §12, §12.5 entry 6)

One world, one mission, three policy arms:
`x1_centralized` / `x1_delegated` / `x1_adaptive`. The three yamls
are BYTE-IDENTICAL bodies except the `authority:` block (pinned by
`tests/test_x1.py` on the parsed dicts). Same real s2 map, same
fleet, same objective, SAME faults: the [c2,uav] uplink CUT for
[10,90) and rover_a's radio PERMANENTLY DOWN at t=75
(`node_down`). The first line of the realignment named the scenario
`x1_search_delegate` — that name was never built; the trio is what
shipped. A FOURTH file, `x1_adaptive_w340.yaml`, is the EXPERIMENTAL
variant of the grant-window falsification run below (entry 16; it
also carries the entry-17 revocation-where-nothing-breaks cell) —
NOT a fourth arm: the adaptive body with ONE authority leaf moved
(a grant window's END), pinned by `tests/test_x1_window.py`.

The stage (measured with `tools/x1_probe.py` against the real
cache, the loader re-asserts at load):
- `crash_w` — s2's buried marker unchanged: the pile occludes every
  spawn's sensor line, so NO lock opens before a shove — the
  mission cannot end early.
- rover_a at (90,235): the NEAREST shovel (42.7 m), inside the
  UAV's ring (139.5 m, LOS clear), c2-INVISIBLE (374 m > min(1500,
  250) AND LOS FALSE). Its radio dies at t=75; its last HELLO fix
  lands on the UAV ~70.
- rover_b keeps s2's spot (130,105): r_m 550 makes it the ONE
  rover c2 hears DIRECTLY — 487.8 m, LOS clear. The cut only
  severs the [c2,uav] PAIR, never this leg.
- `crash_w` carries `task_cap: push_debris`; BOTH rovers declare
  it, so the registry admits either — selection stays nearest-
  first. The doomed tasking below is comms-blindness, NOT a
  capability mismatch.

What the arms ARE (as shipped — the 2026-11-20 plan's arm-sketches
simplified honestly): all three keep s2's ROE rungs (rovers roe 2;
no arm ships a comms-triggered hold — the faults change what
agents KNOW, never what they MAY decide, authority.py law). The
arms differ ONLY in where the map seats assignment/work_action:

    centralized  both klass on c2 — the UAV issues ZERO assignment
                 acts (authority, not ability: its relay law runs).
    delegated    the shipped CONTROL map (assignment+work_action
                 on the UAV) — static, never adapts to the cut.
    adaptive     base centralized + ONE scenario-declared TIME
                 window [10,235) handing both klass to the UAV,
                 then the map re-seats c2 — the re-seat landing
                 mid-drive was the designed collision (below,
                 absorbed by the map).

    MEASURED 2026-11-22 (`tools/x1_scoreboard.py`, straight off the
    dumps; every out dir ALL GATES OK — DETERMINISM/COMMS_AUDIT/
    AUTHORITY/CONFIRM_LAW/ENERGY; double-run whole-dir BYTE-
    IDENTICAL; digests pairwise distinct):

    metric                centralized  delegated    adaptive
    completion t          180.0        290.0        290.0
    first command t       20.0         92.0         92.0
    latency min/med/max s 9.7/9.7/9.7  1.4/41.4/41.4 1.4/41.4/59.7
    sends/delivers        204/165      206/164      208/166
    bytes                 13644        13950        14147
    task: rows            1            2            3
    task_retry: / timed_out 0/0        1/1          1/1
    accepted/rejected     1/0          1/0          2/0
    none_eligible / none_fix 1/0       0/0          0/0
    world_edits           1            1            1
    Wh used uav           7.1          7.2          7.2
    Wh used rover_a       2.1          2.1          2.1
    Wh used rover_b       85.4         85.4         85.4
    digests               2d091e6918e2… 87173d8e68a8… cf50e65936ef…

    The chain each number hides: centralized's c2 holds a fresh
    HELLO fix on rover_b directly (t~10) and tasks the far-but-
    reachable hand at t=20 — 70 s before the cut-starved delegated
    tier's ORDER even lands (~90.2). delegated/adaptive first task
    the nearest hand — rover_a — riding a fix that was CURRENT
    when chosen; its radio has been dead since t=75, and the
    tasker cannot know that (its only belief is the HELLO fix).
    The ANSWER-timeout law (`answer_timeout_s: 20`) is the ONLY
    rescue: retry t=112, timed_out t=132, ban + same-step re-pick
    onto rover_b. Strip the knob (pytest twin, same map) and the
    task pends forever: goal None — pinned as a stall, not hidden.
    adaptive's designed collision: the pile that hid the marker
    ALSO hid the parked rover's radio, so c2's t=240 TASK delivers
    only at 245.6, after the shove reopens LOS; rover_b accepts on
    being free and does ZERO extra work (one work_start, one
    edit). The predicted busy-NO never ran — the MAP absorbed it.

    What x1 ALREADY had vs what this step shipped: authority.py
    (steps 1+2), the capability registry + delegation law (step
    3) and the discovery/stale-fix law (s4) ran UNCHANGED; NEW
    this step: the ANSWER timeout (`answer_timeout_s` — both
    tiers, one law: identical payload + fresh mid on retry, then
    timed_out + ban + same-step re-pick), fault injection in real
    scenarios, `tools/x1_probe.py` + `tools/x1_scoreboard.py`,
    and the c2 gate arm grading the mirror law (20->23) plus
    check.py scoring retry/timeout rows behind their knob (10th
    tamper catch; self-check 11->12). STILL open: "does this task
    serve the mission?" is STILL not a decision class — it remains
    c2 naming the site.

Honest scorecard against the 2026-11-20 hypothesis: the adaptive
arm did NOT win. On this stage CENTRALIZED won by 110 s, and it
won on a single leg — c2's direct HELLO fix on rover_b — not on
policy wisdom; the low tiers' 40 s-ago fix + nearest-first roster
law sent a doomed TASK the timeout law then had to rescue. One
run per arm at ONE knob setting: the table was a DATA POINT, not
the curve — THE CURVE LANDED 2026-11-23 (entry 14,
`tools/x1_sweep.py`, RUN.md): 3 arms × 4 COMMS conditions (the
arms' own fault block SUBTRACTED: shipped / clean_sky / cut_only
/ dead_a_only), 12 full instrumented runs, every cell audited
clean, and the three shipped cells re-digesting the pinned trio
BYTE-EXACTLY (the sweep touches no shipped path — a moving hash
exits 1). WHAT THE CURVE SAYS: centralized finishes t=180 in ALL
FOUR conditions — its ORDER was authorized before the uplink cut,
so comms cost that arm NOTHING; delegated/adaptive run shipped
290, cut_only 200, dead_a_only 120, clean_sky 120 — the TWO
faults COMBINE for +170 s where either alone costs 80 s or
nothing (when only the dead hand is removed, the timeout law's
re-pick finds rover_b instantly); and adaptive is byte-IDENTICAL
to delegated in every condition EXCEPT the shipped pair — the
grant window only MATTERS when both faults bite at once. So the
"centralized wins" finding of the first table was REAL but
CONDITIONAL: it is a comms-condition artifact, now MEASURED as
one — the ranking itself does not invert (no condition gets the
delegated arm under 120), but the MARGIN collapses to nothing
when the uplink stays alive. WHY is answerable from the trace,
not just WHAT: the `instrument: true` scenario knob (a top-level
loader key — an unknown top-level key now DIES at the loader)
grows the seventh ledger notes.jsonl: every tasking decision
carries the candidates it actually weighed (fix age, distance,
cap, ban, grade — e.g. the delegated arm's t=132 pick records
rover_a "fix 62 s, outdated_refused, BANNED" vs rover_b "fix 2 s,
current, 178.7 m" — that row IS the answer to "why rover_b and
not rover_a"). The knob NEVER moves a digest: digest() hashes the
six ledgers and cannot see notes (pinned on s1 AND the x1 arms,
ON vs OFF byte-identical). `src/observe.py` turns those rows plus
the six ledgers into per-agent knowledge views (beliefs with
ages/grades replayed from the delivery rows by each brain's own
consumption law, authority seat from the dumped map, and the
seven why-questions answered from rows — with an explicit UNKNOWN
where nothing was recorded, and scenario faults always labeled as
scenario-authored ground truth, never as agent knowledge).

THE PARAMETER AXES (2026-11-23, same tool, 12 cells -> 30): three
AXES — `hello_s` (comms INTERVAL), `max_fix_age_s` (observation
FRESHNESS for the tasker), `answer_timeout_s` (the tasking law's
PATIENCE) — each axis riding on top of the SHIPPED fault pair (the
same comms stress everywhere) and the SAME value into every arm
(equivalent conditions); points equal to a shipped value are NOT
re-run (that cell IS the point). `goal | medlat (s) | tx bytes`
(full table + digests + audits: `out/x1_sweep_20261123_112557/`,
charts in its `charts/` via `viz/x1_charts.py`; the goal times are
PINNED in `tests/test_x1_sweep.py` so no axis finding can drift
silently):

```
                 centralized        delegated           adaptive
shipped          180 |  9.7 | 13.6k  290 | 21.4 | 14.0k  290 | 21.4 | 14.1k
clean_sky        180 |  9.7 | 24.5k  120 |  1.3 | 24.6k  120 |  1.3 | 24.6k
cut_only         180 |  9.7 | 24.6k  200 |  1.4 | 24.6k  200 |  1.4 | 24.6k
dead_a_only      180 |  9.7 | 13.6k  120 |  1.3 | 13.5k  120 |  1.3 | 13.5k
hello5            170 |  8.6 | 37.6k 290 | 21.4 | 38.0k  290 | 21.4 | 38.2k
hello30           200 |  9.7 |  6.8k 250 |  1.4 |  6.8k  250 |  8.6 |  7.0k
age15        180 (digest==shipped) 250 | 1.4 | 13.7k    250 |  8.6 | 13.9k
age60        180 (digest==shipped) 290 (digest==shipped)  290 (digest==shipped)
timeout10    180 (digest==shipped) 270 | 11.4 | 13.9k    270 | 11.4 | 14.1k
timeout40    180 (digest==shipped) 330 | 41.4 | 14.0k    NEVER | 59.7 | 13.6k
```

WHAT THE AXES SAY — and every sentence below is traceable to ROWS
of the cell it describes (the `explain` dict + notes in each cell's
dump; the author's law honored: nothing was tuned to make any arm
win):

* **Centralization pays in FIXED costs, not knob costs.** The
  centralized digest is BYTE-IDENTICAL to the pinned hash under
  age15/age60 AND timeout10/timeout40 — the knobs of the tasking
  law cannot move an arm whose c2 tasks on its OWN fresh HELLO fix.
  Its only live axis is the beacon interval: 170/180/200 at
  hello_s 5/10/30 — the ORDER rides the freshest fix c2 can get —
  and the tx column PRICES that freshness (6.8k -> 13.6k -> 37.6k
  bytes).
* **The ANSWER timeout is a LITERAL patience budget for the low
  tiers.** delegated: 270/290/330 at timeout 10/20/40, medlat
  11.4/21.4/41.4 — each point is `timeout + ~1.4 s`: the timeout
  IS the time the doomed rover_a gets before the law bans it and
  re-picks rover_b. The medlat JUMP itself is the SIGNATURE of
  taking that detour (21.4 vs 1.4 when no doomed task is ever
  sent).
* **Stricter freshness was FASTER here — a measured accident,
  reported as found.** age15 makes the uav REFUSE to task on a
  fix older than 15 s; with the shipped faults that means the
  doomed rover_a (its radio already dying in the ledger's blind
  spot) never gets a task at all — goal 250 instead of 290. No
  law was changed to make this happen; the trace shows the
  skip (`none_*` wait rows) and the re-pick onto rover_b.
* **Slow rescues collide with authority handoffs — the adaptive
  arm's real risk, found by the sweep, NOT tuned away.** adaptive
  equals delegated on 29 of 30 cells EXCEPT timeout40, which
  NEVER meets the goal. The record: uav tasks rover_a t=92,
  retry 132, timed_out + re-pick rover_b t=172, rover_b accepts
  173 — but with a 40 s patience the uav-issued WORK reaches
  rover_b at t=245, AFTER the scenario's grant window [10,235)
  closed; the work law obeys the ISSUER'S CURRENT hold, so
  rover_b REFUSES its own accepted task (note
  `rover.work_authority_check refused_work_ok`,
  `issuer_holds_work_action: False`); c2's re-task at 240/280
  then times out at 320 on a now-BANNED, 100 s-stale rover_b —
  `none_eligible`, honest stall, goal None. A handover in flight
  across a policy seam invalidates itself: a STRUCTURAL property
  of adaptive authority under slow comms, stated from the
  ledgers, the opposite of "adaptive wins", and left standing
  exactly as measured.

THE GRANT-WINDOW FALSIFICATION RUN (2026-11-23, entry 16;
`tools/x1_window_falsify.py` + the experimental
`x1_adaptive_w340.yaml`, procedure in RUN.md): the question the
bullet above LEAVES OPEN — was timeout40's NEVER the 40 s PATIENCE,
or the [10,235) HANDOVER biting an in-flight task? A CONTROLLED
contrast with exactly ONE authored leaf of difference — the grant
window's END (235.0 -> 340.0; the tool walks the parsed yamls and
GATES that parity, checked not trusted) — three cells through the
SAME `tools/x1_sweep.run_cell` with the SAME timeout40 axis: the
baseline adaptive/timeout40 (its digest MUST re-measure the pinned
entry-15 hash 3723de5d… — the shipped path is intact), the variant
w340/timeout40, and the REFERENCE delegated/timeout40 (uav seated
THROUGHOUT, no window). MEASURED
(`out/x1_window_20261123_122829`; all audits clean; the whole
contrast PINNED in `tests/test_x1_window.py`): goal NEVER -> 330,
and the ONE row that inverts is at t=245 — baseline
`refused_work_ok:crash_w` (its own note records flag TRUE,
`issuer_holds_work_action` FALSE: the seat was lost at 235 and the
drive ended at 245) vs variant `work_start` (SAME task, SAME
instant, issuer still seated). The settling fact: the variant's
SIX LEDGERS are BYTE-IDENTICAL to the delegated timeout40 cell
(digest aea8db40…) even though its DECLARED map differs at [0,10)
and [340,400) — no decision ever fired in those spans. Remove the
handover boundary from the mission's decisive span and the two maps
trace the SAME run: the timeout knob was the STAGE (it set WHEN the
flight crossed the boundary); the HANDOVER BOUNDARY is the CAUSE.
The honest other half: w340 does not make the law SAFE — it
OUTRUNS the boundary (the joule at 245 lands inside [10,340) by the
luck of this stage's drive time), and the flip band between ACCEPT
(173) and joule (245) was NOT yet swept (DESIGN §12.7 named the
cheap window-end axis — it RAN the same day; below). And the
baseline's terminal LOCK is
COMPOUNDED by three mechanisms the rows name: the refusal (ONCE,
the chase stands), c2's rescue TASKs that NEVER LAND (the shove the
refusal forbade was exactly what would reopen rover_b's radio LOS —
then c2's own timeout law BANS its only eligible hand, so
`none_eligible` is honest AND terminal), and the ABSENCE of any
REVOKE path. Nothing was tuned; the failure stands in the baseline
cell exactly as found. DESIGN §12.7 DISCUSSES the three handoff
rules this raises (execution-time / issue-time / explicit handoff)
— discussion only, zero implementation.

THE WINDOW-END BAND, MEASURED (2026-11-23, entry 17;
`tools/x1_window_falsify.py --band`; timeout40 fixed, the window
END moved over {200, 220, 235, 244, 245, 260} through the SAME
`run_cell` — a compound axis, "timeout40+win245"; each cell ALSO
REPLAYS the half-open seat at the joule instant from its OWN
dumped map, so the boundary DEFINITION is measured, not assumed;
win235 is an in-band anchor that MUST re-digest the entry-15 cell
3723de5d…; the measured pattern is then PINNED as BAND_PIN).
MEASURED (`out/x1_window_band_20261123_145132`; all audits clean;
`tests/test_x1_window.py` pins every goal, the anchor, the seat
replays and the refusal structure):

    end 200   goal 330   seat@245 c2   c2's TASK LANDS 200.7 (mid-drive)
    end 220   goal 330   seat@245 c2   c2's TASK LANDS 220.7 (mid-drive)
    end 235   goal None  seat@245 c2   c2's TASKs NEVER LAND; refused 245
            (this cell IS the entry-15 baseline, digest-pinned)
    end 244   goal None  seat@245 c2   refused 245; digest 47418054…
    end 245   goal None  seat uav@244.999 -> c2@245.0; refused AT 245.0;
            digest 47418054… — IDENTICAL to end 244: both windows
            exclude 245.0 and the agent grid lands ON 245.0
    end 260   goal 330   seat uav@245.0; work_start AT 245.0

THE FLIP IS TWOFOLD — not one boundary. LOW ends (≤220) succeed
because c2 re-seats while the hand is still MID-DRIVE and IN RADIO
REACH: c2's TASK lands, the hand's ISSUER becomes c2, and the joule
at 245 is LAWFUL under the map — a lawful issuer SWAP, not a
surviving uav order. The HIGH end (260) succeeds because the uav
STILL HOLDS the seat at the joule — no handover inside the flight.
The shipped 235 sits in the ONE band where NEITHER rescue works:
the handover happened, and the hand has already parked at ~244.5
INSIDE the pile's radio shadow before c2's next tasking grid act
(250) — every later TASK is invisible, the refusal locks the run.
And the HALF-OPEN definition behaves EXACTLY as defined: for
[10,245) the seat is uav at 244.999 and GONE at 245.0, and the
refusal fires AT 245.0 — a CLOSED-window reading would have made
245 a success; it is not. win244 ≡ win245 byte-identical is the
second, independent confirmation.

THE RELEASE LAW (revocation), MEASURED AS A SEPARATE VARIANT (entry
17; the author's requirements: KEEP execution-time authority, stop
AND release the invalid assignment, RECORD the revocation (task,
previous issuer, reason, time), reassignment only through an
AUTHORIZED decision-maker, comms failure NEVER grants, REUSE the
existing records, NO negotiation protocol, the original experiment
PRESERVED). The law: a fleet knob `revoke_on_unseat` (src/agent.py,
DEFAULT OFF — every shipped digest stands by construction): a rover
holding an accepted, not-yet-STARTED work_ok task RE-RUNS THE SAME
`ctx.holds` seam against the CURRENT map at its OWN act; if the
issuer is unseated it emits `revoke_task:<site>` (klass work, basis
order, citing the DELIVERED TASK mid) + its own note
`rover.task_revocation_check` (issuer, flag, why
`issuer_unseated_under_current_map`) and releases the assignment.
DETECTION IS LOCAL — the map is the scenario-declared knowledge the
agent already carries; NO remote revoke message is assumed. It never
aborts a RUNNING push and re-seats NOBODY. check.py's AUTHORITY
gate REQUIRES the knob behind every revoke_task row (its 11th
tamper catch: a revoke row with no law behind it is FORGERY). MEASURED
(`tools/x1_window_falsify.py --revoke`, `out/x1_window_revoke_
20261123_145142`, pinned in `tests/test_x1_window.py`):
  * baseline (no knob): PRESERVED byte-for-byte (3723de5d…, refusal
    at 245, NEVER) — the original experiment intact;
  * law ON across the broken handover: rover_b RELEASES the
    uav-issued task AT t=235.0 — its FIRST act after the half-open
    close, exactly when the task became unexecutable — citing
    m000107; the wheels stop OUTSIDE the pile's radio shadow;
    c2's next grid TASK (240) LANDS (240.7), is ACCEPTED (241) by
    the tier the map seats from 235 — the existing tasking law, no
    new protocol, authority moved by nobody — work 251–291, goal
    t=340. NEVER becomes SUCCESS, TEN SECONDS BEHIND the w340
    arm's 330. The author's prior was "I don't expect revocation
    alone to make the mission succeed" — the measurement says the
    OPPOSITE in this stage, reported as found: THE STUCK CONDITION
    WAS ITSELF THE RADIO BLOCKER — the refusing hand kept its
    assignment AND parked inside the shadow that hid its radio,
    while a RELEASED hand parks WHERE A LAWFUL RESCUE CAN REACH
    IT. The 10 s is the release's honest price (stop at 235, wait
    for the next grid act, accept at 241).
  * law ON where nothing breaks (w340/timeout40+revoke): INERT —
    zero revoke rows, six ledgers BYTE-IDENTICAL to the entry-16
    collapse cell (aea8db40…), goal 330. The knob acts ONLY when
    the map actually unseats an in-flight task's issuer before its
    joule.
`check.py`'s FIVE gates score the live revoke trace CLEAN (the
revoke row scored by the knob rule — run on the dump inside the
test). WHAT THIS SETTLES, from rows: for scenario-DECLARED windows
the EXECUTOR needs NO handoff protocol to learn of a transition —
it detects it locally through the very seam the refusal used;
what an explicit handoff still buys is SPEED and REACH (c2 re-
tasked on its own cadence, and the TASK only landed because the
hand stopped driving into the shadow). DESIGN §12.7 is now
MEASURED-INFORMED — (a)+REVOKE prototyped and pinned, (b)
issue-time still unprobed, (c) handoff last, with a measured
baseline to beat. NOT swept (queued, not run): the release × band
cell — if the window closes when the hand is ALREADY parked AT the
site inside the shadow (end 244/245 + revoke), does the release
still reopen the rescue? The law fires at the site, not before
it; the band's radio half may still stand.

The arms are ALSO proven equivalent at the render-contract level
(2026-11-22, isaac offline batch prep): each arm's
`isaac_manifest.json` (22 captures — 10 credited-window frames +
12 pre-shove controls) agrees byte-for-byte with the other arms'
on the rendered world — same map, same 778 occluders, same marker,
same rigs — and all three clear the SAME four edit boxes; only the
shove's t differs (133 vs 245/245), and that difference IS the
policy. delegated and adaptive even demand byte-IDENTICAL capture
lists (their pixel-claim ledgers coincided on this stage), so
their two renders double as a renderer non-determinism probe.
The GPU session that renders them is PENDING (`./isaac/offline_batch.sh`,
procedure in RUN.md); until it runs and `isaac/batch_check.py`
scores it, the arms' PHYSICS claims stand unverified by pixels —
no isaac result is quoted for x1 yet.

---

## rl_coord — the FIRST RL COORDINATION stages (entry 30,
DESIGN §12.9; CPU-ONLY — no isaac, no maps, no GPU)

`scenarios/rl_coord_{a,b,c,h1,h2}.yaml` — five stages, ONE
question: does the UAV's task-SELECTION CHOICE (a replaceable
policy, src/policy.py) change mission outcomes under the shipped
laws? The laws themselves are UNTOUCHED — the 40 s continuous dwell
(need: one, law: continuous), authority (the shipped control map:
mission_goal/confirm_accept c2, assignment/work_action uav,
route/discrimination agent), TASK accept/reject, retry/ban memory.

Shared shape (all five): mission_s 300 @ dt 0.1; `world.empty` +
ONE planted wreck slab under crash_w
(`world.boxes: [[[-10,-10,0],[10,10,3]]]` — ONE entry = ONE box =
(lo,hi) corners; the CONFIRM_LAW auditor now rebuilds planted boxes
too — the entry-21 law EXECUTED); C2 at ±400 ORDERs
locate_and_confirm_crash with target_site crash_w (the ORDER seeds
the crash_w belief; the uav's own eye makes crash_y a real belief at
t=2); uav (z 80, r 450, max_fix_age 30, stale_task_ok_s 60) + TWO
rovers (r 500 — widened from 250 on purpose: the uav's OWN law
parks it at the far site, and at 250 m the stage TOPOLOGY, not the
policy, would strand the confirm REPORT in the link queue forever;
comms stress lives in c's fault, never here silently) + sites
crash_w (task_cap push_debris, planted box) / crash_y (task_cap
survey); `instrument: true` — the decision-surface audit (§12.9.8)
reads the policy seam's notes ONLY (never hashed).

- **a (TRAIN)** — the nearest-fix trap: rover_a spawns ON crash_y
  (far fix), rover_b is the near fix (265 m from the site). The
  rule tasks rover_b for BOTH beliefs; the rover obeys the LAST
  TASK; crash_y confirms after the drive; the wreck is never pushed
  (0 world edits). The heuristic parallel-dispatch arm confirms 20 s
  earlier and PUSHES (1 world edit).
- **b (TRAIN)** — availability: the two rovers' SPAWNS SWAP (the
  near hand is the UNARMED one — only a `lane_r_m` work entry arms a
  rover, run_mission's loader law). The rule pays ONE visible
  reject_task row, the shipped retry recovers, and it CLOSES 190 s
  EARLIER than the heuristic here — the stage punishes a naive
  site-distance preference; honest tradeoff, measured both ways.
- **c (TRAIN)** — comms: uplink_cut [c2,uav] 0→75 + rover_a
  hello_s 40 → at first tasking the north fix is ~35 s old:
  OUTDATED (past the 30 s tier, inside the 60 s knob band). Hold /
  task-stale (row gains `:stale`) / re-point at the fresh hand are
  THREE lawful futures; the audit measures both c decisions carry
  MIXED fix grades.
- **h1 (HELD-OUT)** — capability: rover_a declares SURVEY ONLY —
  the cap filter masks it out of the crash_w action set for EVERY
  arm (capability is the law's, not the policy's to waive).
- **h2 (HELD-OUT)** — spatial generalization: the whole topology
  mirrors in x — INCLUDING C2 (an uplink needs BOTH radios: a
  half-mirror left the uav 600 m from C2 and the ORDER never
  landed — CAUGHT at first run, fixed, documented in the yaml).

The fleet knob `task_policy: {name: rule_based|random(+seed)|
weights(+checkpoint)|ppo(+checkpoint+.stats sidecar)}`
(src/policy.py load_policy) selects the arm; ABSENT = the shipped
inline law, byte-identical to every pinned trace. Stochastic arms
carry their OWN seed (the sim stays `seed: null`). IDENTITY LAW
(entry-34 update; entry-30's sentence "no RL has run" was TRUE at
writing and is now SUPERSEDED — learning HAS run, entries 31-34):
the weights checkpoint is HAND-SET and its origin string says so
VERBATIM; TRAINED checkpoints (qlearn/SARSA line 31-32, PPO family
34) carry origin + trainer identity in the file, and the row prints
policy-code sha + checkpoint sha (+ stats sha for the ppo arm) —
the label NEVER lies about what produced a weight vector. Measured
stage table + the decision-surface audit: DESIGN §12.9.6/12.9.8;
the run procedure is RUN.md's STAGE-C block.

## rl_coord generalization + energy-visible families (entry 35,
DESIGN §12.9.13; CPU-ONLY; ONE recorded factor each)

The `hello_battery:` scenario knob (top-level; run_mission pairs it
by arming `battery_watch: true` on EVERY uav — half-knobs REFUSE in
both directions: a watcher with no broadcast raises at the uav; a
battery-demanding checkpoint on a battery-less stage raises at the
loader/policy seam and is guarded BEFORE the rollout by
tools/rl_experiment.py). ON, every HELLO beacon payload carries the
sender's CURRENT remaining Wh; the candidate dicts gain the lawful
key `battery_wh`; the uav REFUSES loudly if its watch never saw a
broadcast. OFF (or absent) is the shipped law BYTE-IDENTICAL — no
shipped/pinned scenario sets it, and every pinned digest re-
verified unchanged. The knob is NOT free: the beacon's extra bytes
pay real airtime, so ra_*/g4b digests differ from their parents
BY DESIGN — that is why it is an experimental CONDITION.

- **g1 (HELD-OUT, availability)** — rover_b hello_s 60: its fix is
  ~50 s old at first dispatch. Measured: rule and every PPO family
  close 60 s; the random null pays 230 s — the stage bites nulls,
  and the trained arms transfer.
- **g2 (HELD-OUT, distances x reachability — TWO factors, RECORDED
  as such)** — crash_y MOVES (-150,380)->(-300,500), rover_a spawns
  ON it. Measured semantics (traced from the ledgers): the uav's
  dispatch law parks it over crash_w, and 583 m away the survey
  chain's confirm lands OUTSIDE the 500 m rover rings and the uav's
  own 450 m radio — the confirm is INAUDIBLE. The rule (last-wins
  double-tasking one rover) NEVER closes; every arm that gives the
  crash_w wreck its pusher closes at 200. So g2 measures whether an
  arm picks a chain whose RESULT can reach the authority. The
  ring arithmetic lives in the yaml comment (entry-30's 500 m
  precedent).
- **g3 (HELD-OUT, comms TIMING)** — uplink_cut 100..170 (c moves
  the cut LATE) + rover_a hello_s 60. Measured: rule 140, PPO
  families 120.
- **g4 (HELD-OUT, energy budget)** — rover_b battery_wh 140.
  Measured: the budget does NOT bite the rule's 19.9 Wh path (no
  SHUTDOWN rows); the budget axis is measured by
  tools/rl_budget_sweep.py, not by this one stage.
- **g4b** — g4 + hello_battery (the SAME stage with battery
  broadcast; ppo_ev's allowed column).
- **g5 (HELD-OUT, wait-vs-divert INVERTED vs b)** — b's spawn swap
  PLUS rover_a survey-only / rover_b armed-push (the on-site hand
  is the ARMED one). Measured: the 60 s divert beats the rule's 80
  and the 270 s hold-to-push-chain; rule and hand-set both take 80;
  random:0 falls into 270.
- **ra_a/ra_b/ra_c (TRAIN for ppo_ev) + ra_h1/ra_h2 (HELD-OUT)** —
  the §12.9.9 stages a/b/c/h1/h2 + hello_battery, renamed variant
  `ra_*`. Identical mission to their parents EXCEPT the beacon
  bytes (digests moved, completions matched the parents for
  rule/weights/random — measured in §12.9.13).

- **e1 (entry 36, DESIGN §12.9.14 — the MANDATORY-LEG energy stage;
  HELD-OUT, never trained on)** — the answer to entry 35's
  structural finding (in EVERY earlier rl_coord stage the mandatory
  ONE-confirm objective costs ~17-20 fleet Wh, so no sweep budget
  {600..40} could flip MANDATORY success — SHUTDOWN only ever hit
  OPTIONAL post-latch work). CERTIFICATION HISTORY FIRST: the FIRST
  draft (a 250 m survey, "33 Wh mandatory") was KILLED BY ITS OWN
  TRACE — a lane-less survey is CAP-DECLARED BUT UNARMED (both
  hands answered reject_task:unarmed:survey), and an UNOCCLUDED
  site inside the uav's ~440 m eye is resolved and reported by the
  UAV ITSELF (the draft closed at 60 s with ZERO rover work). The
  corrected stage uses the ONLY mandatory mechanism this sim ships
  that a rover MUST perform — stage a's wreck-slab chain: ONE
  planted box OVER crash_e blocks the uav's line of sight (the
  WORLD gate's slab-LOS law); task_cap push_debris; rovers ARMED
  (push_debris {secs:40, wh:80, lane_r_m:12}). The IRREDUCIBLE
  mandatory bill is the DECLARED push: 80 Wh + drive 250 m @ 2.5 m/s
  at 120 W = 3.33 Wh + idle ≈ **83.4 Wh**; a pack BELOW that dies
  MID-PUSH (SHUTDOWN + node_down, capped draws top the ledger AT
  capacity), the SLAB STAYS (world_edits 0), the site is
  unresolvable by ANYONE, the fix ages past the uav's 30 s tier —
  and the uav NEVER re-consults the dispatched site (entry-37
  CORRECTION, pinned by test: the dispatch bookkeeping pops only
  on an explicit REJECT or an answer timeout, set by NEITHER
  e-family stage, so a doomed push ends in SILENCE, not in "the
  retry to rover_b misses the clock" — the original wording was
  inherited prediction; the OUTCOME facts above stand UNCHANGED)
  → a NEVER whose cause is in three ledgers (the dead arm spends
  FEWER Wh and LOSES — never mistakable for a saving).
  TWO lawful hands, BOTH EXACTLY 250 m from the site (site_dist
  EQUAL — the cost of a choice is the rover's PACK, not the map);
  the uav at (10,200) sees rover_a's fix at 312 m (322 m 3D, per
  comms.py) vs rover_b's 317 m (327 m 3D), so the shipped
  nearest-fix law deterministically picks rover_a — whose
  `battery_wh: 150` is the SWEEP KNOB (rover_b keeps 600). rover_b
  does NOT sit at (-250,0): the loader's SHOVELED-PLANE law
  (s2's buried-shovel certification, run_mission._wreck_check)
  checks EVERY armed rover's spawn against the marker ON THE REAL
  MAP — even for empty-world scenarios (the Rollout runs flat,
  but the CERTIFICATION does not) — and 0.69 m of real-map ground
  there buried the shovel. rover_b sits at (-249.392, 17.445):
  still 250.0 m from the site, 4.45 m of real-map ground, law
  cleared (DESIGN §12.9.14 CORRECTION #2). hello_battery is ON: the pack is LAWFULLY visible
  (entry 35's channel) — the first stage where SEEING energy could
  matter to a MANDATORY decision. The fix asymmetry that decides
  the rule's pick is RECORDED, not hidden: asymmetric for the FIX,
  symmetric for the SITE. The budget sweep here mutates
  **rover_a** (`--agent rover_a`); CORRECTED grid
  {150,120,100,90,86,84,82,80,78,75,70,60,40} bracketing 83.4
  from both sides (declared in §12.9.14 BEFORE any corrected-stage
  row ran). world_edits is the CERTIFICATION column: 0 = the
  objective failed, 1 = the push happened. MEASURED (§12.9.14b):
  the rule/weights arms pick rover_a at EVERY pack and NEVER at
  <= 84 (cliff 86 ok / 84-85 fail; at 86 the pack drains to 0.00
  EXACTLY at the goal tick); random:0 and ALL FOUR PPO families
  pick rover_b at EVERY pack — constant, pack-BLIND, ppo_ev
  digest-identical to ppo (ev_choice_tracks_pack == FALSE). The
  crossover is mandatory (world_edits 0 on every NEVER row) and
  the dead runs spend FEWER Wh (never a saving).

- **e2 (entry 37, DESIGN §12.9.15 — the BATTERY-CROSSOVER stage;
  the TRAINING stage for ppo_bc, evaluated on HELD-OUT pairs)** —
  e1's CERTIFIED mechanism VERBATIM (same slab, same armed push
  {secs:40, wh:80, lane_r_m:12}, both hands 250.0 m, rover_b at
  the certified (-249.392, 17.445), hello_battery ON), with ONE
  change: rover_b's NOMINAL pack is 150 Wh, not 600 — so the
  unmutated e2 baseline (150,150) is the BOTH-SUFFICIENT control
  (closes 200.0 s, ONE world edit, rule picks rover_a by the
  recorded 312-vs-317 m fix asymmetry, 99.37 fleet Wh) and e2 is
  NOT a byte-clone of e1. THE FACTOR: which hand is pack-RISKY
  flips with the battery pair — a constant (rule, fixed rover,
  blind net) is right on exactly HALF the pairs. e2 is where the
  entry-36 line's §12.9.14b proposal becomes a stage: training
  draws the pair per episode from a declared 12-pair list; the
  four evaluated crossover pairs, the (150,150) control and the
  (60,70) both-insufficient control are HELD-OUT (never drawn).
  CERTIFIED BEFORE ANY GRID (out/e37_certify_20261128.log): the
  SAME 85-ish bill kills EITHER hand (fixed_b: 86 ok with the pack
  at 0.00 AT the latch, 85 NEVER); both polarities land (40,150):
  rule -> rover_a -> SHUTDOWN + slab stays; fixed_b/feas ->
  rover_b -> 200 s success; (150,40) mirrors; the feasibility arm
  at (60,70) HOLDS — 0 task rows, 0 SHUTDOWN rows (the ledger
  proves hold != task-then-die); the offered beacon levels UPDATE
  downward and never exceed the drawn capacity; a doomed push
  ends in SILENCE (the never-re-consult law, pinned by test —
  see e1's CORRECTION above). MEASURED (§12.9.15b; every grid run
  TWICE, digest identity, all five gates on every row): ppo_bc —
  trained HERE on per-episode pair draws — names the feasible hand
  on 4/4 held-out crossover pairs at every seed and FLIPS on every
  mirrored exchange; EVERY other family, including the ppo_bh nets
  trained on the e2h mirror, is a constant (2/4, flips 0/2). On
  GRID-B (entry 36's UN-CHANGED e1 pack grid) fixed_a reproduces
  the committed [86 ok .. 84 fail] cliff with a hand-set arm;
  feas/fixed_b/ppo_bc/ppo_bh never fail there — SURVIVAL IS NOT
  CREDIT; the discriminator is the CHOICE columns, not success.
- **e2h (entry 37 — the BATTERY-HIDDEN mirror of e2)** — the e2
  body with EXACTLY ONE code-line difference, `hello_battery:
  false` (pinned by direct loaded-scenario comparison in the
  test: any drift between a mirror pair is a REAL defect). The
  loader pairs battery_watch OFF (no broadcast, no watch —
  genuinely hidden, not watched-and-ignored); no candidate
  carries battery_wh at any consult (pinned); the feasibility
  arm on e2h RAISES by name (a rule that reads the number never
  silently becomes a constant); the ppo_bc checkpoints on e2h
  are REFUSED by the entry-35 pairing guard. e2 vs e2h is the
  ACCESS half of entry 37: the measured comms-byte delta between
  the mirrors is the beacon's PRICE (GRID-C / report), and the
  ppo_bh family is trained HERE so "could it know?" and "did it
  use it?" are separate measured facts. MEASURED: the ACCESS delta
  between the mirrors prices the beacon at +7513.3..+7570.7 bytes
  per matched (arm,pair) row pair — ALL of it HELLO bytes, sends
  +0.0 — and ppo_bh, trained HERE, lands 51.7/48.8/49.2% training
  success (a COIN FLIP on which hand to name) against ppo_bc's
  90.2/89.5/90.1% on the SAME mechanism one observation key away:
  the channel is CAUSALLY load-bearing for the learner.

Budget SWEEP grids are NOT scenarios: the sweep mutates
rover_b.battery_wh in a loaded dict in memory (disk files NEVER
touched) and every row's dump carries the scenario.json that ran.
Primary grid {600,300,200,140,100}: no death anywhere (the fleet's
biggest single-agent bill, rover_b's push-chain, is 86.6 Wh — above
every primary floor). Pre-declared ADDENDUM grid {80,60,40}
(declared after seeing the primary answer, before running): every
push-basin arm loses rover_b to SHUTDOWN + node_down, yet STILL
completes — the death lands AFTER the goal latch. See DESIGN
§12.9.13 for the measured tables.

## rl_coord_e2v — the GENERALIZATION family (entry 40,
DESIGN §12.9.18 PART 3; CPU-ONLY; HELD OUT — no trained family
ever trains on these stages; ONE recorded factor per family)

Four variants of rl_coord_e2's CERTIFIED battery-crossover
mechanism (slab over crash_e, BOTH rovers armed, hello_battery ON,
same confirm/authority/comms laws, baseline pair (150,150) in
every yaml so grid packs stay an in-memory mutation). The purpose:
entry 37's bc nets read held-out PACK VALUES on a stage whose
mandatory BILL was constant — the observation carries no bill —
so MEMORIZED ~85 Wh vs a RELATIVE "bigger pack" rule were
indistinguishable. These stages move the bill while the
observation language stays exactly battery_wh, so the two models
pick different hands and the pick decides the mission.

- `rl_coord_e2v_e60.yaml` / `rl_coord_e2v_e100.yaml` — ENERGY
  factor: push_debris {secs:40, wh:60|100} (e2: 80), both rovers;
  map/spawns/distance/packs verbatim e2. Predicted mandatory bill
  63.4 / 103.4 Wh (predicted effective cliff ~64.6 / ~104.6,
  carrying entry 36's measured +1.2 offset); the SIGN of a
  memorized-85 error FLIPS between the two — what makes M-vs-R
  measurable.
- `rl_coord_e2v_d180.yaml` / `rl_coord_e2v_d300.yaml` — GEOMETRY
  factor: both hands EXACTLY 180.0 / 300.0 m from the site (equal
  site_dist law kept: the cost of a choice stays the pack, not the
  map), push 80 UNMOVED. Predicted bill 82.5 / 84.1 (effective
  ~83.7 / ~85.3) — a ±1-2 Wh threshold-precision read (packs 84 /
  86 sit bracket-adjacent: feasible at one radius, maybe not the
  other). Spawn record: e1/e2's certified bearings FAIL the
  shoveled-plane law on the REAL terrain map off r=250 (ground
  1.40-2.01 m at 176° for r<=230 — a buried sensor plane; the
  loader REFUSES), so BOTH d stages park rover_a at bearing 168°
  and rover_b at 4° — a RECORDED swap, applied at both radii so
  the d family's one factor is the radius; rover_a stays the
  nearer fix (247.1/252.8; 333.2/340.2 m) and the rule's
  deterministic pick rover_a is CERT-PINNED as an observed row.
- Held-out pair grids are FROZEN at the pre-registration commit
  (numbers in DESIGN §12.9.18 PART 3 + the registry in
  tools/rl_e40_cert.py): each stage carries a (150,150) control,
  two far-polarity pairs, two near-threshold TRAP pairs (M≠truth
  by construction), and a both-low hold control (the trained
  nets' known REFUSE gap — carried as a limitation).
- CERTIFICATION (hand-set arms only — fixed_a/fixed_b scans over
  EVERY pair numeral both hands, the both-low hold/die trio, and
  the rule's observed pick): run BEFORE any checkpoint row,
  logged at out/e40_cert_*; the measured brackets + a/b equality +
  the outcome pins land in DESIGN §12.9.18b and
  tests/test_rl_e2v.py with the measurement — never before.
  MEASURED (E40_CERT_OK 25, 2026-11-30, out/e40_cert_*.log):
  brackets a-side == b-side AT EVERY STAGE — e60 65-fail/66-ok,
  e100 105-fail/106-ok, d180 83-fail/84-ok, d300 86-fail/87-ok.
  The e-family cliffs sit EXACTLY +/-20 Wh off e2's committed
  85/86 — the energy factor moved the MEASURED cliff by exactly
  the declared push Wh; d180/d300 moved -2.0/+1.0 as the
  shorter/longer legs imply. Rule pick at (150,150) OBSERVED
  task:rover_a + world_edits 1 on all four (bearing-swap geometry
  licensed by OBSERVATION). Both-low hold!=die re-pinned at every
  UNSEEN bill — EXCEPT e100's (85,90), where the frozen 85.0 bill
  made even M's believed-safer hand (rover_b, 90 Wh) task a DOOMED
  push (true bill ~106): SHUTDOWN 1, edits 0, NEVER — the
  pre-declared H4 M-death, CONFIRMED at cert time before any
  checkpoint touched e2v (CORRECTION CERT-1 in DESIGN §12.9.18;
  the cell stays in G5 as the measured M-death demo).

---

## 2026-12-04 — `authority.agent_grants` — named bounded-delegation
records (entry 49, DESIGN §12.17) — REAL 2026-12-04

the entry-48-documented gap, CLOSED with the smallest extension:
the `authority:` block may carry `agent_grants:` — a list of NAMED
records `{id, agent, issuer, klass, sites, window_s}`, and NOTHING
else (a seventh key, e.g. a comms trigger, is refused as
unbuildable: a window is scenario DATA, comms can never open it).

THE LAWS, enforced at PARSE (authority.py), at LOAD (run_mission
validates against THIS fleet: grantee exists + kind rover, every
site declared) and AGAIN from the dump (check.check_authority
re-scores records, issuer seats and every delegated row):
- grantee: a NAMED agent of kind rover (tier grantees refused);
- issuer: one of GRANT_ISSUERS (c2/uav) AND seated for that klass
  at the window open — a grant cannot exceed its issuer's own seat;
  a rover can never issue (self-grants refused);
- klass: only DELEGABLE = {assignment, work_action}; mission_goal,
  confirm_accept, route and discrimination are NEVER delegable —
  the confirm chain stays c2's in every x49 cell, measured;
- sites: non-empty, every name declared in `sites:`; windows are
  HALF-OPEN [t0,t1), never reversed, never overlapping per
  (agent,klass), and ids unique — decision rows CITE record ids,
  two live records under one (hand,class) make the citation mean
  nothing.
ADDITIVE by law: `holds()` never consults grants and `map_at` is
byte-identical with or without the records — an ungranted map
behaves exactly as before (x49 A/B cells digest-EQUAL their x48
twins; zero delegated rows counted in the census). At runtime the
record licenses the LEG (self-task + walk, basis "grant" citing
the id), the klass licenses the ACT (work_action -> the joule
belt re-scored at the joule instant against capability + the
agent's OWN `work:` datasheet + its own gauge; assignment -> the
duty law that keeps the dwell/confirm chain alive after the act).
See scenarios/x49_{e,l,n}_C.yaml for the shipped shape; probes
x49_p_{cap,exp,batt}.yaml show one broken premise per mission.

---

## cross-scenario honesty

- every scenario runs twice (double rollout) and must be
  bit-identical — determinism first, interpretation second.
- every scenario's gates print OK/FAILED with its own numbers; no
  scenario is allowed a hidden "expected" outcome.
- the scoreboard tool compares variants at identical seeds; any
  comparison across different seeds is labeled as such, loudly.
