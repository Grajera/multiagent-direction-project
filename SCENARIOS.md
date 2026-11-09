# SCENARIOS.md — the few different test cases we can run

five scenarios, one yaml each in `scenarios/`. these stubs are PLANNED
config — the loader does not exist yet, but the knob names below are
the contract the sim will be built against. each scenario states its
hypothesis honestly: the run is allowed to disprove it.

build order agreed at kickoff: **s1 → s2 → s4 → s3 → s5** (control
first — you need the baseline hierarchy working before any of the
other four mean anything; confirm law + work next because s3's scoring
depends on it; s4 proves ad-hoc tasking; s3 stacks everything; s5's
hider is its own module and comes last).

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

## s2 — `confirm40` — the instruction + local distinctions drill (Q2)

C2 issues ONE order: "camera on the crash site, 40 s." both rovers and
the UAV hold that same order and make their OWN distinctions under it:
which blob is the crash, whether their own dwell counts, whether to
keep pushing or reposition. the wreck occludes the aerial look —
confirming REQUIRES a rover under/through the debris. knobs under test:
lock law continuous vs cumulative, one confirm vs two.

readout: `msg_flow` chart + the decision ledger's `basis: judgment`
rows under an identical `basis: order` head. the ORDER is one line;
the OUTCOMES are three robots' separate opinions.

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

## s4 — `adhoc_tasking` — "how does the UAV find that rover in range R?"

the UAV resolves something a rover must touch (the gap is too small
even to push — only `enter_gap` gets the lock). it must discover and
task a rover it holds no fresh fix on. the scenario tunes hello_s,
R and rover speed so the UAV sometimes holds a 45 s STALE fix.

metric: `time_to_first_command` — from UAV's contact to an order
executed at the wreck — across hello rates and R values. the honest
sub-question it answers: is a tasking against a stale fix better or
worse than waiting for the next hello (the UAV must decide, and the
ledger records `basis` for that too).

## s5 — `hider` — something that does not want to be found

the beacon site is a Hider: beaconing with a dying battery, EVADING
on camera lock (moves under wreckage / powers off), plus one decoy.
the fleet must confirm before the beacon dies and while it runs.

hypothesis: beacon-only pulls waste energy after the battery dies
(the last-heard wedge lures a rover to empty ground) and confirming a
runner needs the hierarchy working — UAV marks, rover chases, C2
re-tasks from reports. the primacy chart here should show WHEN the
hider's behavior changes who's in charge of the decision.

---

## cross-scenario honesty

- every scenario runs twice (double rollout) and must be
  bit-identical — determinism first, interpretation second.
- every scenario's gates print OK/FAILED with its own numbers; no
  scenario is allowed a hidden "expected" outcome.
- the scoreboard tool compares variants at identical seeds; any
  comparison across different seeds is labeled as such, loudly.
