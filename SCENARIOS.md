# SCENARIOS.md — the few different test cases we can run

five scenarios, one yaml each in `scenarios/`. **s1 and s2 are REAL
and shipped** — their sections carry the MEASURED truth, and the runs
corrected some kickoff hypotheses (noted inline). s3–s5 are PLANNED
config — the knob names are still the contract the sim is being built
against. every scenario states its hypothesis honestly: the run is
allowed to disprove it.

added by the **2026-11-20 research realignment**: **x1** (section
below) — the first INTEGRATED experiment, three policy arms on one
world. PLANNED, no yaml yet. DESIGN §12 is its map.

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
landed alongside §12.5 step 3 the same realignment day. next in the
queue: s3's own mechanisms, then x1.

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

## x1 — `search_delegate` — the integrated experiment (PLANNED —
added by the 2026-11-20 realignment; DESIGN §12)

one world, one mission, three policy ARMS. the fleet searches for a
crash site; discovers it is blocked by debris; a specialized task
(push_debris, s2's law) that only a CAPABILITY-armed rover can
execute; and a scheduled uplink cut + reconnect mid-mission. x1 is
s4's discovery law + s2's work law + s3's fault/authority machinery
in ONE scenario — and the first place the realignment's research
question gets a measured answer.

    arm 1  CENTRALIZED CONTROL   every tasking decision rides the
             uplink: C2 names sites AND tasks; rovers rung 0/1; on
             the cut they HOLD and log, resuming only when the
             uplink returns.
    arm 2  DELEGATED AUTONOMY    authority fixed at the tier best
             placed to use it — essentially the shipped control map
             (mission_goal c2 / assignment uav / route +
             local_distinction agent / confirm_accept c2 /
             work_action uav); the delegation is STATIC: never
             adapts to the cut (it DOES ask who is capable —
             picking by declared cap has been law for EVERY arm
             since §12.5 step 3, 2026-11-20).
    arm 3  ADAPTIVE HIERARCHY    authority + ROE as an explicit
             POLICY over mission rules, comms state and task risk:
             the scenario GRANTS the UAV assignment authority for
             named cut windows; rovers act only inside a named band;
             every deviation is a ledger row the AUTHORITY gate
             scores. the law arm 3 must obey (and arms 1–2 are
             measured against): LOSING COMMS CHANGES WHAT YOU KNOW,
             NEVER WHAT YOU MAY DECIDE.

scored on the seven metrics the realignment names: mission completion
time; decision latency (t(decision) − t(delivery of its enabling
msg — both already in the ledgers); communication overhead (bytes in
the comms ledger); task completion success; resource consumption
(Wh per agent — already honest); authority compliance (AUTHORITY
gate + decided_by-vs-map divergence rows); recovery from
communication interruptions (reconnect → next lawful command).

what x1 NEEDS before it can run (status 2026-11-20, per item):
`src/authority.py` — **LANDED 2026-11-20 AND EXECUTED THE SAME
EVENING** (DESIGN §12.5 steps 1+2): arms' maps are named policies
that VALIDATE *and RUN* — centralized = control + the middleman's
legs to c2, adaptive = base + named [t0,t1) grant windows obeying
the comms law by construction — and every decision site in
c2/uav/agent asks its scenario's map before acting, so arm 1
genuinely differs from arm 2 in WHO issues orders and arm 3's
windows move the issuer mid-run. the measured catch for x1's
author: on the SHIPPED radio geometry (rovers r_m 250, c2 r_m 1500,
min-radius link law) arm 1 STALLS — c2 can never hold a fresh fix
on a hand it is allowed to point — so x1 must either give c2 real
reach or accept the stall as arm 1's score; the loader refuses no
named policy anymore. a capability
registry + the delegation law — **LANDED 2026-11-20 (DESIGN
§12.5 step 3)**: capsets DERIVED from the fleet's existing work/
work_action blocks, sites tagged `task_cap`, BOTH tasking tiers
pick THROUGH the registry (a nearer declaring-nothing rover is
SKIPPED — capability, not proximity), the executor answers a
capped TASK over the existing ANSWER kind (yes, or an honest no:
no_cap / unarmed / busy), a reject triggers ban-and-retry onto
the next eligible hand, and no eligible hand means the site
WAITS (one none_eligible row, no doomed order invented) — arms
2/3 get capability-aware selection for FREE. still OPEN for x1:
fault injection in a real scenario (s1/s2 ship `faults: []` —
comms.py already implements the whole model, unused);
`tools/sweep.py` + the scoreboard to pull the seven metrics OUT
of the ledgers; and "does this task serve the mission?" is STILL
not a decision class — it remains C2 naming the site.

hypothesis, stated honestly for the runs to disprove (reworded
after §12.5 step 3 landed): the adaptive arm should survive the
cut without the centralized arm's REACH stall — the capability-
blind taskings the old hypothesis priced in are GONE for every
arm (selection is cap-aware everywhere, measured), so what x1
now measures is WHO ISSUES and WHAT HOLDS on the cut, not who
gets the wrong robot sent — and the adaptive arm may well do
WORSE; that is the experiment. NOTHING is claimed until x1 runs
and the scoreboard prints it.

---

## cross-scenario honesty

- every scenario runs twice (double rollout) and must be
  bit-identical — determinism first, interpretation second.
- every scenario's gates print OK/FAILED with its own numbers; no
  scenario is allowed a hidden "expected" outcome.
- the scoreboard tool compares variants at identical seeds; any
  comparison across different seeds is labeled as such, loudly.
