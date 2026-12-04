# DESIGN.md — the direction-2 brainstorm, written down

written 2026-11-09 at kickoff, from the user's direction block. this is
the plan the code will be held against; where the sim deviates, this
file gets corrected in the same commit, same honesty rule as RUN.md.

updated **2026-11-20**: §12 adds the research realignment (the four
research areas, the three policy arms, the integrated experiment x1).
§0–§11 stay EXACTLY as written in the kickoff / s2 / isaac eras —
they are the history the code was measured against.

## 0. the shift from the baseline, in one paragraph

the baseline proved a robot cannot know before its own pixel, with
three peers and zero radio. direction-2 keeps that law — contact is
still the permission to know — and adds the thing that makes it hard:
**radio**. now knowledge travels, late, lossy, and sometimes never.
the interesting object is no longer one robot's belief; it's the gap
between what the commander believes, what the middle man believes, and
what the robot at the wreck actually acts on.

## 1. the hierarchy: three tiers, three tempos

    C2   the "general intelligence." off-map, immobile, sees NOTHING
         directly. tempo ~10 s: mission-level thinking only.
         its entire world-model is the radio traffic that has arrived,
         stamped when it was SENT, not when it was received.
         this inverts the baseline's operator-chart law upward:
         the COMMAND CHART can never know more than what has been
         delivered to it.
    UAV  the middle man, the user's pick for that role. tempo ~2 s.
         three jobs: relay (store-and-forward for anything under it),
         dispatcher (turns C2 intent into taskings it issues itself),
         fleet eye (best camera, worst endurance — it must land to
         recharge or it dies and the fleet goes deaf, since it IS the
         mesh's spine).
    rovers  the hands. tempo ~0.5-1 s local loops. slow, heavy
         batteries, and physically unique: push wreckage, enter small
         spaces. a rover's local loop never stalls waiting for radio —
         ROE decides what it does instead (see §4).

dispatchable small drones (the user's "drones that can be dispatched")
are the same tier as rovers with flight; v1 keeps the cast small
(1 UAV + 2 rovers) and the module interfaces make a third ground/drone
agent a config line, not surgery.

energy is what makes hierarchy COST something (the user's
"mission times should be longer and more energy?"): missions run
600-1200 s sim time, not the baseline's 70 s, and every drive second,
hover second, radio tx and wreckage-push draws Wh from a per-agent
battery. a dead robot is a hole in the mesh — comms and energy are the
same story.

## 2. the comms model (the actual subject of the project)

a link between two radios exists when: both alive, both within range R,
and **line-of-sight through the world's obstacles** — we reuse the
baseline's `world_v1_geom.npz` 778-AABB cache as the occluder set, the
same geometry that made roads drivable now blocks radio. knobs:

    radio: {r_m, bitrate_bps, latency_s, freq-ish channel later maybe}

what rides the wire (every message logged with true bytes + t_sent +
t_delivered + hop path):

    HELLO   every hello_s, broadcast: "I am rover_a, here is my fix,
            my battery, my ROE." this is the answer to "how does the
            UAV find that rover in real life?" — it doesn't scan the
            map for rovers, it collects beacons. a robot with no fresh
            hello is a robot it cannot lawfully task (a command to a
            robot you have no fix on is time-travel: you're tasking
            where it USED to be).
    REPORT  a robot's contact/confirm/news up toward C2 (nearest
            friendly first — the UAV is the relay by placement).
    ORDER   tasking down the chain: C2 -> UAV -> rovers. orders carry
            the sender's knowledge TIMESTAMP so the receiver can tell
            it's being tasked on stale truth.
    QUERY / ANSWER    ask-with-grace ROE traffic (see §4).
    VOTE    propose/tally traffic (see §5).

link physics kept honest: latency is nonzero (order at t, received at
t+lat), bandwidth caps bytes/s (a REPORT burst queues), a message is
delivered once and only once, store-and-forward means the UAV relays
what it holds when it next sees both ends, and **faults are
scenarios, not bugs**: scheduled `uplink_cut`, node death, later jam
regions. when the graph splits, each component's beliefs diverge — and
the trace records exactly when.

the audited law (the fleet wire audit carried upward): **no agent may
act on information it never received.** every decision record names
the msg id(s) that enabled it, or says `basis: own` / `basis: standing`
/ `basis: judgment`. tests re-derive the radio state at that step and
prove the claimed msg was actually delivered. same muscle as the
baseline's "belief may contain planted xy only after its own pixel."

## 3. who decides: the authority map + the decision ledger

the user's primacy question gets an instrument, not an opinion.

every decision falls in a class, and every scenario's yaml assigns
each class to a tier:

    decision class          lawful deciders        default
    mission goal            c2                     c2      ("find the crash site")
    assignment/sector       c2 | uav | agent | vote uav    ("WHO goes")
    route                   agent                  agent   (always local — even an
                                                          extension robot Dijkstras)
    local distinction       agent                  agent   (the law: is this the
                                                          crash? is it confirmed?)
    confirm acceptance      c2 | uav | auto        c2      (does a CONFIRM count
                                                          until command says so?)
    work action             agent                  agent   (push / enter)

the seam is the baseline's decider contract generalized:

    sel, extra = decide(agent, t, step, cands, ctx)   # ctx now carries
        # the authority map, the ROE rung, the message queue, and — for
        # ask ROE — a pending-request state. legality stays rule-side
        # (candidates are pre-screened); only the PICK and the WHO move.

and every pick writes one ledger row:

    {t, agent, klass, chosen, decided_by, basis: order|standing|own|vote,
     enabled_by: [msg ids] | null, comms: link snapshot digest}

`decided_by` vs what the authority map SAYS should decide is the
divergence signal the `who_decides` chart plots. the ledger answers
"who is the decision maker" the way the baseline's trace answers "did
this robot actually see it": from records, not vibes.

## 4. the leeway ladder (Q1), and what the order actually is (Q2)

ROE per agent, three rungs, swept as an experiment:

    rung 0  EXTENSION  acts only on orders. no order -> hold position
             (or keep flying a pre-planned track). an order with no
             fresh fix on its target still can't be executed — the
             robot asks back, and if the radio is dead it WAITS.
    rung 1  ASK        may act after requesting, grace window ~15-30 s;
             silent if no answer inside the window and the ROE says
             proceed-anyway, or must-hold. this rung is where QUERY/
             ANSWER traffic lives.
    rung 2  ACT        acts on standing orders + judgment, reports
             after. "act and report."

the sweep: identical world, identical C2 order, rovers on rung
0/1/2; measures time-to-first-correct-action, confirm time, energy
spent, and how many decisions had basis `order` vs `judgment`. the
answer to "when am I given leeway" becomes a number per rung.

Q2's shape: C2 orders "confirm the crash site — camera on it 40
seconds." the ORDER is common and identical; each robot's
distinctions (which blob is the crash, whether its own dwell counts,
when a better-looking candidate pulls it away) are its own by law.
the 40 s confirm law replaces the baseline's 6 s dwell. (measured s1
corrected this paragraph's kickoff claim: dwell LENGTH alone does not
break the UAV — an OPEN site gets air-confirmed from 80 m up. what
makes aerial lock fail is the §7 wreck, and s2 shipped exactly that:
crash_w under real AABBs, where NO hover altitude resolves the
marker.)

open design choices the sim will expose as knobs (user to weigh in —
defaults marked):

  - lock law: **continuous** 40 s (default) vs cumulative 40 s over a
    window. both runnable; the chart shows the difference.
  - confirm law: **one agent**'s lock suffices (default) vs two
    independent confirms (a rover + the UAV both hold it 40 s).
  - grace window length on rung 1.

## 5. cut uplink, keep mesh (Q3) — the authority experiment

scenario skeleton: fleet finds TWO crash-looking sites (crash_a real,
crash_b decoy — same aerial appearance). C2 uplink cuts at t≈120 s
(scenario-scheduled, honest fault injection). mesh stays alive. now:

    variant all_respond   every agent goes to the first reported site
    variant nearest_n     nearest N (N=2) go, rest hold sector
    variant vote          mesh votes (propose/tally, majority wins,
                          tie -> nearest wins); dissent logged
    variant uav_commands  the UAV becomes the decider by fiat — C2
                          tier effectively deleted from the loop

same seeds, same world; score: time-to-correct-confirm (confirming
crash_b counts as a FALSE confirm — the scoreboard shows it, it is not
hidden), total Wh, mission time, decision divergence. this is the
direct measured answer to "does it make sense for all the systems to
respond?" — all_respond should burn the fleet's battery on the decoy;
whether it does is the experiment, not the assumption.

## 6. the interactive target: things that do not want to be found

a Hider is a world object with a state machine, not a passive marker:

    silent      no beacon, camera-only findable. (default for crash
                sites: a crash does not announce itself)
    beaconing   emits a radio ping with battery cost — distress, or
                a lure. last-heard fix decays like the baseline's
                recall: absence of signal is information, bearings
                only, no planted xy.
    evade       on being observed (any camera lock on it) it moves /
                powers off / re-enters occlusion — "does not want to
                be found" made literal. speed and trigger radius are
                knobs.
    decoy       looks like the thing, confirms like the thing, is not
                the thing.

the hider's observability still obeys the camera law — a beacon gives
a contact without a pixel ONLY for bearing-less "heard something"
knowledge, which may pull but never confirms. confirmation always
requires 40 s of pixels. (this keeps §0's law from leaking through
the radio.)

## 7. wreckage work (the rover's reason to exist) — SHIPPED for
push_debris

the crash sits under a wreck footprint made of real AABBs from the
geom cache. consequences fall out of geometry, not scripts — and the
loader makes the yaml PROVE them at load time:

  - `rover_only_lock: true` is re-VERIFIED from the cache, not
    asserted: aerial_blind STRICT (20 m grid over the footprint,
    every hover altitude) AND on the EXACT plane this UAV spawns at;
    a real AABB must overlap the marker xy (wreck_footprint contains
    it); lying yaml refuses with ValueError, unimplemented knobs with
    NotImplementedError. (measured s1 also corrected §4's kickoff
    claim — occlusion, not dwell LENGTH, is what breaks aerial lock.)
  - work is AUTHORIZED at tier 1: c2's ORDER names `target_site`, the
    UAV relays `work_ok` on the TASK inventing neither site nor
    permission. `lane_r_m` is what ARMS a rover, and the yaml states
    time + Wh so the loader DERIVES the watts (80 Wh/40 s -> 7200 W)
    and the energy ledger bills exactly — no free energy. tasking is
    an ORDER class in the authority map: rung 2 follows the tasking
    over its own ladder, rung 1 must ask; the decision ledger's basis
    shows which.
  - the edit is LEDGERED (world_edits.jsonl) BEFORE the world changes
    and PAIRED with the same-t `work_done` decision — shoves are
    decided actions, not spontaneous physics. check.py REPLAYS the
    edits so post-push confirm windows are judged on the OPENED world.
  - THE SHOVELED-PLANE law: a rover drives ON its sensor plane
    (ground+z_m — the mast never sinks to marker center), so an armed
    shovel must spawn with its plane clearing the marker by > 1 m,
    and its drive path may never rise over that plane. (s2's first
    spawn sat 12.8 m UNDER the marker — a blind shovel whose shove
    would reopen nothing; the loader refuses that exact layout by
    name as a regression, and tools/find_wreck_site.py SEARCHES
    lawful ground — the tool is the search, the loader is the law.)
  - `enter_gap` stays PLANNED as a law: its yaml key parses and
    derives cost, but nothing in the sim performs a gap-entry yet; it
    gets its own module the day it lands.

## 8. determinism + gates (inherited religion)

zero-RNG default (`seed: null` → deterministic event order), double
rollout must be bit-identical across every ledger file. gates print
`*_OK` / `*_FAILED` and lie about nothing:

    DETERMINISM      double rollout byte-identical
    COMMS_AUDIT_OK   no decision names a msg that was not delivered by
                     then; delivered-once law; latency respected
    AUTHORITY_OK     every decision legal per scenario map + ROE rung;
                     rung-0 robot never self-tasks; grace windows kept
    CONFIRM_LAW_OK   every CONFIRMED backed by 40 s of geometrically
                     real camera lock (re-run detect at dwell start/end)
    ENERGY_HONEST    battery never negative without a SHUTDOWN record;
                     tx/drive/work draws balance the ledger
    (and since s2: CONFIRM_LAW first PAIRS every world_edits row with
                     its same-t work_done decision, then REPLAYS the
                     edits so a later window is judged on the OPENED
                     world)

## 9. folder map (no monolith, the user's rule)

    src/
      world.py      terrain (terrain_heights.npy), obstacle cache
                    (world_v1_geom.npz), kinematics, camera law
                    (focal/min_px — the baseline's resolve math), LOS
      comms.py      radios, hello/report/order/query/vote messages,
                    queues, latency, bandwidth, faults, partitions
      c2.py         tier-1 brain: slow planner; knowledge = radio
                    only; the ANSWER-TIMEOUT law mirrored at THIS
                    tier LANDED 2026-11-22 (§12.5 entry 6) — behind
                    the fleet's answer_timeout_s knob only, graded
                    by the c2 gate's dead-hand twin
      uav.py        tier-2: relay law, dispatcher, its own eye; the
                    STALE-FIX GRADING law + time_to_first_command
                    LANDED 2026-11-21 (§12.5 entry 5): a discovery
                    decision graded current / outdated /
                    insufficient from fix ages the comms ledger
                    already carries — outdated is taskable ONLY
                    behind the scenario's stale_task_ok_s knob, and
                    the age rides the TASK as stale_s; the ANSWER-
                    TIMEOUT law LANDED 2026-11-22 (§12.5 entry 6):
                    a TASK unanswered for answer_timeout_s gets ONE
                    retry (identical payload, fresh mid) + a
                    task_retry row, then a timed_out row + BAN +
                    same-step re-pick — unset knob = unreachable
                    branch, s1/s2/s4 digests stand
      agent.py      tier-3: local loop, energy, belief, work hooks,
                    the SENSOR-PLANE law (§7's shovel law starts here)
      hider.py      (planned) the state machine of §6
      authority.py  LANDED 2026-11-20 (§12.5 steps 1+2): the WHO-
                    decides-WHAT map AS DATA — control/delegated/
                    centralized named policies + adaptive time-window
                    grants; the brains EXECUTE it, asking rollout's
                    ctx.holds before every act;
                    may_delegate = the PERMISSION half of delegation,
                    never an executor (the capability seam, §12.1-C);
                    the comms law holds by construction. the ROE
                    ladder still lives in the brains (rung set at
                    spawn, §4) until an arm needs it elsewhere; the
                    decision ledger stays rollout/check's (§3)
      rollout.py    the sim loop + trace writers (determinism here) +
                    the WORK HOOK: push_debris lane steps, the world
                    edit LEDGERED BEFORE the physics changes
                    (no work.py — the push law is small and lives
                    where the world mutates; enter_gap gets its own
                    module the day it lands)
      run_mission.py  entry: --scenario s1_hier_control|s2_confirm40
                    [--variant X]; the yaml loader AND the wreck +
                    shovel LAWS of §7
      check.py      the gates of §8
    viz/            one file per chart, §10
    tools/          find_wreck_site.py (the wreck-layout SEARCH —
                    search is not law; the loader enforces),
                    sweep.py (planned; all variants × seeds →
                    scoreboard rows)
    tests/          test_world, test_comms, test_rollout,
                    test_agents, test_authority,
                    test_authority_behavior, test_run_mission,
                    test_s2, test_check, test_determinism
    scenarios/      s1..s5 yaml (s1 + s2 shipped)
    isaac/          manifest.py (claims -> evidence-frame CAPTURES) +
                    pixel_audit.py (pixels vs ledger, INDEPENDENT law
                    mirror) — CPU gates, testable today; replay_law.py
                    (what a PLAYBACK shows: HUD state + task chains
                    rebuilt ONLY from the ledgers — CPU law,
                    2026-11-22); render_playback.py + run.sh —
                    AUTHOR-run renderer (strata-down windows; the EULA
                    lives in run.sh and nowhere else; pxr/isaacsim
                    imports sit inside main() so the CPU side never
                    touches the Kit kernel); offline_batch.{py,sh,json}
                    + batch_check.py — the ONE pinned GPU command +
                    the CPU checker (§12.5 entry 7);
                    visual_playback.py + visual.sh — the AUTHOR-run
                    VISUAL mode (§12.5 entry 8: watch / scrub /
                    inspect / record the SAME law's world; PLAYBACK,
                    never live control; entries 9+10 fixed its UI +
                    LIFECYCLE against the installed build — the
                    window has SINCE RUN and plays a whole mission;
                    --stream adds the WebRTC serve for SSH sessions,
                    entry 11 — the first client run CONNECTED; entry
                    12 fixed the views it exposed (own-marker eye
                    blindness, action-box overhead, follow, beacons);
                    entry 13 fixed the transform ctor the view code
                    crashed on and gates the whole view surface by
                    CONSTRUCTING it against the installed pxr
                    bindings — --gfx-check — awaiting the author's
                    re-look).

## 10. visualization — "what charts to show what is happening"

matplotlib is NOT installed; PIL (12.1.1) is, and the baseline already
draws its maps with PIL. every chart is an offline script in `viz/`
reading `out/<stamp>/` ledgers — never live, never in the sim. colors
follow the dataviz skill (load it before writing chart code); the
tri-state site law expands:

    site states: ABSENT -> HEARD(beacon, grey wedge) -> SEEN(camera,
    grey) -> CONFIRMING(dwell bar, 0..40s) -> CONFIRMED(magenta ring
    in confirmer's color) -> LOST(lock broke)

1. `viz/mission_map.py` → the what-just-happened GIF. top-down world,
   agents + trails, **radio links as live edges** (solid live, dashed
   relay, gap = outage window shaded), sites in the five states, C2
   drawn as a fixed node whose only connections are delivered msgs.
   this is the chart that answers "did the fleet go deaf there?"
2. `viz/who_decides.py` → THE primacy chart. stacked area: decisions
   per time-bin by `decided_by` tier; marks where `decided_by` != what
   the authority map prescribes (divergence); vertical band where the
   uplink is cut. one picture = "who is the decision maker, and when
   did it change."
3. `viz/msg_flow.py` → swim-lanes per agent, time on x; arrows =
   order/report/query/vote with latency shown as arrow lag; shaded
   outages; queue-depth bars. this is the C&C drill readout: the
   command issues an instruction, then you SEE the robot's own
   distinctions diverging under it.
4. `viz/energy_time.py` → battery curves per agent with task
   annotations (push started, relay burst, dead). answers "longer
   mission and more energy?" with Wh, not adjectives.
5. `viz/link_health.py` → adjacency-over-time heat strip + latency
   histogram + the `time_to_first_command` stat for s4.
6. `viz/scoreboard.py` → the variant comparison table/bars: same seed,
   all five variants side by side: time-to-correct-confirm, false
   confirms, Wh, mission time.

Isaac 3D pass — the BRIDGE shipped (isaac/, menu in RUN.md): the
offline rollout is the deterministic brain; isaac/manifest.py turns
out-dir claims into evidence-frame CAPTURES (credited saw->confirmed
windows sampled every 10 s + pre-saw blindness CONTROLS), and
isaac/pixel_audit.py re-measures the rendered PNGs with an
INDEPENDENT copy of the resolve law — pixels must agree with the
ledger, and s2's 12 control frames are a pixel-level re-proof that
the pile's occlusion is REAL geometry (blob visible on a control =
the audit fails the GEOMETRY, not the detector).
render_playback.py is the AUTHOR-run renderer (strata-down window,
EULA only in isaac/run.sh), UNVERIFIED until its first run; the sim
never waits on it. the movie-era idea (overview map-cam,
LINK/LINKDOWN tickers next to the baseline's SIGHT/BRAIN/RES) stays
PLANNED: frames first — video would be a later consumer of the same
manifest.

## 11. reuse list (nothing invented twice)

    world_v1 terrain heights + 778-AABB geom cache   (real paths in §9's world.py)
    camera resolve law (focal/min_px/pixels)          from the baseline, same math
    decider seam shape                                generalized in authority.py
    trace.jsonl + human trace.log pattern             + comms/decision/energy ledgers
    gate culture (*_OK prints, per-scenario honesty)  unchanged
    LLM brain                                   PARKED for v1: the hierarchy
      questions are about PICKS, and the baseline already proved picks can be
      audited without an LLM. an LLM C2 is a phase-3 idea, and its answers
      would need the same flight-recorder cache trick before they count.

## 12. the 2026-11-20 realignment — the research, named and mapped

the user's realignment directive named the research this repo actually
does: **adaptive hierarchical multi-agent autonomy under
communication constraints.** the drift it corrects is honest and
recent: the 2026-11-20 sessions spent their sweat on the isaac RENDER
— four renderer traps — while the questions §3/§4/§5 ask stand
half-built. this section is a MAP, not a rewrite: §0–§11 stay as the
history they are, and every claim below says REAL or PLANNED. NOTHING
in this section is implemented by the realignment itself — the
realignment commit touched docs only. **same-day update: §12.5 steps
1, 2 AND 3 (`authority.py`, the brains executing the map,
capability-based delegation) all landed later on 2026-11-20 — the
areas below are re-marked REAL where the code now says so.**

### 12.1 the four research areas, honestly mapped

**A. hierarchical decision-making — obey vs independent vs delegate.**
REAL today: three tiers three tempos (§1); the ROE ladder's three
rungs with the exact decision bases MEASURED, not asserted (§4;
AGENT_CHECK_OK proves rungs 0/1/2 incl. grace-window behavior); the
decision ledger + audit — every decision row carries klass,
decided_by, basis, enabled_by, and "no decision may name an
undelivered msg" is enforced (§3, live in rollout.py + check.py); and
since 2026-11-20 the authority map is DATA, not a literal AND
IS EXECUTED — `src/authority.py` (REAL, gate AUTHORITY_CHECK_OK 26)
+ every decision site in c2/uav/agent asking the scenario's Policy
before it acts (REAL the same day, §12.5 step 2): named policies
over the six decision classes, the control map pinned verbatim (the
s1/s2 digests' map), authorized/unauthorized holds() matrix per
policy, delegation permission split (may_delegate), and adaptive
policies as base-map + scenario-declared half-open grant windows.
Rollout builds the Policy once from the scenario and hands every
brain a `ctx.holds(name, klass, t)` seam — brains never import
authority for a ruling, they ask the one map. the loader RESOLVES
any policy yaml, VALIDATES it, and refuses only maps that SEAT a
klass on an owner no decision site runs (unimplemented(), naming the
slot) — a validated centralized/delegated/adaptive map RUNS.
MEASURED, twin-builder tests (tests/test_authority_behavior.py):
centralized MOVES the TASK uav→c2 (c2 tasks from its own HELLO fix,
the rover obeys whoever the map seats, both arms finish, digests
differ); a grant window moves the lawful issuer mid-mission (uav
inside [0,15), c2 after); an isolated rover stalls BOTH maps equally
and never self-grants. the loader's OWN check.py gate (8 items)
catches a relabeled task decider in a dump. s1/s2 digests
f9c1cde0…/056dce25… UNTOUCHED — control map makes every new branch
unreachable, twelve ledgers byte-identical.
MISSING now: the rungs are STATIC per agent, set at spawn; NO policy
ever picks obey-vs-independent-vs-delegate per regime, comms state or
task risk — adaptive EXECUTES its declared time windows, but a map
that re-seats authority when comms actually DROP is refused by the
comms law (§12.4), so adaptive stays base-map + windows; the ARMS
RAN 2026-11-22 on x1's own trio of yamls (§12.3 / §12.5 entry 6 —
the scoreboard PRINTED the seven metrics off the dumps), but the
SWEEP over settings still has never run;
and the comms-loss HOLD behavior under a real fault (rovers rung 0/1
holding on a cut) is s3, not built.

**B. multi-agent coordination — cooperative search, shared
information, task reallocation.**
REAL today: the shared-information plumbing, end-to-end audited —
relay law (every forward cites the msg it carries), store-and-forward
outbox, send-time stamps (beliefs keyed to the payload's stamped_s,
never arrival), the comms ledger's link + partition events.
MISSING: nothing yet COORDINATES. beliefs are forwarded, never
fused; reallocation exists only as C2's single ORDER + the UAV's
dispatcher — no re-tasking when an agent fails or falls behind;
§5's VOTE/propose-tally traffic is still yaml contract with no code;
cooperative SEARCH (dividing the map by what others have already
covered) is not modeled at all.

**C. capability-based task delegation — the directive's scenario:
the UAV finds debris blocking a site and must answer, in order,
(1) does clearing it SUPPORT THE MISSION? (2) do I have AUTHORITY
to task it? (3) WHICH AGENT has the CAPABILITY? then delegate →
accept → complete, the robot making the local execution decisions.**
REAL today: the AUTHORITY half of (2) is law — C2's ORDER names
target_site, `work_ok` RIDES the TASK, the UAV invents neither site
nor permission (s2); the DELEGATE→ACCEPT→COMPLETE half is LEDGERED —
the rover's comply cites the TASK mid, the push writes its
world_edits row PAIRED with its work_done decision, both eyes'
outcomes run on their own clocks (s2's measured chain). a lawful
TASK also requires a fresh HELLO-fix — the discovery law (no fix, no
tasking) is REAL and measured (s1's never-heard rover_a was never
tasked). and since 2026-11-20 the seam between (2) and (3) is a
NAMED API: authority.may_delegate answers "may this decision class
be passed down AT ALL" (true only for assignment/work_action — the
only delegation this sim has ever acted), and NO method in
authority.py takes or returns an executor candidate — the capability
registry's half has an exact, test-pinned place to land and nothing
else to hook into. and since §12.5 step 3 (same day) (3) is REAL
BEHAVIOR, at exactly that seam: `src/capability.py` DERIVES each
hand's capset from the work/work_action blocks the fleet yaml
already has (no parallel caps config, no discovery service), a site
tagged `task_cap` makes BOTH tasking tiers pick THROUGH the
registry — a nearer HELLOed rover declaring nothing for the job is
SKIPPED, the skip is capability not comms, and pick NEVER silently
falls back — while cap-free sites keep the shipped nearest law
VERBATIM (digests f9c1cde0…/056dce25… re-pinned byte-identical).
the executor JUDGES a capped TASK and answers over the EXISTING
ANSWER kind: accept_task cites the delivered TASK; an honest NO
names why (no_cap / unarmed / busy); the requester tracks
task_accepted/task_rejected (both citable) and after a reject
BANs and re-picks; a site with no eligible hand — nobody declared,
or the capable hand out of radio reach — WAITS with one
none_eligible row, no doomed order invented. capability NEVER
answers authority, by construction AND in one measured trace:
rover_b accepts a capped TASK, then refuses the shove when a
grant window unseats its issuer at the park instant
(test_capability_delegation; the AUTHORITY gate catches forged
capability legs — a cap sent to a non-declarer, an accept naming
an undeclared cap — from the trace, via the SAME registry).
STILL MISSING in C: (1) — "does clearing serve the mission" is
still not a decision class (it collapses to "C2 named the site");
no agent-initiated LATERAL proposal (rover→rover never runs);
judge() looks at cap/armed/free only — battery headroom is not a
constraint; no ANSWER TIMEOUT (a lost answer leaves the delegate
pending — pinned, not retried on a clock); and c2's reject-retry
law is code-mirrored but only the UAV's retry runs end-to-end.

**D. communication-constrained autonomy — range R, lost uplink,
delays, reconnect; explicit autonomy policies.**
REAL today: the whole fault MODEL — links = alive ∧ within R ∧ LOS
through the 778 AABBs; latency + bitrate; store-and-forward;
`uplink_cut` / `node_down` faults as scenario data; partition
events; reconnect-by-HELLO; fix-age decay (COMMS_CHECK_OK covers
these laws directly). (s1/s2 ship `faults: []` — the model is real,
the runs are calm.)
MISSING: the autonomy POLICY under a fault is static — whatever ROE
rung an agent spawned with. the realignment adopts the law the
experiments will test, stated so gates can enforce it later:
**losing comms changes what an agent KNOWS, never what it may
DECIDE.** an isolated robot does not gain mission-goal authority
just because the uplink died; what it MAY do comms-blind is an
EXPLICIT scenario knob, not an accident of the ladder. since
2026-11-20 that knob EXISTS as config structure — authority.py's
adaptive policy takes base map + scenario-declared half-open TIME
windows ([t0,t1) named in the yaml before the run), and the law
holds BY CONSTRUCTION: no Policy method nor resolver even accepts a
comms/link/fault/uplink argument, and a grant row naming a comms
TRIGGER is refused (test-pinned by signature introspection). and
since §12.5 step 2 (same day) a run DOES exercise a window: brains
ask map_at(t) at every decision site, and a test twin's lawful
task-issuer moves uav→c2 the instant the window closes. a window is
still ONLY a declared time span: a fault changes what is KNOWN
(links drop, fixes age) and the map never follows the radio — an
arm that re-seats authority at the moment comms die is refused by
design, so fault-window arms are authored as predeclared schedules.

### 12.2 the three policy arms (the experiment's arms — CONFIGS, not
new physics)

same world, same six ledgers, same gates; three ways to configure
authority + ROE + comms-loss policy:

    CENTRALIZED CONTROL  assignment + work authority pulled up to
        C2; rovers rung 0/1; on an uplink cut they HOLD and log —
        resume only when the uplink returns.
    DELEGATED AUTONOMY   authority fixed at the tier best placed to
        use it — essentially today's SHIPPED control map (mission_goal
        c2 / assignment uav / route + local_distinction agent /
        confirm_accept c2 / work_action uav); the delegation is
        STATIC: set at load, never adapts to the cut (picking by
        WHO IS CAPABLE has been law for EVERY arm since §12.5 step
        3 — it is not an arm's differentiator anymore).
    ADAPTIVE HIERARCHY   authority + ROE as an explicit POLICY
        function of mission rules, comms state and task risk: the
        scenario GRANTS the UAV assignment authority for named cut
        windows; rovers act only inside a named band; every
        deviation is a ledger row the AUTHORITY gate scores.

implemented as DATA since 2026-11-20 (authority.py) and EXECUTED by
the brains the same day (§12.5 step 2): all three arm maps exist,
validate, RUN and are gate-tested — DELEGATED IS s1/s2's map (run
s2 with `authority: {policy: delegated}` and the digest comes back
056dce25…, byte-identical, proven in the run_mission gate and
pytest); CENTRALIZED differs from control at EXACTLY the middleman's
legs (assignment + work_action to c2 — route and the eyes cannot
centralize, §12.1's discrimination law) and MOVES behavior when it
runs: on a stage where a c2↔rover link CAN form, c2 issues the
TASKS itself and the uav dispatches nothing; on the SHIPPED s1/s2
radios (rover r_m 250 < c2 1500 — min-radius link law) the arm
honest-STALLS, zero TASKs, zero edits, measured in the run_mission
gate and pytest rather than dodged; ADAPTIVE = base map + named
[t0,t1) grants, and the windows change WHO acts mid-run in a test
twin. what is still NOT built: the PARAMETER SWEEP — x1's arms ran
ONCE each under the scoreboard (2026-11-22, §12.5 entry 6), but the
CURVE over window/fault/hello_s settings is the missing half — and
the comms-loss HOLD behavior a fault scenario (s3) would show;
neither is faked by the arms' maps validating. the CAPABILITY law
rides all three arms (tasking tiers pick by declared cap under
whatever map seats them — pinned on the _wrecktwin stage under
CENTRALIZED, where c2 itself skips the nearer silent rover inside
its own ring).

### 12.3 x1 — the first integrated experiment (see SCENARIOS.md x1)

"search, discovery and specialized task delegation": one world with
an s2-style buried site, a debris task only a CAPABILITY-armed rover
can execute, and an s3-style scheduled uplink cut + reconnect; the
three arms run against it; score = mission completion time, decision
latency (t(decision) − t(delivery of its enabling msg — both already
ledgered), communication overhead (the comms ledger's real bytes),
task completion success, resource consumption (Wh, already honest to
the 0.1 Wh), authority compliance (AUTHORITY gate + decided_by-vs-
map divergence), and recovery from communication interruptions
(reconnect → next lawful command). all seven READ OUT of the six
ledgers — tools/x1_scoreboard.py pulls them off the dumps with NO
re-simulation, and imports check.py, so the table cannot disagree
with the auditor.
2026-11-21 landing note: x1's LEGS were mostly laws then — the
discovery-response law incl. ttf (§12.5 entry 5), the work law (s2)
and the CAPABILITY law (§12.5 entry 3) REAL, the three named arms
EXECUTING (§12.5 entry 2); what was missing was x1's OWN scenario
yaml and the extraction. **2026-11-22: x1 RAN (entry 6) and the
scoreboard PRINTED.** The orderings got their first measured
answer, and the hypothesis got HALF killed: on this stage
CENTRALIZED won by 110 s (completion 180 vs 290/290; first
command 20 vs 92/92) on ONE leg — c2's direct HELLO fix on
rover_b (487.8 m, LOS clear) — while the cut-starved low tiers
first tasked the radio-dead nearest hand (a fix CURRENT when
chosen; comms-blindness, not capability) and were rescued ONLY by
the ANSWER-timeout law. The hypothesis's surviving half — the
adaptive arm may well do WORSE — stands; its winning half is dead
ON THIS STAGE: one run per arm at one knob setting is a data
point, not a curve, and the parameter sweep is the experiment's
next half.

### 12.4 what this does NOT move

isaac is UNHOOKED from the SHIPPED critical path (since entry 24
the seam CAN be opened per-run — isaac/live_seam.py feeds a live
variant's eyes — but only as stamped, pinned, gate-scored DATA; the
six pinned runs and their digests stay isaac-free): a validation +
visualization track (author-run, strata-down windows — since
§12.5 entry 7, 2026-11-22, the cycle is ONE pinned offline command +
one CPU checker, and since entry 8 the SAME day the playback track
has a VISIBLE window (isaac/visual.sh) for watching and inspecting —
but it STILL never gates research, the window makes NO claims and
its HUD shouts PLAYBACK on every frame); RUN.md carries
its honest state: the pinned offline batch HAS RUN on the FIXED
law (out/isaac_batch_20261123_193341, 22 frames per arm) and the
pixel audit now VERDICTS GREEN — batch_check 4/4 arms, 88/88
captures agree: the first round's occlusion failures were the
FLUNG law cubes (entry 19), the second round's 26 "marker"
disagreements were the AUDITOR measuring rust rocks off the
projection center (entry 21) — both causes EXECUTED out before
any fix. §12.6 stage A's readiness gate is SATISFIED and stage A
IS NOW OPENED (entry 22, 2026-11-23: isaac/isaac_observations.py
derives observations from the REAL batch pixels — verdict from
pixels ONLY — and compares them with the recorded saw/REPORT rows:
ISAAC_DETECTIONS_OK 22/22 in every arm, 88/88 AGREE, first
positive == sim saw for both camera agents, every sim flip inside
the pixel-supported bracket; the six ledgers byte-frozen, the
scope honesty (target-PLACED marker visibility, NOT object
detection) baked into every output — see §12.6's STAGE-A STATUS).
The viewer session RAN (2026-11-24) and entry 23 measured out +
fixed every defect it reported — the recordings now become
playable H.264 video with an explicit frame->sim-time sidecar
(isaac/encode_video.py, CPU), the card is sectioned and legible,
the event shots ride the right camera, and the dark-POV question
was ANSWERED with measurements (the map's own lighting — the raw
evidence and geometry UNTOUCHED, see the entry-23 addendum in
§12.6). The GPU owes exactly ONE window more: the same checklist,
now ending with the encode step (RUN.md's two-modes block names
it) — and with that, the visualization track CLOSES (author's law,
entry 23). STAGE B IS NOW OPENED (entry 24, 2026-11-24, CPU-GREEN):
isaac/live_seam.py FEEDS the stage-A witness rows into a Rover's
eyes (the inert isaac_eye/isaac_feed knobs in src/agent.py — the
shipped pinned path stays isaac-free: a live run is a STAMPED
variant, the pinned arms/digests untouched), and the FIRST closed
loop MEASURED on the x1 adaptive arm: the pixel at t=245 lights the
belief AT 245, the 40 s dwell rides the pixel lock, c2's acceptance
CITES the report that pixel caused, and d0 re-digests byte-exactly
to cf50e65936ef… — while feed-off blinds, +10 s latency shifts the
fed chain exactly +10, and a forged positive DIES at check.py's
CONFIRM_LAW (see the entry-24 record + the STAGE-B STATUS under
§12.6). The PRESENTATION-EVIDENCE layer LANDED (entry 25,
2026-11-24, CPU-EXECUTED): the recording becomes a presentation
VIDEO with a title card (scenario/agents/authority/comms/success —
question+hypothesis honestly UNKNOWN: no scenario field) and a
closing results card (outcome, resources, world-fingerprint
baselines, the RL/LLM model schema), event stills burn the RECORDED
event callout, and every package writes an evidence_index.md joining
moments -> ledger t + video t + screenshot + caption + ledger
pointer — raw frames, ledgers, digests and the raw mp4 NEVER
mutated (isaac/presentation.py; see §12.6's PRESENTATION
ADDENDUM). STAGE B GREW ITS FIRST EXPERIMENT FAMILY (entry 26,
2026-11-25, CPU-MEASURED): isaac eyes on BOTH camera agents (the
UAV grew its own eye law — the same _sees/_isaac_advance shape as
the rover), and EIGHT stamped cells on the pinned adaptive arm —
two fed eyes re-digest the pinned hash BYTE-EXACTLY; each eye
WITHHELD leaves that agent stone-blind (zero belief rows, geometry
ignored); both withheld, the mission NEVER ends — the pixels are
LOAD-BEARING; and a verification-policy variant (c2
confirm_required=2 + uav relay_provenance, the 40 s dwell law
UNTOUCHED) turns a single blind sensor into a MISSION FAILURE
(v2_blind_r never ends where the same world closed at 290), with a
per-eye +10 s booking and an uplink_cut cell shifting the close
+10 / +20 exactly as booked (see the §12.6 TWO-CAMERA ADDENDUM +
isaac/offline_batch.json's stamped research blocks). THE STAGE-B
GPU WINDOW RAN 2026-11-26 (entry 27): all ten live plans painted,
13 of 14 render dirs' audits + the full cross-arm probe GREEN, and
the ONE FAIL — a marginal uav capture measured blind in one cell
while its byte-identical twins measured 27/16 — was ROOT-CAUSED to
RENDER STATE (one orchestrator step per capture shipped stale RTX
accumulation/exposure) and fixed RENDERER-side: every capture now
ships a CONVERGED frame (LAW_CHECK 8 -> 11); the run's OWN feed
rode the parent's pinned frames, so no research claim moved. The
warm-law re-render RAN (175638) and proved the STEPS work (zero
verdict flips) while the guard's STOPPING TEST sat below the
measured noise floor and refused 170/173 real captures; entry 28
RETOOLED it to the consumer's axis — verdict + per-step freshness
(§12.6 WARM-LAW RETOOL; LAW_CHECK 13). The RETOOLED re-render RAN
(2026-11-26, out/isaac_batch_20261126_192426): 7 of 10 live dirs
GREEN, cross-arm probes ZERO verdict flips, and the THREE
remaining refusals — all ONE capture, rover_b/crash_w_t00243.00.
png — root-caused to the RENDERER again: its render product DIED
mid-capture (30 consecutive all-zero reads, byte-identical ACROSS
render sessions; the same dir solo-rendered 26 min earlier was
CLEAN). That capture is a declared NEGATIVE CONTROL that measures
blob 0 EVERYWHERE it has ever been painted, so NO decision, goal
time or claim moved — what is owed is re-VERIFICATION, not a
result. Entry 29 made the guard honest about it: dead feeds are
NAMED (trailing-run classifier), BOUNDED (WARM_DEAD_FEED_READS 4,
no 26 reads of a corpse) and WOKEN ONCE (render_product + rgb
annotator recreated on the same camera prim; LAW_CHECK 13 -> 16),
and --probe-capture measures ONE named capture targeted (§12.6
DEAD-FEED ADDENDUM). determinism religion,
the six ledgers, the gates,
and the s1/s2 measured corrections (§4/§7's inline amendments) are
the ground every arm gets scored on — unchanged. no zone/area system;
CPU-first; the LLM brain stays parked.

### 12.5 the smallest architectural changes that unlock all of it
(steps 1, 2 AND 3 LANDED 2026-11-20, entry 5, the discovery-
response law, LANDED 2026-11-21, and entry 6 — the scoreboard +
THE FIRST COMPARISON, x1 RAN — LANDED 2026-11-22; entry 7 (the
isaac OFFLINE cycle) LANDED the same day — a workflow step, not
architecture — and entry 8 (the isaac VISUAL mode), ALSO
2026-11-22: a visualization/inspection step, no physics; the rest
PLANNED — the code has been shaped for exactly these seams since
scaffold)

1. `authority.py` — LANDED 2026-11-20. the control map is OUT of
   run_mission (was a literal + an equality refusal) and INTO data:
   named policies, resolve() turns any yaml authority block into a
   Policy (flat form = today's trace format, unchanged), divergences
   () names what a map changes vs what the brains hardcode, and the
   loader runs ONLY a map == the brains' (digests f9c1cde0…/056dce25
   … re-verified byte-identical after the move). the comms law and
   the delegation split are encoded and test-pinned; the adaptive
   policy is CONFIG STRUCTURE, no learning invented.
2. the BRAINS executing the map — LANDED the SAME evening 2026-11-20,
   one klass at a time, never a big-bang decision rewrite. ONE seam:
   rollout's ctx.holds(name, klass, t); no brain imports authority
   for a ruling. c2 issues TASKs and answers forwarded QUERYs only
   when its map seats assignment on it; the uav's dispatcher sits
   behind the same call (and it forwards QUERY / relays ANSWER under
   every map); the rover REFUSES a work_ok flag whose ISSUER the map
   unseats. measured: on twin geometry the TASK moves uav→c2 under
   centralized and a grant window moves the issuer mid-run; on the
   SHIPPED s1/s2 radios (c2 r_m 1500, rover 250 — min-radius link
   law) a c2<->rover link can NEVER form, so the centralized arm
   honest-STALLS, and that stall is pinned in the run_mission gate
   + pytest, not dodged. the control map keeps every new branch
   unreachable, so s1/s2 digests f9c1cde0…/056dce25… stand
   byte-identical.
3. a capability registry — LANDED 2026-11-20 (step 3), shaped one
   notch SMALLER than planned: no parallel "declared caps" config
   that could rot out of sync — capsets are DERIVED from the
   work/work_action blocks the fleet yaml already has (the work
   block IS the declaration; work_action ARMS it). `capability.
   pick` replaces `_pick_rover`'s nearest law at the tasking
   tiers: cap=None keeps it VERBATIM (s1/s2 sites are cap-free —
   digests untouched), a site's `task_cap` filters, and a filtered
   field NEVER silently falls back. `judge` = the executor's own
   yes/no facts. no new physics, no new msg kind, no new ledger.
   no signature in the module names
   policy/authority/holds/link/comms — capability ⟂ permission by
   CONSTRUCTION (inspect-pinned, same trick as the comms law).
4. the delegation decision classes — the ACCEPT/DECLINE half
   LANDED inside step 3: accept_task / reject_task cite the
   delivered TASK, tracking rows task_accepted / task_rejected /
   none_eligible ride the EXISTING basis+enabled_by schema and the
   EXISTING TASK/ANSWER kinds (no auction, no negotiation, no new
   kind), and the AUTHORITY gate now also catches FORGED
   capability legs from the dump. the ANSWER-TIMEOUT fallback —
   the loose end step 3 pinned ("a lost answer leaves the
   delegate pending") — CLOSED 2026-11-22 behind the tasker's
   fleet-spec knob `answer_timeout_s`, ONE law at BOTH tiers:
   first expiry re-sends the IDENTICAL payload (a fresh mid —
   delegates re-key) + a task_retry row citing the HELLO fix the
   dispatch rode; second expiry rows task_timed_out, BANs the
   hand and re-picks the SAME step. Unset knob = the branch is
   UNREACHABLE (s1/s2/s4 digests stand), check.py scores every
   retry/timeout row against its tasker's OWN knob, and a forged
   timeout on a knob-free fleet is the 10th tamper catch. still
   OPEN here: should-clear as its own decision class (§12.1 C's
   "(1)"), agent-initiated lateral proposals, and the comms-loss
   policy knob as a scenario field the gate scores.
5. the discovery-response law (the SCENARIOS s4 queue item) —
   LANDED 2026-11-21. an unexpected discovery mid-mission becomes a
   NEW tasking decision, GRADED by the stale-fix law at the
   dispatcher that steps 1-3 already seated: CURRENT (fix age <=
   max_fix_age_s — the shipped s1 law, VERBATIM), OUTDATED (only
   behind the scenario's stale_task_ok_s knob: the decision row
   says `:stale`, the age rides the TASK payload as stale_s, and
   the gate verifies flag<->payload<->knob from the dump both
   directions — a stale claim with no fact behind it is CAUGHT),
   INSUFFICIENT (no fix, or older than the knob: the site WAITS —
   one none_fix/none_eligible row, zero invented orders). the
   RESPOND choice stays SEPARATE from the WHO: the map seats the
   tasker (step 2), capability+availability answer (step 3), a
   busy hand's honest NO triggers the ban+re-pick law.
   time_to_first_command measures contact->first-order INCLUDING
   the arms that never command (command_s None, the wait row names
   why) — the same clock every policy arm will be compared on.
   measured on the REAL map (scenarios/s4_adhoc_tasking.yaml,
   digest 8d73528fa79d…): a contact c2 can hear ONLY through the
   UAV once a scheduled cut ends; the freshest fix is 32 s old and
   STALE-tasked onto the one declaring rover; the cap-silent nearer
   rover is never tasked; the order asked a LOOK (work_ok False) —
   ZERO world edits. no new msg kind, no new ledger, no new
   physics. still OPEN: s4's own hello_s/R sweep, the gap/enter_gap
   variant, and the §12.1-C "(1)" should-clear class (open under 4).
6. the scoreboard + THE FIRST COMPARISON — LANDED 2026-11-22, and
   the scoreboard item got reshaped one notch smaller than the
   2026-11-20 plan: no generic `tools/sweep.py` yet — what shipped
   is `tools/x1_scoreboard.py` (the seven x1 metrics as ROWS off
   the DUMPS, failures and timeouts COUNTED not hidden, plus
   check.py's five verdicts per dir verbatim — the tool IMPORTS
   check.py) and `tools/x1_probe.py` (the geometry search against
   the real cache). the arms are three yamls — x1_centralized /
   x1_delegated / x1_adaptive — BYTE-IDENTICAL bodies except the
   authority: block (pinned on the parsed dicts), and the FIRST
   real-scenario FAULTS: [c2,uav] uplink_cut [10,90) + rover_a
   node_down @75. measured (double-run whole-dir byte-identical,
   pairwise-distinct digests 2d091e69…/87173d8e…/cf50e659…):
   centralized WINS this stage — completion 180 vs 290/290, first
   command 20 vs 92/92 — because c2 hears rover_b DIRECTLY while
   the cut starves the low tiers' ORDER 80 s; the low tiers'
   doomed nearest-first tasking of the radio-dead rover_a is
   rescued ONLY by the timeout law (entry 4's CLOSED leg), and
   the knob-stripped twin pends forever (goal None, pinned);
   adaptive's designed busy-collision was ABSORBED by the map
   (the occluder that hid the marker hid the rover's radio too —
   c2's t=240 TASK delivers 245.6 after the shove, zero extra
   work). loose end PINNED, not fixed: comms.py's mid-collision
   quirk (point send() pre-increments, HELLO beacons take the
   current value — a HELLO right after a point-send REUSES that
   mid; inside every shipped digest, fixing means re-baselining
   all of them). STILL PLANNED: the generic sweep (the metric
   CURVE over settings) and §10's charts.

7. isaac as an OFFLINE INSTRUMENT — LANDED 2026-11-22 (workflow
   step; ZERO changes to isaac/manifest.py, pixel_audit.py or
   render_playback.py — the trio and its CPU gates were reused
   whole). the hardware law: Isaac and the author's local model
   cannot coexist on this GPU, so the cycle is: Claude PREPS CPU-
   side (manifests built, digests PINNED in isaac/offline_batch.json),
   the author runs ONE command in a strata-down window —
   ./isaac/offline_batch.sh (isaac/offline_batch.py: preflight
   refuses digest drift rather than render a fiction; one render
   subprocess per dir so the GPU frees between dirs; crashed/hung
   renders RECORDED and KILLED at timeout_s, the batch survives;
   every result lands in out/isaac_batch_<stamp>/summary.json) —
   restarts the model, and Claude reads the saved results with
   isaac/batch_check.py (per-dir render status + pixel_audit
   verbatim + ENV AGREEMENT: the three x1 arms' manifests are
   byte-identical on world/markers/occluders/rigs and clear the
   SAME edit boxes — only the shove's t differs, and that t IS the
   policy — plus a cross-arm blob probe: delegated and adaptive
   demand byte-IDENTICAL capture lists on this stage, so their two
   renders double as a renderer non-determinism test; plus the
   static KNOWN py-vs-isaac DIFFERENCES: stage terrain mesh vs
   sampled grid, chroma blob vs pinhole formula, instant AABB
   clears in BOTH worlds, the DistantLight fill has no sim law,
   and pixels NEVER see comms/authority/decisions). the three
   testing levels are kept SEPARATE: 1 pytest (never needs isaac),
   2 isaac PLAYBACK+validation (this), 3 INTERACTIVE isaac
   experiments — isaac feeds observations, the agents decide, the
   arms run in equivalent live environments — NOT BUILT, and
   playback is never sold as that. first pinned batch: s2
   (the pending trap-4 re-render) + the three x1 arms, 22 captures
   each. the whole cycle was REHEARSED CPU-side on synthetic stub
   batches (OFFLINE_BATCH_CHECK_OK 9 + BATCH_CHECK_CHECK_OK 7 —
   drift refused, failures recorded, forgeries and env drift
   caught); the REAL GPU session is PENDING — until it runs,
   nothing from the swapped-law stage counts as evidence.
8. the isaac VISUAL MODE — LANDED 2026-11-22, same day as entry 7
   (a visualization/inspection step: src/, scenarios/, the physics
   laws, the pinned batch and the proven renderer's OFFLINE path all
   UNTOUCHED — the offline batch stays the ONLY path to GPU
   evidence). the user's words: "I want to be able to watch our
   Isaac Sim experiments in real time, like we could with the
   original environment" — 3D overview, agent camera views, agents
   moving/completing tasks, an HUD naming WHICH agent acts, WHAT
   task it has and WHO authorized it, pause/resume/inspect, optional
   recording, overhead<->agent-cam switching — together with the
   honesty demand, honored verbatim in the code: "start by making
   that [the playback bridge] visible and interactive. Don't
   describe it as live agent decision-making until the policies are
   actually running against Isaac Sim observations." TWO execution
   modes now coexist, both with no Claude/no local model in the
   loop, both author-run in strata-down windows: HEADLESS BATCH
   (entry 7 — validation) and VISUAL (`./isaac/visual.sh
   out/<dir>` — watching). the window opens ONLY after a CPU
   preflight of the dir's pinned manifest (no manifest, no window);
   it shows the SAME law's world because render_playback's
   law_world/law_visible + look_at_orient + preview_material are
   IMPORTED, never re-faked (test-pinned); fleet bodies move on the
   RECORDED positions.jsonl rows; agent cams look ALONG THE MOTION
   (yaw derived from motion — the ledgers hold no heading, and the
   window must never re-stage the marker-aim, which belongs to
   EVIDENCE frames where the aim IS the claim); the HUD — active
   faults, per-agent mode+battery+last decision row, task chains
   (issuer tier, msg delivered, YES/NO/TIMED OUT, work start/done)
   and WHO AUTHORIZED = the tier the run's OWN dumped authority map
   seats the class on at that row's t (map_at incl. grant windows,
   the same keys check.py scores) — is built by isaac/replay_law.py,
   a CPU module with a 21-item self-check, and the SAME text feeds
   the overlay, the console ticker and the captions BURNED into
   recorded PNG frames, whose first line shouts PLAYBACK. recording
   = PNG sequence + meta.json naming the manifest digest it
   replayed (no mp4 dependency). LEVEL 3 stays NOT BUILT and the
   window sells nothing: for live agent control what would be needed
   — isaac observations as the brains' INPUT (the KNOWN
   py-vs-isaac DIFFERENCES then become the actual research subject),
   isaac-side action EXECUTION replacing the scripted AABB clears, a
   brain clock on isaac time, and fresh digests/audits for that
   loop — is listed in RUN.md, not pretended at.
9. the VISUAL window meets the INSTALLED API — 2026-11-22, the SAME
   day as 7 and 8: a compatibility step; physics, scenarios, shipped
   data, the offline batch and the renderer's offline path ALL stay
   untouched. the first real window booted, held the CPU preflight,
   and painted the RIGHT world ("law swap: 778 map prims hidden
   behind 778 cubes; 0 names unresolvable") — then died on the UI,
   not the story: Isaac Sim 6.2's omni.ui exposes Label.text as a
   PROPERTY (the model-attribute path the code reached for does not
   exist), and omni.appwindow 1.2.2 dropped its module-level getter
   and the per-window keyboard-interface pair. the fixed law is
   pinned against the code NVIDIA ships INSIDE the venv (isaaclab's
   keyboard device, isaacsim's interactive policy example):
   get_default_app_window().get_keyboard() + carb.input.acquire_
   input_interface().subscribe_to_keyboard_events(), kinds
   KEY_PRESS/KEY_REPEAT/KEY_RELEASE (KEY_REPEAT as autorepeat's own
   kind replaces the held-set hack). the lesson generalizes the
   house way: what an AUTHOR-RUN GPU file may CALL is now checked
   CPU-side TWO ways — static API-shape pins in the module's
   self-check, and --ui-check reading the VENV's OWN shipped
   declarations (python_api.md, carb/input.pyi, _ui.pyi stubs)
   BEFORE any GPU cycle: drift fails strata-up, not in an author's
   window. plus the SHUTDOWN law: main() owns the ONE close call on
   every path — an exception can never strand the GPU while the
   author waits to put the model back — and a crashed recording's
   meta says clean_exit:false (a LABELED partial, never a silent
   one). and the asset_converter/asset_importer startup errors got
   a VERDICT from evidence instead of fear: the wheel's bundled
   libassimp NEEDS libxml2.so.2 while the wheel's own bundle AND the
   system ship libxml2.so.16 (an NVIDIA pip-rc packaging mismatch) —
   it was already in the PINNED batch logs whose gates all ran
   green, it converts FBX/CAD that no playback path ever imports,
   and per the author's law the system libraries stay untouched
   absent a decision.
10. the playback LIFECYCLE made honest — 2026-11-22, hours after 9,
    same compatibility family, still zero physics: the second real
    window booted CLEAN (no HUD/keyboard errors — entry 9's fixes
    stood) and died ~10 real s in with exactly one HUD line printed.
    The installed SimulationApp source answered what guessing could
    not: this build's update call RETURNS NONE — the loop's truth
    test on it (`not None`) broke the loop on the FIRST rendered
    frame. Three laws came out of it, pinned in the self-check
    (9->12): (1) LIFECYCLE — the update call is a STATEMENT, the
    loop lives on is_running alone, the ONLY quit path is the Q/Esc
    key, and nothing auto-closes at the end: the viewer is a
    mission PLAYBACK application, so the window STAYS OPEN at the
    final frame, keys/cams/scrub/replay all work there, and Q quits
    when the HUMAN is done. (2) the CLOCK — one frame's real dt is
    clamped (0.5 s x speed): the GUI's first-frame warmup froze ~10 s
    once, and unclamped wall time would teleport 400 sim s past every
    frame the viewer never saw; a 40x mission really does finish in
    ~10 REAL s, and the banner says that ETA UP FRONT. (3) the
    console must ANSWER, not shrug — ETA at start, a t=NN/400
    heartbeat every 10 SIM s while playing (proof time advances and
    bodies ride it), PLAYBACK_ENDED with wall time, SESSION_ENDED
    naming the exit reason and whether playback COMPLETED or NOT,
    and an early end nobody asked for exits 1. The lesson generalizes
    entry 9's: the installed build defines not only WHICH names exist
    but WHAT they return — read the shipped source, then pin it.
11. the window gets REMOTE EYES — 2026-11-22, --stream, again zero
    physics and zero new code of our own where NVIDIA ships some:
    the author watches the PhD box only through SSH and can NEVER
    see the window, while the Isaac Sim Streaming Client already
    lives on the laptop. The integration is an ENABLE, not a
    feature: this 6.2 wheel ships the livestream 10.x family
    (omni.kit.livestream .app/.core/.webrtc), and the app ext
    captures the PRESENTED APPLICATION FRAMEBUFFER — so the viewport
    (overhead + agent cams, C still switching) and the omni.ui HUD
    ride the stream for free, and the ONE capture law means window
    and stream cannot drift apart (pinned: no self-built server, no
    self-fed frames in our file). Client keyboards arrive through the
    webrtc ext's own InputHandler, which maps NVStream keycodes to
    the SAME carb.input KeyboardInput enum — so the window switches
    to ONE device-agnostic keyboard subscription (subscribe_to_input_
    events + DeviceType.KEYBOARD filter) and every binding answers
    BOTH sides; entry 9's app-window keyboard law survives as the
    fallback. Connection detection is REAL here: the webrtc binary
    publishes the client_connected/client_disconnected carb events
    (and core ships ovls_isClientConnected), so --stream starts
    PAUSED and resumes at the first connect — with the honesty that
    if the events ever drift the wait is DROPPED, never hung. The
    SSH/headless case needed no invention either: the shipped
    SimulationApp adds --no-window when DISPLAY is absent, and the
    ext captures the PRESENT — an offscreen present is still a
    present. --stream-check (16, CPU, reads tomls/docs/stubs and the
    plugin's own BYTES for the event + keycode-map proof) is the
    same class-guard idea as --ui-check: PASS means the NAMES and
    mechanisms exist in THIS install — it deliberately does not
    promise the wire, which is the author's firewall/NAT and the
    first real client run. The clock, loop, ledger and honesty laws
    are UNTOUCHED: --stream changes who watches, never what is
    watched; level 3 stays unbuilt and un-suggested.
12. the stream CONNECTED; the VIEW failed, and BOTH causes were ours
    — 2026-11-22: the author confirmed the WebRTC session works
    (client connects, paused-until-connect holds), then reported the
    actual blocker: "the rover cameras show black screens, and the
    overhead camera doesn't give me a useful view". Diagnosed on the
    CPU by inspecting OUR OWN transforms — no GPU guessing:
    (1) EYE-BLACK was self-occlusion — each eye cam's translate equals
    its agent's BODY-SPHERE center, and the inside of a single-sided
    surface is EXACTLY black under backface culling: the window's own
    paint occluded its own cameras. The law (own_vis): in an agent's
    OWN eye view its own markers are hidden, everyone else's stay.
    (2) USELESS OVERHEAD framed the 1000 m stage BOUNDS from ~1250 m
    with default optics while the whole x1 story is a ~350 m cluster
    — empty terrain, mission in a corner. The law: overhead frames
    the ACTION box (every recorded position + every manifest marker)
    with explicit 24/24-optics and a computed fit height; F follows
    one agent by driving the SAME scripted overhead Xform ops C
    already switches — follow reuses the existing camera controls,
    no second camera machinery. Visibility upgraded in the same
    spirit — ALL paint on the recorded rows, physics/ledgers/digests
    untouched: a DISTINCT palette color per agent (the first views
    painted BOTH rovers the same green), a yaw CONE and ground RING
    per agent, a printed color legend, 90 m emissive-GREEN beacons at
    the scenario's OWN task_cap sites (positions only from the
    manifest's markers — a site without one says NONE, never an
    invented position), and the edited boxes specifically painted
    AMBER among the grey law cubes with one [edit] console line per
    cleared ledger time: the debris find is locatable BEFORE the
    shove and visibly vanishes AT the edit's t. Self-check 17->22
    (the five new pins are written SPLIT-literal as always); F joined
    BOUND_KEYS so --ui-check now proves it exists in the installed
    KeyboardInput enum too. The lesson rhymes with 9 and 10: the
    platform was right again — our OWN camera geometry was the bug,
    and "inspect the installed APIs" must include inspecting OURS.
13. the OTHER way OUR code can die: a CONSTRUCTOR that does not
    exist — 2026-11-22, the second stream session. The exts loaded,
    the environment initialized, and the run CRASHED before any
    client connected, at apply()'s FIRST frame:
    "Boost.Python.ArgumentError: Quatf.__init__(Quatf, Vec3d,
    float)" — the heading cones entry 12 had just added written as
    an axis-angle Gf.Quatf, a ctor these pxr bindings DO NOT HAVE.
    Three binding facts, MEASURED against the installed pxr (never
    from memory): the axis-angle tool here is Gf.Rotation(axis,
    DEGREES) — the yaw stream is ALREADY degrees, so no radians
    conversion anywhere — pxr's Rotation operator* applies the LEFT
    rotation first to a vector (opposite of the math convention;
    verified numerically, not assumed), and Rotation.GetQuaternion
    () returns the DOUBLE quaternion that UsdGeom's orient op
    REJECTS ("expected 'GfQuatf'") — so cone_orient() converts
    explicitly via Quatf(real, Vec3f(imag)). Every OTHER new
    transform from entry 12 (camera optics, Gf.Vec2f clip ranges,
    marker prims + attrs, translates, materials, visibility ops)
    was probed the same way on an in-memory Usd stage — all clean,
    no second landmine — and one more fact got logged: MakeVisible
    RESETS visibility to 'inherited' (visible by default), NOT a
    'visible' token. THE STRUCTURAL LESSON, and why it is a gate:
    --ui-check and --stream-check READ shipped text — they prove
    NVIDIA's names exist, and they were GREEN while OUR call was
    dying; the only guard for this class EXECUTES the bindings.
    So isaac/visual_playback.py --gfx-check (venv python, pxr only,
    an in-memory Usd stage — NO Kit kernel, NO GPU, NO Isaac launch,
    runs with strata UP) now CONSTRUCTS every transform the view
    fixes make: the crash ctor re-checked (still rejected), the
    cone law verified at four yaws against (cos, sin, 0), and each
    prim/op/material built for real. Where a future wheel accepts
    a shape this code avoids, the gate prints a NOTE, never a FAIL:
    drift to re-read, not our break. Self-check 22->25 (crash-ctor
    ban scoped to the window code — the probe inside _gfx_check
    deliberately EXECUTES it to keep the proof live; ONE heading
    law cone_orient(p[3], Gf); the guard exists AND cannot launch
    Isaac). Physics, ledgers, digests, src/: UNTOUCHED — paint and
    a probe only.
14. the decision process becomes VISIBLE and COMPARABLE — 2026-11-23,
    entry 14, on the author's directive: "we need visibility into the
    decision process, not just the final result… build on the existing
    decision ledgers… don't invent internal thoughts after the fact…
    if something isn't recorded, display it as unknown." THREE parts,
    and NO new logging system:
    (a) INSTRUMENTATION, opt-in: the scenario knob `instrument: true`
    lets a brain call `ctx.note(klass, rule, chosen, **facts)` — the
    ACTUAL rule evaluations at the six sites where candidates really
    ARE weighed (uav._pick_rover, c2.rule4_pick, c2/uav QUERY answer,
    the rover capability handshake, the leeway ladder, the work-
    authority check): every candidate with fix age, distance, cap
    declared, banned, grade. Notes ride the SEVENTH ledger,
    notes.jsonl — and digest() hashes ONLY the six, so the knob can
    never move a pinned digest: pinned TWICE (rollout gate re-digests
    s1 ON vs OFF byte-identical; run_mission gate loads instrument:
    true off the REAL s1 yaml and the digest does not MOVE while the
    notes are NON-EMPTY — the knob records, it never acts). Event-
    driven only: a note rides a decision act, no per-tick firehose.
    The dump law: notes.jsonl exists ONLY when asked for; the six
    files are BYTE-identical under the knob.
    (b) THE KNOWLEDGE LAYER, `src/observe.py` (OBSERVE_CHECK_OK, 10
    items): a pure READ layer over one trace — it simulates NOTHING.
    Beliefs are RECONSTRUCTIONS by replaying each brain's OWN
    recorded consumption of delivered rows (last-HELLO-wins fix for
    uav AND c2; c2 sites first-report-wins MIN stamp; uav sites
    setdefault; ORDER-named site = tier-1 knowledge; the sender's
    own REPORT = own pixels while RELAYS are NOT relabeled as own
    eyes); fix ages GRADED by that agent's own max_fix_age_s window
    — never an invented one. Authority at t comes from scenario.json's
    dumped map + grant windows (the SAME data holds() consulted —
    HUD and auditor cannot disagree). The seven research questions
    are METHODS: what the delegator knew at its delegation time;
    why THIS hand (the note's candidate rows answer it with the
    measurements — e.g. at t=132 rover_b over rover_a: rover_a fix
    62 s outdated_refused AND banned, rover_b fix 2 s current, 178.7 m);
    link-awareness keeps LEDGER evidence (link_down rows, last msg
    heard) separate from LABELED scenario ground truth ("the
    uplink_cut [10,90) is what the SCENARIO authored — NOT what the
    uav knew"); stale acting, rejection reasons (each row's note
    carries the verdict + why), wait-reason attribution (none_fix/
    none_heard/none_eligible + the nearest net event), and the
    cite-chain from the confirm-accept row backwards through
    delivered mids — every hop a real deliver row. Where nothing was
    recorded the answer carries the UNKNOWN tag; a run WITHOUT notes
    answers the candidates question UNKNOWN — never a guess.
    (c) THE VIEW + THE SWEEP: replay_law grew panel_lines / feed_lines
    DELEGATING to observe (one knowledge law; replay_law stays the
    painter, 21->25 items); the window grew TAB (focus agent), V
    (clean view — the OVERLAY only; the burned caption law in
    rec_step is untouched, so a clean-view recording still shouts
    PLAYBACK), panel on I + merged feed on L (HELLO keepalives ride
    the fix view, not the feed), and a recording EVENTS SIDECAR
    (per-frame caption rows + the mission's own feed + ledger
    counts in meta.json) — 25->29 items; --ui-check validated TAB/V
    against the installed KeyboardInput enum BEFORE any session
    (16 items unchanged — BOUND_KEYS makes that automatic).
    tools/x1_sweep.py: 3 arms × 4 comms conditions (faults only ever
    SUBTRACTED from the arms' own block — inventing a fault is not a
    parameter), instrument ON everywhere, and the PROOF the sweep
    touched nothing shipped: the three shipped cells re-digest the
    pinned trio EXACTLY, exit 1 otherwise; all 12 audits clean.
    MEASURED (the CURVE the arms never showed at ONE setting):
    centralized t=180 in ALL FOUR conditions — its ORDER was pre-
    authorized, so comms cost it NOTHING; delegated/adaptive
    shipped 290, cut_only 200, dead_a_only 120, clean_sky 120 — the
    faults COMBINE (+170) where either alone costs 80 or nothing
    (the timeout rescue re-picks instantly when only the hand
    died); adaptive is byte-IDENTICAL to delegated except under the
    shipped pair — the grant window only MATTERS when both faults
    bite. Two laws FOUND and FIXED by the sweep, both pinned:
    a NAMED fleet kind with no registered brain now RAISES instead
    of silently scripting (a cold replay had digested an x1 cell to
    scripted stubs — the digest must never depend on import order;
    loader guard PRE-EXISTED at run_mission:288, the hole was in
    direct Rollout paths, rollout 15->19); and the decision audit
    now scores the EARLIEST landing of a mid, not the last — the
    known HELLO mid-reuse quirk had turned honest citations into
    false violations on the dead_a_only cells (fixing the quirk
    itself would re-baseline every digest: ruled out; the audit
    accommodates it honestly instead). pytest 162->172. Physics,
    comms law, authority law, all six ledgers: UNTOUCHED — new
    records are appended data, and the six gates never read them.
15. THE OBSERVABILITY WRAPS UP, THE SWEEP GROWS THREE AXES, AND Q
    DIES ON A THIRD INSTALLED-API LIE — 2026-11-23 (entry 15; a
    RESEARCH + small COMPATIBILITY step: src physics/comms/authority
    laws, the six ledgers, scenarios/, and the streaming stack ALL
    UNTOUCHED — the pinned digests stand; s1/s2/s4/x1 digests and the
    offline batch ride on unchanged): the author CONFIRMED the stream
    end-to-end (client connected, cams switched, mission played to
    completion) and asked for three things — finish observability,
    expand the sweep (comms interval, observation freshness, ANSWER
    timeout), and a live-Isaac DESIGN ONLY (no implementation).
    (a) OBSERVABILITY, two honest gaps closed in the SAME layer:
    the merged feed never showed NON-HELLO landings (a relayed TASK
    arriving was invisible — the knowledge clock starts at DELIVERY,
    not at send) and the panel had no heard-line (what actually
    landed, most recent first, with send stamps). observe 10->12
    items: the pins cite the REAL rows on the delegated arm — the
    TASK that landed at rover_b at 132.4 beside its accept_task at
    133, and UNKNOWN for c2 at t=0.5. TAB/I/L/V were audited against
    the six viewer requirements and were ENOUGH — nothing else
    changed in the window's information design.
    (b) THE SWEEP, 12 cells -> 30 (CONDITIONS + six PARAMETER POINTS
    on three AXES — hello_s (comms interval), max_fix_age_s
    (freshness), answer_timeout_s (the tasking law's patience); every
    axis runs on top of the SHIPPED fault pair (equivalent comms
    stress) and the SAME value into every arm (equivalent conditions);
    points equal to the shipped value are NOT re-run — that cell IS
    the point). New per-row metrics: tx_bytes (overhead),
    decision_latency_s n/min/med/max (the scoreboard's own formula),
    and an explain dict (waits, rescues, stale acts, the notes'
    candidate rows) so every metric cites its OWN trace.
    viz/x1_charts.py — the PIL-only charts §10 planned are now EARNED
    (completion / latency / comms-overhead grouped bars, unfinished
    cells drawn as honest NEVER bars; CHARTS_OK gate; charts are a
    VIEW of summary.json, never a second measurement). MEASURED,
    from the decision records, nothing tuned:
      * the centralized arm is INERT to freshness/timeout — its
        digest is BYTE-IDENTICAL to the pinned hash under age15/60 +
        timeout10/40 (c2 tasks on its OWN fix; the knobs it never
        reads cannot move it — the strongest possible "authority cost
        ≠ comms cost" statement); hello_s is its only axis
        (170@5 s / 180@10 / 200@30 — the ORDER rides the freshest
        beacon it can get, and tx bytes 6.8k→37.6k show what that
        freshness COSTS);
      * delegated: the ANSWER-timeout axis buys/blocks the doomed-
        task rescue almost EXACTLY at its own value — 270/290/330 at
        10/20(ship)/40 with medlat 11.4/21.4/41.4 (≈ timeout+1.4):
        the timeout IS the patience the doomed rover_a gets before
        the re-pick, and the decision records show it (task_retry →
        task_timed_out → task:rover_b); the medlat JUMP itself is
        the SIGNATURE of taking the doomed detour (21.4 vs 1.4);
      * age15 SKIPS the doomed task entirely (fix too stale to
        task on) and lands 250 — STRICTER freshness was FASTER here,
        a measured accident of this fault pair, reported as found;
      * adaptive ≡ delegated on 29 of 30 cells EXCEPT timeout40,
        which NEVER finishes — and the trace says why, so the
        finding needs no tuning to be honest: the slow rescue
        delivers uav-issued work to rover_b at 245, AFTER the grant
        window [10,235) closed; the work law obeys the ISSUER'S
        CURRENT hold, so rover_b REFUSES its own accepted task (note
        rover.work_authority_check refused_work_ok,
        issuer_holds_work_action False); c2's own rescue then hits a
        BANNED stale rover_b and the mission fails. A slow handover
        crossing an authority handoff is a REAL structural risk of
        this policy — the opposite of "adaptive wins", stated from
        the ledger, not adjusted away (the author's law: "Don't
        adjust policy behavior just to make adaptive autonomy win").
    tests/test_x1_sweep.py grew the FULL-sweep test: all 30 goal
    times pinned, the inert-digest pins, the medlat/tx monotonicities,
    the charts gate (1->2 tests; pytest 172->173).
    (c) Q's AttributeError — the THIRD installed-API lesson in this
    series (9, 10, 13 said: names, then RETURNS and loop ownership,
    then OUR calls): SimulationApp has NO quit() (its own source
    says close/is_running/is_exiting); Q now fires the SUPPORTED
    Kit stop — omni.kit.app.get_app().post_quit(), declared in the
    installed _app.pyi and NAMED IN NVIDIA'S OWN COMMENT beside
    simulation_app.py's close(); carb.app.set_should_quit(True) as
    fallback; main() still owns the ONE close(). --ui-check 16->20:
    four NEW items read the installed stubs (post_quit declared;
    simulation_app source readable; NO def quit( on SimulationApp;
    close/is_running present). NVST_R_BUSY: DOCUMENTED, NOT touched —
    NVIDIA's own 10.1.2 changelog DOWNGRADED it to info ("consistently
    spammed while a client is disconnecting") and troubleshooting.md
    says one client only; the author's kit log shows the 16 errors
    ~11 ms apart at one disconnect moment. The viewer works; the
    streaming stack stays untouched (the author's law).
16. THE GRANT-WINDOW FALSIFICATION RUN: THE HANDOVER BOUNDARY IS THE
    CAUSE — AND REMOVING IT COLLAPSES ADAPTIVE TO DELEGATED BYTE-FOR-
    BYTE — 2026-11-23 (entry 16; a RESEARCH step, scenario DATA only:
    ONE experimental yaml + ONE comparison tool + ONE pinned test —
    src/ policy code, the authority law, the comms law, the six
    ledgers, every pinned digest and the streaming stack UNTOUCHED):
    the author asked to establish whether the [10,235) authority
    transition actually CAUSED the timeout40 mission failure, before
    anything else moved (the queue had already named this run).
    BUILT: scenarios/x1_adaptive_w340.yaml — x1_adaptive.yaml with
    THREE honest deltas (scenario name, the grant window's END
    235.0 -> 340.0, an experimental banner; the tool GATES the parsed
    dicts agree at every other leaf — parity checked, not trusted) —
    and tools/x1_window_falsify.py: THREE cells through the SAME
    tools/x1_sweep.run_cell with the SAME timeout40 axis (equivalent
    conditions): baseline adaptive/timeout40 (its digest MUST
    re-measure the entry-15 hash 3723de5d… — proof the experiment
    leaked nothing into the shipped path), variant w340/timeout40,
    reference delegated/timeout40 (uav seated THROUGHOUT). The
    comparison reads each cell's dump back through observe.Trace —
    decision rows, TASK DELIVERY truth (landed_at per mid), the
    rover's OWN work-authority notes, and the seat REPLAYED at the
    issue (172), handover (235) and joule (245) instants; exit 0 only
    if parity + baseline re-digest + all audits + the boundary claim
    all hold. MEASURED (out/x1_window_20261123_122829): goal
    NEVER -> 330, and the ONE row that inverts is at t=245: baseline
    refused_work_ok (flag TRUE, issuer_holds_work_action FALSE — the
    uav lost the seat at 235 BEFORE the drive ended), variant
    work_start (SAME accepted task, SAME instant, issuer still
    seated). The settling fact: the variant's six ledgers are BYTE-
    IDENTICAL to the delegated timeout40 cell (aea8db40…) even though
    its DECLARED map differs outside the window ([0,10) and [340,400)
    seat c2 — no decision ever fired in those spans). So the patience
    knob was the STAGE (it set WHEN the in-flight task crossed the
    boundary), the HANDOVER BOUNDARY is the CAUSE — confirmed as
    TIMING, not wisdom, exactly the queue's hypothesis. The honest
    OTHER half: w340 does not make the law SAFE — it OUTRUNS the
    boundary (the joule at 245 lands inside [10,340) by the luck of
    this stage's drive time); the flip band between ACCEPT (173) and
    joule (245) is NOT yet swept, and the terminal lock in the
    baseline is COMPOUNDED by two more mechanisms the rows name:
    (i) the shove that would reopen c2's LOS to rover_b's radio was
    precisely the work the refusal forbade — c2's own TASKs (240/280)
    NEVER LANDED, so c2's answer-timeout law BANNED the only eligible
    hand it had and none_eligible is honest AND terminal; (ii) NO
    REVOKE exists — rover_b holds an accepted task it can never
    lawfully execute and nothing cancels it (the refusal is once,
    the chase stands). The author's law honored again: the failure is
    LEFT STANDING in the baseline cell; zero policy code touched to
    fix or flatter any arm. tests/test_x1_window.py pins the whole
    contrast (goal pair, the digest trio, the inverting note and its
    recorded cause, c2's never-landed rescue TASKs, the seat replay);
    pytest 173->174. §12.7 DISCUSSES the three handoff rules the
    finding raises — DISCUSSION ONLY, zero implementation.
17. THE BAND MEASURED AND THE RELEASE MEASURED: THE FLIP IS TWOFOLD,
    THE HALF-OPEN LAW HOLDS AT THE JOULE, AND RELEASING THE STUCK
    TASK IS ITSELF WHAT REOPENS THE RESCUE — 2026-11-23 (entry 17;
    a RESEARCH step + the SMALLEST policy law the author's revocation
    requirements could ask for; the six ledgers' laws, the comms law,
    the AUTHORITY law, the physics and every pinned digest UNCHANGED
    — the one src/ behavior change rides a fleet knob DEFAULT OFF):
    the author asked to finish investigating BEFORE changing the
    authority system: (1) sweep the window END over
    {200, 220, 235, 244, 245, 260} and check the boundary BEHAVIOR
    against our HALF-OPEN definition; (2) prototype the smallest
    useful REVOCATION — execution-time rule KEPT (no issue-time),
    the agent stops/refuses and RELEASES the invalid assignment,
    the revocation is RECORDED (task, previous issuer, reason,
    time), reassignment goes only through an AUTHORIZED
    decision-maker, comms failure NEVER grants authority, existing
    task/decision records REUSED, no negotiation/handoff protocol,
    the original x1 experiment PRESERVED (revocation a separate
    experimental variant); watch WHEN revocation fires (a window
    ending at 235 makes the task unexecutable AT 235), and do NOT
    assume the agent knows a REMOTE decision it cannot hear.
    (a) THE BAND (tools/x1_sweep.py gains COMPOUND axes joined with
    "+" — "timeout40+win245" — and a win<v> mutator that edits only
    the ONE declared grant window's END, refusing loudly if an arm
    has no single window; scenario DATA only). tools/
    x1_window_falsify.py --band runs SIX cells through the SAME
    run_cell, and EACH cell REPLAYS the half-open seat at the joule
    instant from its OWN dumped map (map_at(244.999)/map_at(245.0))
    — the boundary definition is MEASURED, not assumed; win235 is an
    IN-BAND ANCHOR that must re-digest the entry-15 cell 3723de5d…;
    X1_BAND_OK + BAND_PIN (filled from measured rows, never from
    assumptions). MEASURED (out/x1_window_band_20261123_145132, all
    audits clean, anchor OK): THE FLIP IS TWOFOLD — ends <=220
    SUCCESS 330: c2 re-seats while the hand is still MID-DRIVE and
    IN RADIO REACH, its TASK LANDS mid-drive (200.7/220.7), the
    hand's issuer becomes c2, and the joule at 245 is LAWFUL under
    the map (seat c2@245.0); ends 235/244/245 NEVER: the hand keeps
    driving under the uav order and PARKS at ~244.5 INSIDE the
    pile's radio shadow before c2's next tasking grid act (250) —
    the TASKs (250/290) never land, the 245 refusal locks the run
    exactly as entry 16 measured; end 260 SUCCESS 330: the uav is
    STILL SEATED AT the joule instant. THE HALF-OPEN DEFINITION,
    verified at the exact boundary: for [10,245) the seat is uav at
    244.999 and GONE at 245.0 — and the refusal fires AT 245.0
    (a CLOSED-window reading would have made 245 SUCCEED; it does
    not); for [10,260) the seat is uav at 245.0 and work_start
    fires AT 245.0. And win244 ≡ win245 BYTE-IDENTICAL (47418054…):
    the agent grid lands on 245.0 either way, and BOTH windows
    exclude 245.0 — a second independent confirmation the law is
    half-open at the right end. The band ALSO says the patience
    story from entry 15 was HALF the truth: the low ends rescue via
    a lawful ISSUER SWAP (c2 seated + reachable), the high end
    rescue via NO handover at all — the shipped 235 sits in the ONE
    band where NEITHER rescue works: the handover happened but the
    hand is already out of radio reach by the time the refusal
    locks it. (b) THE RELEASE (src/agent.py, the smallest law the
    requirements allow — a fleet knob revoke_on_unseat, DEFAULT
    OFF, so every shipped digest stands BY CONSTRUCTION): a rover
    holding an ACCEPTED, NOT-YET-STARTED work_ok task RE-RUNS THE
    SAME ctx.holds seam against the CURRENT map at its OWN act; if
    the issuer is unseated it emits revoke_task:<site> (klass work,
    basis order, cites the DELIVERED TASK mid that carried the
    order) + its OWN note rover.task_revocation_check (issuer,
    work_ok_flag TRUE, issuer_holds_work_action FALSE, why
    issuer_unseated_under_current_map) and RELEASES the assignment.
    DETECTION IS LOCAL: the map is the scenario-DECLARED one every
    agent already carries — NO remote revoke message is assumed
    (the author's demand: don't assume knowledge that isn't
    available). It NEVER aborts a RUNNING push (only work IS
    None), never touches a COMPLETED site, and grants/re-seats
    NOBODY. Reassignment stays inside the EXISTING laws: the
    re-seated tier tasks through the SAME tasking law, so the task
    becomes available "only through an authorized decision-maker"
    WITHOUT a new protocol. check.py ENFORCES the law behind the
    row: any revoke_task: row on a fleet spec WITHOUT the knob is a
    FORGERY (11th tamper catch forge_revoke; check gate 12->13; the
    agent gate grows 36->38: exactly ONE revoke row citing the
    delivered TASK, and a CLEAN release — no refused/work_start
    rows, zero edits/joules/confirms after it). (c) THE REVOCATION
    EXPERIMENT (x1_window_falsify --revoke: baseline adaptive/
    timeout40, adaptive/timeout40+revoke, and w340/timeout40+
    revoke; goal pins REVOKE_PIN filled from measured rows;
    X1_REVOKE_OK). MEASURED (out/x1_window_revoke_20261123_145142):
    baseline PRESERVED byte-for-byte (3723de5d…, refusal at 245,
    NEVER); law ON, rover_b RELEASES the uav-issued task AT
    235.0 — its FIRST act after the half-open close, exactly when
    the task became unexecutable, citing m000107 — the WHEELS stop
    OUTSIDE the pile's radio shadow, and c2's next grid act TASK
    (240) LANDS (240.7; accept 241, drive, work 251-291, confirm,
    goal t=340 by c2): NEVER -> SUCCESS, TEN SECONDS BEHIND the
    w340 arm's 330, with authority moved, granted or negotiated by
    NOBODY (c2 was already seated at 235 by the scenario's own
    map). THE AUTHOR'S PRIOR WAS "don't expect revocation alone to
    make the mission succeed" — the measurement says the opposite
    HERE, honestly reported: THE STUCK CONDITION WAS ITSELF THE
    RADIO BLOCKER — a refusing hand keeps its assignment AND parks
    inside the shadow the pile throws (the entry-16 terminal lock),
    while a RELEASED hand parks where a LAWFUL rescue can reach
    it. The success is the STRUCTURAL read that matters (revoke
    row fired at the boundary + c2's re-task LANDED for the first
    time + refusal gone), not a concession: goal is REPORTED, and
    10 s slower is the release's PRICE. And the law is INERT where
    nothing breaks: w340/timeout40+revoke carries NO revoke row
    and its six ledgers are BYTE-IDENTICAL to the entry-16 collapse
    cell (aea8db40…) — the knob only ever acts when the map
    actually unseats an in-flight task's issuer before its joule.
    check.py's FIVE gates score the LIVE revoke trace clean (the
    revoke row is scored by the knob rule; pinned in the test).
    (d) WHAT THIS DECIDES, from rows: for scenario-DECLARED time
    windows an EXPLICIT HANDOFF is NOT necessary on the executor
    side — the agent DETECTS the transition LOCALLY through the
    same ctx.holds seam the refusal already used; what (c) EXPLICIT
    HANDOFF still buys is SPEED/REACH (c2 re-tasked on its OWN
    grid cadence and its first TASK only landed because the hand
    stopped driving into the shadow), and it stays MANDATORY only
    if authority ever becomes a REMOTE runtime fact the declared
    map cannot express — a design question NOT asked by this
    scenario. §12.7 is now MEASURED-INFORMED: (a)+REVOKE is
    PROTOTYPED and pinned; issue-time stays UNPROBED (the two-
    issuer double-tasking probe still queued, or its toothlessness
    goes unmeasured); handoff LAST, and now with a measured
    BASELINE to beat. tests: tests/test_x1_window.py 1->3 (the
    contrast, the band, the revocation incl. scoring the live
    revoke dump through src/check.py); pytest 174->176; gates
    agent 36->38, check 12->13, ALL other src gates UNCHANGED;
    the x1_sweep --quick proof re-runs 3x PINNED-MATCH (the knob
    is OFF in every shipped arm).
18. THE FOURTH STREAM SESSION: EVERY KEYSTROKE DIED ON A LOCAL `carb`
    SHADOW — THE GUARD SERIES' FOURTH RHIME: THE CALLBACK ITSELF MUST
    BE INVOKED — 2026-11-23 (entry 18; a COMPATIBILITY fix, paint +
    guards ONLY: clock/loop/lifecycle/ledgers/streaming/src/ ALL
    UNTOUCHED — playback, cameras, HUD and the streaming stack
    preserved; the asset-importer error stays pre-existing, as
    ruled): the author connected and played, then EVERY keystroke
    raised `UnboundLocalError: cannot access local variable 'carb'`
    at visual_playback on_key's FIRST line (659). Cause, found by
    reading the whole on_key as the author asked: the Q handler's
    fallback carried a bare `import carb.app` INSIDE on_key — an
    import binds the root name, so `carb` became a LOCAL of the
    function and EVERY `carb` reference (the KEY_REPEAT/KEY_PRESS
    checks that run on every event, far before the Q branch could)
    read an unbound local. THE HONEST PART: all four guards stayed
    GREEN — --self-check 29, --ui-check 20, --stream-check 16,
    --gfx-check 9; the series had covered NAMES (9), RETURNS + loop
    ownership (10), EXECUTING OUR pxr calls (13) — but NOTHING
    executed the keyboard callback ITSELF, and this bug is a pure
    COMPILE-TIME scoping fact no text read can see. THE FIX IS THE
    SCOPING FIX, one line: `import carb.app as _carb_app` (the `as`
    form binds ONLY the alias — no shadow; a comment at the site
    now teaches why the bare form is BANNED inside the keyboard
    law). THE PROOF IS EXECUTED, NOT READ: tests/
    test_visual_keyboard.py (3 tests) ast-EXTRACTS the shipped
    on_key from the real file (never a copy), wraps it with the
    closure names as parameters and v_i/rec_dir as wrapper locals
    (faithful to the shipping closure; nonlocal compiles for real),
    and INVOKES the callback: KEY_REPEAT FIRST (the exact crash
    line), RELEASE, CHAR, then a PRESS for EVERY bound key the
    author named (TAB, I, L, V, C, SPACE, Q) and every other
    binding on_key holds (F, COMMA, PERIOD, brackets, MINUS, EQUAL,
    R, ESCAPE), on BOTH shutdown paths (omni present -> post_quit
    and the carb fallback NOT reached; omni absent -> the FIXED
    `as`-form fallback sets the quit flag). Fake isaac modules live
    ONLY in sys.modules — plain python3, no Kit kernel, no GPU, NO
    Isaac launch (the author's law: never launch Isaac while
    Strata runs). RED-VERIFIED: re-injecting the bare import makes
    ALL THREE fail with the author's VERBATIM UnboundLocalError —
    the repo's tamper-catch culture, pointed at the window. A
    fourth assertion asks the COMPILER directly: on_key's
    co_varnames must not hold `carb`; `carb` must stay a
    co_freevar (the mechanism pin, not the symptom). THE USD
    TIMECODE-RANGE WARNING the same session logged: ZERO timeCode
    references exist in isaac/ or src/ — playback drives the stage
    by DIRECT .Set() per frame and never samples or keys the USD
    timeline — so it touches NOTHING on the current playback path;
    it earns attention only when level 3 (§12.6) puts SENSORS on
    stage TIME — noted there, scope NOT expanded (the author's
    rule). gates re-measured UNCHANGED: VISUAL_PLAYBACK_CHECK_OK
    29, UI_COMPAT 20, STREAM_COMPAT 16, VIEW_GFX 9; ALL ten src
    gates UNCHANGED (src/ untouched); pytest 176->179.
19. THE BATCH AUDIT IS RUN — THE PINNED FRAMES HAD NEVER BEEN
    AUDITED AND ALL FOUR ARMS FAIL ON OCCLUSION: THE GUARD SERIES'
    FIFTH RHIME IS THE TRANSFORM ITSELF — 2026-11-23 (entry 19; a
    DIAGNOSIS + small RENDERER fix + an EXECUTED guard — the six
    ledgers' laws, the comms + authority laws, every pinned digest,
    the pixel-audit law and the streaming stack ALL UNCHANGED; the
    validation track kept SEPARATE from the authority experiments
    exactly as demanded)
    what the author asked: "Let's finish the physical validation
    before adding new features" — run `python3 -I
    isaac/batch_check.py latest` over the completed offline GPU
    batch; do Isaac's RENDERED camera observations AGREE with the
    Python simulation for visibility, debris occlusion and post-
    clearance observations? "If anything fails, identify the cause
    before modifying code"; keep validation results SEPARATE from
    the authority-policy results; NEVER claim visual playback
    proves physical correctness; then: what passed, what failed,
    ready for the first isaac-in-the-loop observation experiment?
    (a) THE AUDIT (out/isaac_batch_20261123_161133; re-ran clean,
    identical verdicts; the author's batch session: summaries
    2026-11-22 15:06 all_clean + 2026-11-23 02:34/02:35 — the
    frames on disk are ALL pre-this-fix): PASSED — render 4/4
    (22/22 frames each, rc 0, 19.7-28.3 s, zero missing); ENV
    AGREEMENT true (env sections + edit boxes EQUAL across the
    three x1 arms — only the shove's t differs, and t IS the
    policy); cross-arm blob probe (delegated vs adaptive,
    IDENTICAL capture lists) max diff 21 px — the renderer runs
    NEAR-DETERMINISTICALLY; and EVERY post-clear (resolvable)
    capture PASSES in EVERY arm: once the law clears its boxes,
    isaac's pixels AGREE with the sim's pinhole claims. FAILED —
    all FOUR pixel audits: s2 11/22, centralized 11/22, delegated
    8/22, adaptive 9/22 — and the failure shape is ONE law broken:
    EVERY disagreement is a PRE-SHOVE control showing the marker
    where the law demands pile occlusion (rover_b t=243: blob
    120-139 px at 7.6 m from a pile whose AABBs CONTAIN it; uav
    controls 27-30 px where 14.4 px says hidden), and the
    pre-clear controls that "passed" passed by pinhole SIZE luck
    (marker smaller than min_px wherever it was far).
    (b) THE CAUSE, EXECUTED out BEFORE any code changed (the
    author's order): law_world's trap-4 occluder cubes listed ops
    [AddScaleOp, AddTranslateOp]. pxr POST-multiplies ops in
    listed order — the LAST-listed op acts on the local point
    FIRST — so [Scale, Translate] applies TRANSLATE first: the
    cube moves to the AABB center, then the scale MULTIPLIES that
    center. every cube landed at center×size, ~10-13x off-map
    (installed-venv-pxr probe, in-memory stage, before the edit:
    box 537's corner at (968.5, 2745, 175) vs the law's (68.5,
    270, 33); the corrected [Translate, Scale] puts corners
    EXACTLY on the AABB). the swap still HID the 778 map meshes
    (log: "778 hidden, 0 unresolvable") but the law cubes stood in
    front of NO camera — nothing occluded anything, pre-clear
    blobs ≈ post-clear blobs, and far-control "blindness" was
    size luck. the fifth installed-API rhyme (9 NAMES, 10 RETURNS,
    13 OUR CALLS, 18 the CALLBACK, 19 the TRANSFORM): the 2026-
    11-20 trap-4 commit shipped that order WITH a header comment
    asserting the OPPOSITE composition law, and its CPU check
    replayed the REMOVAL-TIME law (cam_sees over all 22 captures)
    — the TRANSFORM was never CONSTRUCTED by any guard:
    --gfx-check EXECUTED cone/camera transforms ([Translate,
    Orient] — correct semantics, verified) but never an OCCLUDER
    cube. text reads could not see it; only construction could.
    (c) THE FIX + GUARD (paint + guards ONLY — laws untouched):
    ops relisted [Translate, Scale]; the TRUE composition law now
    taught at every site (header, law_world docstring, inline);
    NEW CPU gate `--law-check` (VENV python, pxr ONLY, in-memory
    stage — no isaacsim import, no Kit kernel, no GPU, NO Isaac
    launch, Strata stays UP): EXECUTES the SHIPPED law_world/
    law_visible on a mini-manifest shaped like the REAL one and
    MEASURES both occluder cubes' real local-transform corners
    EXACTLY onto their AABBs, the marker at pos±size/2, the
    EARLIEST edit t winning per box, boxes STANDING below the
    shove, the shove's OWN t being the CLEAR side, markers never
    toggled — LAW_CHECK_OK 8, RED-VERIFIED (re-injecting the bug
    order fails exactly the 2 occluder-corner checks, 2/8).
    tests/test_isaac.py +1 (pytest 179->180): runs the guard
    under the batch's OWN venv python (venv_python in isaac/
    offline_batch.json — the SAME binary that rendered the failing
    frames; skips cleanly where the venv is absent) + an ALWAYS-ON
    op-ORDER text pin. gates: LAW_CHECK_OK 8 NEW; VISUAL_PLAYBACK
    29 / UI_COMPAT 20 / STREAM_COMPAT 16 / VIEW_GFX 9 re-measured
    UNCHANGED; ALL ten src gates UNCHANGED (src/ untouched). THE
    HONEST MIRROR: visual_playback IMPORTS law_world — every
    visual window's stage carried the SAME flung cubes, so the
    windows proved WATCHING only, never physical correctness (the
    author's demand honored with evidence, not assertion).
    (d) SEPARATION, kept as demanded: the batch scored the PRE-
    experiment pinned arm runs (2026-11-22 dirs; the pinned trio
    digests stand UNCHANGED) — it says NOTHING about the entry
    15/16/17 authority findings, and those findings ride the six
    ledgers + check.py (all green), NOT these pixels. the physical
    verdict today: post-clearance observation AGREEMENT is PROVEN;
    visibility/occlusion AGREEMENT is DISPROVEN for the on-disk
    frames (INVALID — rendered by the broken swap), and the law-
    vs-isaac occlusion comparison stands UNSWEPT until a re-render
    goes GREEN.
    (e) READINESS for §12.6 stage A (the author's question): NOT
    yet. stage A compares isaac detections against the recorded
    saw/REPORT rows — the very claims these failed controls
    disprove; running it on a stage whose occluders do not occlude
    would MEASURE A LIE. the precondition is the cycle already
    written: ./isaac/offline_batch.sh (author, Strata down) then
    batch_check — stage A opens the session batch_check reports
    4/4 pixel audits GREEN on the FIXED law. everything ELSE
    stage A needs already stands: seam shape, loop, manifest,
    audit layer, pinned arms.
20. THE VIEWER BECOMES A RESEARCH INSTRUMENT AND EVERY RUN GAINS
    ITS PACKAGE — ONE EVENT LAW, ONE CARD LAW, PACKAGES THAT
    COMPARE — 2026-11-23 (entry 20; INFRASTRUCTURE — src/observe.py
    grew a READ-ONLY layer (energy split, comms tally, event index,
    research card); the six ledgers' laws, the comms + authority
    laws, the physics, every pinned digest and the streaming stack
    ALL UNCHANGED; NO scenario touched — SCENARIOS.md carries no
    change)
    what the author asked (one directive, four priorities): finish
    the visualization/observability/experiment-data foundation before
    real experiments — (P1) prepare the offline batch for re-run and
    hand over the EXACT commands (no physical-visibility claim until
    the four pixel audits pass on the corrected renderer); (P2) the
    viewer must show, for a SELECTED agent and "from real simulation
    records… never invent an agent's thoughts… UNKNOWN for missing
    information": id/type/camera, policy + actual version, goal/
    task/action/recorded next action, authority + source of orders,
    observations + freshness, candidates + selection + recorded
    reason, energy, tx/rx/dropped where measured, partners/links/
    latency, recent events — "a clean camera mode and a detailed
    research mode"; (P3) one reproducible PACKAGE per run — ledgers
    + notes + telemetry + comms + screenshots + video when recorded
    + charts + config + hashes + a human summary, "do not create
    duplicate ledgers", pause-the-video-to-reconstruct-what-each-
    agent-knew/did/why/spent/heard, compare arms without opening
    dozens of logs, automatic screenshots of important events,
    charts ONLY where measurements support them; (P4) the six-stage
    experiment sequence as ROADMAP DOC ONLY. CPU-side checks only —
    "leave GPU testing for my Strata-down sessions."
    (a) WHAT ALREADY STOOD vs WHAT WAS BUILT, honestly split: level
    2 (offline renders + window playback + streaming) IMPLEMENTED
    and four real sessions RUN; physical validation IMPLEMENTED but
    its verdict OWED (entry 19's re-render); the research card, the
    event index, the event screenshots, the package and the per-run
    charts were NOT implemented — this entry builds exactly those,
    nothing else.
    (b) KNOWLEDGE LAYER (src/observe.py read layer only; OBSERVE
    12->21): energy_at (Wh billed/left from the position rows' own
    wh_left), energy_split (move/tx from energy.jsonl — TWO
    independent billing paths MEASURE EQUAL on the pinned rover_b:
    delta 85.405 == split 83.585+1.82; c2 honestly returns the
    None-triplet), comms_tally (tx/rx/drops n+bytes per agent —
    bytes exist on every comms row — plus last delivery with its
    MEASURED latency t - t_sent), _EVENT_HEADS + key_events() (the
    index [{t,kind,agent,text}] from rows ONLY: decision heads;
    FIRST REPORT contact per site (relays excluded) = discovery;
    authority edges replayed through map_at at the declared window
    edges ±eps, text labeled "scenario-declared window edge —
    GROUND TRUTH, not agent knowledge"; link cuts/restores/
    partitions from link rows; faults labeled GROUND, permanent
    ones say so; debris_cleared from world_edits; shutdowns), and
    research_card (~30 labeled lines): id+kind; policy honestly +
    model version UNKNOWN WITH REASON ("NO model runs in this sim"
    + the six-ledger digest instead of a version); camera line
    labeled "(WINDOW state — the viewer's picture, NOT a ledger
    fact)"; next RECORDED action labeled "a LEDGER FUTURE (playback
    …)" never an intent; goal/task/authority through the existing
    methods; why from notes WITH candidates, else UNKNOWN + the
    instrument:true explanation; energy with the split; comms with
    bytes and measured latency (no send stamp on a row -> latency
    honestly NOT computable); last events line.
    (c) WINDOW (isaac/visual_playback.py — paint ONLY): M RESEARCH
    MODE joins the keyboard law (V keeps its clean-cut meaning —
    entry-14 pins stand): the ONE overlay swaps between the mission
    HUD and the FOCUS agent's card, both fetched through replay_law
    -> observe (the window never authors a HUD fact in either
    mode); pressing M over a clean cut brings the overlay BACK —
    a card you cannot see is no card. AUTOMATIC EVENT SCREENSHOTS:
    the loop crosses key_events MONOTONICALLY (scrubbing back never
    re-narrates or re-shoots), prints each crossing in the
    ledgers' words, and while a recording is ON captures the
    current view through the SAME caption law (PLAYBACK honesty
    line burned, pinned by counting the exact call sites EXACTLY
    twice) into rec_dir/events/event_<kind>_t<t>_<agent>.png with
    the event ROW's t (row_t) beside the frame's crossing t — the
    video-sync-to-ledger-row law in pixels; events.jsonl also
    carries the full index ("kind":"key_event" rows) and meta.json
    counts event_shots. --self-check 29->34; the entry-18 keyboard
    harness EXECUTES M now (toggle order, clean-cut re-show, the
    exact set_visible calls).
    (d) PACKAGE (tools/experiment_package.py, NEW): <run>/package/
    = events.jsonl (the SAME key_events law — screenshots, card
    and package share ONE event law), summary.txt (config, half-
    open grants + faults GROUND-labeled, goal REACHED t or NEVER
    from the mission_complete index row, the FIVE check.py gates
    RE-RUN live on these rows VERBATIM, the six-ledger digest,
    notes ABSENT/PRESENT honesty, per-agent decisions-by-klass +
    energy billed/left/split + comms bytes + last msg + latency +
    event count) and files.txt (size+sha256 of every file; PNG
    frames INVENTORIED against isaac_manifest's demanded list —
    loud on a missing frame — the manifest digest pins content
    rather than re-hashing pixels). MULTI-RUN: compare.txt with the
    six-ledger DIGEST + a WORLD fingerprint (scenario minus the
    authority surface and the name) per run; the x1 trio prints
    SAME WORLD x3 — goal 180/290/290 DIRECTLY comparable; anything
    else prints the differing scenario keys and says do NOT compare
    blindly. Exit 0 ONLY with every gate green and every frame
    present: a copy with one forged revoke_task row EXITS 1 via
    check.py's live forge catcher — and no bypass flag exists.
    (e) CHARTS (viz/run_charts.py — a VIEW, never a second
    measurement; the dataviz skill loaded BEFORE the first chart):
    palette = the skill's default light slots 1-3 pinned as
    constants, validated ALL-PAIRS ("#2a78d6,#eb6834,#1baf7a"
    --mode light --pairs all: all six checks, worst CVD 9.2 /
    normal 24.0; aqua's 2.74:1 WARN answered by RELIEF — direct
    labels + summary.txt as the table view); the CAP is three and
    a fourth name RAISES, never cycles. energy_wh_left (0 baseline,
    the rows' own wh_left); comms_tx (fleet cumulative sent/
    delivered/dropped BYTES, each flow at its own clock, drop rows
    as x marks; per-agent tallies live in the summary TABLE);
    timeline (the key_events index on agent lanes, with LINKS
    (measured) and GROUND TRUTH (scenario-declared) as SEPARATE
    lanes and authority edges as dashed verticals — the picture
    never blurs "the world changed" with "the agent decided";
    shape carries family; c2 wears INK because the validated trio
    colors only the three battery series — lane + shape carry
    identity); authority_steps (per declared klass the seat stepped
    through the declared map, half-open rings AT the edges;
    honestly SKIPPED with a printed reason for a policy with no
    declared windows — delegated proves that path). RUN_CHARTS_OK.
    (f) ROADMAP: §12.8 ADDED below — DOC ONLY, the author's six
    stages, dependencies named, NOTHING built.
    (g) tests +9 (pytest 180->189): test_experiment_package (3:
    the pinned adaptive arm's package — goal/digest/billed 85.405/
    grants/PERMANENT/ABSENT-notes, index kinds + GROUND labels +
    pinned moments 235/245/290 + determinism of the index, the
    frame inventory with NO missing; the FORGED revoke copy ->
    exit != 0 citing revoke_on_unseat; the trio compare -> SAME
    WORLD x3, one world fingerprint across all three arms);
    test_run_charts (4: palette hexes re-pinned with the validator
    line, fourth series FAILS the cap, four charts on the pinned
    adaptive dir with sizes + series colors actually ON the canvas,
    delegated's no-window SKIPPED not drawn); test_observe +1
    (index/split/card on the built instrumented adaptive — split
    pinned (83.585, 1.82, 85.405), c2 the None-triplet, card
    labels); test_isaac +1 (card_lines + key_events through
    Mission on the PINNED batch dirs, deterministic across fresh
    loads). gates: OBSERVE 12->21, REPLAY_LAW 25->30 (card_lines/
    key_events through the mission + honesty pins), VISUAL_PLAYBACK
    29->34; UI_COMPAT 20 (unchanged count — its BOUND_KEYS walk now
    ALSO validates M's name against the installed KeyboardInput
    enum, and that walk is GREEN: KeyboardInput.M exists),
    STREAM_COMPAT 16 / VIEW_GFX 9 / LAW_CHECK 8 / MANIFEST 13 /
    PIXEL_AUDIT 7 / OFFLINE_BATCH 9 / BATCH_CHECK 7 / CHARTS_OK
    UNCHANGED; ALL TEN src gates UNCHANGED (inside src/ ONLY
    observe.py's read layer grew). P1 answered as asked: CPU side
    ready (--law-check runs under the batch's OWN venv binary),
    the exact re-run commands handed to the author, and physical
    visibility stays UNCLAIMED until the four pixel audits pass —
    the entry-19 gate stands untouched.
    lesson (the series rhymes, and a new one joins): a guard that
    EXECUTES our calls, a callback we INVOKED, a transform we
    CONSTRUCTED — and now a VIEWER PROMISE: every label on the
    screen needs a ROW behind it, or the label says UNKNOWN;
    key_events + research_card turned "pause the video and ask
    what every agent knew, did, why, spent, heard" from a wish
    into a LOOKUP — one law feeding the card, the screenshots and
    the package, so the three can never tell three different
    stories about one moment.

entry 21, 2026-11-23 — the SECOND audit round, and the DETECTOR's
    POSITION law: the audit that DISAGREED on 26 controls while
    NOTHING physical disagreed (a DIAGNOSIS + an auditor fix, CPU
    ONLY: the six ledgers' laws, the comms + authority laws, the
    physics, every pinned digest, the scenario files, the camera
    rigs, the min_px/resolve thresholds and the streaming stack ALL
    UNCHANGED; no Isaac launched, Strata stayed UP throughout; the
    author's directive honored to the letter — "I want to diagnose
    the disagreement BEFORE changing any more simulation or
    renderer code", "Don't assume the Python model is correct",
    "Do not change thresholds, move geometry, or modify the
    scenario simply to make the audit pass"): (a) THE RE-RENDER the
    entry-19 gate owed HAD RUN (out/isaac_batch_20261123_193341,
    author-side: render 4/4 arms, 22/22 frames each, 18-23 s, zero
    missing names, ENV AGREEMENT true) — and the FIRST audit on the
    FIXED renderer still FAILED 0/4 arms: 62/88 frames agreed, the
    26 disagreements ALL pre-clear controls claiming a marker where
    the law says pile-occluded (worst: delegated uav t=100.66,
    "45-pixel marker blob" vs not_resolvable). (b) THE DIAGNOSIS,
    measured BEFORE any edit, through all seven named steps: (i)
    the occluder prims' WORLD BOUNDS re-verified on the REAL
    on-disk manifests by constructing the shipped law_world in an
    IN-MEMORY venv pxr stage — 778/778 boxes match their geom_npz
    AABBs EXACTLY, 0 bad (the entry-19 transform fix genuinely
    shipped; the GPU session's own log says "778 map prims hidden
    behind 778 cubes; 0 names unresolvable"); (ii) the camera->
    marker SEGMENT for each chosen disagreement slab-hits pile boxes
    ON ITS OWN RAY (delegated uav t=100.66 pose [68.075,271.002,
    93.431] enters Box538 at t=0.8555 then 537, 569; s2 rover_b
    52.26 hits 553/571/569; centralized rover_b 30.28 hits
    571/569) — and world.py's LOS (3D slab over the SAME 778
    AABBs + terrain, independently reconstructed) was JUSTIFIED
    on every ray; (iii) THE AIM LAW, verified 88/88: every
    capture's aim_at EQUALS its site marker pos, so look_at_orient
    projects the marker EXACTLY onto the principal point
    ((W-1)/2,(H-1)/2) — and the frame CENTER there is grey law
    cube (213,210,207), or terrain, or dark: NO red anywhere near
    center in ANY failing control; (iv) component forensics FOUND
    the phantom "markers": the map's OWN rust/amber rocks, which
    the trap-4 swap does NOT hide (they are not occluder AABBs),
    measured RGB (150,95,50) and (210,136,123) PASS the loose
    chroma mask — the uav's 45 px "marker" is a rust patch ~510 px
    OFF center. The sim and the pixels AGREE on occlusion
    everywhere; the AUDITOR was measuring scenery. (c) THE FIX —
    a POSITION law in isaac/pixel_audit.py, thresholds/geometry/
    scenario UNTOUCHED: a component counts as THE MARKER only if
    its bbox OVERLAPS a ±2 px window at the principal point;
    center=None keeps the whole-frame measure for diagnostics.
    The subtlety, measured: the emissive core BLOWS OUT to
    (255,231,225) and FAILS the mask (r-g=24), so "the component
    CONTAINING the center pixel" would blind the audit to REAL
    markers — the law is bbox-overlaps-center (on the resolvable
    rover_b t=245: 144 px component bbox (403,400)-(546,526)
    astride the center, core inside it failing the mask). THE
    PREMISE IS CHECKED, NOT TRUSTED: audit_capture takes the
    site's marker pos and FAILS LOUDLY ("AUDIT PREMISE MOVED")
    when aim_at != marker pos, when a capture declares NO aim_at,
    or when a site has no declared marker — if the aim law ever
    moves the auditor must be RE-DERIVED, never quietly retuned.
    batch_check's cross-arm probe followed to the same centered
    measure, and its gate moved from byte-equal blob px (two
    SEPARATE render sessions of the IDENTICAL scene jitter a few
    px at the anti-aliased blob boundary — measured now 144/145,
    146/147, 25/26, 30/33, 34/35, max 3 px; entry 19 saw the SAME
    fact as 21 px across whole-frame rust) to VERDICT agreement:
    blob >= min_px in BOTH renders or NEITHER — a flip = the
    renderer disagreeing with itself; the jitter rides the report
    as evidence. NO threshold, geometry or scenario was changed
    to make anything pass. (d) THE VERDICT (CPU on the EXISTING
    193341 frames — the detector law RE-SCORES frames, no GPU
    rerender needed for it): PIXEL_AUDIT_OK 22/22 in EVERY arm,
    88/88 agree; BATCH_CHECK OK with env EQUAL and ZERO verdict
    flips. The entry-19 readiness gate reads GREEN on the fixed
    renderer: pre-clear BLINDNESS is now PAID FOR in pixels, not
    assumed — while the KNOWN_DIFFERENCES line stands: the pixels
    agree with the LAW's solids, not the map's porous rubble.
    §12.6 stage A is now PERMITTED by the gate; opening it stays
    the author's call. The physical re-render as CONFIRMATION,
    when the author wants it, is ONE flag through the EULA
    launcher (its "$@" passthrough already existed):
    ./isaac/offline_batch.sh --only x1_delegated after killing
    strata. (e) THE TEETH, both directions, EXECUTED live on the
    REAL uav t=100.66 control frame (in memory, on-disk bytes
    untouched): painting marker chroma AT center flips the
    centered measure to 13 px and the audit to FAIL; painting rust
    OFF center stays 0 — scenery. gates: PIXEL_AUDIT_CHECK_OK
    7->12 (the leak REPRODUCED synthetically: whole-frame law
    counts an off-center rust blob, the position law ignores it
    and the control AGREES; a centered blob counts EVEN rust-hued
    — position wins, not hue; aim_at != marker pos FAILS LOUDLY;
    the self-check's MPOS pins the REAL marker value);
    BATCH_CHECK_CHECK_OK 7 items UNCHANGED but TOOTHER (the
    forgery must now be caught AS A VERDICT FLIP; the synthetic
    manifest grew a real-schema aim_at BECAUSE the audit now
    refuses a capture with no aim at all); OFFLINE_BATCH 9 /
    MANIFEST 13 / REPLAY_LAW 30 / VISUAL_PLAYBACK 34 / UI_COMPAT
    20 / STREAM_COMPAT 16 / VIEW_GFX 9 / LAW_CHECK 8 all
    re-measured UNCHANGED; ALL TEN src gates UNCHANGED (src/
    untouched by this step); tests/test_isaac.py +1 (pytest
    189->190): the disagreement REPRODUCED on the PINNED real
    frames — phantom pinned (whole-frame blob == 45 AT the audit
    moment), centered window 0, center pixel grey, rover_b t=245
    centered 144, aim premise asserted on all 22 captures, a
    moved aim FAILS LOUDLY — skipping CLEANLY where the gitignored
    out/ frames are not local. lesson (the guard series rhymes
    on — 9 NAMES, 10 RETURNS, 13 OUR CALLS, 18 the CALLBACK, 19
    the TRANSFORM, 20 the LABEL, 21 the PLACE): an auditor that
    measures the right substance at the WRONG place still
    measures the world wrong — "wherever red is" was never where
    the MARKER is, because the marker projects to the principal
    point ONLY by the aim law, and the law that makes the look
    valid must itself be CHECKED, never trusted.
entry 22, 2026-11-23 — STAGE A OPENED: isaac-derived camera
    OBSERVATIONS vs the RECORDED observations (a NEW isaac-side
    file; the six ledgers' laws, the comms + authority laws, the
    physics, every pinned digest, min_px + the chroma thresholds,
    the camera rigs, the scenario files and the streaming stack
    ALL UNCHANGED; NO scenario touched — SCENARIOS.md carries no
    change; NO new GPU render — the detector law RE-SCORES the
    existing 193341 frames; no Isaac launched, Strata stayed UP,
    every probe CPU/in-memory; the GPU checklists handed to the
    author UNVERIFIED and SAID so): the author's directive began
    §12.6 stage A — "establish a trustworthy connection between
    Isaac Sim's rendered camera evidence and the existing multi-
    agent observation system", finish/verify the existing
    infrastructure rather than rebuild it, distinguish the
    marker-aim validation from real object detection, keep stage
    B (brains consuming isaac observations) UNBUILT. (a) THE
    STATE AUDIT BEFORE building, honestly split: the audit/BATCH
    machinery GREEN (entry 21); the M card + event shots +
    package/charts layer CPU-verified, GPU-PENDING; the ONE thing
    genuinely missing was the DIRECTION-FLIP tool — pixels ->
    observation -> compared with the recorded saw/REPORT rows.
    built exactly that, nothing else (the HUD, the recorder, the
    package, the charts and the audit were NOT rebuilt; the card
    checklist was AUDITED field-by-field against the author's
    list — only PROCESSING data was missing, and no ledger
    measures it, so the card now prints the UNKNOWN line with its
    reason instead of leaving the field silently absent). (b) ONE
    MARKER LAW, TWO CONSUMERS: pixel_audit gains centered_marker
    (size AND bbox — the full face); blob_maxdim delegates to it;
    the PINNED equality pins the delegation so the audit and the
    observer can NEVER tell two stories about one frame; 12->14
    items. (c) THE OBSERVER (isaac/isaac_observations.py): FIVE
    honest verdicts (detected / not_detected / below_min_px =
    INSUFFICIENT image evidence / unavailable = missing demanded
    frame / premise_moved = AUDIT PREMISE MOVED, the audit's own
    loud words), derived by centered_marker + the rig's min_px —
    cap["expect"]/px_pred NEVER enter a verdict: the claim must
    never contaminate the witness; EVERY observation carries its
    ASSOCIATION (agent, site, sim t, pose+yaw, source frame +
    sha256 of the exact PNG bytes, blob bbox, manifest digest);
    the COMPARE step reads the sim's claim ONLY then — per-
    capture AGREE/DISAGREE/EVIDENCE GAP + per-(agent,site) TIMING
    rows whose every difference is NAMED by its law: pixel
    bracket (last non-positive, first positive] vs the sim's flip
    (world_edit rode by the saw row), contact REPORT == saw act,
    measured +0.4 s delivery latency, the 40 s dwell law on the
    commanded gaze, the rover-vs-uav 1 s = the agents' OWN tempo
    grid; the SEAM SHAPE without feeding anybody: positives also
    become REPORT-SHAPED CANDIDATES (payload keys == agent.py's
    contact law, bytes == comms.py's formula — 87 B, byte-equal
    to the live sim's contact REPORT rows — unrouted to:null/
    mid:null, labeled, NEVER injected; stage A replays, no brain
    acts on isaac pixels). (d) THE VERDICT, measured on the four
    pinned 193341 arms: ISAAC_DETECTIONS_OK 22/22 in EVERY arm —
    88/88 AGREE, detected 10 / not_detected 12 per arm, 0
    below_min_px, 0 unavailable, 0 premise_moved; first isaac
    positive == sim saw t for BOTH camera agents (delta 0.0);
    every sim flip INSIDE the pixel bracket (adaptive rover
    (243.0, 245.0] ∋ 245.0; uav (244.0, 246.0] ∋ 245.0); the
    writes go ONLY into isaac/{observations,observation_compare,
    observation_candidates}.jsonl — six ledgers + scenario +
    manifest byte-frozen (teeth EXECUTED), re-derive byte-
    identical. THE SCOPE, printed in every output's own line:
    TARGET-PLACED marker visibility from RECORDED poses — NOT
    object detection, NOT classification, NOT independent
    discovery. (e) THE PACKAGE (tools/experiment_package.py,
    VIEW only): summary.txt gains the isaac block — manifest
    digest + capture counts; when derived: verdict counts, the
    AGREE/DISAGREE line, per-agent flip brackets, the seam line
    (candidates "unrouted and NEVER fed"), and the scope line;
    when NOT derived it prints the honest UNKNOWN + the one
    command; files.txt HASHES the three new jsonl; the package
    never re-measures pixels. (f) gates + tests: PIXEL_AUDIT 12->
    14; NEW gate ISAAC_DETECTIONS_CHECK_OK 17 (the five verdicts,
    AGREE both directions, all THREE forgery classes FAIL —
    painted control DISAGREE + the failure TRACKS the pixels when
    restored, missing frame NAMED unavailable, moved aim AUDIT
    PREMISE MOVED; timing bracket CONTAINS the edit; candidate
    keys+bytes mirror the live comms law; ledgers frozen; re-
    derive byte-identical); REPLAY_LAW 30 / VISUAL_PLAYBACK 34 /
    UI_COMPAT 20 / STREAM 16 / VIEW_GFX 9 / LAW_CHECK 8 /
    MANIFEST 13 / OFFLINE_BATCH 9 / BATCH_CHECK 7 / OBSERVE 21
    all re-measured UNCHANGED; ALL TEN src gates UNCHANGED
    (inside src/ ONLY observe.py's card gained the processing
    UNKNOWN line); pytest 190->191 (test_isaac +1: the whole
    stage-A chain on the PINNED adaptive arm's REAL frames — 10/
    12 verdicts, rover_b t=245 blob 145, uav t=100.66 blob 0 with
    the sha256 pinned to the actual PNG bytes, bracket contains
    245, candidate bytes == len(json.dumps(payload)) — skipping
    CLEANLY where the gitignored frames are not local);
    test_experiment_package +6 asserts pin the isaac block lines
    + hashed inventory; test_observe pins the processing line.
    (g) THE GPU side, EXACT commands in RUN.md, UNVERIFIED as
    demanded: the stage-A HUD/recording CHECKLIST — CPU guards
    first, then one ./isaac/visual.sh out/x1_adaptive_base_
    20261122_134046 --speed 40 --stream window to SEE the M card
    (incl. the new processing row), V clean-cut + M back, TAB
    focus, R record through the goal, and CPU-side afterwards the
    package must COUNT that recording. NO GPU-dependent behavior
    was claimed from CPU tests. (h) docs updated in their
    lifecycle (SCENARIOS carries NO change — no scenario was
    touched). lesson (the guard series gains its EIGHTH rhyme —
    9 NAMES, 10 RETURNS, 13 OUR CALLS, 18 the CALLBACK, 19 the
    TRANSFORM, 20 the LABEL, 21 the PLACE, 22 the WITNESS): a
    witness that has READ the verdict testifies for free — the
    88/88 agreement means nothing unless the observation was
    formed WITHOUT cap["expect"]/px_pred in scope; asking the
    IMAGE first, then the law, is what makes the sibling of the
    audit a MEASUREMENT and not a tautology.

entry 23, 2026-11-24 — the STAGE-A viewer session RAN, reported
    FOUR defects, and all four were MEASURED out before a line
    changed; the ENCODER was the missing step; the VISUALIZATION
    work CLOSES here at the author's law ("our priority is the PhD
    research, not endlessly polishing the visualization" — stage B
    is the NEXT move, nothing of stage B was started): the author's
    directive: the mission reached its goal and screenshots were
    generated, but there was NO playable video; one inspected
    screenshot (rover_a eye, t≈399.3) was a dark view with tiny
    yellow HUD text; investigate and fix the ACTUAL problems,
    keep changes focused; smallest reliable offline encode step,
    NOT a new recording system; explicit frame->sim-time mappings,
    never a constant-interval claim on uneven frames; sections +
    UNKNOWN honesty, never invented thoughts; don't change camera
    geometry or raw perception evidence to make images pretty;
    preserve the validated perception/visibility results; reuse
    infrastructure, no duplicate logs. (a) FORENSICS BEFORE CODE,
    all four answered with MEASUREMENT: (1) THE VIDEO — the encode
    step NEVER existed: the recording header itself said "encode
    later with ffmpeg if wanted — no dependency added," and NOTHING
    ever encoded; the on-disk 20261123_221210 dir was 331 PNGs and
    a sidecar with no consumer. (2) THE TINY TEXT — TWO laws: the
    burned caption drew with PIL's DEFAULT bitmap font at a fixed
    16 px on 640 px frames (and rec-res 640 UNDER-sampled the 960/
    1920 rigs), and the HUD window ran a fixed 13 px; the 108-char
    PLAYBACK line could clip with no wrap. (3) THE DARKNESS — the
    map's OWN lighting (asset sun 4000 lux + dome sky 1000 lux);
    even the PINNED evidence blind controls measure luma 4.2–13.5,
    and rover_a@399.3 is PARKED facing +X with its marker 110.6°
    OFF-AXIS — a VALID agent perspective, not an exposure bug.
    So geometry, optics and the raw evidence stay UNTOUCHED: the
    already-validated perception/visibility results ride the raw
    frames, unchanged. (4) THE EVENT SHOTS — one live instant
    could fire 15 PIXEL-IDENTICAL twins (every crossed event shot
    the VIEWER's camera), and the names carried no camera
    identity. AND a bug FOUND WHILE BUILDING CHAPTERS: entry 20's
    sidecar wrote {"kind": "key_event", **e} — every event's OWN
    kind key OVERWROTE the label, so the real recordings carry 45
    UNLABELED rows and grep key_event = 0, while the --self-check
    TEXT pin sat GREEN the whole time: the source pin never read
    the WRITTEN file. (b) THE ENCODER (isaac/encode_video.py, NEW;
    CPU, strata-UP-safe): ONE tool that READS a recording dir
    exactly as visual_playback writes it — no new recording system,
    no duplicate logs. ffmpeg resolves --ffmpeg arg > $FFMPEG >
    PATH > the imageio-ffmpeg WHEEL (a py3-none-manylinux wheel
    carrying a static ffmpeg n9.0.2 WITH libx264, pip-installed
    into the user env WITHOUT sudo — the system stays untouched).
    capture-order mode (the default, honest to a VIEWER's recording:
    speed changes, pauses and seeks are part of the story): a
    constant VIDEO fps labeled as the ENCODER's own tempo + a
    video_sidecar.jsonl header MEASURING the sim ride (monotonic /
    pause_holds / seek_steps / sim_dt min-max-median FROM the rows
    — the author's law: the interval is NON-constant, and the law
    line SAYS so) + one row per frame (idx, frame, t, view,
    video_t, wall_s when present — pause the VIDEO, read the
    LEDGER); MP4 chapters from the key_event rows ONLY when the
    ride is monotonic, REFUSED loudly otherwise. --sim-paced rides
    the SIM clock via the concat demuxer's per-entry duration and
    REFUSES a non-monotonic ride unless --segments splits the
    video AT the seek (per-segment sidecars). Mixed rig sizes
    letterbox onto ONE canvas (JPEG q95) — the source PNGs ride
    UNTOUCHED, never re-encoded evidence. A missing demanded PNG
    names itself and leaves NO partial mp4. H.264 pinned: libx264
    crf18 yuv420p +faststart + a metadata comment; the pytest
    battery finds b"avc1" in the real bytes. EXECUTED on the REAL
    331-frame recording (sim t 37.2→399.3, dt 1.0–3.316 MEASURED
    non-constant): 6.6 MB video.mp4 on a letterboxed 1280x720
    canvas + 331 sidecar rows + chapters. (c) THE READABILITY LAWS
    (paint only): _burn_caption — TrueType sized max(12, width//
    40), wrapped on font.getlength, max 6 rows over a black band
    (the EXACTLY-twice burn pin RE-ANCHORED to the call sites by
    INDENTATION so the def line can never masquerade as a call);
    --rec-res default 960; --hud-font (default 17) feeds the
    overlay style; the overlay grows to 780x660 for the card.
    research_card SECTIONED into the author's field list — ==
    MISSION == (a NEW mission line ANSWERING AT t, with the honest
    caveat that a later ledger row may hold a goal_met the card
    cannot yet see) / SELECTED AGENT / CURRENT ACTION / AUTHORITY /
    OBSERVATIONS / DECISIONS / COMMS / ENERGY & DATA / RECENT
    EVENTS ==; every field line kept VERBATIM, so every existing
    pin still holds; the UNKNOWN-with-reason law and the LEDGER-
    FUTURE label ride unchanged; V stays the clean-camera cut. (d)
    THE EVENT-SHOT LAW: the loop COLLECTS the crossings of one
    instant into a batch and fires capture_event(batch) ONCE while
    recording — ONE shot per instant — from the EVENT AGENT's OWN
    eye cam when one exists (the discovery shot SHOWS the
    discovery; own_vis applies to the SHOT view and restores in a
    finally), falling back to the current view; name =
    event_<kind>_t_<t>_<agent>_<view>.png (safe-slugified, _2
    dedup); twins that share a picture keep their OWN sidecar rows,
    marked shares_shot. rec_step rows now carry BOTH clocks (sim t
    + wall) + the view — the encoder needs the real capture tempo;
    the SIM rows stay the time law. (e) THE LIGHTING LAW,
    presentation vs EVIDENCE kept APART: default 0 = the map's own
    lighting rides UNTOUCHED (the raw agent evidence);
    --present-light 4000 defines ONE labeled /PresentationAmbient
    DomeLight, the window SHOUTS that it rode, and meta.json's
    stage_lighting names which lighting the dir rode — a
    presentation frame can never pretend to be evidence. The aid
    is CONSTRUCTED against the installed bindings BEFORE any GPU
    session (--gfx-check 9->10, lesson 19's rule applied to
    UsdLux.DomeLight). Camera geometry, rig optics and the audited
    evidence UNTOUCHED. (f) THE LABEL FIX: the sidecar now writes
    {**e, "kind": "key_event", "event_kind": e["kind"]} — the
    merge law corrected, the bug's shape documented at the site;
    the encoder reads BOTH shapes so the already-recorded 20261123
    dirs encode honestly. (g) THE PACKAGE REFERENCES the video, it
    never re-measures: summary.txt prints per recording stamp the
    frames@fps, the sim span, the MEASURED dt spread and the mp4
    sha256 — or, when the sidecar is absent, "the frame->sim-time
    mapping is UNKNOWN here" — or UNKNOWN + the ONE encode
    command; files.txt names the recording's video presence and
    the walk hashes mp4 + sidecar. No new logs anywhere. (h)
    gates + tests: NEW gate ENCODE_CHECK_OK (9: ffmpeg resolution
    order, the frame filter that keeps event STILLS out of the
    video, the honesty stats, the sidecar law, capture-order vs
    sim-paced modes + the refusal, the letterbox law, the hole
    law, the H.264 law, the chapter law); VISUAL_PLAYBACK 34->45
    (burn helper EXACTLY twice at CALL sites, wall rows,
    capture_event(batch) def+call, shares_shot + safe-name +
    event-agent-cam + own_vis save/RESTORE counts pinned by
    indentation, the key_event label law, the present-light gate +
    stage_lighting, THREE named encode handoffs, rec-res/hud-font
    defaults); VIEW_GFX 9->10 (the DomeLight construction); every
    OTHER gate re-measured UNCHANGED — ISAAC_DETECTIONS 17,
    PIXEL_AUDIT 14, MANIFEST 13, OFFLINE_BATCH 9, BATCH_CHECK 7,
    LAW_CHECK 8, OBSERVE 21, REPLAY_LAW 30, UI_COMPAT 20,
    STREAM_COMPAT 16, and all TEN src gates (inside src/ ONLY
    observe.py's card re-sectioned); pytest 191->197:
    test_encode_video.py NEW (5 tests EXECUTING the encoder on
    SYNTHETIC recordings — pause hold + seek MEASURED into the
    sidecar, mixed sizes onto one canvas, stills filtered out,
    b"avc1", hole named + no partial mp4, sim-paced refusal then
    --segments split AT the seek, chapters on a monotonic ride —
    skipping CLEANLY where no ffmpeg resolves) +1 package test
    (video line BOTH directions: stripped recording -> UNKNOWN +
    the command; mp4-without-sidecar -> mapping UNKNOWN here);
    test_observe + test_isaac pin the card sections IN PLACE
    (index order + the mission line answering AT t) — no new
    test. (i) THE GPU side, unchanged in shape and still OWED:
    the same live-window checklist, now INCLUDING the encode step
    — after recording through the goal, python3 -I isaac/
    encode_video.py <rec_dir> must produce video.mp4 + sidecar +
    chapters, and the package must COUNT + HASH them. NO GPU-
    dependent behavior claimed from CPU tests. (j) docs updated in
    their lifecycle (SCENARIOS carries NO change — no scenario was
    touched). lesson (the guard series gains its NINTH rhyme —
    9 NAMES, 10 RETURNS, 13 OUR CALLS, 18 the CALLBACK, 19 the
    TRANSFORM, 20 the LABEL, 21 the PLACE, 22 the WITNESS, 23 the
    OUTPUT): a pin that reads SOURCE cannot see the RUNTIME fact —
    the key_event rows were mislabeled for FOUR sessions while the
    text guard sat GREEN; only the WRITTEN file testifies. And a
    step promised only in a header comment ("encode later if
    wanted") is a feature HALF-built: the artifact you never
    produce is the artifact the author cannot watch.

entry 24, 2026-11-24 — STAGE B OPENS: the isaac pixels BECOME an
    agent's LIVE EYES and the first closed loop RUNS + MEASURES on
    the shipped x1 adaptive arm — the author's directive: assume the
    GPU recording checklist passes, FREEZE the viewer, begin §12.6
    stage B, its ten-point milestone (existing rule brains + one
    existing mission; a REAL isaac observation as input; converted
    into the existing observation/REPORT schema; through the existing
    knowledge + comms system; a NEW decision from what the agent
    actually possesses; authority + comms constraints enforced; the
    action applied to live mission state; a SUBSEQUENT observation
    showing the sim responded; everything in the existing ledgers +
    energy/data accounting + camera evidence + packages; pinned
    scenarios/digests untouched) and its law: "This must be
    genuinely closed-loop. Do not precompute the entire mission and
    replay decisions afterward."; deterministic + seeded; latency
    accounted WITHOUT confusing wall clock with sim time; CPU-side
    first, exact GPU commands handed over; NO Ollama/LLM/RL/moving
    targets/new scenario complexity: (a) THE STATE AUDIT FIRST:
    stage A's seam existed as CANDIDATES never fed; the brains' eyes
    were the headless algebra (agent.site_visible; uav.py's own
    call) — the loop was OPEN BY CONSTRUCTION. What closed it is an
    INERT EYE KNOB on the Rover (src/agent.py spec keys isaac_eye +
    isaac_feed, default OFF — every shipped digest byte-identical,
    AGENT gate re-measured 38->44 with the new eye cells), NOT a new
    brain kind: an isaac-side AGENT_KINDS entry would have made
    check.py's DETERMINISM unable to REPLAY a live dir (the scoring
    process registers only shipped kinds). The UAV's eye stays
    law-driven this milestone, and live_seam REFUSES to attach isaac
    eyes to a brain that has no isaac-eye law — no half-closed loops,
    no quietly decorative "closed loop"; (b) THE SEAM
    (isaac/live_seam.py NEW): feed rows = the PARENT dir's isaac
    frames scored by the SAME stage-A witness law (derive_observation
    -> pixel_audit.centered_marker; expect/px_pred never in scope);
    t_arrive = t_capture + scenario-declared isaac_sensor_latency_s
    — SIM seconds, the honest booking of render+derive cost; a row
    lands at the FIRST act >= t_arrive, the LAST verdict HOLDS
    between captures, only "detected" is positive, below_min_px
    lights NOTHING, and a MISSING frame or a MOVED aim REFUSES the
    whole run with stage-A's loud words. The wall clock NEVER enters
    the loop — the ~0.2 s derive cost prints ONCE, labeled wall,
    bookkeeping; (c) THE POSE GUARD, the two-process honesty law
    (CPU and GPU can never coexist, so the frames were painted in
    ANOTHER session from the PARENT's recorded poses): a fed frame
    may light a belief ONLY where THIS run's ledger says its agent
    STOOD at that frame's pose (TOL_POSE_M 1e-3; MEASURED max
    0.0003 m on the real arm); a diverged frame -> LIVE_SEAM_STALE_
    EVIDENCE: dir written, FAILED stamped in its own scenario.json,
    and its GPU capture plan REFUSED — the GPU never paints a
    fiction. When the loop genuinely diverges the live dir writes
    its OWN isaac_manifest.json from LIVE poses: the capture plan
    for the NEXT render; (d) THE MANIFEST OVERLAY (isaac/manifest.py
    live_eye_t; None = the SHIPPED plan): when the live shove
    (world_edit) lands BEFORE the fed belief, the [edit..saw) zone
    rides as RESOLVE-WITNESS samples (pixels from the LIVE pose
    painting the sim's reaction before the belief lights) and the
    evidence controls move BEFORE the edit; edit_t == saw_t ->
    BYTE-IDENTICAL to the shipped plan. MANIFEST 13->15, and the
    FOUR pinned manifests REBUILD digest-equal at 22 captures — the
    shipped evidence plans provably untouched; (e) THE FIRST LOOP,
    MEASURED (out/x1_adaptive_live_d0, delta=0): 11 isaac rows
    derived from the pinned parent's PNG bytes (5 detected / 6
    not_detected; a feed row's sha == the sha of the REAL PNG bytes
    it came from); pose guard 0.3 mm; the fed eye lights
    saw:crash_w AT 245.0 from crash_w_t00245.00.png (sha 97139238…,
    blob 145 px >= rig floor 2) — the contact REPORT the SAME act
    (m000138, 87 B billed, +0.4 s to uav, forwarded m000140); the
    40 s dwell rides the PIXEL LOCK (five credited-window frames) ->
    confirmed:crash_w@285.0 -> confirm REPORT m000158 -> uav
    m000159 -> c2 accept:crash_w@290 CITES m000159 -> goal_met@290;
    the sim's reaction the pixels WITNESS: world_edit@245 (4 boxes
    removed) with the CONTROL frame at 243.0 blind and the CREDITED
    frame at 245.0 positive — the very pixels stage A certified. ALL
    FIVE check.py gates score the live dir UNCHANGED (DETERMINISM
    replays it from scenario.json alone — the feed is scenario
    DATA), and it re-digests BYTE-EXACTLY to the pinned adaptive
    hash cf50e65936ef…: a MEASUREMENT that pixel witness and law
    agreed at EVERY act (88/88, entry 22), NOT a replay mechanism —
    every row was decided at run time; (f) THE REACTIVITY CONTROLS
    — the live-vs-scripted proof the author's law demands: feed-OFF
    on the SAME eyes -> ZERO local_distinction rows for the fed
    agent though the geometry is CLEAR — the isaac observation is
    LOAD-BEARING; delta=+10 (out/x1_adaptive_live_d10) shifts the
    ENTIRE fed chain EXACTLY +10 (saw 245->255, contact 245->255,
    confirm 285->295) while the UN-FED legs (uav sight@246, its own
    dwell, the authority seat laws) do NOT move; a FORGED positive
    pasted onto the REAL blind control frame 195.42 -> belief@196.0,
    confirm@236.0, and the SHIPPED CONFIRM_LAW REFUSES it (41 grid
    samples in [196,236] do not resolve crash_w — the pre-shove pile
    really occludes the site): pixels cannot lie about GEOMETRY;
    double runs byte-identical across all ten artifacts; (g) THE
    HONEST FINDING at delta=+10: goal stays 290 — by the UAV's OWN
    un-fed chain (its law lit at 246; c2's accept now cites
    m000158, uav's own confirm), while the isaac-fed rover chain
    lands at 295, AFTER the mission ends, relayed to nobody's use.
    For THIS mission at THIS latency the fed leg is load-bearing for
    the ROVER's whole belief chain, NOT for the goal — because the
    SECOND camera agent's eye is still headless. That IS the author's
    named next experiment (collaborative discovery + verification,
    comms failures, the 40 s camera confirmation): feed the uav's
    eyes or SEVER its leg and the goal becomes isaac-load-bearing.
    DEFINED, not built; (h) THE AUDITOR FIX the d10 run FORCED
    (src/check.py check_comms_audit): per-flow mids collide at a
    shared recipient as a SHIPPED ledger fact (the pinned adaptive
    carries 6 collisions today, e.g. m000010 = c2's ORDER to uav AND
    rover_a's HELLO to c2); the audit's last-write-wins map made a
    LEGITIMATE cite (m000158 delivered 286.4, cited at 290.0) look
    un-landed when a later rover_b HELLO that ALSO numbered m000158
    arrived at 290.3 — the AUDIT was wrong, not the WORLD (the
    entry-21 law: fix the auditor, never the witness). It now reads
    the EARLIEST landing; both teeth RE-PINNED (never-landed still
    fails; a cite moved BEFORE its landing still fails). CHECK
    13->15; no digest moves (comms rows untouched); (i) THE
    ARTIFACTS + pins: live dirs carry six ledgers + notes (the
    rover.isaac_pixel_sight note names frame sha + blob + capture/
    arrive times BESIDE the belief — provenance beside the act,
    digest unmoved per entry 14) + isaac/live_feeds.jsonl (the O->D
    trail: every feed row + the act that consumed it + the decision
    it lit + the report/relay/mission rows it caused); scenario.json
    stamps live_seam (parent + parent manifest digest + latency +
    eyes + SELF-DECLARED forgeries + the pose-guard verdict);
    isaac/offline_batch.json gains TWO live entries (the shipped
    four UNTOUCHED): d0's plan is BYTE-IDENTICAL to adaptive's
    (ZERO new frames — the guard proves the run never diverged),
    d10's names ONE frame the shipped batch never demanded —
    rover_b/crash_w_t00295.00.png, the post-decision witness — plus
    the resolvable response witness at 245. experiment_package on a
    live dir exits 1 PRE-render (demanded frames) — honest by design;
    batch_check's scope line updated (interactive isaac LANDED; what
    THAT track validates is still only geometry, never policy); (j)
    gates/tests: LIVE_SEAM_CHECK_OK 16 NEW (synthetic stage: arrival
    drives the belief clock, delta shifts exactly, feed-off blinds,
    below_min_px inert, hole/moved-aim/stale-pose/eye-without-law
    all REFUSE, forgery content-reactive + self-labelled, double run
    byte-identical, five gates certify the honest cell); AGENT
    38->44, MANIFEST 13->15, CHECK 13->15; ISAAC_DETECTIONS 17 /
    PIXEL_AUDIT 14 / OFFLINE_BATCH 9 / BATCH_CHECK 7 / WORLD 17 /
    COMMS 11 / ROLLOUT 19 / CAPABILITY 11 / UAV 44 / C2 23 /
    AUTHORITY 26 / RUN_MISSION 44 / OBSERVE 21 / REPLAY_LAW 30 /
    VISUAL_PLAYBACK 45 / ENCODE_CHECK 9 / UI_COMPAT 20 /
    STREAM_COMPAT 16 / VIEW_GFX 10 ALL RE-MEASURED UNCHANGED;
    pytest 197->203: tests/test_live_seam.py NEW (6 tests on the
    REAL arm — d0 digest equality + the whole chain + provenance sha
    + plan==parent plan; d10 exact +10 + the goal-race contrast + the
    earliest-landing cite; feed-off blindness; the forged positive
    DIES at CONFIRM_LAW on the real geometry; the live plans pinned
    + the NEW witness frame named), skipping CLEANLY where the
    gitignored out/ frames are not local; the SAME three ffmpeg-
    under--I encode probes skip as before. THE GPU HANDOVER, exact
    (RUN.md): CPU prep DONE (both live dirs built + pinned today);
    in ONE strata-down window ./isaac/offline_batch.sh --only
    x1_adaptive_live (d0's 22 + d10's 23 through the SAME
    preflight/pin law); then strata back and CPU: isaac_observations
    on each live dir — the SUBSEQUENT observation IN ISAAC PIXELS,
    d10's t=295 frame being the witness that the sim RESPONDED to a
    decision the pixels caused — then tools/experiment_package.py.
    NO scenario touched — SCENARIOS.md carries NO change (a live dir
    is a stamped DATA-variant of the pinned run's OWN saved
    scenario, not a new scenario); no Ollama/LLM/RL/moving targets;
    NO pinned digest rebaselined (d0's byte-equality is a
    MEASUREMENT, never a re-pin); no Isaac launched from chat,
    Strata untouched. lesson (the guard series gains its TENTH
    rhyme — 9 NAMES, 10 RETURNS, 13 OUR CALLS, 18 the CALLBACK,
    19 the TRANSFORM, 20 the LABEL, 21 the PLACE, 22 the WITNESS,
    23 the OUTPUT, 24 the LOOP): a witness you never FEED proves
    nothing — stage A's 88/88 was a MIRROR until a belief could
    light ONLY because a pixel said so; closed-loop is not a claim,
    it is THREE controls: blind without the feed, shifted by the
    latency, and REFUSED by the geometry the day the pixel lies.

entry 25, 2026-11-24 — the PRESENTATION-EVIDENCE layer: what a
    video or a screenshot must ANSWER before a paper can USE it —
    the author's directive: "Before we move much further into the
    next research experiments, I want to make sure our existing
    videos, screenshots, and experiment packages are useful for
    future PhD presentations, papers, and research reviews… I don't
    want more visualization feature creep… someone watching a video
    or looking at a screenshot can understand what the experiment is
    testing, what each agent is trying to accomplish, what decision
    was made, and why the event matters", with ten requirements:
    an experiment INTRO (research question, hypothesis, mission
    goal, agents, policy/model config, scenario, comms+authority
    conditions, success criteria — "All fields must come from actual
    scenario or experiment metadata; unavailable fields should be
    marked UNKNOWN or omitted"), a research overlay distinguishing
    objective/goal/action/observations/decision+reason/authority/
    comms/energy-data/sim-time, SHORT event-specific explanations
    for the named event classes ("based on recorded evidence, never
    invented agent reasoning"), an optional CLOSING RESULTS card
    ("Distinguish observation from interpretation"), a per-package
    EVIDENCE INDEX ("support selecting evidence for future slides
    without reviewing every frame"), raw-evidence separation ("Never
    alter the original Isaac perception frames, pinned ledgers,
    hashes, or scenario results"), a FUTURE RL/LLM recording schema
    ("Do not fabricate these values or build the model integration
    now"), readable restraint ("Avoid covering the camera with
    excessive text… Long technical details belong in the evidence
    package, not burned across every video frame"), REUSE of the
    existing encoder/screenshots/cards/charts/package ("Don't create
    duplicate logs, another visualization framework, or additional
    top-level Markdown documents"), and CPU tests for alignment/
    provenance/missing-data/consistency, GPU only if truly needed:
    (a) THE AUDIT FIRST — everything the author asked to reuse
    already existed except the ANSWER layer: the encoder knew frames
    but not WHY a moment matters; the HUD card (entry 20/23) already
    answered the author's overlay list section-by-section — objective
    (== MISSION == + mission line), goal (objective_at), action,
    observations (fixes+ages), decision + RECORDED reason (why +
    candidates from notes.jsonl, UNKNOWN-with-reason if the run was
    never instrumented), authority, comms, energy/data, sim t — so
    requirement 2 needed ZERO card changes, only verification; what
    was MISSING everywhere: a title card, a results card, event
    explanations on the stills, and any index that ties a moment to
    a VIDEO time + SCREENSHOT + ledger row; (b) THE ONE TEXT-LAW
    MODULE (isaac/presentation.py NEW — gate PRESENTATION_CHECK_OK
    8): read by the encoder, the viewer and the package, it renders
    NOTHING and re-measures NOTHING — it reads scenario.json, the
    batch manifest (the run's ARM label — pinned experiment
    metadata), the six ledgers (observe.Trace), and a recording's OWN
    rows, and returns LINES; the honesty law outranks every line:
    a field with no row prints observe.py's UNKNOWN WITH its reason;
    the research question + hypothesis print UNKNOWN + the pointer
    to SCENARIOS.md prose — the loader's TOP_KEYS schema has NO
    question field and scenarios stay PINNED, so inventing a card
    question is exactly the fiction the author forbade; the RL/LLM
    model block (id/version/policy type/latency/tokens/compute) is a
    SUPPORT schema — for rule-based arms all six answer UNKNOWN/
    rule-based; if a scenario ever declares a model block the SAME
    lines print ITS values (tests pin both directions — support,
    never fabrication, requirement 7); world_fp MIRRORS the
    package's comparison law (pinned equal on the real x1 dicts) so
    a card's baseline list and compare.txt can never call different
    runs comparable; (c) THE ENCODER --present: cards/intro.png +
    cards/outro.png painted at the canvas size (entry-23's readable-
    text law: sized to the frame, wrapped, font shrinks until it
    FITS), then cards + THE SAME normalized frames + closing card ->
    video_presented.mp4 with TITLE/CLOSING chapters and the event
    chapters SHIFTED by the lead-in — the presented chapter starts
    on the SAME ledger-frame as the raw one, only later by the card;
    raw video.mp4 written first and NEVER mutated, the PNGs and
    events.jsonl byte-identical across a --present run (pinned by
    test); the sidecar stays ONE map with BOTH mappings — video_t
    (raw), video_t_presented = (lead_in+idx)/fps, + video_card rows
    labeled "PREVIEW CARD — NOT footage" (requirement 6: presentation
    output and raw evidence are separate files, never one mutated
    video); EXECUTED on the REAL 331-frame 20261123_221210 recording:
    40+331+40 frames @10 fps = 41.1 s, 23 chapters, cards legible at
    1280x720; (d) THE EVENT CALLOUT: presentation.event_callout is
    the RECORDED key_events text with kind + the LEDGER row's t,
    clipped — consumed by chapter titles, the evidence-index caption
    column, and the viewer's NEW bottom band on every event STILL
    (visual_playback._burn_callout, called EXACTLY once at the
    event-shot site; caption band TOP + callout band BOTTOM = the
    camera CENTER stays uncovered, requirement 8; routine footage
    stays clean); VISUAL_PLAYBACK 45->47; (e) THE EVIDENCE INDEX
    (requirement 5): package/evidence_index.md — one row per key
    moment joining the recording's event rows (stills + the key index
    rows, BOTH on-disk shapes), the encoder's sidecar, and
    KIND_EVIDENCE (which ledger file + row each kind cites); columns
    (ledger sim t, video t, agent, camera/view, event, suggested
    caption = the RECORDED text, screenshot path, source evidence);
    events with no still still get their video pause point; raw isaac
    frames are DELIBERATELY absent — they are evidence, pinned by
    isaac_manifest.json; the index is deterministic (built from
    on-disk rows only, no clock) — re-run byte-identical, pinned like
    events.jsonl; the package ALSO gained the model block + the
    presentation line (PRESENTED copy state + the ONE --present
    command when absent) and files.txt names the presented mp4 +
    cards — REPORTED, never re-made; (f) THE BUG THE LAYER FOUND —
    THE TWO CLOCKS of one moment: the goal_met LEDGER row says t=290.0
    while the shot that fired on its crossing rode the frame at
    t=290.7 (crossing lag; the entry-18 two-clock law again); the
    first index printed the FRAME's clock — a slide timestamp the
    ledger never stamped. The index prints the LEDGER's time (the
    author's "exact simulation timestamps"); the capture time stays
    in the recording's own rows; (g) CONSISTENCY as STRUCTURE
    (requirement 10): the index reads the encoder's sidecar (never a
    wall clock), the chapter and the index use the SAME first-frame-
    crossing law, the caption IS the recording row's event_text —
    three artifacts agreeing BY CONSTRUCTION, and the tests prove it
    on the REAL recording: index video_t == the sidecar's number for
    the same frame, every named screenshot exists on disk, every
    caption is the recorded text; (h) gates/tests: PRESENTATION_CHECK_OK
    8 NEW, ENCODE_CHECK 9->13 (the presented copy never touches raw;
    the two-mapping sidecar law; PREVIEW CARD labels; the shifted
    chapters), VISUAL_PLAYBACK 45->47 (the single callout band; the
    center-clear law); ISAAC_DETECTIONS 17 / PIXEL_AUDIT 14 /
    MANIFEST 15 / LIVE_SEAM 16 / OFFLINE_BATCH 9 / BATCH_CHECK 7 /
    LAW_CHECK 8 / REPLAY_LAW 30 / OBSERVE 21 / WORLD 17 / COMMS 11 /
    ROLLOUT 19 / CAPABILITY 11 / UAV 44 / C2 23 / AUTHORITY 26 /
    RUN_MISSION 44 / CHECK 15 / UI_COMPAT 20 / STREAM_COMPAT 16 /
    VIEW_GFX 10 ALL RE-MEASURED UNCHANGED; RUN_CHARTS re-run OK
    (no new chart earned — no new row); EXPERIMENT_PACKAGE_OK 4 runs
    REBUILT LIVE (the four pinned packages now carry the model block,
    the presentation line + the evidence index; adaptive's files.txt
    hashes the new video_presented.mp4); pytest 203->214:
    tests/test_presentation.py NEW (9: the world_fp mirror on the
    REAL scenarios; model block BOTH directions — UNKNOWN for
    rule-based, VERBATIM for a future model block; missing-metadata
    UNKNOWNs incl. a minimal synthetic scenario; caption provenance
    across both row shapes; the synthetic index join + determinism +
    no-sidecar UNKNOWNs; the REAL-recording consistency test; the
    encoder-produced sidecar read back by the index — the two
    ffmpeg-dependent probes skip CLEANLY under -I like entry 23's
    three) + test_encode_video +1 (--present leaves EVERY recorded
    PNG + events.jsonl byte-identical; both mappings; cards are NOT
    footage rows; TITLE/CLOSING + the callout chapter in the bytes) +
    test_experiment_package +1 (model lines honest; the index's
    mission_complete video time == the encoder's own sidecar value;
    every screenshot exists; the index re-runs byte-identical); (i)
    THE GPU line, HONEST and SMALL: cards, chapters, sidecar and the
    index are CPU artifacts EXECUTED TODAY on real bytes — they need
    NO GPU session; the ONLY new GPU-visible thing is the event
    STILL's callout band, which paints inside the viewer — the next
    GPU window's checklist gains ONE line: SEE the green band on an
    event shot. No scenario touched — SCENARIOS.md carries NO change;
    no pinned digest rebaselined; no isaac raw frame, ledger or hash
    re-measured; no new top-level doc, no second recording system,
    no duplicate logs; no model integration built (requirement 7
    SUPPORTED, not implemented). lesson (the guard series gains its
    ELEVENTH rhyme — 9 NAMES, 10 RETURNS, 13 OUR CALLS, 18 the
    CALLBACK, 19 the TRANSFORM, 20 the LABEL, 21 the PLACE, 22 the
    WITNESS, 23 the OUTPUT, 24 the LOOP, 25 the CLOCK): one moment
    has TWO sim clocks — the ledger row's t and the frame the shot
    rode are NOT the same instant (290.0 vs 290.7) — an evidence
    index that prints the FRAME's clock hands a slide a timestamp the
    ledger never stamped; the LEDGER's time is the one a paper cites,
    and the capture time stays where a capture fact belongs: the
    recording's own rows.

### 12.6 live Isaac integration — the smallest practical seam (PROPOSAL ONLY, entry 15: NOT BUILT, NOT started)

the author's demand, honored as a PROPOSAL this milestone: "propose
the smallest practical way to connect Isaac Sim observations to our
agent decision-making system… We still cannot run Isaac Sim and
Strata at the same time, so any future Isaac tests must work
independently without the AI model running." The level-3 list from
§12.5 entry 8 (isaac observations as the brains' INPUT, isaac-side
action EXECUTION, a brain clock on isaac time, fresh digests) is the
requirement; this is the smallest seam that satisfies it WITHOUT
touching the research laws. ONE new file, ZERO src/ changes:

1. WHERE THE SEAM LIVES: an isaac-side module (isaac/live_seam.py in
   the proposal — inside the Kit process, like visual_playback).
   The src/ brains are PURE PYTHON and never import pxr/carb (an
   existing law) — so the seam goes isaac→ledger-shape, NEVER
   isaac→src internals: it feeds the SAME Msg shapes the brains
   already consume (REPORT for sites seen, HELLO for positions) by
   CALLING THE COMMS NET like a radio does. Nothing bypasses the
   comms ledger: the audit, observe, notes and digest laws keep
   working with NO changes, because they read rows, not code paths.
2. THE CLOCK: visual_playback ALREADY owns the right loop (entry 10
   made it live on is_running alone) — the live change is one line of
   law: the recorded-row advance (state["t"] += speed*dt) is replaced
   by one Rollout.step() per isaac frame (dt clamp stays). The brain
   clock becoming isaac's frame clock IS the level-3 requirement,
   and the loop that does it already exists and is pinned. WHEN
   stage TIME becomes a data path, note the ONE warning a stream
   session logged that current playback ignores: a USD
   TIMECODE-RANGE warning — playback drives the stage by DIRECT
   .Set() per frame and never samples or keys the USD timeline
   (isaac/ + src/ hold ZERO timeCode references), so today it is
   harmless noise; level 3, driving sensors on stage time, is where
   the timecode range would have to be SET deliberately.
3. SENSORS (the real work): today positions/visibility come from the
   headless world law. In live mode the seam READS isaac's truth —
   the stage the offline batch/manifest already pins (same map files;
   the STRATA constraint is PROCESS separation, the data files are
   shared and digest-pinned) — and emits observations: agent HELLO
   fixes from isaac prim transforms; site REPORTs from the SAME
   visibility machinery the evidence frames use (law_visible's
   marker visibility + occlusion state, camera resolve). KNOWN DIFF
   becomes the SUBJECT: stage mesh vs sampled grid, pixel vs pinhole
   — that difference stops being a caveat and becomes the experiment.
4. ACTUATORS (later stage): work DONE is already a world_edits row
   (and the window already renders the clear); the seam subscribes to
   those rows and executes them on prims. Motion stays headless-law
   driven at first (positions.jsonl → prims is already the playback
   direction, reversed).
5. DETERMINISM, honestly: a live run is SEEDED, not digest-pinned —
   isaac frame order is the clock, and its digests are marked live
   (a live stamp in scenario.json) and NEVER rebaselined against the
   six shipped hashes. The pinned digests guard the RESEARCH; live
   runs add a new family that must earn its own pins.
6. THE SMALLEST TESTABLE INCREMENT — stage A, no brain acts yet:
   isaac-in-the-loop REPLAY. Keep decisions replayed from the ledgers
   and compute ONLY the detections from isaac; compare isaac's
   camera/LOS verdicts against the recorded saw/REPORT rows — a CPU-
   law-vs-GPU-truth audit, the sibling of the pixel audit. It
   validates the sensor seam's SHAPE (what a REPORT from isaac would
   look like, what it costs, where the worlds disagree) while the
   agents watch and never act — exactly "independent of the model,
   without the AI running". Stages B (brains consume seam REPORTs,
   headless still actuates) and C (isaac executes the acts) each get
   their own gate BEFORE the next opens, same ladder as levels 1→3.
NOT THIS MILESTONE: none of it is built — no live_seam.py, no isaac
import in any brain, no src/ file touched for it. The proposal's
value is that the seam is ONE file + TWO one-line law swaps, because
the comms-net entry point, the loop, the manifest and the audit were
all built as if this day would come.

ENTRY 19 GATE ON THIS PROPOSAL (2026-11-23): stage A does NOT open
until the pinned offline batch RE-RENDERS on the FIXED law_world
and batch_check reports 4/4 pixel audits GREEN. the first-ever
audit of the batch frames FAILED EVERY pre-shove occlusion control
in all four arms: the trap-4 swap's law cubes shipped listed
[Scale, Translate] — pxr applies the last-listed op first, so
every cube landed at center×size, off-map, occluding NOTHING (see
entry 19, executed + guarded by --law-check). stage A's comparison
baseline IS those law solids — an unfixed stage would MEASURE A
LIE. the post-clear/marker side of the law already AGREES with
sim in every arm; only occlusion stands unproven until the
re-render.
ENTRY-19 GATE STATUS (end of 2026-11-23, entry 21): SATISFIED —
the batch RE-RENDERED on the fixed law_world (out/isaac_batch_
20261123_193341, 4/4 arms × 22/22 frames) and batch_check now
reports PIXEL_AUDIT_OK 22/22 in EVERY arm (88/88 agree, zero
cross-arm verdict flips) — the second audit round's 26 "marker"
disagreements were MEASURED OUT as the auditor measuring the map's
unhidden rust rocks away from the principal point where the marker
projects, never a physics disagreement (entry 21: occluder bounds
778/778, ray-by-ray slab hits, grey cube at center, chroma
forensics). stage A is PERMITTED by this gate; opening it stays
the author's call, and the audit's scope stands as written: it
proves the LAW's solids occlude in pixels, not the map's porous
rubble (KNOWN_DIFFERENCES unchanged).
STAGE-A STATUS (2026-11-23, entry 22 — OPENED, CPU-GREEN; no new
GPU render was needed: the detector law RE-SCORES the existing
193341 frames): one new isaac-side file, isaac/isaac_observations
.py — the sibling DIRECTION of the pixel audit. the audit asks
"does the image match the claim"; stage A asks "WHAT does the
image claim, and does the law agree?" — the direction the live
seam will one day answer for an agent. (a) DERIVE: five honest
verdicts per capture (detected / not_detected / below_min_px =
INSUFFICIENT image evidence / unavailable = missing demanded
frame / premise_moved = the aim law moved, FAIL LOUDLY with the
audit's own words), produced by pixel_audit.centered_marker — the
entry-21 position law SHARED so audit and observer can never
disagree about one frame — plus the rig min_px; cap["expect"] and
px_pred NEVER enter a verdict ("the claim must never contaminate
the witness"). every observation carries its ASSOCIATION: agent,
site, sim t, pose+yaw, source frame + sha256 of the exact PNG
bytes, blob bbox, manifest digest. (b) COMPARE against the
ORIGINAL records — first saw:/confirmed: decision rows and the
REPORT send/deliver/drop rows in comms — per capture (AGREE /
DISAGREE / EVIDENCE GAP) and per (agent, site) as a TIMING story
whose every gap is named by its LAW: the sim's flip = its
world_edit t rode by the saw row; what the pixels CAN resolve is
the BRACKET (last non-positive, first positive] — 2 s wide at the
flips here; contact REPORT shares the saw act (observation and
report are one decision), delivery adds the MEASURED +0.4 s
latency, the confirm REPORT rides the 40 s dwell law (a law on
the agent's commanded gaze, not re-derivable from stills), and
the 1 s rover-vs-uav saw difference is the agents' OWN tempo
grid. (c) SEAM SHAPE without feeding anybody: each positive also
becomes a REPORT-shaped CANDIDATE (payload keys == agent.py's
contact law; bytes == comms.py's formula — the real arms'
candidate cost 87 B, byte-equal to the live sim's contact REPORT
rows) in isaac/observation_candidates.jsonl: unrouted (to:null,
mid:null), labeled, NEVER injected — stage A replays decisions
from the ledgers; NO brain acts on isaac pixels yet. MEASURED
VERDICT, the four 193341 arms: ISAAC_DETECTIONS_OK 22/22 EACH
(88/88 AGREE; detected 10 / not_detected 12 per arm; 0
below_min_px; 0 unavailable; 0 premise_moved); first isaac
positive == sim saw t for BOTH camera agents (delta 0.0); every
sim flip t INSIDE the pixel bracket (e.g. adaptive rover (243.0,
245.0] ∋ edit 245.0); writes ONLY isaac/{observations,
observation_compare, observation_candidates}.jsonl — the six
ledgers + scenario + manifest byte-frozen (pinned digests
untouched, teeth EXECUTED); reproducible byte-for-byte. THE
SCOPE, said in every output's own line: every capture aims_at a
MANIFEST-DECLARED marker from a RECORDED pose — TARGET-PLACED
visibility. NOT object detection, NOT classification, NOT
independent discovery; stage A's positive means "the rendered
camera sees the declared target", and stage B's honest form of
"the agent consumes isaac observations" keeps that boundary
until a real detector is its own milestone. GPU-side, stage A
owes ONE live window (M-card + recording checklist, RUN.md);
stage B's gate (brains consume seam REPORTs, seeded+stamped live
runs NEVER rebaselined) stands as written above.

STAGE-A VIEWER ADDENDUM (2026-11-24, entry 23 — the live-window
session RAN and the check-list is now a VIDEO checklist): the
author's Stage-A window reached the goal and shot screenshots but
produced no playable video, and the inspected frames read badly.
All four defects were measured out and fixed WITHOUT touching the
validated evidence above — the audited captures, the six ledgers,
every pinned digest and the camera rigs are UNCHANGED, and the
raw frames the audits score are untouched: the encoder is a DOWN-
STREAM reader of the recording dir (isaac/encode_video.py — H.264
+ a frame->sim-time sidecar that MEASURES the uneven spacing;
chapters only when monotonic; ffmpeg via the imageio-ffmpeg wheel,
no sudo), the caption/HUD fixes are paint-size laws (TrueType burn
sized to the frame, --rec-res 960, --hud-font, the SECTIONED M
card), the event shots now come from the EVENT AGENT's own eye cam
ONE per instant, and the dark-POV question was ANSWERED, not
papered over: the map's own lighting, luma 4.2–13.5 on the pinned
blind controls — a VALID perspective, so nothing about geometry
or exposure changed; a labeled default-off --present-light aids
presentation only and meta.json names which lighting a dir rode.
The GPU checklist is unchanged in shape and gains exactly one
step: after recording through the goal, the encode command must
produce video.mp4 + sidecar + chapters, and the package must
COUNT + HASH them (it now REFERENCES the video, never re-measures
it). With entry 23 the VIEWER track is CLOSED by the author's law
— the next stage-A/B move is stage B's closed-loop seam, not more
visualization.
STAGE-B STATUS (2026-11-24, entry 24 — OPENED, CPU-GREEN; the loop
RUNS and every claim below is MEASURED, not proposed): the seam is
no longer a candidate file — isaac/live_seam.py FEEDS stage-A
witness rows into a Rover's eyes (inert isaac_eye/isaac_feed knobs,
shipped path untouched) and the first closed loop re-digests the
pinned adaptive arm BYTE-EXACTLY at delta=0 (the pixels and the law
agreeing at every act, MEASURED) while three controls PROVE the
loop is genuinely reactive: feed-off blinds the fed agent (zero
belief rows though the geometry is clear), delta=+10 s SIM-time
shifts the ENTIRE fed chain exactly +10 and nothing else, and a
forged positive on a genuinely blind frame is REFUSED by the
shipped CONFIRM_LAW (pixels cannot lie about geometry). The clock
law holds structurally: t_arrive = t_capture + scenario-declared
isaac_sensor_latency_s in SIM seconds; the wall clock is printed
once as bookkeeping and never enters a decision. The two-process
pose guard (max 0.3 mm measured on the real arm) refuses stale
evidence LOUDLY, and a diverged live run writes its OWN capture
plan for the next GPU window (d10 demands ONE frame never rendered
before: rover_b/crash_w_t00295.00.png, plus a resolvable response
witness at 245). The honest limit, measured: at delta=+10 the
mission goal stays 290 by the UAV's OWN headless chain — the fed
rover leg is load-bearing for the ROVER, not yet for the goal,
because only one camera agent has isaac eyes. That limit is CLOSED
by entry 26 (below): the uav grew its own eye law and EIGHT stamped
cells ran — both agents fed, each blind alone, both blind, and
single- vs two-source confirmation under delays and a comms cut.
The entry-24 GPU window still OWED its renders for d0/d10; entry 26
adds EIGHT more live capture plans to the same list (RUN.md).
PRESENTATION-EVIDENCE ADDENDUM (2026-11-24, entry 25 — CPU-
EXECUTED on real bytes; the ONE GPU line it owes is named below):
the viewer track being closed did NOT mean the recordings were
presentation-ready — entry 25 adds the ANSWER layer on top of what
exists, never beside it. isaac/presentation.py is the single text
law (title card: scenario/mission/agents/authority/comms/success
from scenario.json + the batch manifest, research question +
hypothesis UNKNOWN-with-pointer because the pinned scenario schema
carries no question field; closing card: outcome, resources,
world-fingerprint baselines, the RL/LLM model block honestly
UNKNOWN for rule-based arms; event callout = the RECORDED
key_events text). --present adds cards/ + video_presented.mp4 +
shifted callout chapters as SEPARATE files — video.mp4, the PNGs
and events.jsonl are byte-identical across the run (pinned); the
ONE sidecar carries BOTH mappings so the evidence index, the video
chapters and a paused frame agree by construction. The package now
writes evidence_index.md — pick slides from it, not from frame
review — and event stills burn a bottom callout band (camera center
clear). Executed on the real 331-frame recording: 40+331+40 frames
@10 fps, 23 chapters, cards legible. THE GPU owes ONE new line in
the standing checklist: SEE the green callout band on an event shot
(cards/index/sidecar are CPU artifacts needing no window). Raw
isaac frames, ledgers, digests and scenario files: UNTOUCHED, as
always.
TWO-CAMERA + VERIFICATION ADDENDUM (2026-11-25, entry 26 — the
FIRST stamped experiment CELLS of stage B; CPU-MEASURED on real
bytes; the GPU render they demand is listed in RUN.md): entry 24's
honest limit — only Rover had isaac eyes, so at Δ=+10 the goal was
NOT yet isaac-bearing — is CLOSED. src/uav.py grew the SAME eye
law as agent.py (`isaac_eye`/`isaac_feed` knobs, `_sees`/
`_isaac_advance`, a `uav.isaac_pixel_sight` note naming the exact
frame sha): with the eye ON, BOTH the fleet-eye saw loop AND the
40 s dwell lock ask the PIXEL state, never the LOS algebra, and
there is NO silent fallback — an eye ON with an empty feed is
stone-blind where the geometry is CLEAR. Two new laws ride beside
it, both default OFF (every shipped digest byte-identical, re-
measured): `relay_provenance` (a uav relayed REPORT payload gains
`relayed_from: <original reporter>` — without it the relay's OWN
name collides at c2 and one voice counts twice, a measured stall:
uav.py's vc cell) and c2 `confirm_required = N` (default 1 = the
shipped law VERBATIM; N>1 counts DISTINCT reporters per site —
reporter = `relayed_from` else sender — latches `goal_met` on the
Nth, and the ONE accept `acceptN:site` cites EVERY counted mid;
check.py now scores the pairing: distinct ≥ N, every counted
reporter OWNS a confirmed: row, `goal_met` implies the accept, and
a `relayed_from` without the knob is a FORGERY — three new tamper
catches, CHECK 15 -> 18). The run loader translates a scenario's
`confirm.need: two_agents` onto those knobs (run_mission: no law
invented, the 40 s dwell untouched). live_seam gained the CELL
knobs — `--eyes a,b`, `--blind` (eye ON / feed OFF per agent),
`--delay AGENT=SEC` (per-eye sensor booking; a non-uniform map
stamps as a map), `--fault` (appends scenario-declared GROUND-
TRUTH faults), `--verify N` (arms c2 + every uav) — and each cell
LOOKS UP its own entry in isaac/offline_batch.json BY PLANNED DIR
NAME and stamps its research block (question / hypothesis / IV /
controlled / measures / expected failures) into scenario.json, so
entry 25's cards, index and package fill AUTOMATICALLY; a cell with
no entry gets no claim (the UNKNOWN pair still prints). EIGHT
cells ran on the pinned adaptive arm (live dirs x1_adaptive_live_
cam2_* / v2_*, digests + capture plans pinned in offline_batch.json
with their research blocks; parent + shipped four + d0/d10
UNTOUCHED): cam2_d0 (two fed eyes, Δ=0) re-digests cf50e65936ef…
BYTE-EXACTLY — rover_b believes at 245 and the uav at 246 from
their OWN recorded PNG bytes, dwells 285/286, pose guard max 0.5
mm; blind_r / blind_u each carry the mission on the surviving eye
(goal 290) while the blind agent posts ZERO belief rows despite
clear geometry; blind_both NEVER ends (eyes dark, bodies still
tasked, the world edit still fires — load-bearing, measured);
v2_d0's single accept2 cites BOTH landed mids (the rover's RELAYED
confirm counted via relayed_from — the provenance row IS the join
from c2's count back to the original reporter); v2_blind_r — the
headline — the SAME fed world that closes at 290 under one voice
NEVER closes under the two-source policy (one clean uav confirm,
1 < 2; no accept, no goal) — a verification POLICY converting a
sensor loss into mission failure, every law else identical;
v2_delay_u shifts the uav chain exactly +10 and the goal 290 ->
300 while the rover chain stands still; v2_cut (uplink_cut
[c2,uav] [284,300)) queues both confirms to 300.30 (measured
+14.3 s) and the goal to 310 (+20) — faults stay IN the world
fingerprint, so the cut cell sits honestly OUTSIDE the closed
family while fed/blind/delay/policy variants sit INSIDE it (the
comparison law grew its strips once, in presentation.world_fp, and
experiment_package now DELEGATES to it). The engine label rode
EVERY artifact: `Rule-Based Baseline` in intro/summary cards, the
HUD research card's new `engine` line, the evidence index's new
decision-engine column, meta.json, and package/experiment_meta.json
(machine-readable per-agent engine + verification-policy blocks);
a future `decision_engines` / model block prints VERBATIM — nothing
fabricated, every absent field an honest UNKNOWN with its reason.
The text-law gates GREW with the labeling: PRESENTATION_CHECK_OK
8 -> 10 (the world_fp FP_STRIP mirror — a live cell's isaac /
live_seam / verification-policy knobs + variant LABEL ride OUT,
world/sites/fleet/faults/clocks stay IN — and the ENGINE_LABEL
law) and VISUAL_PLAYBACK_CHECK_OK 47 -> 48 (every recording's
meta.json names its decision engine, from the SAME module the
cards read: no screenshot dir gets presented without its engine
provenance); LIVE_SEAM_CHECK_OK 16 -> 29, UAV_CHECK_OK 44 -> 51,
C2_CHECK_OK 23 -> 27, RUN_MISSION_CHECK_OK 44 -> 45, CHECK_CHECK_OK
15 -> 18; every OTHER gate re-measured green UNCHANGED; pytest
214 -> 226.
These are CPU-seeded runs CONSUMING previously rendered camera
evidence: the decision chain is live and reactive, the PERCEPTION
is still a replay — the fully-online form (actuation steering the
next capture) stays gated behind isaacsim's EULA, and the GPU owes
TEN live capture plans their first render — the eight cells PLUS
the d0/d10 plans entry 24 pinned and never rendered (RUN.md's
STAGE-B block, exact). lesson
(the guard series gains its TWELFTH rhyme — 9 NAMES, 10 RETURNS,
13 OUR CALLS, 18 the CALLBACK, 19 the TRANSFORM, 20 the LABEL, 21
the PLACE, 22 the WITNESS, 23 the OUTPUT, 24 the LOOP, 25 the
CLOCK, 26 the VOICE): an independence count that reads the
DELIVERY names rather than the ORIGIN can count ONE voice TWICE —
a relay carries a name, not a witness, so the payload must carry
WHOSE evidence it is, or the two-source policy enforces nothing
while looking enforced.

EVIDENCE-INTEGRITY ADDENDUM (2026-11-26, entry 27 — the stage-B
GPU window RAN, the first FAIL in five audit generations came out
of it, and the RENDERER is the one who lied; the audit and the
detectors never moved): the author rendered the ten live capture
plans (out/isaac_batch_20261126_135853; all 10 dirs painted their
demanded frames, blind_both honestly painted ZERO — zero captures;
summary + batch_report record it). the complete batch verdict,
read rather than assumed: 13/14 preflighted, every demanded frame
FOUND everywhere, env agreement true — and ONE audit FAIL in the
whole batch: out/x1_adaptive_live_cam2_d0, uav/crash_w t=246.0,
expect resolvable (px_pred 14.4, min_px 2) but blob_px=0 —
PIXEL_AUDIT_FAILED (1 of 23) — and the batch's OWN cross-arm probe
flagged the same frame as the ONLY verdict flip among cells that
share manifest digest 414f5168… (cam2_d0 / v2_d0 / v2_cut: BYTE-
IDENTICAL capture plans, blob 0 / 27 / 16 for the same capture,
plus rover blobs drifting 130 vs 147 elsewhere — the same
mechanism, non-flipping). THE FORENSICS, measured before any edit:
the pose/aim ARE the manifest's (identical across the three cells;
aim_at == marker pos, audit premise stands); the occluders cleared
at t=245 by the ledger law and the center of the failing frame
SHOWS THE MARKER — a blown emissive core (255,239,234) AT the
principal point, not grey cube, not terrain; capture timing rides
the ledger's saw row (246.0). What differs is RENDER STATE: the
renderer stepped the orchestrator ONCE per capture, and
Replicator/RTX carry accumulation/denoise/exposure state ACROSS
steps — uav@246 sits at capture-list index 5, the uav camera's
FIRST step at its pose after the probe warmed 30+ steps at the
UNSEEDED (0,0,0) seat, and a fresh-pose first step ships the
PREVIOUS view's state: 35 chroma px in the 48 px center window
against 100-269 px in same-pose neighbors (t=245 blob 19, t=256
blob 26, SAME dir, SAME pose — only the frames AFTER a pose jump
are stale). The chroma detector is NOT defective: the same law
reads the same capture as 27 in v2_d0 and 16 in v2_cut; blob=0 is
an honest read of a BAD frame. The sim decision is untouched: the
run's uav belief at 246 rode the PARENT dir's pinned frame (out/
x1_adaptive_base_20261122_134046, uav@246 sha 95dfe5d3…, blob 26,
detected — stage-A 88/88 territory), so the discovery-at-246 /
40 s dwell / two-source / outcome claims stand on evidence this
defect never touched; the failing frame is the live dir's OWN
response-witness verification, and it re-derives under the fixed
law. THE FIX, renderer-side per pixel_audit's own law (thresholds,
min_px, geometry, scenario, digests: ALL UNTOUCHED): (a) EVERY
camera seeds its own first capture pose before the probe; (b) ONE
CAPTURE = ONE CONVERGED VIEW — warm_to_convergence steps until two
consecutive denoised frames agree (WARM_TOL 0.05 mean-abs on the
0..255 scale, cap WARM_MAX_STEPS 12) and ships the LAST frame; a
view that never settles prints WARM_NOT_CONVERGED LOUD and still
ships its last frame, never a stale one; the warm law is pure
python (step/fetch injected), so --law-check EXECUTES it on the
CPU: LAW_CHECK_OK 8 -> 11, plus tests/test_isaac.py
test_capture_warm_law_executes (no venv, no GPU). Pixels are
STILL not byte-identical across runs (per-run RTX sampling RNG) —
what convergence buys is a stable VERDICT, and the cross-arm
probe (identical capture lists ⇒ REFUSE verdict flips; blob
jitter REPORTED) is the standing detector of exactly this class.
The defect's bytes are PRESERVED, not deleted: out/
isaac_batch_20261126_135853/defect_evidence/ (the failing PNG
sha e94b66d5…, its passing sibling, the v2_d0 PASS copy, and
defect_note.json with every measured number). A test the GPU
session ALSO retired: test_experiment_package pinned the live
cell's package exit 1 "frames owed" — the render PAINTED them, and
the test now scores BOTH directions off the on-disk frames (exit
tracks existence, never which session painted); pytest 226 -> 227
(222 passed, 5 unchanged ffmpeg skips). THE GPU owes ONE more
short window: re-render the TEN live cells through the warm law
(`./isaac/offline_batch.sh --only x1_adaptive_live`), then
`batch_check.py latest` + `isaac_observations.py` on the live dirs
+ package rebuilds — RUN.md's STAGE-B block, exact; the FOUR
pinned arms keep their 193341 frames (they passed; mixing render
generations inside one comparison family is the one thing the
probe exists to catch). RL stays gated behind exactly this
question: do not build models on camera evidence whose verdict
depends on how many frames the GPU happened to render beforehand.
FOLLOW-UP THE SAME DAY (the author's added law, committed apart):
WARM_NOT_CONVERGED must be an EXPLICIT evidence-quality failure /
UNRESOLVED capture in every validation result — NEVER silently a
trustworthy positive or negative Isaac observation. The seam is the
renderer's OWN ledger: isaac/render_convergence.jsonl — header law +
one flushed row per capture (agent/frame/steps/converged), written
by the warm law AS the frames land. Every consumer refuses what it
condemns, loudly and before anything rides it: pixel_audit scores
the capture UNRESOLVED from the LEDGER, before pixels (its
thresholds/chroma/position law UNTOUCHED — PIXEL_AUDIT_CHECK 14 ->
18); isaac_observations gives the frame a sixth verdict,
render_unconverged — REFUSED before pixels (no blob, no sha, no
verdict), never a bracket edge, never a REPORT-shaped candidate,
compare row RENDER_UNCONVERGED (ISAAC_DETECTIONS_CHECK 17 -> 24);
live_seam REFUSES the WHOLE cell on such a feed frame — the same
loud path as a hole or a moved aim, so a stale frame can never
light, nor silently fail to light, a belief on the GPU's schedule
(test-pinned); batch_check prints UNRESOLVED CAPTURES per dir,
records unconverged[] in the report and flips all_ok
(BATCH_CHECK_CHECK 7 -> 11). Absence is DOCUMENTED, never guessed:
dirs rendered before the ledger (the pinned 193341 batch) report
"no render_convergence.jsonl — pre-warm-law render"; convergence is
never INVENTED from absence, and the real cam2_d0 dir keeps its
measured 1/23 pixel FAIL exactly as the defect_evidence documents
it. pytest 227 -> 229 (224 passed, 5 unchanged ffmpeg skips).
lesson (the guard series gains its THIRTEENTH rhyme — 9 NAMES,
10 RETURNS, 13 OUR CALLS, 18 the CALLBACK, 19 the TRANSFORM, 20
the LABEL, 21 the PLACE, 22 the WITNESS, 23 the OUTPUT, 24 the
LOOP, 25 the CLOCK, 26 the VOICE, 27 the STATE): an evidence frame
whose look depends on the renderer's HISTORY observes the GPU's
schedule, not the world — identical digests rendered blob 0 and
27, and the ONLY witness that can't be blamed for silence is one
that was made to CONVERGE before it testified.

THE WARM LAW RETOOLED — THE STOPPING TEST ITSELF WAS MEASURED
(2026-11-26, entry 28 — the author's re-run through the warm law,
live batch isaac_batch_20261126_175638: all 10 live dirs painted
their demanded frames and the cross-arm probe reported ZERO verdict
flips, yet batch_check FAILED because the convergence guard marked
170 of 173 captures UNRESOLVED — the evidence got BETTER and the
verdict got WORSE. the author's order: investigate scientifically,
no conclusions or RL work first, no ten-dir re-render before a
small targeted test, NO threshold loosened to force green):
THE INVESTIGATION, CPU-only, on the bytes that batch itself
painted. (1) THE LEDGERS: every refused row read steps=12 +
converged=false (the cap, not a settle); the ONLY three accepts in
the whole batch were the SAME capture — rover_b/crash_w_
t00243.00.png — accepted in d0/blind_u/v2_cut at 5/3/5 steps while
the SAME frame in d10/cam2_d0/v2_d0 refused at 12: an accept
pattern only per-run noise can produce. (2) THE NOISE FLOOR,
measured on the shipped PNGs: for the three cells sharing digest
414f5168…, the 23 pose-matched twin pairs across cam2_d0/v2_cut
differ by mean-abs pixel (0..255 scale) 0.267 AT BEST and 1.29 on
the MEAN; v2_d0 — same digest, third render — sits 66.8 mean units
off both, because cross-render EXPOSURE alone doubles frame
brightness (mean_px 71 vs 128 on identical poses). WARM_TOL 0.05
sat 5x–3000x BELOW that floor: two consecutive FRESH denoised
frames can never be that quiet, and mean-abs exactly 0 happens
only when two fetches return the SAME BYTES. entry 27's law
therefore refused every fresh frame and accepted only possible
duplicate/stale-buffer reads — an INVERTED signal, and the three
accepts at 3–5 steps are exactly that signature. (3) FRESHNESS
(author's question 3): the old ledger recorded only the flag —
fresh-vs-stale was UNANSWERABLE from it, so this law fixes THAT
first: every warm step now records {step, sha8, mad, blob_px,
fresh} and the capture row carries the whole per-step run; the
GPU-side answer for real frames is what --probe exists to print.
(4) THE REPRESENTATIVE SET (a blind control, a rover positive,
uav@246) needs per-step GPU data — shipped as --probe (RUN.md);
CPU-side, the same three dirs' SHIPPED frames carry the outcome:
uav@246 measures blob 37 / 30 / 37 across cam2_d0 / v2_d0 /
v2_cut — entry 27's 0/27/16 flip family is GONE. the warm STEPS
did their job; only the STOPPING test was wrong. (5) harmless vs
verdict-relevant variation, measured: blob SIZES wander across
cells (rover 147 vs 130 — a 2x-exposure render reads the chroma
mask over a smaller area) while every (blob >= min_px) verdict
HOLDS — precisely the entry-19/23 tolerance the cross-arm probe
already ships. (6) the same-pose cross-arm comparisons ARE item
6's evidence, above. THE FIX (author's item 7: not a loosened
threshold — the raw-pixel threshold is RETIRED, and the new test
reuses the SHIPPED consumer law, nothing invented):
warm_to_convergence now stops on the MARKER VERDICT — pixel_audit
centered chroma blob >= min_px at the principal point — agreeing
across CONSECUTIVE FRESH frames (consecutive content sha256 must
DIFFER: two byte-identical consecutive reads are ONE observation,
not two; freshness MEASURED per step, not assumed);
WARM_AGREE_PAIRS = 2 (three frames must close — entry 27's lag is
a stale FIRST frame, one agreeing pair cannot prove the view is
past it); WARM_MAX_STEPS 12 -> 32 (12 was never measured; the
measured precedent at a fresh seat is the 30-step black probe —
--probe replaces precedent with distribution). NOT-CONVERGED at
the cap keeps EVERY entry-27 refusal exactly as shipped (item 8),
now with the reason NAMED (verdict_never_agreed /
consecutive_identical_reads / no_frame). TWO honest shapes landed
for the ZERO-capture control: render_playback's zero branch
returned rc 1 — the cell that renders EXACTLY what its manifest
demands (nothing) was reported as a failed render — now rc 0 + a
header-only ledger ("nothing had to converge" as a FACT, not an
absent sidecar misread as pre-warm-law), and batch_check reads
EXISTS-vs-ABSENT for the ledger accordingly. And the reported
packager CRASH traced to the writer: isaac_observations wrote
"\n".join([])+"\n" for zero rows — a file whose only "line" is
BLANK — and tools/experiment_package.py's line reader json.loads'd
it (JSONDecodeError: Expecting value: line 2 column 1 (char 1) on
out/x1_adaptive_live_cam2_blind_both/isaac/observations.jsonl).
BOTH directions pinned (item 9): the writer writes an EMPTY file
for zero rows (byte-identical output otherwise; ISAAC_
DETECTIONS_CHECK 24 -> 25); the packager gained _read_jsonl_strict
— blank lines skipped, the zero-row control packages as 0 rows and
SAYS "empty control — ZERO captures", a malformed line is CORRUPT
JSONL named by file AND line and FATAL — and its candidate line-
count, which silently reported ONE candidate for a one-blank-line
file, now counts strict rows; tests/test_experiment_package.py
pins legacy-blank vs empty vs CORRUPT separately. test_isaac now
EXECUTES the real failure modes (item 9 again: noise-but-verdict-
stable CONVERGES at 3 frames — burning the 175638 over-rejection
for good; a duplicate pair NEVER closes the loop; an all-identical
feed is named consecutive_identical_reads; entry 27's false-blind
first frame is outlived and the settled frame ships; a verdict
that oscillates says NOT-CONVERGED LOUD at the cap; every step's
numbers recorded) plus a subprocess test that the zero-capture
manifest exits 0 and opens the header-only ledger — no venv, no
Kit (the zero branch returns BEFORE the isaacsim import).
LAW_CHECK_OK 11 -> 13. NOTHING else moved: no pixel-detector,
threshold, geometry, scenario or authority change; no pinned
digest touched; the 175638 frames stand on disk as the mis-guard's
evidence, and those dirs owe ONE re-render through the RETOOLED
law — item 10's small test FIRST:
`<venv python> -I isaac/render_playback.py out/x1_adaptive_live_cam2_d0 --probe`
(the three representative captures, per-step table + per-step
frames into out/render_probe_*, NEVER into the pinned dir), then
ONE dir (./isaac/offline_batch.sh --only x1_adaptive_live_cam2_d0)
through batch_check + isaac_observations + package rebuild, BEFORE
any ten-dir window. GATES: MANIFEST 15 / PIXEL_AUDIT 18 / BATCH_
CHECK 11 / OFFLINE_BATCH 9 / LIVE_SEAM 29 / REPLAY_LAW 30 /
PRESENTATION 10 UNCHANGED; ISAAC_DETECTIONS 24 -> 25, LAW_CHECK 11
-> 13 EXECUTED under the batch's OWN venv python; pytest 224 ->
226 passed, 5 SAME ffmpeg-under--I skips. Stage-B evidence
validation stays OPEN — it closes only when the corrected GPU
renders and the rebuilt packages pass, not before.
lesson (the guard series gains its FOURTEENTH rhyme — … 25 the
CLOCK, 26 the VOICE, 27 the STATE, 28 the AXIS): a witness asked
the WRONG QUESTION testifies either way — entry 27 made the frame
converge but judged it on raw pixels the GPU never promised to
hold still, and the guard built to PROTECT evidence became its
largest refuser (170/173). The stopping test must sit on the axis
the CONSUMER judges — one marker law, now applied to render STATE
— and every verdict must carry its per-step numbers, or the next
investigation starts blind again.

THE DEAD FEED — A LEDGER THAT NAMED THE WRONG CORPSE (2026-11-26,
entry 29 — the author's ten-dir re-render through the entry-28 law,
live batch isaac_batch_20261126_192426: all 10 live dirs painted
their demanded frames, cross-arm probes ZERO verdict flips, SEVEN
of ten audits GREEN — and THREE cells (cam2_d0 / cam2_blind_u /
v2_cut) still UNRESOLVED on ONE capture: rover_b/crash_w_t00243.
00.png, the step right before the world edit at t=245. the
author's order: read the per-step ledgers of the failures against
the successes of the same capture, answer five named questions,
distinguish a legitimate not-detected from renderer instability,
PRESERVE the failed evidence, change NO detector/law/pin/threshold
to force green, smallest justified fix + regression test + CPU
validation, and if GPU work is needed TARGET this one capture, not
a whole new batch). THE LEDGERS ANSWERED ALL FIVE (the entry-28
law made this investigable at all — the numbers were finally
THERE): (1) alternation detected/not-detected: NEVER — the failing
capture measures blob 0 at EVERY step in all three dirs, and the
four dirs that share the capture CONVERGED at 3 steps at blob 0;
the same rover view measures 146/147 DETECTED at t=245, exactly
after the edit clears the boxes. (2) marker or occluders changed
unexpectedly: NEVER — every twin rides digest 414f5168…;
law_visible's stand-until-t_edit / clear-AT-t_edit law is
EXECUTED by --law-check; the capture's OWN manifest why says
"control: sim never resolved crash_w for rover_b before t=245.0".
(3) genuinely fresh frames: NO — that IS the failure: steps 3..32
carry the SAME sha8 (771fa16b) with fresh=False at every step, in
all three dirs. (4) a boundary-case defect in the convergence
criterion: YES, TWO, and the reason field CONVICTS the guard —
the rows say verdict_never_agreed while the verdict AGREED 30
times (blob 0 every step): the classifier recognized only "every
read but the first identical" and MISSED a frozen TAIL, so a
capture whose feed had died was blamed on its verdict; and the
loop then re-read the same dead buffer 26 more times. (5) camera/
exposure/temporal/sync: NONE of the world's — the shipped PNGs are
mean 0.000, min 0, max 0, uniq 1, and BYTE-IDENTICAL across three
separate render sessions. entry 28 MEASURED that real RTX renders
never match across runs — the only bytes that can match across
sessions are bytes that were NEVER WRITTEN: a render product that
DIED mid-capture, returning its all-zero uninitialized buffer.
Proof it is per-run flakiness, not world content: the SAME dir
solo-re-rendered 26 minutes earlier (batch 191811) audited CLEAN,
and four twins of the SAME capture in THIS batch render lit
terrain (mean 12.2, uniq 33-35). WHAT IT DOES NOT CHANGE (the
author's impact question, measured): rover@243 is a manifest-
DECLARED negative control whose only job is to prove the shove at
245 mattered, and it has measured NOT-DETECTED everywhere it has
ever been painted — four twins fresh-converged at blob 0, the
frozen frame itself measures 0, and the prior clean renders'
isaac/observations.jsonl rows (the five cells whose stage-B
observations pass ran) carry t=243 verdict not_detected with a
REAL frame sha. No belief, REPORT, accept or goal row rides it:
the ten cells keep their entry-26 measurements (goal_met 290 ×6,
300 delay_u, 310 cut, never for blind_both + v2_blind_r — the
verification variant's one-blind-sensor mission failure STANDING
exactly as measured), and the cross-arm probes reported ZERO
verdict flips. THE CONCLUSION: the observation is legitimately
NOT-DETECTED; tonight's failure is purely RENDER STATE; the
evidence debt is re-verification of three cells, not a moved
result. THE FIX (smallest, renderer-side; pixel detector,
thresholds, min_px, geometry, scenario, authority, pins and the
REFUSAL chain UNTOUCHED): (a) the reason classifier counts the
TRAILING run of identical reads — a frozen tail is named
consecutive_identical_reads, and a reason that blames a verdict
for a feed's death can never return; (b) WARM_DEAD_FEED_READS = 4:
a feed frozen that long is DEAD, not slow — the loop stops AT the
threshold instead of reading a corpse to the cap, but FIRST it
gives the renderer ONE wake: main() recreates render_product +
rgb annotator on the SAME camera prim (pose, law_visible and
stage untouched) — WARM_FEED_REBUILT / WARM_FEED_REBUILD_FAILED
printed LOUD, the wake rides the per-step rows as feed_rebuilt —
and a feed that dies AGAIN ends in the named refusal, never a
wake loop; (c) --probe gained --probe-capture AGENT/FRAME: the
AUTHOR's GPU measurement of ONE named capture (exactly this
shape) in one short window, per-step frames+rows into out/
render_probe_*, never into a pinned dir — the author's "targeted
test of this single capture, not another ten-dir batch". THE
FAILED EVIDENCE STANDS UNTOUCHED: the three dirs' black frames +
32-step ledgers stay exactly as rendered on disk and batch_check
still names them UNRESOLVED; the guard fix changes what the NEXT
render records, never what this one says. GPU next steps
(author-run, strata-down, SMALL first):
`$V isaac/render_playback.py out/x1_adaptive_live_cam2_d0 --probe --probe-capture rover_b/crash_w_t00243.00.png`
— does the wake actually revive a dead product? — then
`./isaac/offline_batch.sh --only x1_adaptive_live` (the ten live
dirs ride ONE render generation; the four pinned arms KEEP their
193341 frames), then batch_check + isaac_observations per live dir
+ the TEN experiment packages: Stage-B validation closes there,
and the FIRST RL coordination experiment begins AFTER it — never
on top of an open evidence debt (the author's standing order).
GATES: LAW_CHECK 13 -> 16 EXECUTED under the batch's OWN venv
python (dead feed NAMED + stops early; ONE wake revives the
capture and rides the ledger; a second death refuses LOUD);
MANIFEST 15 / PIXEL_AUDIT 18 / ISAAC_DETECTIONS 25 / BATCH_CHECK
11 / OFFLINE_BATCH 9 / LIVE_SEAM 29 / REPLAY_LAW 30 /
PRESENTATION 10 / VISUAL_PLAYBACK 48 RE-MEASURED UNCHANGED;
pytest 226 -> 227 passed (test_dead_render_feed_is_named_woken_
once_then_refused EXECUTES the 192426 shape on CPU: named, early,
one wake, refusal) + 5 SAME ffmpeg-under--I skips (232 collected).
lesson (the guard series gains its FIFTEENTH rhyme — … 27 the
STATE, 28 the AXIS, 29 the PULSE): entry 28 taught the ledger to
answer "was this frame NEW?" — a dead feed asked the next
question, "is this feed ALIVE?", and the answer was already in
plain sight: the same bytes forever, identical even ACROSS render
sessions, is not a view of the world, it is a buffer that was
never written. A guard's REASON is evidence too —
"verdict_never_agreed" on a capture whose verdict agreed 30 times
pointed the investigation at the world when the render product
had stopped breathing: name a failure for the thing that DIED,
bound the retry, wake ONCE, and refuse loudly when the wake
fails.

ENTRY 30 ADDENDUM (2026-11-26/27) — THE 220543 RE-RENDER READING: THE
WARM LAW HOLDS ON NINE DIRS, THE DEAD FEED RECURRED ON ONE CAPTURE,
THE ONE WAKE DID NOT REVIVE IT, AND THE STAGE-B CPU PIPELINE IS CLOSED
WITHOUT ANY FURTHER GPU WORK (the author's order: no extended renderer
debugging cycle, no full GPU batch; document the limitation honestly):

WHAT 220543 MEASURED (author-run GPU window, ten live dirs): the
warm law's STOPPING TEST now passes on 9/10 dirs with the cross-arm
probe showing ZERO verdict flips across digest-414f5168… twins
(pixel jitter reported as evidence, e.g. rover_b@245 147 vs 135,
uav@246 34 vs 27 — entry 28's law: jitter is REPORTED, flips are
FATAL). The entry-27/28 uav@246 defect class is RESOLVED on this
render: every twin pair agrees on the shipped pixel_audit verdict.

THE ONE REMAINING FAILURE, measured and PRESERVED (cam2_blind_u,
rover_b/crash_w_t00243.00.png — the SAME capture entry 29 named):
the targeted --probe-capture run reproduced the frozen buffer, and
in the FULL render the warm law's ONE wake EXECUTED (render log:
steps 1-2 fresh, steps 3-6 identical 771fa16b…, step 6 feed_rebuilt,
steps 7-11 STILL 771fa16b). NEW measured fact, and it is the honest
limit: THE WAKE DID NOT REVIVE THE WRITES — every post-rebuild read
is byte-IDENTICAL to the pre-death frozen buffer, and the shipped
PNG is an all-zero never-written buffer (mean 0.0000 min 0 max 0
uniq 1; sha256 4d8482cc0fb7…b833d5). So the entry-29 fix bounds and
NAMES the dead feed and gets exactly ONE free rebuild, but it does
NOT guarantee revival: the dead-feed class is guarded, not
eliminated. Rare: one capture in ~240 across the whole 220543 batch;
the same dir solo-rendered CLEAN 26 min earlier (191811) — render-
product death is cross-run GPU flakiness, not content (entry 29's
root-cause stands).

THE STAGE-B CPU CLOSE (this session, no GPU, Strata untouched):
isaac_observations on all TEN live dirs — d0 22/22, d10 23/23,
cam2_d0 23/23, cam2_blind_r 12/12, cam2_blind_both 0/0 (empty
control, ZERO captures, honest), v2_d0 23/23, v2_blind_r 12/12,
v2_delay_u 24/24, v2_cut 23/23 — every one ISAAC_DETECTIONS_OK;
cam2_blind_u 10/11 agree + 1 render_unconverged REFUSE row IN THE
observations (ISAAC_DETECTIONS_FAILED printed, exit as designed:
the failing capture is NAMED in the certified artifacts, NEVER
silently excluded). experiment_package on all TEN dirs: exit 0 ×10.
batch_check latest: STILL BATCH_CHECK FAILED (that one UNRESOLVED
capture) — WHICH IS THE POINT: the Stage-B GPU evidence matrix is
NOT declared fully validated. Nine of ten live dirs are render-GREEN,
observed and packaged; the tenth carries its named UNRESOLVED capture
end-to-end. NO belief/REPORT/accept/goal row rides the unconverged
capture (it is a manifest-declared negative control that measures
not_detected in every FRESH rendering of this family — entry 29's
four converged twins; the cells whose prior isaac_observations pass
carry a REAL t=243 not_detected row with a REAL frame sha). What is
owed, and owed ONLY to a future author-run GPU window, is RE-
VERIFICATION of that one capture — NO Stage-B conclusion moves and
NO pinned digest moves. Per the author's directive, renderer
development STOPS here; the limitation stands documented.
lesson (the guard series gains its SIXTEENTH rhyme — … 27 the STATE,
28 the AXIS, 29 the PULSE, 30 the WAKE): a wake that restores the
object must be measured against the BYTES, not the API —
render_product + annotator rebuilt LOUD and SUCCEEDED, and the
buffer stayed zero forever; "the guard ran" is not "the feed is
alive", and a fix is only as honest as the number that follows it.

### 12.7 authority HANDOFF rules — the three options entry 16 raises (DISCUSSION ONLY — nothing chosen, nothing built)

what the sim ACTUALLY runs today is option (a) — and it is worth
saying precisely: agent.py's work trigger verifies the TASK's ISSUER
against map_at(t) at the instant the joule is spent, so authority is
checked at EXECUTION time, per-joule, against the CURRENT map. Entry
16 measured both that law's virtue and its price on the real ledgers;
the three rules below are what the author asked to weigh BEFORE any
code. Not implementations — consequences, each pinned to rows.

(a) EXECUTION-TIME authority (today's law). The issuer must hold
work_action WHEN THE WORK EXECUTES.
  * what it BUYS: NO revoked authority can EVER buy a joule — a
    window that closes at T guarantees nothing after T rides a
    pre-T delegation; and every work_start row is re-scoreable at
    its OWN instant, which is exactly what check.py's authority
    gate does for free today. The audit story stays one line.
  * what it COSTS (measured, entry 16): every delegation lives only
    as long as its window — accepted, in-flight work CROSSING a
    handover self-invalidates (refused_work_ok at 245 with the
    accept at 173 on the same task), and the invalidation is
    SILENT at mission level: the hand keeps the task, keeps
    chasing, and no law ever tells it the pretense is over.
  * the SMALLER sibling that fixes the deadlock, NOT the handover:
    a REVOKE leg — at the boundary the outstanding tasks are
    marked dead (issuer cancels, or the map transition itself), so
    the hand stops chasing and the incoming tier sees an ELIGIBLE
    hand instead of re-tasking blind into its own timeout law (the
    240/280/320 rows). Execution-time + teardown NEVER executes a
    revoked order, so every audit invariant survives.

(b) ISSUE-TIME authority. A task stays valid if the issuer held the
class AT ISSUE; execution checks nothing new (the flag is a RECEIPT).
  * what it BUYS: in-flight work SURVIVES every handover — entry 16's
    baseline cell WOULD have completed (work_ok rode a TASK issued
    at 172, when the uav held the seat; the joule at 245 rides that
    receipt). It is also the most literal fit with authority.py's
    DELEGATION SPLIT: may_delegate answers PERMISSION to delegate,
    never who executes — under (b) permission is evaluated once,
    at the moment delegation actually happens.
  * what it COSTS: revocation becomes TOOTHLESS — the boundary
    cannot stop an order it is supposedly closing (in a richer map
    where a window closes because the issuer LOST standing, the
    dead issuer's orders keep spending joules). The comms law says
    comms never GRANTS authority; (b)'s mirror is the CLOCK NEVER
    STOPS it, past issuance. The audit grows: the issuer check must
    cite map_at(t_issue), which today's gate never replays.
  * second-order, measurable: DOUBLE tasking across the boundary —
    c2 DID re-task the same site at 240 under (a); under (b) both
    chains are valid at once, and only the one-task law at the
    hand prevents the same site being shoveled twice by orders of
    two issuers. A two-issuer probe would price that.

(c) EXPLICIT HANDOFF. Outstanding tasks are TRANSFERRED or
REAFFIRMED when authority changes.
  * what it BUYS: keeps (a)'s guarantee (a task executes only while
    the CURRENT seated tier stands behind it) while repairing the
    entry-16 accident at its source: at 235 c2 would reaffirm or
    re-sign the outstanding uav->rover_b task instead of tasking
    blind. And entry 16 shows the BLIND version already ran and
    failed FOR EVIDENCE-BACKED REASONS: c2 never learns the task
    exists (the accept landed on the UAV), and its invented TASK
    never lands (the pile hides the radio, and only the refused
    shove could reopen it).
  * what it COSTS: the exchange must happen AT the boundary and
    costs COMMS at exactly the moments transitions are most likely
    under degraded links — this stage shows the failure mode: an
    outgoing tier that cannot reach the incoming one hands off
    NOTHING, and the deadlock returns through the radio instead
    of the map. It also adds state the audit must score: the
    TASK's issuer becomes MUTABLE (re-sign = a generation), every
    issuer-check row cites a generation, and check.py's one-line
    authority story grows a third act.
  * honest observation from the ledgers: everything a handoff NEEDS
    is ALREADY RECORDED (the TASK send, its landing at 172.4, the
    task_accepted row at 174 — the uav KNOWS the task is
    outstanding; c2 does not). The gap is not observability; it is
    that NO LAW READS ACROSS THE BOUNDARY.

what entry 16 says about SEQUENCING the probes (opinion from rows,
not a decision): first the WINDOW-END axis on this same map (end in
{200, 220, 235, 244, 245, 260} — scenario DATA only, ~6 cells x
1.6 s) to pin the EXACT flip band between accept (173) and joule
(245): it measures WHERE (a) is fragile before any law is chosen to
soften it. If a rule gets a prototype first, (a)+REVOKE is the
smallest change that turns the terminal lock into a visible wait
the seated tier can act on, with every audit invariant preserved.
(b) should not be adopted without the two-issuer double-tasking
probe, or its toothlessness goes unmeasured. (c) LAST: it is the
only one that adds ledger state (issuer generations) every gate
must score from day one. The choice should ride measured numbers,
not taste — and per this repo's law, whatever is chosen must first
be MEASURED, and what is measured must be PINNED.

WHAT THE PROBES MEASURED (entry 17 — this section is no longer
discussion-only; the band and the REVOKE prototype ran, and §12.5
entry 17 carries the numbers):
  * The WINDOW-END band RAN. The flip is TWOFOLD, not one edge:
    low ends (<=220) rescue through a LAWFUL ISSUER SWAP (c2 seated
    AND in radio reach — its TASK lands mid-drive); the high end
    (>=260) rescues by having NO handover inside the flight at all;
    the shipped 235 sits in the ONE band where NEITHER rescue
    reaches — the handover happened, and the hand has already
    driven into the pile's radio shadow before the re-seated tier's
    next grid act. The HALF-OPEN window definition was VERIFIED at
    the joule instant (seat uav@244.999 / GONE@245.0 with the
    refusal firing AT 245.0; win244 ≡ win245 byte-identical — both
    windows exclude 245.0 and the agent grid lands on 245.0). A
    CLOSED-window reading would have called 245 a success; the law
    says it is not.
  * Option (a)+REVOKE (the "smaller sibling") IS NOW PROTOTYPED: a
    fleet knob behind a gate-scored law (check.py refuses any
    revoke_task row whose fleet spec lacks the knob). Measured on
    the SAME broken handover: it removes the stuck condition AT
    the exact boundary (release row at 235.0), and — because the
    refusing hand had parked itself inside the very radio shadow
    that hid it from the seated tier — the release REOPENS the
    lawful rescue: c2's next grid TASK lands, is accepted, and the
    mission COMPLETES at 340 (10 s behind the w340 arm), with no
    authority granted, moved or negotiated. The law is INERT where
    authority never breaks mid-flight (w340+revoke ≡ the collapse
    cell byte-for-byte).
  * CONSEQUENCE FOR (c) EXPLICIT HANDOFF: for scenario-DECLARED
    windows it is NOT necessary for the EXECUTOR to learn anything
    remotely — the declared map is LOCAL knowledge every agent
    already carries, and the refusal's own ctx.holds seam sees the
    boundary at the rover's OWN act. What handoff still buys is
    SPEED and REACH (c2 re-tasked on its own cadence, and the
    first TASK only landed because the released hand stopped
    driving into the shadow). It becomes MANDATORY only if
    authority ever changes as a REMOTE runtime fact the declared
    map cannot express — a design question this scenario never
    asks, and NOTHING in it is built.
  * Option (b) ISSUE-TIME remains UNPROBED and unchosen: the
    two-issuer double-tasking probe is still queued, and without
    it (b)'s toothlessness goes unmeasured. The handoff CHOICE is
    still the author's — but it is now a choice between measured
    options, not opinions.


### 12.9 the first RL COORDINATION experiment — design, seam, stages, and the measurement that licenses training (entry 30, 2026-11-27; CPU-ONLY: no isaac, no GPU, no renderer, no pinned scenario or digest touched)

the research question, verbatim from the author: "Can an RL-based
UAV coordination policy outperform the existing rule-based UAV
task-delegation policy under communication failures, varying agent
availability, and limited resources?"

12.9.1 WHAT MOVES AND WHAT IS FIXED. The movable half is ONE
function: which LAWFUL hand the UAV dispatcher points at which
belief (uav._pick_rover's selection half, inline since step 3). The
fixed half is every law the sim already ships: the authority map
(a policy for an unseated tier is dead code via ctx.holds), the
comms stack, the TASK accept/reject handshake (capability.judge +
the busy law), the 40 s continuous dwell (UNCHANGED — the author's
law: not moved to make a stage succeed), the retry/ban memory, and
check.py's five gates as the ONLY judges. The RL arm will be a new
DECISION ENGINE with its own label; the "Rule-Based Baseline" label
NEVER moves onto it (§12.8 entry-26 reservation honored).

12.9.2 THE SEAM (src/policy.py + uav._policy_select). load_policy
builds the arm from the fleet spec ALONE (name + params +
checkpoint path), so check.py's DETERMINISM replay rebuilds it
from scenario.json byte-identically. The ACTION MASK IS THE SHIPPED
LEGALITY, not a suggestion: never-heard rovers, outdated-refused
fixes (the outdated_ok hand exists ONLY when the scenario's own
stale_task_ok_s knob built it), cap-not-declared hands and banned
names are never offered; `wait` is always legal (a policy that waits
rows uav `hold:<site>` and the site STAYS IN THE QUEUE). A choice
outside the mask raises at policy.choose — it never reaches the
comms ledger. POLICY_CHECK_OK (15 items) executes all of this on
synthetic surveys; tests/test_policy.py executes it inside real
rollouts (observation honesty, hold law, seam inert without a spec).

12.9.3 THE OBSERVATION (anti-cheating law). The policy sees ONLY
what the UAV already holds through lawful channels: HELLO fixes
(pos + send-stamp → graded fix_age_s, dist_m), its own clock, the
site's task_cap (it rides the TASK payload the UAV issues), its own
bookkeeping (dispatched / ineligible / beliefs), distances IT
computes from fix and site positions, and already_tasked (its own
delegate bookkeeping). Field-exact: the candidate record is
{rover, grade, fix_age_s, dist_m, site_dist_m, cap_declared,
banned, already_tasked}; the obs dict is {t, agent, site, task_cap,
goal_in_hand, beliefs_unconfirmed, dispatched, ineligible,
candidates}. ABSENT BY CONSTRUCTION (comms.py HELLO law +
capability.py armedness law + rollout keeps Wh OUTSIDE agents):
rover battery, work state, ARMEDNESS (invisible to the requester —
learned by REJECT), any energy number, any link state. A learned
arm can never out-know the rule with hidden simulator truth;
tests/test_policy.py scans the captured observations field-by-field
on a real run. What the shipped rule is BLIND to although the
observation offers it — already_tasked, site_dist_m — is exactly the
tradeoff the experiment measures; the rule reads what it always
read (NOT to be "fixed" — it IS the baseline).

12.9.4 THE RL ARM'S ARRIVING SHAPE (design; NOT built — nothing
here is RL). A learned checkpoint replaces tools/
rl_weights_parallel_v0.json as DATA: per-candidate linear scores
over the §12.9.3 features + a `wait` bias (Q-learning over episode
returns trains the weights: return = success bonus − completion
time − measured energy penalty − comms cost, episode ends at
goal_met or mission_s; the MASK bounds every action so an
untrained policy is legal by construction). The checkpoint shipped
TODAY is a HAND-SET parallel-dispatch heuristic whose own origin
string says VERBATIM "NOT reinforcement learning"; it is the
pre-training sanity arm that proves the comparison can MEASURE a
choice-driven difference at all.

12.9.5 THE STAGES (scenarios/rl_coord_{a,b,c,h1,h2}.yaml;
SCENARIOS.md carries the family; nothing pinned touched). Zero-RNG
by law (seed: null; stochastic POLICIES carry their OWN seeds).
Shared world: empty map + ONE planted wreck slab (world.boxes —
which is how the auditor bug below surfaced). Two sites (crash_w
push_debris / crash_y survey), c2 ORDER seeds the crash_w belief,
the uav's own eye makes crash_y a real belief at t=2. TRAIN a/b/c;
HELD-OUT h1 (rover_a declares survey ONLY — a capability axis the
mask enforces) and h2 (the whole geometry mirrored in x — a spatial
generalization test; the mirror must include C2: an uplink needs
BOTH radios, a half-mirror strands the ORDER and that was CAUGHT,
not shipped). The trap the rule walks into HONESTLY on a: rover_a
spawns ON crash_y (far fix), rover_b is the near fix (far from the
site) — nearest-fix points BOTH beliefs at rover_b, its commanded
target becomes the LAST TASK, the wreck is never pushed (zero
world edits — an honest trace), and the confirm lands 20 s later
than under parallel dispatch. b SWAPS the rovers (the near hand is
the UNARMED one: lane_r_m arms — run_mission's loader law — and
rover_a has no lane → one visible reject, then the shipped retry
recovers). c adds uplink_cut [c2,uav] 0..75 + rover_a hello_s 40
(the stale-fix arc: at first tasking the north fix is 35 s old —
OUTDATED-but-knobbable: hold / task-stale / re-point are three
lawful futures, and the audit measures BOTH c decisions carry
MIXED grades). instrument: true on every stage — the decision-
surface audit reads the notes ledger ONLY (the seventh ledger never
enters digest(), so the audit cannot move a measured result).
AUDITOR FIX FOUND BY THIS STAGE (entry-21 law — fix the AUDITOR,
never the world): check._world_from rebuilt terrain but not
planted world.boxes, so CONFIRM_LAW replay died on ANY planted-
box scenario; _world_from now appends the boxes (pin added;
CHECK_CHECK_OK 18 -> 19). No pinned scenario has boxes, so no
pinned trace moved.

12.9.6 THE METRICS (every row = scenario × arm, one Rollout, dumped
like every other run, scored by the SAME FIVE gates): success
(goal_met latch), completion_s, energy_wh per agent + total (the
energy ledger's honest accounting — work Wh rides its mode rows),
comms_sends, reject/hold rows VISIBLE, world_edits, the five gate
verdicts VERBATIM, and per-arm policy identity + MEASURED inference
cost. The measured baseline table (out/rl_experiment_20261126_
235220, 30 rows, ALL FIVE GATES OK on EVERY row): completion_s per
arm — rule_based inline a 80, b 80, c 140, h1 80, h2 80; weights
a 60, b 270, c 120, h1 60, h2 60; random(0/1/2) a 80/80/60, b
60/60/80, c 140/140/120, h1 170/60/60, h2 80/80/60. The hand-set
heuristic beats the shipped rule on FOUR of five stages and LOSES
BADLY ON ONE (b: 270 vs 80) — and on b a RANDOM arm beat BOTH (60).
This is the point of held-out stages and multiple seeds: no
conclusion from a single stage counts, and the comparison table
REPORTS the tradeoff instead of hiding it — on a the parallel arm
closes 20 s EARLIER (60 vs 80) while spending MORE energy (99.6 vs
19.9 Wh — it actually starts the 80 Wh push the rule never starts;
world edits 1 vs 0) and 5 more comms sends. (Measured twice —
out/rl_experiment_20261126_235220 then out/rl_experiment_20261127_
003502 AFTER the section-numbering docstring rename — and ALL THIRTY
DIGESTS ARE IDENTICAL ACROSS THE TWO RUNS: a docstring rename moved
NOTHING, which is its own quiet proof that the ledgers, not the
comments, carry the result. Citations below name the 003502 run.)

12.9.7 IDENTITY (never a mystery arm): experiment_meta carries the
sha256 OF src/policy.py (the code every non-inline arm executes;
measured 7e55fe12faad… at this writing), the task_policy spec, the
checkpoint sha256 (c5a732c05b3c… at this writing) + policy_id
(rlcoord.parallel-heuristic.v0) + origin VERBATIM, the zero-RNG sim
note, "isaac: NONE", and per-arm engine labels: the inline and
rule_based arms BOTH print "Rule-Based Baseline (…)", the weights
arm prints "Hand-Set Weighted Heuristic — NOT RL (checkpoint origin
recorded; no learning has run)", each random arm names its seed,
and an UNLABELED arm RAISES (no implied RL). Inference cost
MEASURED per select (rule 0.0012 ms, weights 0.0039 ms, random
0.0013-0.0030 ms mean at this stage — the numbers a real net will
replace with larger REAL numbers).

12.9.8 THE TEST LAWS AND THE TRAINING GATE. (a) CAUSAL law —
"changing the POLICY, not hidden simulator conditions, causes the
difference": for every arm pair the scenario.json files are EQUAL
after popping ONLY fleet.uav.task_policy, the observation and mask
are identical, and the digests/outcomes still differ (measured on
the REAL yaml: inline == rule_based BYTE-IDENTICAL on all five
stages — ea585a213b8c a/h1, df36a9cedeb5 b, ec78878a27be c,
4e7cf1b90bb0 h2 — so the seam provably cannot move the baseline;
weights differs on all five). (b) SEED law: same stochastic arm +
same spec -> byte-identical; different seed -> different trajectory
(the seed moves the POLICY's draws; check.py re-runs every arm
from scenario.json). (c) TRAINING GATE (measured before any
training may START): the decision-surface audit must show real
alternatives — measured: a 2 decisions / 2 with ≥2 hands; b 3
decisions / 2 with ≥2 hands (the third decision is the post-reject
retry, mask of 1 — honest); c 2/2 AND 2/2 with MIXED fix grades;
h1 2 decisions / 1 with ≥2 hands (the capability axis deliberately
narrows it — held-out, not training); h2 2/2. Training on any
TRAIN stage is LICENSED by these numbers (the §12.9.5 stages all
offer ≥2 lawful hands at ≥2 decisions); it has NOT started: the RL
arm's status is NOT RUN with its reason printed in every artifact,
and NO RL result is claimed anywhere in this entry.
GATES THIS ENTRY SHIPS/MEASURES: POLICY_CHECK_OK (15) NEW,
RL_EXPERIMENT_CHECK_OK (11) NEW (the --self-check end-to-end pin:
five gates on every arm, byte-identity, causal swap, seed law,
surface audit, measured inference cost, identity, NOT RUN label);
CHECK_CHECK_OK 18->19 (auditor fix), UAV_CHECK_OK 51->54 (the
§12.9.2/3 laws EXECUTED); everything else re-measured UNCHANGED
(C2 27, AGENT 44, COMMS 11, ROLLOUT 19, WORLD 17, CAPABILITY 11,
AUTHORITY 26, OBSERVE 21, RUN_MISSION 45, MANIFEST 15, PIXEL_AUDIT
18, ISAAC_DETECTIONS 25, BATCH_CHECK_CHECK 11, OFFLINE_BATCH 9,
LAW_CHECK 16, LIVE_SEAM 29, REPLAY_LAW 30, PRESENTATION 10,
VISUAL_PLAYBACK 48, UI_COMPAT 20); pytest 232 -> 242 collected,
237 passed, 5 skipped (the SAME ffmpeg-under--I probes).

12.9.9 THE FIRST REAL TRAINING RUN (entry 31, 2026-11-27;
tools/rl_train.py + tools/checkpoints/ + tests/test_rl_train.py;
CPU-ONLY: no isaac, no GPU, no pinned scenario/digest/threshold/
evidence-check moved; policy.py UNTOUCHED — its code sha stays
7e55fe12faad…, measured again this entry). MEASURED results and
INTERPRETATIONS are kept in separate paragraphs throughout; the
answer to the research question with THIS data is NO — the trained
RL arm is NOT superior, and the dominant finding is an ALGORITHMIC
INSTABILITY, not a policy-quality result.

ALGORITHM CHOICE + THE FORMAT CHECK (the author's order: check the
checkpoint format FIRST). Question: can the shipped checkpoint
(WeightsPolicy {weights} + wait bias) represent a learned
observation->action mapping? ANSWER: YES, no extension — proven by
arithmetic and by PIN, not assertion: WeightsPolicy.select IS
argmax over the legal mask of a linear candidate score Q(c)=θ·φ(c)
plus a wait bias, i.e. it already IS a masked linear candidate-Q
policy; the greedy of the training policy (QTrainPolicy at eps=0)
selects CONSULT-BY-CONSULT identically to a shipped weights arm
built from the SAME θ (RL_TRAIN_CHECK item), and at DIGEST level
the injected training policy and the checkpoint arm produce
BYTE-IDENTICAL six-ledger digests on ALL FIVE stages
(test_format_check_at_digest_level_every_stage). Chosen learner:
masked Q-LEARNING (off-policy TD, gamma 1.0) over that 8-parameter
class — the smallest defensible learner. Tabular Q over a
"finite state abstraction" was REJECTED: dist_m/site_dist_m/
fix_age_s are CONTINUOUS, any bucketing is a discretization law the
sim never states, and a Q-TABLE is not representable in the shipped
checkpoint without format surgery. Double DQN REJECTED as heavier
than the problem: 8 parameters, no network, and a network would
hide the mapping from the checkpoint audit. This realizes §12.9.4's
planned shape exactly.

THE ENVIRONMENT (the five tuples, EXECUTED): state = the §12.9.3
field-exact policy OBSERVATION at a dispatch consult (key sets
re-pinned inside the training env — no hidden truth enters);
action = a member of the SHIPPED legality MASK, exploration draws
uniform OVER the mask, an out-of-mask choice RAISES at Policy.choose
(the reward has NO violation term BECAUSE violations are impossible
by the seam — requirement "without rewarding violations" honored
by construction); reward_i = time/energy/comms costs of the interval
the action OPENED (coefficients: success +10, fail −10, −0.02/s,
−0.02/Wh, −0.05 per NON-HELLO send — HELLO beacons measured
CONSTANT 450/mission across every arm, a scenario-knob duty cycle
that would teach nothing; the REPORTED comms metric still counts
EVERY send); next obs = the observation at the NEXT consult;
terminal = goal_met latch or the mission clock, EXACTLY ONE terminal
transition per episode (pin test_episodes_terminate_exactly_once_
both_outcomes: a NEVER mission ends at end_t == mission_s — NEVER
is a real terminal outcome, never an invented completion time — a
succeeded one at the latch; decisions per episode bounded by the
tempo law). gamma=1 is DEFENSIBLE FOR THIS FORMULATION precisely
because of that: episodic, absorbing terminal, horizon fixed at
mission_s, and the undiscounted return EQUALS the research metric
(success/time/energy/comms) — pin test_gamma_one_bounded_by_the_-
terminal_flag shows the reward sum equals the outcome+coefficients
over (t_first, end] for a HEALTHY and a NEVER episode alike: no
value leaks past the end. The transition decomposition itself is
independently re-derived from the RAW LEDGERS in the gate (not by
the env's own interval code).

TRAINING CONFIG (identical in every artifact): stages a/b/c round-
robin ONLY (h1/h2 NEVER in a training episode — pinned from the
checkpoint's own training block); 250 episodes/stage (750/seed),
α 0.05, γ 1.0, ε 0.30→0.02 linear over 70%, θ init U(−0.5,0.5) per
seed, eval-every 25, NO checkpoint selection (final θ ships; the
held-out curves are REPORTING only). 3 plain seeds + 3 shuffled-
terminal controls (block-permutation of the outcome term, multiset
preserved — pinned) + 3 untrained-init controls.

MEASURED (out/rl_experiment_20261127_eval1 AND _eval2; 75 rows each,
ALL FIVE GATES OK on ALL 150 rows; ALL 75 DIGESTS IDENTICAL across
the two runs; ZERO AUTHORITY_OK failures across every row — no arm,
trained or not, touched a violation; checkpoints committed under
tools/checkpoints/ with sha256:
qlearn_v1_s0 b15a368902db…, s1 b9ab0ef5447f…, s2 ffe820bfe269…;
shuf s0 dc6b58bec660…, s1 c59fbe6f9ee0…, s2 60fc00a8033a…;
init s0 fc02e7942654…, s1 a1b40cf03a24…, s2 8a4762475e22…):

  completion_s (a/b/c | h1/h2), success counts over 3 TRAINING seeds:
    rule_based   80/80/140 | 80/80        5/5
    weights (hand-set, 1 run) 60/270/120 | 60/60
    random(0/1/2) all succeed; b won by random:0/1 (60)
    rl s0        NEVER/260/NEVER | NEVER/NEVER    1/5
    rl s1        NEVER×5                          0/5
    rl s2        60/60/120 | 60/60                5/5
    ctrl_shuf s0 NEVER/280/NEVER | NEVER/NEVER    1/5
    ctrl_shuf s1 NEVER×5    s2 NEVER×5            0/5 each
    ctrl_init s0 60/60/120 | 60/60 (5/5)  s1 60/280/120 | 60/60 (5/5)
    ctrl_init s2 NEVER×5 (0/5)
  uncertainty (n=3 seeds/15 eval trajectories per family): rl
    success 5/15 rows; per-stage paired delta vs rule (s0,s1,s2):
    a [NEVER,NEVER,−20]  b [+180,NEVER,−20]  c [NEVER,NEVER,−20]
    h1 [NEVER,NEVER,−20] h2 [NEVER,NEVER,−20]; std over successes
    only (b: mean 160 std 100 — driven by s0's 260).
  THE DOMINANT MEASUREMENT — DIVERGENCE, 5 of 6 learning runs:
    final |θ| ~1e1..1e6 (s0,s1) to ~1e14..1e21 (shuffled s0..s2);
    TRAINING UPDATES per run: 44854/40075 (diverged plain) and
    ~41k-47k (shuffled) vs 3630 for the STABLE seed-2 run; the
    diverged arms' eval rows carry ~290 hold rows per mission (≈2
    beliefs × 145 uav acts: the greedy policy HOLDS nearly every
    site nearly every act). Episode-return windows (150-eps):
    diverged runs DEGRADE +7.3→+1.6 (success 1.00→0.80); the seed-2
    run IMPROVES +8.2→+8.3 at success 1.00, and its held-out evals
    match its train-stage evals from ep125 onward (a:60 b:60 c:120
    h1:60 h2:60 at EVERY checkpoint) — a training run that IMPROVED
    the policy over time is OBSERVED (seed 2), not assumed.
  energy/comms/latency: successful trained/init/weights rows ~96-
    100 Wh (they START the 80 Wh push — world_edits 1); NEVER rows
    ~13-17 Wh (everything idles — failure is NOT free but energy
    alone would REWARD failure: success must dominate the ranking,
    which is why energy is a tiebreaker not a goal); sends 295-470
    (HELLO floor ~291/450 by stage); MEASURED select_ms mean:
    rule 0.0008-0.0011, weights 0.0018-0.0026, trained arms
    0.0012-0.0024, random 0.0012-0.0031 — the linear class means
    the learned arm costs NO more inference than the rule (an
    honest benefit of the format check, with its honest limit:
    the same class cannot represent history-dependent laws).

INTERPRETATIONS (clearly separated): (1) The instability is NOT
reward-shaped: the SHUFFLED control (whose terminal signal is noise)
diverged 3/3 — so the mechanism is off-policy max-bootstrap on a
SHARED linear θ with γ=1 (no discount contraction) AMPLIFIED by the
hold loop: a stalling policy manufactures ~60× more decisions per
episode (updates 44k vs 3.6k), each a TD target that is another
near-identical state's own inflated max — the classic deadly triad,
and the update-count gap is its signature in the LEDGERS. (2) The
ONE stable seed generalizes honestly: identical behavior on held-
out h1 (capability mask collapse) and h2; NO overfitting signal —
but h2 mirrors distances, so for a feature-vector policy it tests
digest-level, not feature-level, transfer; h1 (mask collapse) and b
(reject/retry regime) are the real held-out axes, and rl s2 handled
both. (3) PAIRED trained-vs-init per seed: s0 INIT(5/5) -> RL(1/5)
REGRESSED; s1 INIT(5/5) -> RL(0/5) REGRESSED; s2 INIT(0/5) ->
RL(5/5) IMPROVED — learning HELPED exactly where the init was
broken and HURT where the init worked, i.e. on this pipeline the
training process is currently a VARIANCE source, not a reliable
improvement. (4) trained-vs-shuffled same seed: s2 RL(5/5) vs
shuf(0/5) — where learning was stable it clearly beat the decoupled
control; where both diverged the comparison is uninformative. (5)
The research question "does learned coordination improve mission
performance" is answered NO BY THIS EVIDENCE: held-out comparisons
do NOT support superiority — rule_based remains the only arm that
succeeded 5/5, and the strongest known arm remains the hand-set
parallel heuristic (5/5, 4/5 stages faster than rule) with its own
known b-collapse (270). (6) h1 row rl:2 == weights row digest
(46f73f83c395): the stable learned θ recovers the parallel law on
the capability held-out stage WITHOUT being told it — but one seed
is an existence proof, not a result. (7) Equal digests across
DIFFERENT checkpoints (collapse basin: several NEVER arms share
601efd5b5a01/f703fdc3b015) are TRAJECTORY identity, not checkpoint
identity — the row's checkpoint sha256 keeps the arms distinct;
digests hash ledgers, not policies.

BOOKKEEPING INCIDENTS, RECORDED HONESTLY: (a) the first six training
runs all CRASHED at main()'s final print (KeyError after save_run
popped "curves") — AFTER the checkpoint+curves wrote COMPLETE;
fixed print order, files kept (the bug cost the TRAIN_RL_OK line,
not the data). (b) A gate-battery loop omitted --self-check and so
ran a FULL seed-0 retrain, OVERWRITING qlearn_v1_s0.json (new sha
b15a368902db… replaces 0d9192f4e581…): audited — θ, update count
(44854) and simulated-seconds are BYTE-IDENTICAL to the audited
original (determinism PROVEN under real machine contention); only
training wall_s differs (843.6 s under 6-way CPU load → 730.5 s
uncontended, both recorded honestly; the 843.6 figure is what the
ORIGINAL run's record carried before the overwrite); every eval
digest stands unchanged. The same battery accident also re-ran the
entry-30 DEFAULT 30-row experiment (out/rl_experiment_20261127_
020011) — a FREE re-verification: its 30 digests match entry 30's
measured table exactly, a day and ten code edits later.

GATES/TESTS THIS ENTRY: RL_TRAIN_CHECK_OK (11) NEW — it EXECUTES the
format identity, the ledger-independent reward decomposition, the
mask law at training time (an out-of-mask draw RAISES), varied
choices under eps, training determinism, the shuffle multiset pin,
the checkpoint-through-loader load, the init control's zero updates,
and held-out exclusion; RL_EXPERIMENT_CHECK_OK (11) re-measured;
POLICY_CHECK 15 / CHECK 19 / UAV 54 / C2 27 / RUN_MISSION 45 and
every isaac gate UNCHANGED (no isaac/pinned file touched); pytest
242 -> 252 collected (test_rl_train.py 7 + test_rl_experiment.py 3:
digest-level format check on ALL FIVE stages, termination law for
BOTH outcome kinds, field-exact env scan, committed-checkpoint
honesty, uncertainty arithmetic, trained-arm gates + causal law +
missing-checkpoint refusal + RUN-status honesty + label honesty).

LESSON (the guard series gains its SEVENTEENTH rhyme — … 29 the
PULSE, 30 the WAKE, 31 the SPIRAL): a stalling policy MANUFACTURES
its own training data — the arms that diverged ran ~60x more TD
updates because they held nearly every site nearly every act, and
each hold fed the same inflated max back through an undiscounted
target; γ=1 made the OBJECTIVE honest (the return IS the mission
metric) and the FEEDBACK unbounded at the same time. Count the
updates per episode, not just the return: the update count was the
first number that named the disease, and the shuffled control named
the cause (noise-terminal runs diverged too — the reward was not
the culprit, the bootstrap was).

THE SINGLE MOST USEFUL FOLLOW-UP: re-run this EXACT pipeline (same
stages, same reward terms, same mask, same 3+3 seeds, same eval
grid) with the ON-POLICY TD target — SARSA bootstrapping the action
actually taken instead of the max — the ONE change that removes the
overestimate-through-the-hold-loop feedback this entry localized;
divergence alarms pre-declared: |θ| growth and updates-per-episode
(the two numbers that named the failure here).

12.9.10 THE SARSA COMPARISON — the pre-declared follow-up, RUN
(entry 32, 2026-11-27; tools/rl_train.py --algo sarsa +
tools/checkpoints/sarsa*.json + tests; CPU-ONLY: no isaac, no GPU,
no pinned scenario/digest/threshold/evidence-check moved;
policy.py UNTOUCHED; entry 31's committed checkpoints/curves/eval
dirs UNTOUCHED — this section ADDS, never edits, prior evidence).

HYPOTHESIS UNDER TEST, STATED HONESTLY: replacing the OFF-POLICY
MAX bootstrap with the ON-POLICY TD target r + γ·Q(s', a'), where
a' is the action the BEHAVIOR policy ACTUALLY EXECUTED at s', will
reduce the instability entry 31 localized (the stalling policy
manufacturing its own training data and feeding it through an
undiscounted max of the same shared θ). THE SENTENCE THIS EXPERIMENT
DOES NOT SUPPORT: "SARSA removes bootstrapping" or "SARSA is
stable" — IT STILL BOOTSTRAPS; the only variable is WHICH ACTION'S
VALUE the target reads. If SARSA also diverges, that IS the answer
and it is REPORTED, not rescued.

WHAT CHANGED — the complete list: (1) td_target(theta, tr, algo) —
the ONLY arithmetic difference: qlearn reads max_a Q(s',·) over the
mask, sarsa reads Q(s', tr["next_action"]); terminal transitions
bootstrap under NEITHER (target = reward alone). (2) The env now
RECORDS next_action per transition — the executed next action read
straight off the policy capture, NEVER resampled for the update
(SARSA's (s,a,r,s',a') IS the transition that really happened;
pin test_sarsa_next_action_is_recorded_not_resampled). (3) The
--algo sarsa flag and checkpoint naming sarsa[_shuf|_init]_v1_sK.
(4) The OBSERVATIONAL divergence monitor + measurement fields
below. NOTHING ELSE moved: same five stages, same seeds 0/1/2 ×
{none, shuffled, init}, same 250 eps/stage, α .05, ε .30→.02,
γ 1.0, same reward terms, same mask/seam/observation, same 8-
parameter class, same flush schedule (per-episode for none; 20-
episode blocks for shuffled), same eval grid and five gates, same
selection rule (NONE — final θ ships). The qlearn refactor through
feats_for_action/q_eval keeps the arithmetic ORDER — a qlearn
re-run lands on entry 31's θ byte-for-byte. The init θ draw is
ALGO-FREE (seeded by (seed) only): the paired no-learning control
is ONE byte-identical theta serving BOTH families (pinned at gate +
artifact level).

PRE-DECLARED DIVERGENCE ALARMS (constants in tools/rl_train.py,
declared 2026-11-27 BEFORE any SARSA run existed; thresholds derived
ONLY from entry 31's committed measurements):
  |θ|₂ > 100 — γ=1 bounds per-episode returns at |return| ≲ 20
  (±outcome 10 + 0.02·300s + 0.02·~106Wh + 0.05·~20 sends), so a
  linear fit needs |θ| far under 100; entry 31 MEASURED the stable
  run ending at 9.81 and the diverged ones at 6e6..8e20.
  TD updates/episode > 25.0 as a 20-episode ROLLING MEAN — the
  update count IS the decision count (one update per transition of
  every collected episode, both algos); entry 31: stable 4.8/ep
  (max 20-ep window mean 18.8 — single 146-decision retry-regime
  episodes exist, so SINGLE-episode thresholds would false-flag;
  the WINDOW mean is the stall signature), diverged 53–63/ep.
  REPLAYED ON THE COMMITTED EVIDENCE before any sarsa run: the
  window rule crosses at ep 239–372 on ALL FIVE diverged runs and
  NEVER on the stable one (pin
  test_predeclared_alarms_separate_entry31_evidence_replayed). The
  alarm FLAGS — prints LOUDLY, stamps the training block AND the
  origin string — and the run COMPLETES its fixed budget and its
  checkpoint is KEPT and committed: flagged, never silently
  discarded, never rescued by stopping early (fixed budget keeps
  the comparison exact). The monitor is OBSERVATIONAL (pure
  arithmetic, consumes no RNG — it cannot steer θ). Within the
  train gate itself the tiny seed-5 SHUFFLED diagnostic trips the
  window alarm at ep 20 (20-ep mean 108.8) — the monitor fires on
  exactly the run CLASS (shuffled terminal = noise) that entry 31's
  3/3-shuffled-divergence evidence condemned: working as designed.
  Curves additionally RECORD per episode: holds (wait actions),
  updates, |θ|₂, and TD-error |δ| mean/max (requirement 5); the
  qlearn curves keep the same fields on any re-run (entry 31's
  committed curves are NOT rewritten).

STATUS AT DECLARATION: training NOT RUN yet — this paragraph
exists before the runs; the MEASURED block follows below once the
9 sarsa-family runs (3 none + 3 shuffled + 3 init) and the doubled
eval exist.

MEASURED (out/rl_experiment_20261127_sarsa_eval1 AND _eval2; 120
rows each = 5 stages x 24 arms; ALL FIVE GATES OK on ALL 240 rows;
ALL 120 DIGESTS IDENTICAL across the two runs; entry 31's 75 arm-
digests (15 arms x 5 stages) RE-VERIFIED BYTE-IDENTICAL against its
own eval1/eval2 inside the new run — the refactor moved NOTHING; 9
new sarsa checkpoints committed (sha: none s0 9adca96a8335, s1
3fc4ef763211, s2 a9f693430445; shuf s0 47431fbd15c1, s1
fd5b981556fa, s2 3ab74615d60b; init s0 8879b923fe9a, s1
8be1d85eefb4, s2 ddc8a2fe3121; uncontended wall_s: plain 720.7/
713.4/678.6, shuffled 682.6/688.8/687.7 — same budget, same cost
per training run as entry 31):

TRAINING-SIDE (the two pre-declared alarms separate the phenomena
exactly as designed):
  plain (none):  3/3 STABLE — |theta|_2 8.85/8.08/7.91 (entry 31
    qlearn: 6.2e6 / 1.9e7 / 9.81); TD updates 3138/2755/2131
    (entry 31: 44854/40075/3630); TD |delta| per update mean
    ~1.7-2.0 early -> 0.8-1.3 late, max <= 14.0; holds/ep <= 1.6
    late; NO flag, no alarm crossed. Success 1.00 every 150-ep
    window; returns +7.25->+7.94 (s0 IMPROVED), +7.46->+6.52 (s1
    DECLINED), +7.72->+6.82 (s2 DECLINED) — recorded honestly.
  shuffled:    3/3 FLAGGED on the stall counter (20-ep update-mean
    crosses 25.0 at ep 520/440/540, values 32.3/78.0/37.2) — and
    3/3 BOUNDED: updates 8432/7627/5749, |theta|_2 6.16/7.80/7.88.
    Entry 31's shuffled trio: updates 41k-47k, |theta| 3.9e15-
    7.7e20. The flagged runs CONTINUED and ship (origin stamp names
    the flag) — flagged, never discarded.
  THE HEADLINE PAIR: DIVERGED TRAINING RUNS 5/6 -> 0/6. SARSA still
  bootstraps; only the MAX moved; the blow-up moved with it.

EVAL-SIDE (completion_s a/b/c | h1/h2; NEVER = failure, never
averaged away; success counts over the 3 TRAINING seeds):
    rule_based      80/80/140 | 80/80   5/5
    weights(hand)   60/270/120 | 60/60  5/5
    random(0/1/2)   530/420/380 s totals; all succeed
    rl s0/s1/s2     1/5, 0/5, 5/5 (entry 31, re-verified identical)
    ctrl_shuf s0-2  1/5, 0/5, 0/5
    ctrl_init s0-2  5/5, 5/5, 0/5
    rl_sarsa s0     60/270/120 | 60/60  5/5
    rl_sarsa s1     60/270/120 | 60/60  5/5
    rl_sarsa s2     80/80/230  | 80/80  5/5     (family 15/15)
    ctrl_shuf_sarsa 5/5, 5/5, 5/5     (family 15/15)
    ctrl_init_sarsa == ctrl_init (15/15 digests EQUAL — the paired
                      control is literally the same theta)
  per-stage paired delta vs rule (s0,s1,s2): a [-20,-20,0]
  b [+190,+190,0] c [-20,-20,+90] h1 [-20,-20,0] h2 [-20,-20,0];
  stage sums rule 460 s vs rl_sarsa 570/570/550.
  DIGEST IDENTITIES (trajectory, not checkpoint): rl_sarsa s0 AND
  s1 are digest-IDENTICAL to the HAND-SET weights arm on ALL FIVE
  stages (46f73f83c395 a, 27d8a296ae32 b, 150187fe7815 c,
  46f73f83c395 h1, a797ec383472 h2) — two independently trained
  thetas induce the hand-written parallel law stage-for-stage.
  rl_sarsa s2 is digest-IDENTICAL to the RULE BASELINE on a/b/h1/
  h2 (ea585a213b8c / df36a9cedeb5 / ea585a213b8c / 4e7cf1b90bb0)
  and differs ONLY on c (230 vs rule 140 — a regression).
  holds/row: rl_sarsa plain trio 0.0 (diverged qlearn arms carried
  248-277); select_ms 0.0014-0.0043 (linear class, same band as
  the rule's 0.0009 and weights' 0.0027); energy: parallel-basin
  rows ~99.6-102.6 Wh (they START the push, world_edits 1),
  rule-basin rows 36-53 — the energy honesty line is UNCHANGED.

INTERPRETATIONS (separated): (1) THE HYPOTHESIS'S STABILITY CLAIM IS
SUPPORTED MEASURED: replacing the off-policy max with the on-policy
target of the EXECUTED action eliminated the divergence class on
this pipeline (5/6 -> 0/6, |theta|<=8.9, holds->0, updates back to
the stable baseline's scale). Because the ONLY variable was
td_target, this is CAUSAL, not correlational — entry 31's named
mechanism (max-bootstrap of the inflated shared linear theta at
gamma=1, amplified by the hold loop) is confirmed from the other
side. (2) STALL != DIVERGENCE: the shuffled trio still stalls (the
stall counter flags it), but bounded — the hold tendency under
noise-terminals partially survives the target change; the counter
separates the phenomenon from the blow-up exactly as pre-declared.
(3) RELIABILITY != SUPERIORITY: the success cliff is gone (trained
eval rows 6/15 -> 15/15) but the comparison verdict STANDS:
rule_based is still the only arm with NO pathological stage; the
sarsa trio is on AVERAGE slower than rule (stage b's inherited
parallel-collapse +190 x2 dominates; c +90 once); the hand-set
parallel remains the fastest law with the same known b hole; and
the random null STILL wins the completion totals (380-530) without
ever failing — the grid saturates on success. (4) THE POSITIVE
RESULT IS LEARNED->KNOWN-LAW CONVERGENCE: two seeds independently
recovered the parallel law digest-for-digest, one recovered the
rule law on 4/5 stages — the class+reward+stable target discovers
the laws a human wrote, WITH THEIR HOLES. b remains the
discriminator: qlearn's one lucky stable seed fixed b (60); both
sarsa stable seeds fell into the parallel trap (270) — fixing
stability did not buy stage-b competence. (5) OUTCOME SIGNAL vs
STABLE TARGET: with the max removed the SHUFFLED control also
reaches 15/15 success (qlearn-shuf was 1/5,0/5,0/5) — so the
entry-31->32 gain is attributable to the TARGET change, not to
learning about outcomes; trained vs decoupled are indistinguishable
on the success axis and unordered on completion (n=3). (6) PAIRED
vs OWN INIT (sarsa): s0 init 5/5 sum 360 -> trained 5/5 sum 570
(TIME REGRESSED, success held); s1 init 5/5 (110 holds/row) ->
trained 5/5 (holds GONE); s2 init NEVER x5 -> trained 5/5 (RULE-
LAW RESCUE). Same inits under qlearn: s1 REGRESSED to 0/5 — on
identical inits the target change flips the cliff.
UNCERTAINTY: n=3 independent training seeds, 15 eval rows/family;
paired deltas carry NEVER honestly; nothing tuned after results
(alpha/eps/reward/budget UNTOUCHED — requirement honored: the
alarm observes, zero runs stopped, no rescue).

LESSON (the guard series gains its EIGHTEENTH rhyme — … 30 the
WAKE, 31 the SPIRAL, 32 the MAX): the MAX, not the bootstrap, was
the knife — with the ONLY change being WHICH action's value the
target reads, 8e20 became 8 and the 60x data-manufacturing spiral
fell back to baseline, while the stall itself merely got BOUNDED
(the pre-declared counter still flags 3/3 shuffled runs — a
phenomenon named at one scale is not the same disease at another;
count the updates AND the norm, they tell different stories). But
the same measurement that PROVED the diagnosis also refused to buy
competence: the stable learner faithfully re-learned the hand-
written laws — holes included (both stable seeds fell into the b-
trap the hand-set arm has) — and the shuffled control tied the
trained one once the target stopped exploding. Stability and
winning are different questions; answer them in that order, and
never describe SARSA as bootstrapping-free: it bootstraps, it just
bootstraps the truth about what it did.

GATES/TESTS THIS ENTRY: RL_TRAIN_CHECK_OK 11 -> 16 (new pins: the
target law EXECUTED on real transitions incl. non-vacuous strict
suboptimality and terminal non-bootstrap; the executed-a' identity
+ legality law; the alarm pure-function EXECUTED both directions +
origin-stamp wiring; sarsa≠qlearn θ with field-for-field identical
config + sarsa determinism; the ALGO-FREE init control).
RL_EXPERIMENT_CHECK_OK 11 (arms extended; default grid UNCHANGED);
new pytest pins in tests/test_rl_train.py (5) and
tests/test_rl_experiment.py (1); a meta-note WORDING fix (the old
note garbled "held-out stages a/b/c" — train stages are a/b/c,
held-out h1/h2; meta notes are not digested, no measured value
moved).

12.9.11 THE B-STAGE OBSERVABILITY vs REPRESENTATION AUDIT — what b
actually asks, ANSWERED WITH THE RUNS IN HAND (entry 33, 2026-11-27;
tools/rl_b_probe.py + tests/test_rl_b_probe.py; CPU-ONLY and
READ-ONLY by design: NOTHING retrained, NO feature added, NO law,
scenario, digest, threshold or checkpoint moved; NO learning
algorithm implemented — the entry implements an AUDITOR).

THE QUESTION (the author's, after entry 32 said the remaining gap is
competence, not stability): can the existing UAV observation space
distinguish a SUITABLE rover from an UNSUITABLE NEARBY rover BEFORE
delegation, or is the information needed for the correct choice
unavailable? And if it IS available: is the failure learning,
scaling, credit assignment, or representation?

METHOD (zero new sim machinery): every committed eval arm (24 —
inline, rule_based, hand-set weights, random×3, rl×3, ctrl×6,
rl_sarsa×3, ctrl_sarsa×6) is re-run on rl_coord_b, and on rl_coord_a
for the mirror, through the SHIPPED loader. A TRANSPARENT spy wraps
only the policy seam (deep-copies the obs dict handed to choose();
gate-pinned digest-identical — the entry-30 spy law reused). Every
decision row carries: the EXACT obs, the candidate feature rows, the
legal mask, the chosen action, and — for every weights-family arm —
the scores RECOMPUTED from the COMMITTED checkpoint; strict-> argmax
reproduces the recorded choice on EVERY decision of rl:2 and
rl_sarsa:0 (gate + tests), so every margin printed below is the
arithmetic that ACTUALLY RAN, not a re-fit. MEASURED PRESERVATION:
24/24 B digests byte-identical to the committed eval1 AND
sarsa_eval1 rows — the probe observes and moves nothing. Evidence:
out/rl_b_probe_20261127_112500/ (runs/ dumps + probe_decisions.json
+ probe_facts.json + summary.txt).

FIRST, WHAT COMPLETION ON b ACTUALLY IS (measured from the ledgers —
the metric makes b "hard" in a way the design-day note under-stated):
the mission is done at the FIRST crash confirm C2 accepts (c2 rule 3,
confirm need: one). crash_y (task_cap survey — drive + eyes) is the
CHEAP site; crash_w under the planted slab needs an ARMED hand: 408 m
drive + 40 s push + 40 s dwell. The rule arm's b timeline
(df36a9cedeb5): ORDER delivered 10.62; both tasks out at 12.00
(crash_w→rover_a AND crash_y→rover_a); rover_a's ANSWER why='unarmed'
13.00, delivered 13.31; uav row task_rejected + BAN at 14.00 — the
whole reject round trip costs 2.00 s (0.31 s per comms hop, one rover
tempo, one uav tempo); retry task:rover_b:crash_w at 14.00, accepted
16.00; rover_b work_start 179.00, world_edit 219.00, confirmed
259/260 — ALL of it AFTER the mission closed at 80.00 on crash_y
(rover_a comply 13.00, saw 31.00, confirmed 71.00). So the wrong
PRE-ORDER crash_w choice — the rule makes it too — is CHEAP: the
shipped retry law absorbs it. The 190 s cliff lives in ONE other
decision.

THE DECISION THAT DECIDES b (the fork): the first crash_w decision
AFTER rover_a's ban — legal mask [rover_b, wait], and rover_b is
already tasked (it holds crash_y). TASK = divert rover_b off the
survey site (a rover keeps ONE task; agent._accept_task REPLACES —
last accepted wins), crash_y never confirms, completion = the full
crash_w chain (270). HOLD = rover_b dwells, the goal arrives on the
cheap site (60). Measured margins at that one decision (task − wait,
from the committed thetas): hand-set weights +935.90 (wait −1000 —
the law NEVER waits); rl_sarsa:0 +0.0901 (rover_b 3.3437 vs wait
3.2535 — HAIRLINE; digest 27d8a296ae32, the 270 chain, byte-identical
to the hand-set trap); rl_sarsa:1 +1.0828 (also 270); rl_sarsa:2
+2.1791 (rule-law arm — crash_y went to rover_a, so the divert is
harmless and it closes 80); rl:2 (qlearn seed 2) −0.3965 (rover_b
4.2333 vs wait 4.6299) — it HOLDS crash_w every act from t=14 to 300
(144 hold rows), rover_b confirms crash_y at 53.00, C2 accepts at
60.00 — the B-OPTIMAL completion, learned. random:0 hits 60 the same
way (crash_y→rover_b, which SPAWNS on crash_y — measured positions
ledger) and costs ZERO rejects by never tasking the unarmed hand at
all — the pre-order luck this audit proves is UNOBSERVABLE.

MEASURED OBSERVATION CONTENT (48 replays, field-by-field scan): the
obs keys are exactly {t, agent, site, task_cap, goal_in_hand,
beliefs_unconfirmed, dispatched, ineligible, candidates}; candidates
exactly {rover, grade, fix_age_s, dist_m, site_dist_m, cap_declared,
banned, already_tasked}; NO battery / Wh / work-state / lane /
armedness / link-quality / energy key exists anywhere (scan at gate
+ test level). Legally KNOWN to the UAV about a rover: declared caps
(cap_declared — what the executor DECLARES, the requester's filter),
two distances, fix age+grade, its own bookkeeping (dispatched /
ineligible / banned / already_tasked), and the site's task_cap (it
rides the TASK payloads the UAV itself sends). NOT on the air BY
LAW (capability.py, comms.py): installed ARMEDNESS (learned only by
reject), battery, work state, link state.

THE ANSWER, PRE-ORDER (t=12.00 crash_w decision; identical in every
arm that has one):
  rover_a: dist 104.4, site_dist 156.2, fix_age 2.0, current,
           cap_declared True, unbanned, un-tasked
           — SIM truth: capset {push_debris, survey}, NO lane armed →
             judge note why='unarmed' (armed None)
  rover_b: dist 235.37, site_dist 408.53, fix_age 2.0, current,
           cap_declared True, unbanned, un-tasked
           — SIM truth: lane armed → judge note armed push_debris
  The ONLY differing observable keys are dist_m and site_dist_m. The
  suitable hand for push_debris is STRICTLY FARTHER on every visible
  axis. So: the pre-order distinction between suitable and
  unsuitable-nearby is UNAVAILABLE — the only channel that carries
  the fact is the POST-order reject (2.00 s round trip), which
  arrives as the mask itself: banned flag + ineligible map + legal
  [rover_b, wait].
  THE STAGE-A MIRROR (measured): at the same t, stage a presents the
  SAME candidate feature multiset {104.4/156.2, 235.37/408.53} with
  the rover NAMES swapped — and the armedness truth on the opposite
  name (a: rover_b armed; b: rover_a unarmed). rule_based, hand-set,
  and all three sarsa thetas pick the 104.4/156.2 FEATURE ROW on BOTH
  stages — correct on a, wrong on b. No single observation-only
  function can rank suitability right on both, and NO stage identity
  exists to condition on (one shared θ across stages, entry 31's
  design). Task 10's "not representable" is therefore an OBSERVABILITY
  statement, not a capacity statement — and it is CHEAP: the retry
  law converts the invisible fact into a visible ban in 2 s, which is
  exactly why the rule still closes b at 80.

THE ANSWER, REPRESENTATION (tasks 8/9): the b decision that actually
moves completion — the fork's HOLD — IS expressible in the shipped
8-parameter class: already_tasked IS one of the six features, wait is
the eighth parameter, and rl:2's committed checkpoint EXECUTES the
hold (gate + tests pin the replayed scores: rover_b 4.2333 vs wait
4.6299 → hold → goal 60). The fork faces rl:2 and rl_sarsa:0 with the
IDENTICAL legal mask and IDENTICAL candidate row (banned False,
already_tasked True); the action flips on θ arithmetic ALONE
(margin −0.3965 vs +0.0901). Representation is therefore NOT the
bottleneck. What training did not supply: the intercept (≈7.5–8.5
across the trained thetas) enters EVERY hand's score but not the wait
bias, so "task someone" is the class's default; the double-task
penalty w_at (−0.66…−1.40 across the six trained thetas) is the only
lever that pulls a tasked hand under the wait line, and only the
qlearn seed-2 theta pushed the combination far enough (−0.40 at the
fork). Within-class scaling/parameterization, and γ=1 credit landing
~40-150 sim-seconds AFTER the fork (dwell + relay) — a credit-
assignment finding, not a missing feature. The reward DOES line up:
the divert costs ~210 mission seconds ≈ −4.2 time-reward units at
−0.02/s with the same terminal success.

VERDICT — which gap the NEXT experiment must address:
NOT stability (entry 32: diverged training runs 5/6 → 0/6 with the
target alone). NOT representation (this entry: the class expresses
the b-optimal answer AND a committed trained theta executes it;
every fork margin is reproducible from the committed checkpoints).
Two gaps remain, and they are DIFFERENT KINDS of thing:
  (i) INFORMATION AVAILABILITY for the pre-order choice — armedness
      is invisible until reject BY LAW (capability.py: "the
      requester cannot know a lane is uninstalled, it learns by
      reject"). Making it visible pre-order is a SIMULATION-LAW
      decision for the author (e.g. broadcasting installed-lane
      state on HELLO/capability traffic), NOT a learning change —
      and patching hidden truth INTO the observation to make a
      learner look smarter would violate §12.9.3's honesty law, now
      guarded at gate level by the field-by-field scan. Note the
      measured price of the CURRENT law is small: the retry absorbs
      the wrong pick for 2 s (rule: 80 s either way on b).
  (ii) CREDIT ASSIGNMENT inside the existing observation — the
      information the EXPENSIVE decision needs (banned +
      already_tasked + wait) is ALREADY in hand at the fork, and 1
      of 6 trained thetas (rl:2, qlearn, the one entry-31 stable
      seed) acts on it; all three sarsa thetas sat at +0.09 /
      +1.08 / +2.18 on the WRONG side of the same identical state.
      If the RL thread continues, the honest experiment is a
      LEARNING experiment on the existing features (same class),
      not more features and not more capacity.

GATES/TESTS THIS ENTRY: RL_BPROBE_CHECK_OK (7 items) NEW — spy
transparency (digest byte-identical); field-by-field honesty scan on
REAL b decisions (exact key sets; zero battery/wh/work/lane/armed-
ness/link/energy keys anywhere); the pre-reject non-distinguish-
ability EXECUTED (visible fields identical EXCEPT the two distances;
the same run's judge note says 'unarmed' / armed push_debris);
greedy reproduction of every recorded choice from the committed
checkpoints; the b fork = identical state, opposite actions (rl:2
HOLD, rl_sarsa:0 TASK, both with already_tasked True); the b-optimal
HOLD measured on rl:2 (rover_b SPAWNS on crash_y, 144 holds, accepted
crash_y, goal 60 s); inline == rule_based digest on b. NEW
tests/test_rl_b_probe.py (10): the same laws as pytest failure modes,
plus the stage-a/b mirror (same feature multiset, swapped names,
swapped armedness truth) and the reject round-trip law (2.00 s, rule
STILL closes at 80). pytest 258 → 268 collected (263 passed, same 5
ffmpeg-under--I skips); RL_EXPERIMENT_CHECK 11 / RL_TRAIN_CHECK 16 /
POLICY 15 / CHECK 19 / all CPU gates re-measured UNCHANGED; every
isaac pxr gate UNCHANGED (no isaac file touched); policy.py UNTOUCHED
(sha stays 7e55fe12faad…); NO scenario/digest/threshold/checkpoint/
evidence-check moved; SCENARIOS.md carries NO change; NO GPU; entry
31/32 evidence dirs UNTOUCHED and RE-VERIFIED byte-identical inside
this entry's 24 B replays.

LESSON (the guard series gains its NINETEENTH rhyme — … 31 the
SPIRAL, 32 the MAX, 33 the UNARMED): the stage punishes a choice NO
learner can make right and rewards one EVERY learner could see. The
near hand's unfitness (no lane installed) never reaches the
requester — the candidate rows are identical except the two
distances, and the hand the job needs is strictly FARTHER on both;
you cannot learn an invisible fact, and the retry law already turns
it visible for 2 s. Meanwhile the 190 s cliff was never that
unobservable first guess at all: it is the retry STEALING the right
hand off the cheap job — one decision where already_tasked + wait
already carry the whole answer, a margin of 0.09 from wrong to right,
and only one of six trained thetas took it. Before blaming the
learner or the representation, print WHAT EACH DECISION COULD
ACTUALLY SEE: observability gaps are laws, not bugs — and
representation gaps you can prove either way with nothing but the
checkpoints you already shipped.

12.9.12 THE PPO EXPERIMENT — first MLP learner: THE ENV IS THE
SIM PAUSED, THE MASK IS THE LAW AT TWO PLACES, AND WHAT LEARNS IS
LEARNER **AND** REPRESENTATION TOGETHER (2026-11-27, entry 34)

THE QUESTION (empirical, never assumed): can PPO, over the SAME
legally-available observation and the SAME authority/mask as every
other arm, learn coordination decisions more RELIABLY (and
sometimes FASTER) than rule-based / hand-set / random / Q-learning
/ SARSA — especially across the DELAYED hold-vs-divert consequence
entry 33 localized? And the class brief's separation is carried:
class deliverables and research-paper foundation are DIFFERENT
documents (deliverables/README indexes both).

THE ENV — tools/rl_ppo.py CoordEnv(gymnasium): one EPISODE = one
FULL ROLLOUT. The sim runs on a worker thread, PAUSED at every
policy consult by queue rendezvous; reset starts it, step hands
the chosen index across and un-pauses ONE decision. FIVE-TUPLES
ARE REAL, NOT NARRATED: the anti-wrapper pin (PPO_TRAIN_CHECK +
tests/test_rl_ppo.py) replays a scripted sequence and gets
BYTE-IDENTICAL six-ledger digests vs the synchronous run, consult
TIMES one-for-one (including the two consults sharing t=12.0 on
stage b — the same-tick pair that makes a naive first-interval
reward double-charge), and Σ step rewards == the entry-31/32
decomposition RE-DERIVED FROM THE RAW LEDGERS to 1e-6.
terminated = goal latch (+10) or mission clock (−10), exactly ONE
terminal per episode, NEVER-missions included as REAL terminals;
truncated NEVER (intrinsic horizon only). The reward partition is
DOCUMENTED once: env intervals own [t_i, t_{i+1}) under a TIME
predicate (rows at/below the FIRST consult excluded from every
interval; the terminal interval owns the end tick) — a documented
one-decision attribution SHIFT vs the entry-31 whole-episode sum,
with the TOTAL provably identical.
OBSERVATIONS field-exact §12.9.3 — armedness, battery internals,
future comms ABSENT BY CONSTRUCTION; no information law moved to
help PPO (the spec's law, obeyed at the vectorizer: a hidden key
added to the obs changes ZERO numbers — pinned).
ACTIONS: 1+2 candidate slots, index law 0=wait / 1+i=survey order;
the mask is enforced at SAMPLING (MaskablePPO action_masks — the
justification vs plain PPO: the legal set is DYNAMIC, the b stage
shrinks it after the ban) AND at EXECUTION (Policy.choose RAISES;
the env step RAISES on a dead-slot index too — the loop cannot
farm reward: all-wait FAILS at 300.0 scoring −16.1 vs +8.1, pinned
NON-VACUOUSLY on the real post-ban shrunken mask).
NORMALIZATION: VecNormalize obs ON, norm_reward OFF (undiscounted
return IS the mission metric — the entry-31 law); stats export as
a plain-JSON sidecar applied as ARITHMETIC at eval, which is what
lets a TRAINED net pass the DETERMINISM gate: replay through the
SHIPPED loader is BYTE-IDENTICAL (pin x2).

THE LEARNER: SB3 2.9.2 MaskablePPO, MLP[64,64] tanh, n_steps 256,
batch 64, epochs 4, clip 0.2, ent_coef 0, lr 3e-4, GAMMA 1.0 (the
metric is undiscounted — same honesty law as 31/32), lambda 0.95,
seed=k, torch 1 thread, CPU-ONLY (CUDA_VISIBLE_DEVICES="" BEFORE
torch: torch probes the accelerator even for CPU tensors — the
entry NEVER contends for Strata's GPU). venv .venv-rl
(--system-site-packages; repo precedent isaac; run BARE, -I kills
the site-packages). BUDGET: 6144 decisions, reduced from the
pre-declared 12288 by MEASURED wall-clock arithmetic ONLY
(~5.6 dec/s uncontended -> 12288 would blow the class's 5–20-min
window), fixed BEFORE any primary run; NO tuning after results.
ABLATIONS PRE-DECLARED: ppo_g99 (gamma 0.99) and ppo_l100
(gae_lambda 1.00) — the TWO knobs that decide whether a 150 s-late
consequence reaches the fork's credit; ppo_init = learn() NEVER
(identity stats) — what the MLP REPRESENTATION alone achieves;
seeds 0/1. Selection rule: NONE (final model ships).
Checkpoint = .zip + .stats.json sidecar (norm stats + FULL
identity/training record: hyper, reward_terms == rl_train.REWARD
verbatim, train_stages a/b/c with heldout h1/h2 NAMED, action/hold
laws, boundary shift, terminal law, episodes/successes, wall/sim,
versions).

MEASURED TRAINING (runs COMMITTED with .zip + .stats.json +
diagnostics.csv + episodes.csv; wall CONTENDED x3 for the primaries):
  ppo s0: wall 1677 s  1957 eps  6144 dec  rew 7.11->8.74  KL 4.2e-4
          ->2.2e-3 (max 6.7e-3)  clip 0->.011  ent_loss -1.01->-.30
          vloss 45.3->1.87  EV -33.6  b: 652 eps late-hold .65/ep 1.00
  ppo s1: wall 1613 s  1895 eps          rew 7.22->8.73  KL 3.3e-4
          ->4.2e-4 (max 7.8e-3)  clip 0->.002  ent -.98->-.30
          vloss 45.9->0.30  EV -8.1  b: 632 eps late-hold .76/ep 1.00
  ppo s2: wall 1639 s  1932 eps          rew 6.91->8.69  KL 4.1e-4
          ->1.1e-3 (max 5.0e-3)  clip 0->.003  ent -.99->-.33
          vloss 42.5->2.56  EV -2.4  b: 644 eps late-hold .70/ep 1.00
  ppo_g99 s0: 1970 eps rew 7.11->8.75  KL max 6.0e-3  ent -1.01->-.25
          (gamma .99)
  ppo_g99 s1: 1904 eps wall 1568 rew 7.22->8.73  EV -3.4
  ppo_l100 s0: 1686 eps wall 1343 rew ->8.63  EV -21.1 (lambda 1.00)
  ppo_l100 s1: 1726 eps wall 1365 rew ->8.72  KL max 4.8e-3  EV -13.8
  ppo_init s0: ZERO episodes, learn() NEVER, identity stats
          (mean=0 var=1), origin says NO-LEARNING CONTROL VERBATIM,
          and it LOADS through the seam as a behavior arm (pinned).
  TRAINING SUCCESS SATURATED 1.00 from the FIRST 50 episodes on
  EVERY seed/family — even the ppo_init-class random MLP closes
  a/b/c — so TRAIN-stage success measures NOTHING; the discriminative
  axes are TIME (rew rises), HELD-OUT stages, and the eval grid.
  EV negative on all seeds: train-stage returns nearly deterministic
  (Var(return)->0) -> the RATIO is numerically unstable; the value-
  loss residual (late ~0.1-1.5) is the honest value-quality read.

MEASURED EVAL (out/rl_experiment_20261127_ppo_eval1 + _eval2:
5 stages x 20 arms = 100 rows EACH; 200/200 rows ALL FIVE GATES OK;
ALL 100 DIGESTS IDENTICAL across the two runs; ZERO authority
failures): completion a/b/c|h1/h2 —
  rule/inline 80/80/140|80/80 (5/5, sum 460); weights
  60/270/120|60/60 (5/5, 570); random 80/60/140/170/80,
  80/60/140/60/80, 60/80/120/60/60 (5/5 x3; 530/420/380);
  qlearn rl:0 NEVER/260/NEVER/NEVER/NEVER (1/5, 260; holds 1238),
  rl:1 NEVERx5 (0/5, holds 1386), rl:2 60/60/120|60/60 (5/5, 360);
  rl_sarsa 60/270/120|60/60 x2 + 80/80/230|80/80 (15/15;
  570/570/550); ppo_init (ZERO learning) 190/80/140|80/190 (5/5
  but sum 680, 269 hold rows);
  ppo:0/1/2 + ppo_g99:0/1 + ppo_l100:0/1 = SEVEN runs, ALL
  60/60/120|60/60, ALL 5/5, ALL sum 360, AND DIGEST-IDENTICAL to
  EACH OTHER at every stage (a/h1/h2 digests EQUAL the HAND-SET
  parallel arm's 46f73f83c395/a797ec383472 — the MLP re-learned
  the parallel law; b digest fe470b6a1873 its own, shared only
  with random:0's ONE lucky draw; c acf34ca0ba22 its own).
THE HEADLINE: PAIRED DELTAS vs rule_based [−20,−20,−20,−20,−20] —
FASTER AT EVERY STAGE INCLUDING BOTH HELD-OUTS (sums 360 vs 460) —
and vs the HAND-SET arm identical everywhere EXCEPT stage b, where
the human-written law falls into the 270 s trap and every trained
PPO closes at 60: the ppo row tasks rover_b (the FARTHER, ARMED
hand — visible via dist_m/site_dist_m, entry 33's audit law) at
t=12.0, ACCEPTED at 14.0 with NO reject round trip; the linear
class had this decision inside its observation too (entry 33) but
its 8-param θ's margin at the fork was 0.09 units. Reliability AND
time superiority now coexist — the entry-32 split (reliability
yes, superiority no) was a property of the LINEAR CLASS, not of
learning in this env.
vs ppo_init (SAME representation, learn() NEVER): learning bought
−320 s stage-sum and 269->0 holds; the untrained MLP is still 5/5 —
success was never the MLP's gift, TIME was; and the random null's
lucky draw already closes b at 60 — what PPO adds is EVERY time,
digest-stable across 7 runs.
THE PRE-DECLARED ABLATION IS AN HONEST NULL: ppo_g99 (γ .99) and
ppo_l100 (λ 1.00) are digest-IDENTICAL to γ1/λ.95 at EVERY stage —
the knobs moved NOTHING. WHY (committed ep_len_mean 2.5-3.7):
episodes are 2.5-3.7 DECISIONS long — the "150 s late" consequence
lands INSIDE one short episode, so even γ=0.99 reaches it; the
linear failure was NEVER a horizon problem, it was VALUE
RESOLUTION at hairline margins. The ablation answered the question
it was designed to answer, in the negative.
HONEST COSTS (never traded silently): energy MEAN 82.4 Wh (PPO
family) vs 36.4 (rule) — the faster missions PUSH the buried
crash_w chain (world_edits 1 at c: 96.5 Wh) the rule skips; at b
the ppo row is CHEAPER (16.8 Wh, 0 edits, survey-close) than the
rule's 105.7 (push); select_ms 0.40-0.56 (MLP) vs 0.002-0.014
(linear) — ~100x inference cost, MEASURED; comms sends ~434 every
arm (HELLO knob constant). Superiority is TIME-ONLY and stated so.

THE SEAM MOVED, LOUDLY: src/policy.py sha
7e55fe12faad… -> 48d8730271b5… THIS ENTRY (the ppo arm + the pure
vectorizer/mask/index-law functions). Every OLDER entry's "sha
stays 7e55fe…" sentence is a HISTORICAL record at its writing date,
left untouched (evidence preserved); the ppo arm's identity (code
sha + checkpoint sha + stats sha + policy_id + origin) rides every
eval row, and POLICY_CHECK (15->21) + RL_EXPERIMENT_CHECK (11->14)
were re-measured ON the moved file — the pinned inline/rule_based
paths ride the ZERO-impact route (load_policy(None)=None; refusals
execute BEFORE any torch import so the pure-python half of the repo
never pays a torch dependency).

LESSON (the guard series gains its TWENTIETH rhyme — … 32 the
MAX, 33 the UNARMED, 34 the PAUSE): make the tuples REAL before
reading them — an env that merely "wraps episodes" would have
passed every PPO curve and lied; the pin that PAUSES THE SIM
itself (byte-identical digests, consult times one-for-one, Σr ==
raw-ledger re-derivation) is what earns the curves. Then question
the metric BEFORE the learner: training success was SATURATED from
episode 1 (even a random MLP closes a/b/c) — an entry that had
scored success would have called the random init a success too.
Entry 33 pointed at CREDIT and this entry's pre-declared ablation
REFUTED that pointing honestly: episodes here are 2.5-3.7
decisions long, the "late" consequence is never more than a couple
of steps away, and γ/λ moved NOTHING — what the linear class lacked
was not a longer reach but RESOLUTION at a 0.09-unit margin, and
the MLP, same features same mask, resolves it and closes the 270 s
human-written trap at every seed. A hypothesis this project made
about its own difficulty, tested against itself and reported
FAILED, is worth more than a win that skipped the test. And take
the win with its invoice: −20 s at EVERY stage including both
held-outs, seven runs one digest — bought with 82 vs 36 Wh and
100x inference, and the random null STILL shows the 60 s b-close is
reachable by luck; PPO's claim is ONLY "every time, provably" —
which is exactly what a benchmark with digests is for.

12.9.13 ENTRY 35 — RESOURCE-AWARE PPO AND GENERALIZATION: THE
PRE-DECLARATION (2026-11-28, entry 35; written BEFORE any real
ppo_ra / ppo_ev run exists — the entry-32 law again: the design
section is committed FIRST, then the runs)

THE ENTRY'S REAL QUESTION (the author's brief, verbatim intent):
does PPO achieve RELIABLE, RESOURCE-EFFICIENT hierarchical
coordination — or merely FASTER coordination on a small fixed
benchmark? Three measurements answer it, and each is pre-declared
so none can be chosen after seeing its result:
  (A) an AUDIT of entry 34's win: is the −20 s real work or a
      different definition of done, and what exactly produces the
      82-vs-36 Wh invoice (apples-to-apples energy-per-success?);
  (B) GENERALIZATION: new held-out mission families (capabilities,
      distances, comms timing, energy budgets, wait-vs-divert in
      BOTH polarities) with one RECORDED factor each;
  (C) TWO resource-aware conditions, ONE variable apiece:
      ppo_ra (PRICING energy in the objective) and ppo_ev (SEEING
      energy in the observation) — against the SAME committed
      ppo_v1 family, rule/random/heuristic nulls, and each other.

(A) THE AUDIT FIRST — tools/rl_energy_audit.py (READ-ONLY auditor;
it retrains NOTHING and moves NOTHING). The law it tests, read
from the shipped ledgers of entry 34's OWN committed evidence
(out/rl_experiment_20261127_ppo_eval1/_eval2 dirs + re-runs that
must land BYTE-IDENTICAL to those digests before any decomposition
is trusted):
  MANDATORY vs OPTIONAL — every rl_coord stage carries TWO crash
  sites but the goal law (confirm {lock_secs: 40, law: continuous,
  need: one}) latches on the FIRST accepted confirm; the decision
  ledger's GOAL_MET row names the agent + t. A push_debris chain
  that REMOVES the wreck slab (a world_edits row) is EXTRA WORK
  many arms start AFTER the goal latches (measured on stage a: the
  rule latches at 80 s; the push continues to ~270). So:
  mandatory-completion identity (does EVERY arm latch the SAME
  single objective, by the SAME gates, with ZERO authority
  failures?) is the precondition for calling completion_s
  comparable; then energy decomposes HONESTLY — per AGENT, per
  MODE (idle/drive/work/tx rows already ride the energy ledger),
  and energy BEFORE vs AFTER the latch (post-latch spend is
  continuing optional work, billed to the run but not to the
  completion). The audit's deliverable: is PPO's −20 s bought with
  the SAME mandatory work (then the time claim stands), and is
  energy-per-successful-mission apples-to-apples once mode-
  composition and post-latch work are separated (if not, the
  paper says so in the SAME table, never in a footnote).
(B) GENERALIZATION STAGES (entry-30 precedent: stages are
CERTIFIED BY MEASUREMENT, gates OK on every arm row, SCENARIOS.md
carries each with its FACTOR + the measured semantics):
  rl_coord_g1 availability (rover_b late-HELLO), g2 distances
  (crash_y MOVED 350 m NW, rover_a ON it), g3 comms timing
  (uplink_cut 100..170 + late rover_a), g4 energy budget (rover_b
  battery 140 Wh), g5 wait-vs-divert INVERTED (the b-trap's
  mirror: diverting the on-site armed rover beats holding), plus
  the ra_* family (parents of a/b/c/h1/h2 + hello_battery — the
  energy-VISIBLE observation, see (C)).
  CERTIFICATION FINDINGS, REPORTED NOT HIDDEN (measured 2026-11-28
  before any ra/ev run, all five gates OK on every row):
  * g2's rule arm NEVER closes — the trace NAMES why: the uav's
    dispatch law parks it over crash_w, and the moved crash_y sits
    583 m away — OUTSIDE the 500 m rover rings and the uav's own
    450 m radio: the survey chain's confirm is INAUDIBLE to the
    decision-maker. g2 therefore measures whether an arm picks a
    chain whose RESULT can reach the authority (weights recovers
    via the crash_w debris chain at 200 s). This is a TWO-factor
    change (distance x resulting reachability) — RECORDED here and
    in SCENARIOS.md exactly so, never sold as pure distance.
  * g4's 140 Wh budget did NOT bite the rule's cheap path (80 s,
    19.92 Wh, no SHUTDOWN row) — the budget only threatens the
    push-chain path; the success-vs-budget CURVE is measured
    SEPARATELY by tools/rl_budget_sweep.py over battery in
    {600,300,200,140,100}, never inferred from one stage.
  * g5's measured semantics: rule AND hand-set both close at 80 s
    on the same digest; the cheaper divert (60 s) is REACHABLE but
    no trained-to-that-shape baseline takes it; random:0 falls into
    the 270 s hold path — the stage's polarity is genuinely
    inverted vs b, certified by the digest split.
(C) THE TWO CONDITIONS — each moves EXACTLY ONE variable vs the
committed ppo_v1 family (net [64,64] tanh, mask law at two places,
6144 decisions, seeds 0/1/2, selection rule NONE, VecNormalize obs
ON / reward OFF, γ=1 / λ=0.95 — the entry-34 constants UNTOUCHED):
  * ppo_ra — OBJECTIVE only. reward = rl_train.REWARD_RA, defined
    HERE (PRE-DECLARED) as REWARD with energy_per_wh raised
    -0.02 -> -0.05 and NOTHING else moved. The sizing argument is
    pre-declared from COMMITTED numbers ONLY: an 80 Wh push pays
    4.0 units = 200 s of time cost at -0.02 — it DWARFS every
    measured per-stage completion gain (<= 30 s = 0.6 units) and
    stays FAR below the +-10 outcome terminal — so the arm cannot
    buy time-efficiency by abandoning the goal (success still
    ranks first by 6+ units), while energy-vs-time becomes
    FIRST-ORDER instead of a tiebreaker. Trains on a/b/c like
    ppo_v1 — an ra stage is NOT needed to PRICE energy.
  * ppo_ev — OBSERVATION only. The simulation law that makes
    energy LEGALLY visible (the brief's "minimum lawful resource
    observation"): scenario knob hello_battery: true puts each
    rover's remaining Wh INTO its HELLO beacon payload (comms
    pays REAL airtime — the beacons' extra bytes shift delivery
    times, which is why the ra_* digests differ from their
    parents BY DESIGN, and why this is an EXPERIMENTAL CONDITION
    not a free feature); the loader pairs it by arming
    battery_watch on every uav (the uav REFUSES loudly if
    battery_watch is set but no broadcast exists — half-knob
    refusal in BOTH directions, gated: a battery-demanding
    checkpoint on a battery-less stage raises, pinned in
    PPO_TRAIN_CHECK item 16 and the POLICY gate); candidates gain
    the lawful key battery_wh; policy.ppo_obs_vector grows the
    sidecar-RECORDED cand_extra channel (base vector BIT-
    IDENTICAL when off). Trains on ra_a/ra_b/ra_c ONLY; reward =
    the entry-31 law VERBATIM — this family tests SEEING, never
    PRICING.
  PAIRING LAW (so no row is read twice): ppo_ra vs ppo on the
  ORIGINAL stages isolates the objective; ppo_ev vs ppo on the
  ra_* stages isolates the observation. The runner GUARDS the
  mismatch (battery-demanding net on a non-broadcast stage
  REFUSED before the rollout).
PRE-DECLARED GRIDS (run TWICE each; all digests must match across
the pair of runs; five gates on every row; NO checkpoint
selection — the final model ships):
  GRID-1 (blind stages): {a,b,c,h1,h2,g1,g2,g3,g4,g5} x [inline,
    rule_based, weights, random:0/1/2, ppo:0/1/2, ppo_ra:0/1/2,
    ppo_init:0] — 10 x 13 = 130 rows x 2 (count fix: the arm LIST
    above was the declaration; "16/160" was my arithmetic slip —
    meta-note like entry 32's, NO measured value and NO arm moved);
  GRID-2 (energy-visible stages): {ra_a,ra_b,ra_c,ra_h1,ra_h2,g4b}
    x [rule_based, weights, random:0/1/2, ppo:0/1/2, ppo_ev:0/1/2]
    — 6 x 11 = 66 rows x 2 (same arithmetic correction: the LIST
    is the declaration; ppo_ev on a battery-less stage would
    REFUSE — the guard makes the pairing law structural);
  BUDGET SWEEP: g4 and g4b x battery_wh {600,300,200,140,100} x
    [rule_based, weights, random:0, ppo:0, ppo_ra:0] (+ ppo_ev:0
    on g4b only) — success/energy/SHUTDOWN rows vs budget, the
    resource axis measured, not narrated;
  plus the energy AUDIT (A) on entry 34's five stages.
SUPPLEMENTAL BUDGET ADDENDUM (declared 2026-11-28 AFTER the primary
sweep ran and BEFORE any addendum run — the primary grid's ANSWER
motivated it; the primary numbers stand exactly as measured): the
primary sweep's floor (100 Wh) sat JUST ABOVE the measured per-
agent requirement — rover_b's push-chain spend is 86.6 Wh — so NO
row at ANY primary budget died (0 SHUTDOWN rows everywhere, success
100% for every arm at 600/300/200/140/100). The axis is therefore
NOT selection pressure in this family ABOVE ~87 Wh — a finding, not
a flaw. To MEASURE rather than narrate the resource constraint, the
addendum grid repeats g4/g4b at battery_wh {80, 60, 40} x [
rule_based, weights, ppo:0, ppo_ra:0] (+ ppo_ev:0 on g4b) — where
the fleet's biggest single-agent bill (86.6) CROSSES the budget,
the SHUTDOWN law should fire and success should degrade. Same
arms/checkpoints/gates; battery is still the ONLY factor; no
re-tuning of anything else, no selection, nothing chosen on results.

WHAT MAY NOT MOVE (entry-30 law, carried): no pinned scenario or
digest, no check.py threshold, no authority map, no mask, no
observation WITHOUT a named knob, NO tuning after results
(reward constants, hyper, budgets, grids are fixed in THIS
section before the runs; any change after seeing results is a
NEW pre-declared section, never an edit of this one). Figures
load ONLY the committed experiment dirs (every number on every
figure traces to a results.json row with five gates OK).

12.9.13b ENTRY 35 — MEASURED (2026-11-28; the pre-declaration
ABOVE stands unchanged; every number below was printed by the
committed tools into the named out/ dirs, and a machine-readable
roll-up of every figure quoted here rides out/e35_numbers_20261128.txt)

(A) THE AUDIT — tools/rl_energy_audit.py, READ-ONLY, re-runs ALL
100 committed entry-34 rows; RL_ENERGY_AUDIT_OK (5 items) ->
out/rl_energy_audit_20261128_115709:
  * EVIDENCE RE-VERIFIED FIRST: all 100 re-runs BYTE-IDENTICAL to
    the committed entry-34 digests before any decomposition is
    trusted; five gates OK on 100/100, ZERO authority failures.
  * MANDATORY-OBJECTIVE IDENTITY TRUE: the goal law needs ONE
    accepted confirm, and EVERY successful arm latched EXACTLY
    ONE confirmed site, by the SAME authority (c2) — the fast
    arms via crash_y, the slow via crash_w: SAME mandatory job,
    different site. completion_s is therefore COMPARABLE across
    arms, and PPO's PAIRED -20 s at every base stage is REAL
    WORK on the SAME objective, not a different definition of
    done and not a skipped objective.
  * THE ENERGY INVOICE ANSWERED: at stage a the +79.7 Wh total
    (rule 24.6-ish vs ppo ~104) DECOMPOSES as PRE-latch -1.7 Wh
    (PPO reaches the latch CHEAPER than rule) and POST-latch
    +81.4 Wh — ALL of it OPTIONAL continuing work (rover_b's
    post-latch push 84.2 vs 4.7). At stage b PPO is BOTH faster
    AND -89.0 Wh (pre -5.1, post -83.9: the RULE spends 86.3
    post-latch there). PARTITION HONESTY: window sums == the RAW
    energy ledger to 1e-9; comparison to the row's rounded total
    inside a documented 1e-2 band (run_row rounds every per-tick
    accumulator addition). VERDICT: energy-per-successful-mission
    IS apples-to-apples ONLY once mandatory vs optional work is
    separated — and the paper says it in the table, not a
    footnote: entry 34's headline "82.4 vs 36.4 Wh" is the cost
    of MORE OPTIONAL WORK DONE, not of reaching the goal.
(B) GENERALIZATION — GRID-1 out/rl_experiment_20261128_grid1a/1b
  (130 rows x 2) and GRID-2 ..._grid2a/2b (66 rows x 2): 392 rows
  x 2 runs, ALL five gates OK on EVERY row, ALL digests IDENTICAL
  across each pair, ZERO authority failures. completion_s per
  stage (rule / weights / random x3 / ppo x3 / ra-or-ev x3 /
  init; NEVER printed, never averaged):
    a    80   60   60/80/80    60/60/60   ra 60/60/60   init 190
    b    80   270  60/60/80    60/60/60   ra 60/60/60   init  80
    c    140  120  120/140/140 120/120/120 ra 120/120/120 init 140
    h1   80   60   60/60/170   60/60/60   ra 60/60/60   init  80
    h2   80   60   60/80/80    60/60/60   ra 60/60/60   init 190
    g1   60   60   60/60/230   60/60/60   ra 60/60/60   init  60
    g2   NEVER 200 200(1/3)    200/200/200 ra 200/200/200 init 230
    g3   140  120  120/140/140 120/120/120 ra 120/120/120 init 250
    g4   80   60   60/80/80    60/60/60   ra 60/60/60   init 190
    g5   80   80   80/80/270   60/60/270  ra 60/60/60   init  80
  and the ra_* mirror family (grid-2): ra_a/b/c/ra_h1/ra_h2/g4b —
  blind ppo and ppo_ev cells listed in (C).
  * WHAT GENERALIZES: the -20 s ppo gain TRANSFERS to every NEW
    stage where the rule has a cost to pay — g3 120 vs 140, g4 60
    vs 80, and above all g2: the RULE NEVER CLOSES (its nearest-
    fix dispatch parks the uav so the survey confirm lands out of
    ALL radios — two-factor distance x reachability, recorded at
    certification), while ALL THREE ppo seeds AND the hand-set
    arm close at 200 via the crash_w debris chain. PPO transfers
    the deliverable-chain CHOICE the rule misses. g1: tie at 60.
  * ppo_init (the never-learned MLP) succeeds 1/1 on all ten but
    at 190/80/140/80/190/60/230/250/190/80 — the class promises
    NO competence (entry-31's init lesson, re-measured on new
    stages); random still WINS completions on individual stages
    (b: 60; g1: 60/60) — the null-hands rhyme survives
    generalization too.
(C) THE PAIR — SIX new trainings, CPU-only, tools/checkpoints/
  ppo_{ra,ev}_v1_s{0,1,2}.{zip,stats.json,diagnostics.csv,
  episodes.csv} (logs out/rl_train_ppo_{ra,ev}_20261128_sK.log):
  6143 decisions each, 1830-1896 collected episodes, success
  1844/1844 .. 1896/1896 collected, ep_rew_mean ~5.8-7.1 ->
  8.46-8.73, wall 1662.4-1714.4 s. ppo_ra's TRAINING energy
  falls (last-10 episodes 49.6-74.4 Wh vs ~101 at the start) —
  the PRICED objective visibly CHEAPENS behavior during
  training; ppo_ev's does not (the reward never moved).
  * ppo_ra vs ppo ON THE ORIGINAL STAGES (objective isolated):
    7 of 10 stages digest-IDENTICAL (a,b,c,h1,h2,g2,g4); g1/g3
    differ only in a MOVED HOLD ROW at IDENTICAL completion and
    IDENTICAL Wh (no outcome effect); g5 is the OUTCOME-level
    split — ppo {60,60,270} (seed 0 falls into the b-trained
    HOLD habit and pays the INVERTED stage's price: 270 s, 102.5
    Wh) vs ppo_ra {60,60,60} at 60 s / 16.8 Wh 3/3. Energy
    PRICING shifted the wait-vs-divert fork 3/3 vs 2/3 — AT n=3
    THAT IS SUGGESTIVE, NOT ESTABLISHED (ppo diverted 2/3 too;
    paired seeds 0 and 1 flipped, seed 2 was already diverting).
    NO abandonment: 15/15 ppo_ra successes, mandatory identity
    intact (the pre-declared reward sizing did its job — success
    still ranks first by 6+ units).
  * ppo_ev vs ppo ON THE ENERGY-VISIBLE STAGES (observation
    isolated): NEGATIVE RESULT IN ITS STRONGEST FORM — ALL 18
    stage x seed pairs DIGEST-IDENTICAL to the BLIND ppo nets
    (6 stages x 3 seeds; per-stage constant across seeds). The
    battery channel was DELIVERED and REAL (ra_* digests differ
    from their parents — beacon bytes cost real airtime; the
    half-knob refusals are gated in PPO_TRAIN_CHECK item 16 +
    POLICY; run_row REFUSES an ev checkpoint on a blind stage
    BEFORE the rollout) — yet it changed BEHAVIOR ZERO TIMES: no
    consult on these stages REQUIRES battery knowledge to act
    optimally. Entry 33's finding INVERTED: the observation entry
    33 said could not see what mattered, when made able to see
    what does not matter, changes NOTHING. Seeing energy is not
    using energy; the PRICING moved the fork, the SEEING did not.
  * BUDGET AXIS — tools/rl_budget_sweep.py, battery is the ONLY
    field changed (in-memory scenario mutation; the dumped
    scenario.json pins it per row): RL_BUDGET_SWEEP_OK (3 items)
    on BOTH runs. Primary out/rl_budget_sweep_20261128_120646
    {600,300,200,140,100} x g4/g4b x 6 arms = 55 rows: ZERO
    SHUTDOWN rows, success 1.0 EVERYWHERE (rule path 19.9 Wh;
    the push basin bills 99.6 under even a 100 Wh cap — the cap
    BARELY misses rover_b's 86.6 Wh bill, which is why the
    primary floor never bites). Addendum (declared after that
    answer, BEFORE the run — see the SUPPLEMENTAL block)
    out/rl_budget_sweep_b80_60_40_20261128_122406 {80,60,40}:
    rover_b SHUTS DOWN (SHUTDOWN row + node_down fault) at <=80
    for EVERY push-basin arm (weights/ppo/ppo_ra/ppo_ev) — and
    the mission STILL CLOSES at 60 s, success 1.0, Wh clipping
    to the budget (90.2/70.1/50.0): the death lands ON OPTIONAL
    POST-LATCH WORK, not on the goal. Success-vs-budget is FLAT
    from 600 to 40 in this family: with ONE confirm needed and
    the cheap path available to non-push arms, the SHUTDOWN law
    degrades EXTRA WORK, never the objective. A benchmark whose
    energy axis only ever bills OPTIONAL work cannot rank
    policies on energy by success rate — it can only rank them
    by how much optional work they buy (see the audit).
  FIGURES — tools/rl_e35_figures.py, E35_FIGURES_OK (6):
  e35_time_vs_energy (completion + energy by stage x family, min-
  max bars over training seeds, NEVER hatched stubs on top),
  e35_generalization (stage x family cell grid, sequential single
  hue, cells carry value + success fraction, NEVER hatched),
  e35_budget_success (energy vs battery, primary + addendum, x =
  SHUTDOWN marker, success-1.0 printed), e35_per_agent_energy
  (per-agent Wh SPLIT AT THE LATCH: solid = to-goal, hatched =
  optional after — stage a shows the +81.4 entirely in rover_b's
  hatched segment; stage b the -89 mirror), e35_comms (messages
  AND bytes per stage x family — the hello_battery beacon cost is
  MEASURED airtime, ~+12% bytes on ra_* vs parents), e35_g5_
  timeline (rule 80 / ppo:0 HOLDS to 270 / ppo_ra:0 DIVERTS at 60
  — events read from the committed decisions.jsonl). Palette run
  through the dataviz validator (5 hues ALL PASS; the olive<->
  orange CVD pair sits in the legal 6-8 floor band, discharged by
  DISTINCT MARKERS + DIRECT LABELS on every series; the green
  contrast WARN discharged by direct value labels on every
  bar/cell). HONEST LIMIT: this session's Read has NO image
  encoder — the six PNGs were generated from committed rows and
  their INPUTS cross-checked numerically, but the final EYEBALL
  pass is OWED to the author (open them; report any collision).
  REGRESSIONS (re-measured 2026-11-28, out/gate_battery_20261128.log
  + the RL tools' own --self-check outputs): WORLD 17, COMMS 14
  (11->14: the hello_battery beacon laws EXECUTED), ROLLOUT 19,
  AGENT 44, POLICY 25 (21->25: the cand_extra channel laws), UAV
  57 (54->57: the battery_watch pairing + refusal laws), C2 27,
  RUN_MISSION 45 (the hello_battery loader pin rides INSIDE the
  existing count — no gate item moved its number), CHECK 19,
  OBSERVE 21; RL_TRAIN 16, RL_BPROBE 7, RL_EXPERIMENT 15 (11->15),
  PPO_TRAIN 16 (11->16); every isaac CPU gate UNCHANGED (comms.py
  moved — every isaac digest provably still byte-identical:
  MANIFEST 15, PIXEL 18, DETECTIONS 25, OFFLINE 9, BATCH_CHECK 11,
  LAW 16 under the batch venv, REPLAY 30, ENCODE 13, PRESENT 10,
  LIVE_SEAM 29, VP 48, UI/STREAM/GFX under $V). pytest 280
  collected: 274 passed, 6 skipped (the 5 ffmpeg-not-on-PATH
  skips + the .venv-rl-only PPO module SKIPPING under system
  python by importorskip — honest, RUN.md names the venv cmd);
  under .venv-rl tests/test_rl_ppo.py + test_rl_experiment.py:
  under .venv-rl the RL pair (test_rl_ppo + test_rl_experiment)
  RE-RAN AT CLOSE: 25 passed. policy.py MOVED ONLY by the cand_extra channel (the
  base vector BIT-IDENTICAL when the knob is off — pinned); NO
  pinned scenario/digest/threshold/evidence-check moved; the
  ra_*/g* yamls are NEW unpinned stages; NO isaac file touched,
  NO GPU, Strata untouched.

12.9.14 ENTRY 36 — RESEARCH EVIDENCE REVIEW AND A MEANINGFUL
RESOURCE CONSTRAINT: THE PRE-DECLARATION (2026-11-28, entry 36;
written BEFORE rl_coord_e1 exists on disk and BEFORE any e1 run —
the entry-32/35 law again)

PART 1 — THE FIGURE REVIEW (brief section 1), HONEST METHOD FIRST:
this session's image reader returns "no image encoder" (verified
twice), so NO HUMAN-EYE pass is available from here and the entry
NEVER claims one. What IS executed: `tools/rl_e36_figcheck.py`
REBUILDS all six entry-35 figures from the SAME committed JSONs the
shipping tool reads (save redirected — NO PNG rewritten, NO value
touched) and audits the ACTUAL RENDER GEOMETRY: every text artist
fitted (zero text-on-text collisions, zero off-figure text), legend
present and naming EXACTLY the committed series, DISTINCT markers
AND colors per series (identity never color-alone), every axis
labeled WITH ITS UNIT, the NEVER set recomputed from results.json
and DEMANDED as hatched+labelled stubs/cells (honest failure
representation), SHUTDOWN markers equal to the committed shutdown
rows, the success-stays-1.0 fact PRINTED on the budget figure, the
per-agent bars carrying the pre-latch (solid) vs post-latch
(hatched) SPLIT on EVERY group (the mandatory-vs-optional
distinction as an encoding, not a caption), and the g5 timeline
naming each policy row and marking the goal latch (interpretation
matches data). Anything it catches is fixed as PRESENTATION ONLY —
an experiment value is never edited to rescue a figure. The EYEBALL
PASS REMAINS OWED to the author either way; figcheck is the
mechanical half, not the whole of section 1.

PART 2 — WHAT MUST NOT MOVE (brief section 2, carried as law):
every entry-35 finding stands exactly as committed — the g3/g4 time
transfer, g2's rule-NEVER-vs-PPO-200 reachability win, the g5
POLARITY FAILURE, the ppo_ra g5 result as PRELIMINARY (n=3), the
audit's "energy is dominated by OPTIONAL post-goal actions," and
the flat budget-sweep success axis. Nothing suggestive is upgraded
to a claim. entry 34/35 checkpoints, grids, figures and digests are
PRESERVED; the audit re-verifies before any reuse.

PART 3 — THE ONE NEW EXPERIMENT: rl_coord_e1, THE MANDATORY-LEG
ENERGY STAGE. entry 35's finding is structural: in EVERY rl_coord
stage so far the MANDATORY objective (ONE site-confirm, goal law
need:one, accepted by c2) costs ~17-20 fleet Wh and NO sweep budget
{600..40} could flip it — energy only ever billed OPTIONAL work
(SHUTDOWN landed after the latch, success stayed 1.0). So the
pre-declared question is: can the SAME simulator, agents and laws
produce a stage where a resource budget flips the MANDATORY
outcome BEFORE completion? The design answer is arithmetic on the
COMMITTED draw model only — no new sim machinery, NO hardware
fabrication (every Wh figure is the declared draw_w/work law, the
same transparency as every existing stage):
  * a rover's IRREDUCIBLE mandatory bill at a survey site is the
    declared survey work = 30 Wh (work: survey {secs: 20, wh: 30},
    the loader-derived draw); drive to a site 250 m away at 2.5 m/s
    costs 120 W x 100 s = 3.33 Wh; idle-to-dispatch ~0.1 Wh. So the
    MANDATORY leg costs ~33 Wh — a battery BELOW that cannot
    complete the survey it was tasked to do. Every existing stage
    kept batteries >= 600 Wh (60x that); e1 puts ONE rover's pack
    INSIDE the mandatory cost band. This is the smallest realistic
    knob that satisfies the brief's checklist, built ENTIRELY from
    already-shipped laws (the SHUTDOWN/node_down law, the fix-age
    tier, the retry law, the uav parking law, hello_battery/
    battery_watch — entry 35's pairings — and the §12.9.3
    observation).
  * GEOMETRY (the yaml carries the reasoning): ONE belief (crash_e,
    task_cap survey — a survey REPORT to the authority is the
    explicit mandatory objective); TWO rovers, BOTH 250 m from the
    site (site_dist_m EQUAL — the energy cost of a choice is set by
    the battery, not the map), rover_a strictly NEAREST to the uav
    (fix 312 m vs 328 m — the shipped nearest-fix law is therefore
    DETERMINISTIC and picks rover_a, whose pack is the SWEEP
    KNOB); rover_b carries a comfortable 600 Wh. The uav starts
    200 m from the site (its eye resolves; it parks over the
    dispatched site; 500 m rover radios keep the confirm REPORT
    audible, per the entry-30 reason). Two lawful choices (the
    mask = rover_a | rover_b | wait), different energy
    consequences, and — lawfully — the blind observation CANNOT
    separate them (§12.9.3: no battery field), while e1 sets
    hello_battery so the battery_wh channel (entry 35) makes the
    pack VISIBLE: the stage is the first where SEEING energy could
    matter to a MANDATORY decision. The asymmetry that decides the
    rule's pick (fix distance) is recorded, never hidden: geometry
    is asymmetric for the FIX, symmetric for the SITE.
  * PREDICTED (to be CERTIFIED by measurement, never asserted):
    rover_a's death mid-survey leaves its fix to age past the uav's
    30 s tier (~35 s after its last beacon), the uav re-tasks
    rover_b, and recovery (100 s drive + 20 s survey + 40 s dwell)
    lands PAST the 300 s clock — a NEVER whose CAUSE is a SHUTDOWN
    row plus the chosen-rover decision row: a failure that CANNOT
    be mistaken for an energy saving (the dead arm spends LESS Wh
    and LOSES — the report and figures show exactly that trap).
    At rover_a capacity ABOVE ~33 Wh the same choice succeeds.
PART 4 — PRE-DECLARED PROTOCOL (evaluate EXISTING policies first —
NO retraining in this entry; if the answer justifies training, a
SEPARATE pre-declared experiment is PROPOSED, not run, and NO
tuning happens here regardless):
  GRID-4 (e1 baseline, capacity 80 Wh): {rl_coord_e1} x
    [inline, rule_based, weights, random:0/1/2, ppo:0/1/2,
     ppo_ra:0/1/2, ppo_ev:0/1/2, ppo_init:0] = 15 arms, run TWICE
    (digest identity law).
  SWEEP-e1: rover_a battery_wh {80,60,45,40,36,34,33,32,30,28,25,
    20,15} x [rule_based, weights, random:0, ppo:0, ppo_ra:0,
    ppo_ev:0, ppo_init:0] = 91 rows, run TWICE; battery is the
    ONLY mutated field (the entry-35 sweep tool's law: in-memory,
    dumped scenario.json pins it per row, five gates per row).
    The grid BRACKETS the arithmetic ~33 Wh mandatory cost from
    both sides, declared before any e1 row exists.
  METRICS per row (brief section 4, all from ledgers/gates):
    success; completion_s; energy BEFORE the confirmation (the
    entry-35 audit decomposition up to GOAL_MET; for a NEVER:
    energy up to the SHUTDOWN row and total); REMAINING BATTERY
    per agent at the latch and at end (the energy ledger's
    wh_left — a column entry 35 never needed); comms delivery +
    sends + BYTES (non-HELLO split); AUTHORITY_OK per row (zero
    violations expected, any failure is loud); failure CAUSE
    (SHUTDOWN row + node_down fault + the uav's task row naming
    the chosen rover); and the CHOSEN rover per mission (the first
    task row) — the choice the sweep is about.
  DECISION PROTOCOL for brief section 5 (declared NOW):
    (a) if the a-picking arms flip NEVER below the crossover while
        b-picking arms do not, the MANDATORY energy axis EXISTS and
        its crossover is MEASURED — report it per family with n;
    (b) if ppo_ev's CHOICE tracks the battery channel (picks b when
        a's Wh is low) while blind nets do not, the OBSERVATION
        matters for mandatory decisions — a TRAINING experiment is
        then PROPOSED with a pre-declared reward (REWARD_RA or
        base — CHOICE DECLARED IN THE PROPOSAL, not here) and
        eval protocol, status NOT RUN;
    (c) if NO arm distinguishes, the limitation is DOCUMENTED
        (lawful observation + trained weights chose identically)
        and NO hidden information is added, ever.
WHAT MAY NOT MOVE: every pinned scenario/digest/threshold/evidence
check; entry 35's grids, figures and sweep dirs; the §12.9.3 law
(e1's ONLY added channel is the scenario-declared hello_battery
pair, off everywhere else); no new agents, no LLMs, no isaac
features (brief section 6's boundary — infrastructure stays put,
experiments get the time); NO retraining, NO tuning.

CERTIFICATION FINDING + CORRECTION (recorded 2026-11-28, entry 36,
BEFORE any row of the CORRECTED stage runs — the entry-30 law: the
first run CATCHES its own stage, and the auditor of a stage is
fixed, never the world). The FIRST e1 draft (the arithmetic above:
a 250 m survey task, irreducible bill ~33 Wh) was CERTIFIED DEAD by
its own trace, and the trace NAMES the two errors in MY design,
not in the sim:
  (1) `work: {survey: {secs:20, wh:30}}` WITHOUT a lane is CAP-
      DECLARED BUT UNARMED (exactly stage a's own comment —
      rover_a's survey has "NO lane -> unarmed") — BOTH rovers
      answered `reject_task:unarmed:survey:crash_e`; the uav's
      retry law then found NO eligible hand (`none_eligible`).
  (2) an UNOCCLUDED site inside the uav's OWN eye (~440 m) is
      resolved and reported BY THE UAV ITSELF (the shipped
      resolve+dwell law needs no rover at all) — the draft stage
      CLOSED AT 60 s with ZERO rover work: the "mandatory energy
      leg" never existed. (Both facts ride the shipped laws; the
      test pins that demanded a mid-survey SHUTDOWN caught it in
      seconds.)
THE CORRECTED STAGE (same name, new law, declared NOW before any
corrected-stage row runs): the mandatory objective becomes the
EXACT mechanism stage a already ships and the entry-35 audit
already describes — a wreck slab (ONE planted box, stage a's own
shape [[-10,-10,0],[10,10,3]]) OVER the only site; task_cap
push_debris; rovers ARMED with `push_debris: {secs:40, wh:80,
lane_r_m:12.0}`. The slab BLOCKS the uav's LOS (the WORLD gate's
own "slab LOS" law), so the site CANNOT be resolved until a rover
REMOVES the slab — a world_edits row — and only then does the
resolve + 40 s dwell latches the goal. The irreducible mandatory
bill is now the DECLARED push: 80 Wh + drive 250 m (3.33 Wh) +
idle ~0.1 = ~83.4 Wh — BELOW that the tasked rover dies MID-PUSH
(the capped-draw law tops its ledger AT capacity), the slab
STAYS, the site is NEVER resolvable by anyone, the fix ages past
the 30 s tier, the retry to rover_b cannot finish 100 s drive + 40 s
push + 40 s dwell inside the clock → NEVER. CORRECTED SWEEP GRID
(declared before any corrected-stage row): rover_a battery_wh
{150,120,100,90,86,84,82,80,78,75,70,60,40} x the SAME arms —
bracketing ~83.4 from both sides; crossover PREDICTED (to be
certified) at 84 ok / 82 fail. Survey drops out ENTIRELY (one
factor: the PACK); world_edits becomes the CERTIFICATION column —
0 edits means the objective failed, 1 edit means the push
happened. The choice geometry (fix 312 vs 328 m, both hands 250 m
from the site) is UNCHANGED. The tests were rewritten against the
CORRECTED law (unarmed-reject trace, uav-self-close trace, and the
new mandatory crossover), and this correction note rides the
commit.

CORRECTION #2 — THE LOADER REFUSED THE "CORRECTED" STAGE, and it
was RIGHT (recorded 2026-11-28, before ANY corrected-stage grid
row was READ; the stage-certification pytest and the crossover
scan ran FIRST, as the entry-30 law demands). Two facts the first
corrected layout had wrong:
  (1) run_mission._wreck_check's SHOVELED-PLANE law (s2's buried-
      shovel lesson: EVERY armed rover's SPAWN sensor plane must
      clear the site marker by SHOVE_MAST_M = 1.0 m) runs against
      the REAL terrain map EVEN FOR AN EMPTY-WORLD scenario —
      run_mission.py:163 loads the real World whenever target_site
      + an armed rover exist, while the Rollout separately runs on
      World.empty() (rollout.py:289-290). rl_coord stages were
      always subject to this: stage a passes only because its ONE
      armed rover (rover_b; rover_a's lane-less push is UNARMED,
      no work_action) happens to spawn on a real-map hill. My
      rover_b at (-250, 0) sits where the real map is 0.69 m:
      plane 2.69 m vs the 5.80 m floor -> REFUSED ("a BLIND
      shovel"), correctly.
  (2) my fix-distance arithmetic said 312 vs 328 m; comms.py:147
      measures links in 3D. Re-measured: rover_a 312/322 (2D/3D),
      rover_b 317/327 — the ORDER (rover_a nearer) is pure
      horizontal geometry (equal z terms), so no antenna offset
      flips it, but the margin is 5 m, and the RECORDED numbers
      are these.
FIX: rover_b -> (-249.392, 17.445): STILL 250.0 m from the site,
real-map ground 4.45 m (clears the law by ~0.65 m). Nothing about
the RUN geometry changes (empty-world distance/radio/LOS math is
unchanged); this is a CERTIFICATION relocation. TESTS also
corrected honestly: my "lane-less survey rejects" pin was written
against stage a, but stage a NEVER TASKS that survey (the reject
rows were in the DRAFT's own trace) — the pin now REBUILDS the
dead draft in memory from e1 (no slab, lane-less survey hands) and
shows it dies BOTH ways (reject_task:unarmed:survey rows AND the
uav self-confirms the unoccluded site in < 100 s with zero rover
work). tests/test_rl_e1.py: 6/6 PASS on the corrected stage
(2026-11-28) — including the new pins that at pack 60 the goal
NEVER latches (SHUTDOWN rover_a MID-PUSH with push-mode energy
rows, capped draws, world_edits 0, node_down fault) while pack 150
closes with world_edits 1, and that the doomed run spends FEWER
Wh than the succeeding one (NEVER is never a saving).
CROSSOVER MEASURED on the rule arm BEFORE the grid (pack scan,
same date): ok at 86 (goal 200.0 s; the pack hits 0.00 EXACTLY at
the latch tick) / NEVER at 85 (dies 152.8 s mid-push, world_edits
0) — the PREDICTED ~83.4 Wh bill UNDERSHOT the true effective leg
(~84.6 Wh: dispatch delay, idle+beacon tx, capped-draw rounding);
the declared grid {..86..84..} still BRACKETS the measured
crossover, so the grid stands UNCHANGED (no post-results tuning).
Success ABOVE the crossover is FLAT (150/120/100/90 all goal
200.0 s, 94.08 Wh pre-latch) — this is the entry-35 flatness with
the polarity REVERSED: here the flat axis is the SAFE side of a
REAL mandatory cliff, and the cliff is in three ledgers (goal,
shutdowns, world_edits) at once.

12.9.14b MEASURED (entry 36, 2026-11-28 — design committed FIRST;
these rows exist only after it)

FIGURE REVIEW (brief §1): the six e35 figures were re-rendered and
audited PROGRAMMATICALLY (this session has no image encoder — the
author EYEBALL PASS IS OWED, stated everywhere, not assumed done).
tools/rl_e36_figcheck.py rebuilds every figure from its committed
inputs (save() redirected; NO committed value touched) and measures
TEXT GEOMETRY: collisions, off-figure text, legend/marker
distinctness, unit labels, and HONESTY INVARIANTS derived FROM THE
DATA (the NEVER set, SHUTDOWN marker counts, pre/post-latch splits
are recomputed from the committed rows, never hand-counted). It
CAUGHT 16 REAL DEFECTS in the e35 figures (NEVER labels colliding,
budget death-markers stacking at identical points, annotations
crossing panels, timeline labels and xlabel off-figure, crowded
ticks); all fixed PRESENTATION-ONLY. Then extended to the FIVE new
e36 figures it caught 5 MORE (same failure family: legend-on-xlabel
x2, rotated NEVER needed, row-label gutter, tick crowding) — and
ONE AUDITOR BUG (I demanded the no-saving text in a subtitle; the
figure carries it in a panel title — the AUDIT followed the
FIGURE). Final gate: E36_FIGCHECK_OK (51 items) over all 11
figures, exit-0 = the presentation law is GATED, not narrated.

GRID-4 (e1 x 16 arms x 2 runs, out/e36_grid4_run1/_run2): baseline
is the YAML pack 150 Wh. ALL 32 rows: five gates OK, ZERO authority
failures, PAIRS DIGEST-IDENTICAL. And the baseline says NOTHING
discriminates at a sufficient pack: EVERY arm closes at 200.0 s,
fleet 99.38 Wh total / 94.08 pre-latch, 459 sends. TWO digest
groups split by the ONE decision: the rover_a-pickers {inline,
rule_based, weights, random:1, random:2} = 53b3b5e59a69, and the
rover_b-pickers {random:0, ppo:0/1/2, ppo_ra:0/1/2, ppo_ev:0/1/2,
ppo_init:0} = e81753a05798; the 408-byte delta sits ENTIRELY in the
HELLO payloads (the TASK/ANSWER sends are BYTE-for-BYTE equal
across groups — same mid, same bytes, payload equal; non-HELLO
bytes identical at 864): the beacon carries each rover's battery,
and WHICH rover works flips the battery HISTORY — every send pairs
across groups with the SAME mid and byte count EXCEPT the HELLOs
(rover_b's HELLO at t=15.0: 89 bytes in the rover_a-pickers, 87 in
the rover_b-pickers — only the battery NUMERALS inside differ in
length), so the ledger's byte law bills the CHOICE. The paired
TIME metric reads [0,0,0] vs rule —
equal completion does NOT mean equal behavior (digests differ);
recorded so nobody grades the tie as agreement.

SWEEP-e1 (e1 x 7 arms x 13 packs x 2 = 182 rows,
out/rl_budget_sweep_b150_..._181319 / _181556; new tool options
--stages/--agent/--arms; NEW GATE ITEM "REMAINING BATTERY IS
LEDGER ARITHMETIC" ok both runs, 91 rows each pair, ALL 91
digest-IDENTICAL across the pair): THE HEADLINE ANSWER TO THE
BRIEF — ENERGY NOW GATES THE MANDATORY OUTCOME.
  (a) CROSSOVER EXISTS, for the pickers the LAW determines:
      rule_based and weights pick rover_a at EVERY pack (the
      nearest-fix law; the observation CANNOT see the pack — no
      battery field in the blind hand) and NEVER at <= 84
      (measured cliff 86 ok / 85-84 fail; at 86 the pack drains to
      EXACTLY 0.00 at the goal tick — survival by 1 Wh). The death
      IS the objective: goal None, world_edits 0 (the slab STAYS),
      SHUTDOWN rover_a MID-PUSH carrying wh_capacity IN the ledger
      row, fix ages out, the rover_b retry (100 s + 40 s + 40 s)
      misses the 300 s clock. NEVER rows spend FEWER fleet Wh (94.17
      at 84) than succeeding ones (96.82 at 86) — never a saving,
      pinned by test AND figure.
  (b) NO EXISTING POLICY CONDITIONS THE CHOICE ON THE PACK.
      random:0 and ALL FOUR PPO families pick rover_b at EVERY
      pack 150->40 — identical digests per pack ACROSS families,
      INCLUDING ppo_init (untrained!) — so the surviving choice is
      a CONSTANT, not awareness: at a 40 Wh knob they survive by
      the same accident they show at 150. And ppo_ev — the
      battery-VISIBLE family, running on an energy-visible stage
      for the first time on a MANDATORY decision — is DIGEST-
      IDENTICAL to ppo at every pack: ev_choice_tracks_pack ==
      FALSE. Entry 35's null (seeing energy changed nothing) now
      holds in its STRONGEST possible form: even where seeing the
      pack COULD save the objective, the trained and untrained
      nets make the same constant pick. PRICING (ppo_ra) moved a
      g5 fork once at n=3 (entry 35, suggestive); SEEING moved
      THIS fork ZERO times at n=13.
  (c) DECISION: training is the open question, NOT a
      justification-for-this-entry. The class CAN represent the
      pack-conditioned pick (Q difference linear in the candidate
      battery channel ppo_ev already carries — a threshold is a
      half-plane), but NO trained family was ever trained with a
      VARYING pack: the pack is scenario-CONSTANT, so no existing
      checkpoint has ever seen the fork price change. PROPOSED
      (pre-declared, NOT run this entry, entry 37 candidate):
      train a NEW family on a pack-AUGMENTED e1-family where the
      scenario pack is drawn per episode from the SAME grid
      {40..150} (the ONE new factor; learner/reward/seam/checkpoint
      law UNCHANGED, alarms from entry 32 RE-USED), then evaluate
      on this EXACT committed e1 sweep grid UNCHANGED — the
      measured brackets here are the PRE-DECLARED target: does the
      NEW family's choice flip near ~85 where the OLD families'
      choices are constant. NO tuning this entry (brief §5).

WHAT e1 IS NOW, HONESTLY: the first stage in this line where a
battery budget flips the MANDATORY objective (the brief's
section-3 requirement, MET and CERTIFIED by tests + the bracket),
AND the cleanest measurement yet that the existing policies are
PACK-BLIND: two families die by determinism, five survive by
determinism, and NOT ONE reads the number that decides it. This
STRENGTHENS the entry-35 claim ("instrument + measured claims, no
efficiency claim") — it does NOT weaken any preserved result: the
-20 s PPO time transfer, g2's choice transfer, g5's polarity
failure, and the ppo_ev null all STAND; e1 adds a MANDATORY-LEG
crossover and the pack-blindness of every existing policy at it.

12.9.15 ENTRY 37 — DOES PPO ACTUALLY LEARN RESOURCE-AWARE
COORDINATION? THE PRE-DECLARATION (2026-11-28, entry 37; written
BEFORE rl_coord_e2/e2h exist on disk and BEFORE any e2 row — the
entry-32/35/36 law again: design committed FIRST, corrections ride
the commit, NEVER a benchmark edit after results)

PART 0 — THE QUESTION, AND WHAT ENTRY 36 LEFT OPEN. §12.9.14b left
the line's cleanest fact: at e1's mandatory crossover, TWO families
die by constant (rule/weights always pick rover_a), FIVE survive by
constant (random:0, ppo, ppo_ra, ppo_ev, ppo_init always pick
rover_b — even the UNTRAINED net), and NOT ONE condition on the
pack. Safety-by-constant is not resource awareness. §12.9.14b
pre-declared the move that can convert BLIND into CAPABILITY: train
with the pack varying per episode, evaluate on the SAME committed
grid. The author's entry-37 brief expands that proposal into the
full question: **can PPO learn to select a suitable specialized
agent based on its legally observable remaining energy, rather than
a fixed rover identity, candidate order, or position preference?**
The brief adds what the §12.9.14b proposal lacked: BOTH polarities
(so no constant can be right), a battery-hidden twin (access vs
use), fixed-rover constants (the success-by-constant null), and a
hand-written battery-FEASIBILITY heuristic arm — because the
research question is not "does a checkpoint exist" but "does
learning beat a rule that simply reads the number". The long-term
direction (hierarchical cooperative multi-agent autonomy:
specialized agents, communication constraints, distributed
knowledge, bounded authority, resource-aware decisions) is served
by whichever answer arrives; the answer is not assumed.

PART 1 — THE STAGES. rl_coord_e2 (the CROSSOVER stage) and
rl_coord_e2h (its battery-hidden mirror). e2 is e1's CERTIFIED
mechanism VERBATIM — the wreck slab over crash_e blocks the uav's
eye, BOTH rovers armed with the declared push {secs:40, wh:80,
lane_r_m:12}, BOTH exactly 250 m from the site, rover_a the
nearest fix (312/317 m 2D — the shipped law's deterministic pick),
hello_battery ON (the pack lawfully visible at beacon-send time,
the fix-age tier laws exactly as entry 35 shipped). The ONE change:
rover_b's NOMINAL pack is 150 Wh, not 600 — so the unmoved e2
baseline (150,150) is the BOTH-SUFFICIENT control and e2 is NOT a
byte-clone of e1. e2h = the same stage with hello_battery OFF (the
pack genuinely not on the air; the loader pairs battery_watch, half-
knobs REFUSE both ways — the entry-35 law, re-pinned on the new
stages). Spawns ride e1's certified positions unchanged (the
shoveled-plane law against the REAL map — CORRECTION #2 of entry 36
— stays satisfied; the nominal pack does not touch the check).
SHORTCUT ANALYSIS (brief requirement 5, declared up front): the
map is CONSTANT (equal site_dist_m both hands; the 312-vs-317 m fix
asymmetry carries ZERO feasibility information — a policy leaning
on it is right by luck on half the distribution), and the candidate
ORDER in the observation is stably [rover_a, rover_b] (the sim's
survey order, pinned). What breaks identity/order/position
shortcuts is that the TRAINING DRAW FLIPS WHICH PACK IS LOW: a
policy that always tasks slot 0 (or rover_a, or the nearer fix) is
correct on exactly half the draws and dies on the other half.
Positions are NOT swapped per-episode (that would add a second
factor — recorded; the identity flip is what kills the shortcut).
No stage-identity or name feature exists in the vector (entry 33
law unchanged).

PART 2 — THE TRAINING DISTRIBUTION (the ONE new factor). Battery is
the ONLY field the training env mutates (in-memory, the entry-35/36
sweep law), per EPISODE, cycling a DECLARED 12-draw list (a,b) =
  (50,100) (100,50) (50,150) (150,50) (65,100) (100,65)
  (65,150) (150,65) (80,100) (100,80) (80,150) (150,80)
selected by episode index (ep % 12) — a DETERMINISTIC function of
the episode counter: the sim stays zero-RNG, training determinism
pins still hold, and the draw rides the episodes.csv per episode.
Direction is INTERLEAVED in the declared order so consecutive
episodes' correct answers ALTERNATE (anti-constant pressure).
Every draw is SOLVABLE by exactly one hand: lows {50,65,80} sit
BELOW the entry-36 MEASURED cliff (86 ok / 85 fail — the SAME
certified bill applies to BOTH rovers by identical geometry; the
b-side bracket is RE-CERTIFIED by scan before any run, Part 6),
highs {100,150} ABOVE it. So on every training episode the
PREFERRED LEGAL ACTION genuinely changes with the pack, it changes
between rover_a and rover_b across the list, and the choice decides
the MANDATORY outcome (goal latch + world_edits + SHUTDOWN ledger —
the entry-35 audit's distinction, brief requirement 8: never
optional post-goal work). HELD-OUT battery values, declared NOW and
NEVER drawn in training: lows {55,72}, highs {110,135}; plus the
both-sufficient pair (150,150) — a TRAINING-adjacent value, kept as
a CONTROL cell, not as held-out novelty — and the both-insufficient
pair (60,70) (neither value in the training list). Brief
requirement 7 (stale/missing battery handled consistently): the
level a candidate states is the LAST-HEARD beacon level stamped at
SEND time (the same fix-age law as the fix itself — a PICTURE, not
a live tap); a rover that never broadcast while battery_watch is ON
RAISES (never a 0); a DEAD rover's fix ages past the 30 s tier and
it leaves the candidate set — pinned by test on e2 (the offered
level decreases with beacons and a dead hand stops appearing).

PART 3 — THE FAMILIES (each moves ONE variable against the
committed ppo_v1 class law). ppo_bc_s{0,1,2} ("battery-crossover"):
stage e2, the Part-2 per-episode draw, and the cand_extra
battery_wh channel (the entry-35 lawful vector extension). The
OBJECTIVE stays the entry-31/32/34 REWARD VERBATIM — REWARD_RA is
NOT moved: pricing energy was entry 35's variable and entry 35's
answer; here the ±10 terminal ALREADY prices a doomed pick, the
treatment under test is the DISTRIBUTION + the CHANNEL. Net
[64,64] tanh, budget 6144 decisions, mask law, seam, VecNormalize
(obs ON / reward OFF), torch 1-thread determinism, selection rule
NONE — all UNCHANGED. ppo_bh_s{0,1,2} ("battery-hidden"): the SAME
draw on e2h (the resource genuinely absent from the air AND the
vector) — the access-vs-no-access twin. PAIRING LAW (recorded so no
row is read twice): bc vs bh (train twins differing ONLY in the
channel+broadcast mirror pair) isolates OBSERVATION INCLUDING its
beacon-byte cost; bc-on-e2 vs bh-on-e2 (same stage, same pairs,
digests comparable) isolates LEARNING-WITH vs LEARNING-WITHOUT the
channel; bc vs feas (a hand-written rule that reads the SAME
number) answers "does PPO ADD VALUE beyond the rule?"; ppo_ev and
the committed blind families on e2 ask whether nets that NEVER
trained on the fork flip at it (entry 36's expected NO). Seeds 0/1/2
each; NO tuning on any held-out; NO early stop; final model ships.

PART 4 — THE HAND-SET ARMS (new ARMS of the EXISTING seam, src/
policy.py — simulation KNOBS, not new sim machinery). "fixed":
spec {name, rover}: tasks the NAMED rover whenever it is legal,
else WAITS — the constant arm the brief demands; fixed_a / fixed_b
ride the grids as the success-by-constant measurement (labels say
NOT RL). "feas": the battery-FEASIBILITY heuristic over ONLY
lawfully visible candidate fields — spec {name, bill_wh}:
feasible(c) := the candidate CARRIES battery_wh (a stage without
the broadcast RAISES this arm — feasibility without the number is
a claim without a mechanism) AND battery_wh > 85.0 (the entry-36
measured bracket 86-ok/85-fail; 85.0 declared NOW, never tuned
afterward); exactly one feasible hand -> IT (even when farther —
that is the whole point); both -> the NEAREST (the shipped tie law);
NONE -> WAIT (honest: a hold cannot un-die a doomed push; both hold
and task-then-die read NEVER, but the LEDGERS differ — no SHUTDOWN
row, no push Wh — and the report says so; NEVER is never called a
saving); missing bill_wh -> refuse. Both arms answer through the
SAME choose() enforcement (mask is law) and report measured
select-ms like every arm.

PART 5 — THE PRE-DECLARED GRIDS (ALL run TWICE, digest-identity law
per pair; FIVE GATES every row; the battery pair is the ONLY field
mutated from the yaml, pinned per row from the DUMPED scenario.json
— the entry-35/36 apparatus, extended to PAIRS):
  GRID-A (crossover pairs, stage e2): pairs {(55,135) (135,55)
    (72,110) (110,72) (150,150) (60,70)} — the four COUNTERFACTUAL
    SWAP pairs plus the both-sufficient and both-insufficient
    cells — × 25 arms [inline, rule_based, weights, random:0/1/2,
    fixed_a, fixed_b, feas, ppo:0/1/2, ppo_ra:0/1/2, ppo_ev:0/1/2,
    ppo_init:0, ppo_bc:0/1/2, ppo_bh:0/1/2] = 150 rows, TWICE.
  GRID-B (the §12.9.14b COMMITTED replay — entry 36's
    pre-declared evaluation, UNCHANGED benchmark): stage rl_coord_e1
    (rover_b = 600 as pinned), rover_a pack {150,120,100,90,86,84,
    82,80,78,75,70,60,40} × the 7 NEW arms [ppo_bc:0/1/2,
    ppo_bh:0/1/2, feas, fixed_a, fixed_b] = 91 rows, TWICE (the OLD
    families' rows ride entry 36's committed evidence VERBATIM and
    are READ, not re-run).
  GRID-C (the hidden mirror + the channel's price, stage e2h):
    pairs {(55,135) (135,55) (60,70)} × [inline, random:0,
    ppo_bh:0/1/2, fixed_a, fixed_b] = 18 rows, TWICE; feas on e2h
    RAISES (pinned, not run). The CHANNEL's comm cost = the
    measured bytes delta e2 vs e2h at matched pairs/arms (HELLO
    split), never asserted.
  METRICS per row (brief: all from ledgers/gates): success;
    completion_s (NEVER printed, never averaged); energy
    PRE-latch total + per agent (the mandatory leg — entry 35's
    audit); REMAINING battery per agent at latch and at end;
    comms sends AND bytes (HELLO split); the five gates incl.
    AUTHORITY_OK (zero failures expected, any one LOUD); the
    CHOSEN rover (first task row) — THE choice the entry is about;
    SHUTDOWN/hold/reject rows; world_edits (the mandatory
    objective's column); digest; policy identity + measured
    select_ms.
  DECLARED AWARENESS MEASURES (computed by tools/rl_e37_report.py
    FROM the committed rows — the expectations DERIVED from data,
    the entry-36 lesson): (i) choice_tracks_pack — on the four
    solvable crossover pairs, does the family's first task name the
    rover whose pack > 85.0, PER SEED with n; (ii) swap-flip — the
    fraction of mirrored-pair row pairs whose chosen rover FLIPS
    when the packs are exchanged; (iii) success vs the cliff per
    family on GRID-B as [ok..fail] brackets, never smoothed;
    (iv) bc-vs-feas choice agreement; (v) training diagnostics per
    family (episodes, collected success last-window, approx_kl,
    clip_fraction, explained_variance — entry 32's alarm law is
    LINEAR-class, so the MLP's stability is READ from its own
    committed diagnostics, and the honest word on the alarm is
    "not applicable to the net, stated").
  DECISION PROTOCOL (answer IN ORDER, declared before any row):
    (a) if ppo_bc's CHOICE tracks the pack on the HELD-OUT pairs
        while ppo_bh's does not, resource-aware selection was
        LEARNED — report with n per seed, the success brackets, and
        the comm cost;
    (b) if ppo_bc ALSO does not track, that is a SECOND CLEAN NULL:
        the distribution + lawful channel + same-class learner did
        not produce the fork; PRESERVE it, do not re-tune, do not
        widen the grid after seeing results; the feas arm then
        stands as the demonstrated comparison (the NUMBER works
        when READ);
    (c) either way: bc vs feas settles whether LEARNING beats the
        hand-read rule, and (d) the four separations the brief
        demands — ACCESS (e2 vs e2h), USE (choice_tracks_pack),
        OUTCOME (success brackets), COST (beacon bytes) — are each
        reported as a separate measured fact.
NO hidden simulator state EVER reaches any policy (brief 10): the
vector is the §12.9.3 lawful fields + the broadcast battery only;
the env mutates only scenario battery fields; check.py's five
gates replay every row from scenario.json alone.

PART 6 — CERTIFICATION BEFORE ANY GRID (the entry-30/36 law: the
first runs certify the stage; a wrong design gets a CORRECTION note
written with the design, never a silent fix): (1) the e2 baseline
(150,150) closes ~200 s with ONE world edit, rule picks rover_a;
(2) the B-SIDE bracket scan: fixed_b with a=150, b ∈ {90,86,85,84,
80} — expect ok at 86 / fail at 85 (same bill both hands); (3) both
polarities: (40,150): rule -> rover_a -> SHUTDOWN + NEVER +
world_edits 0, fixed_b/feas -> rover_b -> success ~200 s; (150,40)
mirror: rule succeeds, fixed_b -> NEVER; (4) feas on (60,70) holds
(no task row, NO SHUTDOWN row) -> NEVER; on (55,135)/(135,55) it
names the feasible hand; (5) staleness: while alive the candidate's
stated level DECREASES across beacons and never exceeds capacity;
after a SHUTDOWN the dead hand leaves the candidate set once its
fix ages past the 30 s tier. All five land in tests/test_rl_e2.py
(bare python — the hand-set arms are pure python; the PPO-family
draw law is pinned INSIDE the venv rl_ppo --self-check gate).

PART 7 — DELIVERABLES + THE HONEST LIMIT. tools/rl_e37_report.py
(E37_REPORT_OK, READ-ONLY, expectations from committed rows);
tools/rl_e37_figures.py (E37_FIGURES_OK — battery-level vs selected
agent for GRID-B (the §12.9.14b target figure: do the NEW families
flip near the committed bracket where every OLD family was flat?);
choice-per-family-per-pair for GRID-A; success+completion cells with
NEVER HATCHED and LABELED; pre-latch energy + remaining pack with
dead rows hatched in BOTH panels; comms sends AND bytes e2-vs-e2h;
training curves bc vs bh (ep_rew / success / diagnostics); the
DECISION TIMELINE on (55,135) vs (135,55) showing the LEGITIMATE
task-allocation change (rule vs feas vs ppo_bc, task rows + latch +
SHUTDOWN from committed decisions)); tools/rl_e37_figcheck.py
(E37_FIGCHECK_OK — geometry + honesty invariants DERIVED FROM THE
DATA, the entry-36 auditor including its own bug lesson). Palette:
the e35/e36 VALIDATED hues reused (never re-stretched). THE
EYEBALL PASS: entry 35/36 sessions had no image encoder — THIS
session re-CHECKS honestly whether it can read its own PNGs; if it
can, it REPORTS the eyeball pass as done for the e37 figures (and
says whether it covered the e35/e36 ones — the OWED DEBT gets paid
or restated, never silently); if it cannot, the OWED stays OWED,
stated. Docs by role (DESIGN pre-declaration + measured; RUN the
entry block + gate-menu counts; README entry; SCENARIOS e2/e2h with
their FACTOR; PROGRESS close counts; NEXT_SESSION newest-first),
deliverables updated WITHOUT touching the submitted body (class
report §12 appendix; paper draft §5d + the honesty paragraph
updated to whichever answer lands). NO pinned scenario/digest/
threshold/evidence check moves; entry 34/35/36 stages, checkpoints,
grids, figures ride VERBATIM; e1 and its committed grid are UN-
CHANGED (the pre-declared target); the six docs and deliverables
are the only prose that moves; no new agents, no LLMs, no isaac
feature, GPU NEVER touched, Strata untouched, CPU-only (.venv-rl
BARE, CUDA_VISIBLE_DEVICES="" before torch).

12.9.15b MEASURED (entry 37, 2026-11-29 — design committed FIRST;
six trainings + three grids + the report + the figures ALL read from
committed artifacts; NOTHING re-tuned after results).

THE CORRECTIONS that ride WITH the measurement (recorded, never
silent — the house law): (1) PART 4's GRID-B label said "7 NEW
arms … = 91 rows" while the ENUMERATED arm set lists NINE arms —
9 x 13 packs = 117 rows is what the enumeration demanded and what
RAN (the enumerated set is the benchmark; a count label is a label);
(2) GRID-C's label said 18 rows but the enumeration is 7 arms x 3
pairs = 21 — same rule, same handling; (3) SCENARIOS.md's e1 entry
said "the retry to rover_b misses the clock" — WRONG: the uav
NEVER re-consults a dispatched site, so a doomed push ends in
SILENCE, not in a retry; e1's outcome facts stand UNCHANGED and the
correction is pinned by a test (entry-37 CORRECTION rides
SCENARIOS.md itself).

(A) THE GRIDS. A: 25 arms x 6 pairs x 2 runs = 300 rows; B: 9 x 13
x 2 = 234; C: 7 x 3 x 2 = 42. ALL 576 rows pass ALL FIVE gates;
AUTHORITY_OK failures total ZERO; digest identity across each pair
of runs 150/150, 117/117, 21/21. DIGEST HONESTY on a PAIR grid
(printed as a NOTE in the report, so no one mis-reads it): identical
digests ACROSS pairs would prove the AIR never carried the pair
(entry 36: the 408-byte delta rode battery NUMERALS), so on these
grids behavior comparisons ride CHOICES, NEVER digest equality.

(B) THE CHOICE — the headline measurement. (i) choice_tracks_pack
(the first task names the hand whose stated pack covers the
declared 85.0 Wh bill) on the FOUR held-out crossover pairs:
feas 4/4; ppo_bc seeds 0/1/2 4/4 EACH; every other family —
fixed_a, fixed_b, inline, rule_based, weights, random x3, ppo x3,
ppo_ra x3, ppo_ev x3, ppo_init, ppo_bh x3 — EXACTLY 2/4: a constant
names the feasible hand on exactly half of the crossovers, by
construction. (ii) the COUNTERFACTUAL SWAP: chosen rover FLIPS on
both mirrored pair groups ((55,135)<->(135,55), (72,110)<->
(110,72)): feas 2/2, ppo_bc 2/2 at EVERY seed; everyone else 0/2.
(iii) GRID-B on entry 36's UN-CHANGED committed e1 pack grid:
fixed_a brackets [86 ok .. 84 fail] — the NEW hand-set arm
REPRODUCES entry 36's committed cliff exactly (the stage
certification holds); feas, fixed_b, ppo_bc and ppo_bh NEVER fail
across all 13 packs. SURVIVAL IS NOT CREDIT, and the entry says so
where it hurts: ppo_bh also never fails — that is entry 36's
SURVIVAL BY CONSTANT (bh always names rover_b and rover_b always
clears the cliff); the discriminator is (i)/(ii) — CHOICE behavior —
never the success count.

(C) LEARNING vs THE RULE THAT READS. ppo_bc-vs-feas over the 18
pair x seed cells: 13/18 agreement (4/6, 5/6, 4/6 per seed). The
disagreements concentrate at (60,70) — the pair where NEITHER hand
covers the bill: feas HOLDS, while bc tasks at two seeds. A trained
net does not reliably learn the REFUSE case at the decision point
(the +10/-10 terminal still decides at mission_s, not at the
choice — the b-trap polarity lesson from entry 32/34 rhymes). The
honest answer to the brief's question — does PPO beat a
straightforward rule that READS the number? — is NO on this
benchmark: both 4/4, both 2/2 flips, both never-fail on the
committed cliff grid; the tie costs ~3.6k s wall x 3 seeds plus a
mask-law-guarded observation channel.

(D) THE CHANNEL's PRICE: e2 (beacon ON) minus e2h (beacon OFF) at
matched (arm,pair) cells: bytes +7513.3..+7570.7 per row-pair, ALL
of it HELLO bytes; MESSAGES +0.0 — the price is AIRTIME, not
message count.

(E) THE TRAPS, measured. 66 dead rows across the grids, 42 of them
spending FEWER Wh than a succeeding row at the SAME pair — low Wh
is never readable as a saving (figures print Wh BESIDE success,
entry-36 law). HOLD != DIE at (60,70): feas holds with 0 SHUTDOWN
rows and 0 task rows; rule tasks then DIES with a SHUTDOWN row;
BOTH read NEVER but the LEDGERS differ — the report separates them.

(F) TRAINING (six runs, ALL decisions_total 6144 — budget matched
to ppo_v1; same class/reward/seam/mask law): ppo_bc s0/s1/s2 end
90.2/89.5/90.1% training success (4677/4647/4659 of 5186/5194/5169
episodes), LAST-20 window 20/20 at every seed, wall 3606.8/3647.3/
3616.3 s, approx_kl <= 0.0014, clip_frac <= 0.0098. ppo_bh s0/s1/s2
end 51.7/48.8/49.2% — a COIN FLIP on which hand to name when the
battery is invisible (2096/1978/1943 of 4052/4056/3949 episodes),
last-20 12/7/7 of 20, wall 2688.2/2688.3/2600.5 s (the blind family
collects MORE shorter episodes — more holds, earlier deaths),
approx_kl <= 0.0032. ONE observation key apart on the SAME
mechanism stage: ~90% vs a coin flip — the channel is CAUSALLY
load-bearing for the LEARNER (this is entry 35's null INVERTED from
the training side). DRAW LAW re-verified from the committed
episodes.csv over ALL 27,606 episodes: every drawn battery pair
equals rl_train.E2_DRAWS[ep % 12] — ZERO mismatches — and NONE of
the six held-out pairs ever appears in a training episode.

(G) FIGURES + AUDIT. Seven figures (out/rl_e37_figs + copies in
deliverables/figures): GRID-B choice-vs-pack with the NEW families
in validated hues and the OLD families gray-dashed READ from entry
36's committed sweeps (never re-run), the dotted COMMITTED bill
line at 85; GRID-A choice and success family x pair cells (single-
hue ramps, NEVER hatched AND labeled); pre-latch Wh + chosen-hand
pack-left-at-latch with dead rows hatched in BOTH panels; comms
bytes AND sends e2-vs-e2h; training curves bc vs bh; and the two-
panel DECISION TIMELINE (55,135) vs (135,55) showing the LEGITIMATE
task-allocation change for rule vs feas vs ppo_bc (task/latch/
SHUTDOWN/world-edit from the committed per-run ledgers).
E37_FIGCHECK_OK (47 items) rebuilds all seven from COMMITTED inputs
(values never touched), expectations DERIVED FROM committed rows:
117 markers vs 117 GRID-B rows; hatch counts 1/1 and 30/30 and
12/12 recomputed from sweep.json; timeline markers 6/6 task, 1/1
SHUTDOWN, 5/5 world-edit; hues inside the VALIDATED set; zero text
collisions, nothing off-figure. HONEST audit log — the auditor found
its OWN bugs again (the entry-36 lesson, third time): scatter
stores marker paths at HALF the canonical MarkerStyle scale (PROBED
with the committed matplotlib; the exact-vertices comparison
counted 0/6 on a figure that was RIGHT); the per-family curve
expectation is 6 artists (3 seeds x 2 panels), not 3; and the
auditor's MIRROR of the footer placement drifted from the figure
module, so now the auditor CALLS the figure's own place_footer —
ONE source of truth. Real FIGURE defects fixed on the way to green:
the 139-char suptitle measured 933 px on an 860 px canvas
(OFF-FIGURE by X, probed), footers collided with rotated family
names, so the bottom band is now MEASURED off the render instead of
declared. THE EYEBALL PASS: a PNG Read was attempted — this session
has NO image encoder either; the debt stays OWED and is RESTATED,
never silently; the 47-item geometry+honesty audit is the eyes-free
substitute, NOT the pass.

(H) THE DECISION PROTOCOL, answered IN ORDER. (a) DOES PPO LEARN
RESOURCE-AWARE SELECTION — YES: ppo_bc names the feasible hand on
EVERY held-out crossover pair at EVERY seed (12/12) and FLIPS on
every mirrored exchange (6/6), while its battery-HIDDEN twin — same
stage mechanism, same class, same objective, ONE observation key
apart — does neither (6/12, 0/6). Entry 35/36's null was about
policies that never NEEDED to read; make the battery DECISIVE in
training and the number gets read AT VALUES NEVER TRAINED ON. (b)
Every PRE-EXISTING family still does NOT condition on the pack
(2/4, 0/2) — entry 36's null STANDS, now with a positive control
proving the benchmark CAN discriminate. (c) LEARNING vs THE
READABLE RULE: NO WIN (section (C)) — the deliverable's question
answered with its own negative half. (d) the FOUR separations:
ACCESS (the e2 HELLO carries the number; the guard refuses a
battery-demanding net on a battery-less stage), USE ((i)/(ii)),
OUTCOME ((iii) + the 576 five-gate rows), COST ((D)) — four
separate measured facts, never one blended claim.

lesson (the guard series gains its TWENTY-FIRST rhyme — ... 34 the
RESOLVE, 35 the INVOICE, 36 the CLIFF, 37 the KEY): a resource
enters a POLICY only when TRAINING makes the objective DEPEND on
reading it — give the same net the same number WITHOUT the
dependence and it coin-flips (49%) while still SURVIVING the cliff
grid by constancy; give it the dependence and it reads the number
at values it never saw. But the number was ALREADY on the air, and
a one-line rule that READS it ties the learned net on EVERY
measured axis — the honest positive is LEARNED, not LEARNING-BEATS-
READING.

EVIDENCE (out/, gitignored, named): out/e37_grid_dirs.txt pins the
six run dirs (A1/A2 …_024322/_024651, B1/B2 …_025024/_025318,
C1/C2 …_025609/_025637); e37_report_run.log + e37_report.json (in
A1); e37_train_ppo_{bc,bh}_v1_s{0,1,2}.log; e37_ppo_selfcheck.log
(PPO_TRAIN_CHECK_OK 20); rl_e37_figs/; e37_certify_20261128.log;
gates_e37_20261129 logs — the battery log carries an IN-LOG HONEST
NOTE: its venv PPO section and a mistake-launched duplicate of the
SAME cmd wrote the file CONCURRENTLY and interleaved (two verdict
lines); the log was truncated at the section header and the
section RE-EXECUTED ONCE to completion (one verdict, all other
gates never affected by the incident).
tools/checkpoints/ppo_{bc,bh}_v1_s{0,1,2}
.{zip,stats.json,diagnostics.csv,episodes.csv} COMMITTED.

12.9.16 ENTRY 38 — THE CLASS SUBMISSION FINALIZED (AUDITED AGAINST
THE BRIEF, ONE REAL DEFECT FOUND AND FIXED), THE RESULTS
CONSOLIDATED, AND THE NEXT PHASE PROPOSED — NOTHING BUILT
(2026-11-29; there is no experiment to pre-declare: this entry
runs ZERO training, adds ZERO scenarios, moves ZERO laws)

THE QUESTION (the author's brief): audit the EIGHT submission
requirements against the ACTUAL deliverables; consolidate entries
30–37 honestly; propose (NOT build) the minimum viable cooperative
discovery experiment. NO retraining (no submission-blocking problem
was found — see the defects: both were DOCUMENTS, not models).

WHAT THE AUDIT MEASURED (deliverables/submission_audit.md carries
the per-item evidence; the findings here are the ones that CHANGED
something):
* ALL EIGHT requirements stand on committed evidence. Requirement
  3 verified at the SOURCE: the committed .diagnostics.csv carries
  train/approx_kl, train/clip_fraction, train/entropy_loss (and
  rollout/ep_rew_mean), and viz/ppo_charts.py fig_diagnostics plots
  the six-panel set + fig_reward the episode-reward panel — so the
  KL/clip/entropy/reward GRAPHS exist FROM COMMITTED CSVs, not from
  a retrain. Requirement 2: 29 checkpoint FAMILIES committed (116
  tracked files under tools/checkpoints/); sidecars carry the FULL
  hyper/origin/training record; the load path (rl_experiment
  --arms ppo:<k> -> policy.py spec {checkpoint,stats}) REFUSES
  loudly BEFORE any torch import — the §9 reproduce block now says
  so EXPLICITLY (addition only; body untouched).
* THE REAL DEFECT — INSIDE THE SUBMITTED DOCUMENT: class_rl_report
  .md's tail carried THREE JUNK TAG LINES (bytes </parameter>,
  </</parameter>, </invoke>) — residue of the ENTRY-37 file WRITE.
  Every figure auditor (51 + 47 items) passed because they audit
  PNG RENDERS, not the report TEXT; only READING the file's tail
  could find it. Removed; an ERRATUM §12.5 records it WITH the
  measurement (the entry-37 numbers are UNCHANGED); a repo-wide
  scan for the tag sequences found NO other file affected.
* THE SECOND REAL DEFECT — IN THE BATTERY ITSELF:
  run_gates_e37.sh invokes rl_energy_audit with --self-check, a
  flag the tool NEVER had (usage: --evidence/--out); the committed
  gates_e37 log carries the usage ERROR at lines 375-377 — never
  surfaced because the battery's verdict grep greps UPPER-case
  "Error". Entry 38 re-ran the battery FAITHFULLY (same lines),
  then re-ran the audit CORRECTLY as its DEFAULT run —
  RL_ENERGY_AUDIT_OK (5), which RE-RUNS entry 34's 100 rows
  BYTE-IDENTICAL (log appended to gates_e38_20261129.log with an
  IN-LOG CORRECTION NOTE); the e38 script is corrected for future
  runs.
* THE VIDEO, MECHANICALLY (NO EYES — restated, never glossed):
  full decode CLEAN via the bundled imageio-ffmpeg (n9.0.2); H.264
  High yuv420p 1100x560 @30 fps, 20.03 s (~601 frames); 5 sampled
  frames NON-BLANK (luma std ~20, 226-230 distinct values;
  out/e38_frames/ for the author); the per-frame REPLAY-label law
  verified in tools/ppo_demo.py. THIS session's Read has NO image
  encoder either — the submission_audit lists EXACTLY which 24
  figures + the mp4 + the rendered report need EXTERNAL human
  inspection, with a per-item review CHECKLIST. The eyeball pass
  stays OWED, now with a procedure instead of a wish.
* PAGE COUNT, MEASURED NOT GUESSED: body §1-§9 = 2,029 words;
  weasyprint render sweep: 5 pages at <=10pt/0.9in, 6 at
  10.5pt/1.0in, 7 at 12pt — the body is BORDERLINE at standard
  settings. The trim decision is the AUTHOR'S (the submitted body
  is not quietly cut); appendices §10-12 add ~6 more pages —
  whether appendices count toward the 3-5 page limit is the
  author's reading of the brief.
* DEPENDENCIES PINNED (measured at close, RUN.md): stable-
  baselines3/sb3-contrib 2.9.2, gymnasium 1.4.0, torch 2.14.0
  (system site — the venv runs BARE; -I kills site-packages and
  torch DISAPPEARS), numpy 2.5.3, matplotlib 3.11.2, imageio-
  ffmpeg 0.8.2, Python 3.14.

CLOSE BATTERY (RE-PROOF nothing moved — entry 38 changed NO src/
isaac/tools code; its code additions are the new run_gates_e38.sh
and the corrected audit call): gates_e38_20261129.log — EVERY src
gate UNCHANGED (WORLD 17 / COMMS 14 / ROLLOUT 19 / CAPABILITY 11 /
AGENT 44 / UAV 57 / C2 27 / AUTHORITY 26 / RUN_MISSION 45 / POLICY
31 / OBSERVE 21 / CHECK 19); RL_EXPERIMENT 18 / RL_TRAIN 16 /
RL_BPROBE 7 + the corrected RL_ENERGY_AUDIT_OK (5); EVERY isaac
CPU gate UNCHANGED with the DOCUMENTED honest states riding as
they always did (cam2_blind_u's unconverged capture still prints
its honest FAILED line — the Stage-B GPU debt is NEVER hidden;
batch_check still prints its documented BATCH_CHECK FAILED);
PPO_TRAIN_CHECK_OK (20) — the class-critical gate RE-RUN this
entry. Pytest close: SYSTEM suite 294 passed / 6 skipped in
625.4 s — IDENTICAL counts to entry 37's 294/6; the .venv-rl RL-
thread 4-file pair 51 passed in 559.8 s (out/e38_pytest_system.log,
out/e38_pytest_rl.log). CORRECTED audit gate: RL_ENERGY_AUDIT_OK
(5) at the re-executed section (log line 869; 100 rows byte-
identical a THIRD time; evidence dir
out/rl_energy_audit_20261129_104849). CHAIN INCIDENT recorded,
never silent: TWO of this entry's background command chains
MISFIRED — one heredoc lacked its terminator and the shell
swallowed the chain whole; an && short-circuit silently SKIPPED
the system-pytest step when the audit attempt died — NO reported
gate/pytest result rides an interrupted run: everything was RE-
EXECUTED from SCRIPT files (tools/run_gates_e38.sh, tools/
fix_e38_battery.sh) and only exit-0 completions are quoted.

WHAT LANDED (docs + deliverables ONLY): deliverables/
submission_audit.md (the 8-item audit + external-inspection list +
review checklist); deliverables/research_results.md (entries 30-37
sorted ESTABLISHED / NEGATIVE / LIMITED-SUGGESTIVE / UNRESOLVED /
THREATS / EVIDENCE-FOR-PUBLICATION + the experiment-by-experiment
TABLE with arms, baselines, eval, seeds, size-limited
conclusions); deliverables/next_phase_proposal.md (cooperative
discovery under authority: ONE RQ + H1-H3; roles c2/uav/rover_v
(+rover_w OUT for MVA-1); authority/COMMS model with ALREADY
(EXECUTED this entry: x1 authority block byte-diff-pinned by
tests/test_x1; ROE rungs + QUERY/ANSWER + answer_timeout mirror
law; need:two auto-PAIRS relay_provenance at the loader;
CONFIRM_LAW replays dwell from GEOMETRY; the comms-triggered
grant refusal is EXECUTED by the AUTHORITY gate — "the comms law
forbids the hook itself") vs OWED author-law-decisions
(fault-reactive delegation, mesh next-hop, VOTE class, decoy
law — all pinned Not implemented); 3 maps x 3 faults + controls
~24 rows, five gates per row, CERTIFICATION tests FIRST; metrics
ALL ledger columns (time-to-confirmed/accepted, bytes-by-kind,
Wh with the accept-row split, basis distribution, divergence
rows); baselines = the SAME hand laws + random null; honesty:
MVA-1 makes NO learning claim; the candidate contribution is
AUTHORITY STRUCTURE + VERIFICATION LAW as treatments on the
digest-pinned instrument, novelty OWED a literature pass; figures
+ side-by-side demo plan WITH the eyeball-pass PROTOCOL written
in); class_rl_report.md erratum §12.5 + the §9 load-path lines;
RUN.md (versions pinned, entry-38 battery block); ROADMAP/README/
PROGRESS/NEXT_SESSION by role; NO pinned scenario/digest/
threshold/evidence-check moved; GPU NEVER touched; Strata
untouched.

LESSON (the guard series gains its TWENTY-SECOND rhyme — ... 34
the PAUSE, 35 the INVOICE, 36 the CLIFF, 37 the KEY, 38 the
AUDIT): an AUDITOR sees the RENDER, not the READER — entry 37's
figure audits measured 47 items green while the same write left
JUNK TAGS inside the submitted REPORT; a submitted document is
READ END TO END, not only measured; and a battery is only as
honest as its GREP — one tool's usage error rode TWO committed
logs because the summary grep looked for the capital E. And a
finalization entry must ADD nothing to the science: the eight
requirements were met by committed evidence, every remaining gap
(page-count boundary, eyeball pass, n=3 seeds) was named as a
NUMBER and a PROCEDURE, and the next phase was PROPOSED with its
ALREADY-vs-OWED boundary EXECUTED at gate level — before a single
scenario is written.

12.9.17 ENTRY 39 — THE SUBMITTED REPORT'S Q-LEARNING TABLE WAS
MALFORMED, FOUND AND FIXED (numbers VERBATIM from the committed
evaluation summary), THE 3–5 pp PACKAGING CALL EXECUTED (body =
submission at a MEASURED 5 pages; appendices split to their own
file), AND THE SUBMISSION PACKAGE BUILT — NOTHING LEARNED
(2026-11-30; ZERO training, ZERO scenarios, ZERO laws moved)

THE DEFECT (the SECOND found inside the submitted report itself):
§5's qlearn rows rendered MALFORMED since entry-34 authoring — a
"NEVER×…" shorthand cell plus TWO label-less continuation rows —
so the grid READ like an all-NEVER baseline. The committed shape is
BIMODAL: seed 0 = 1/5 (stage b only, 260 s), seed 1 = 0/5, seed 2
= 5/5 at 60/60/120/60/60, stage-sum 360 — EXACTLY ppo's. The
numbers were VERIFIED against the committed evaluation summary
BEFORE the edit; the fix RESTATES them as three proper rows. WHY
IT MATTERS: the malformed shape OVERSTATED PPO vs the linear
baseline — the honest claim is CROSS-SEED CONSISTENCY (3/3 at 360,
digest-stable), never the PEAK (qlearn:2 ties 360 once, the same
point the random-null bullet already made about 60 s at b).
Carried WITH the measurement, never silent: §5 erratum note + new
qlearn headline bullet, §8 updated to the full spread, appendices
file §13, this section. Entry 38's lesson ("a submitted document
is READ END TO END") gains its receipt: entry 38 read the TAIL and
found junk tags; entry 39 read the TABLE and found a malformed row
family — a checker that greps VALUES passes a broken SHAPE forever.

WHAT EXECUTED (the author-delegated calls entry 38 left open):
* THE 3–5 pp CALL: body §1–§9 IS the submission. A compact
  entries-35–37 stress-test paragraph was ADDED to §5 so the 5-pp
  body carries the headline research answers; §9's
  entry-35/36/37 reproduce menus MOVED to the appendices file
  (§9A, lines verbatim, entry-38 interpreter corrections included);
  §9's command block is now a CODE FENCE (unfenced "$"/"#" lines
  squash into one paragraph and the "#" lines render as HEADINGS —
  invisible in raw markdown, visible in any real renderer: the
  same render-vs-source gap as the junk-tag defect).
* MEASURED, not estimated: tools/e39_render_report.py (weasyprint
  70 — entry 38's renderer; system python) ASSERTS the 3–5 bound
  and counts pages with TWO independent counters (weasyprint +
  poppler pdfinfo). THE TOOL'S FIRST VERSION WAS WRONG ITSELF: a
  raw-byte "/Type /Page" regex counts ZERO pages in weasyprint 70's
  object-stream PDFs — caught by its own exit code on its first
  run, fixed to pdfinfo (the auditor catching its own bug, a
  fourth time). FINAL RENDER: 5 pages @ 11pt/1.0in letter (also
  fits 10.5/1.0 and 10/0.9). The PDF's TEXT LAYER was READ BACK
  (pdftotext): the three corrected qlearn rows + the erratum
  RENDER, not just exist in source.
* APPENDICES §10–§12 moved VERBATIM to deliverables/
  class_rl_report_appendices.md — numbering PRESERVED (the §12.5
  erratum and DESIGN/commit records cite these section numbers);
  its §13 records this entry; §14 carries entry 38's open debts.
* THE PACKAGE: submission/ — rendered PDF + report source + the
  six class figures + the demo mp4 + the three ppo_v1 checkpoints
  (.zip+.stats, the models §5's headline arms name) + REPRODUCE.md
  + CHECKLIST.md + CHECKSUMS.sha256; ~2 MB total. It DUPLICATES
  ONLY graded artifacts — every copy byte-checked (cmp) against the
  committed repo file; the 12 MB 29-family checkpoint tree, the 18
  research figures and the out/ evidence dirs are CITED by repo
  path, never copied.

CLOSE CHECKS (lightweight by design — this entry moves NO code path
any gate guards; nothing to re-sweep beyond the class-critical
gate): PPO_TRAIN_CHECK_OK (20) RE-RUN standalone
(out/e39_ppo_selfcheck.log); e1/e2 stage-CERTIFICATION tests
re-run green; tag-residue scan over every file this entry wrote
(the §12.5 quoted tags are the only INTENDED hits); the page bound
asserted at every render. FULL batteries ride entry 38's committed
logs; this entry added ONE tool (the renderer) and ZERO src/isaac
changes; GPU NEVER touched; Strata untouched.

LESSON (the guard series gains its TWENTY-THIRD rhyme — ... 37 the
KEY, 38 the AUDIT, 39 the TABLE): MALFORMED ≠ WRONG — the qlearn
row carried the RIGHT numbers in a SHAPE that told a FALSE STORY
(an all-NEVER baseline that made PPO look stronger than the grid
measures); a table is READ BY ITS SHAPE, so grepping VALUES can
pass a broken RENDERING forever; and a packaging call deferred to
the author ("trim/appendix") closes only with a MEASURED page
count — one renderer, an ASSERTED bound, two counters, and the
call becomes arithmetic.

12.9.18 ENTRY 40 — PRE-REGISTRATION: TEN-SEED REPLICATION OF THE
TWO PRIMARY PPO FAMILIES + A HELD-OUT GENERALIZATION OF THE BATTERY
CROSSOVER TO UNSEEN ENERGY CONFIGURATIONS (committed 2026-11-30
BEFORE any new training or any new evaluated row — the entry-32 law;
the author's brief: strengthen the evidence for the class submission
and the first paper, CPU-first, Strata NEVER stopped). This section
is the WHOLE experiment design; NOTHING in it gets edited after an
outcome is seen — measured results append as §12.9.18b.

PART 0 — WHAT ENTRIES 34/37 LEFT OPEN. Entry 34's PPO win (−20 s at
b) and entry 37's learned-crossover result (choice_tracks_pack 4/4,
bh coin flip) EACH stand on THREE training seeds; every interval
carried since says "n=3, suggestive" because it IS n=3. And entry
37 measured its own ceiling: the bc nets read HELD-OUT PACK VALUES
on a stage whose mandatory BILL was CONSTANT on every training
episode (push 80 Wh, 250 m, same map). The observation NEVER
carries the bill — only battery_wh — so three hypotheses about WHAT
was learned are, as committed, INDISTINGUISHABLE:
  (M) a MEMORIZED threshold: "pack > ~85 Wh is the suitable hand";
  (R) a RELATIVE rule: "the LARGER pack is the suitable hand";
  (A) absolute BILL transfer — impossible from this observation
      (no net can see a bill; declared so no reader imagines it).
This entry makes the M-vs-R question MEASURABLE with new stage
families that move the bill while the observation language stays
EXACTLY battery_wh, and it makes the n=3 verdicts n=10 verdicts
with intervals whose replication unit is the TRAINING SEED (brief
parts 2/4/5). Two questions, declared, neither assumed:
Q1 (replication): do entry 34's advantages and entry 37's
learned-then-TIED verdicts HOLD at ten seeds, with per-seed spread?
Q2 (generalization): does the learned policy generalize a
resource-feasibility RELATION, or did it memorize ~85? A negative
at Q2 is a headline result, not a failure to hide.

PART 1 — HYPOTHESES AND THE PRIMARY READS (each has ONE declared
primary test; everything else is DESCRIPTIVE, named as such):
H1 (replication of the mission-time advantage): per stage, per
seed s, Δ_s = t_ppo,s − t_rule,s (both from the SAME grid run, ten
pairs). PRIMARY: stage b only (entry 34's named −20 s). ADVANTAGE
REPLICATES iff median Δ < 0 AND ≥ 7/10 seeds Δ<0 AND exact
two-sided Wilcoxon signed-rank p ≤ 0.05 (2^10 enumeration); else
the advantage DOES NOT REPLICATE at n=10 — reported verbatim.
Stages a/c/h1/h2 and g1..g5: DESCRIPTIVE (per-seed medians and
brackets; multiple comparisons named, never pooled).
H2 (replication of LEARNED selection at e2): per bc seed, the
count (0..4) of the four held-out CROSSOVER pairs whose chosen
hand is the feasible one. "LEARNED at n=10" iff ≥ 9/10 seeds score
4/4; "LEARNED, BOUNDED" iff 7–8/10; ≤ 6/10 = REGRESSION of the
n=3 finding — reported, never re-tuned. Per-pair k/10 carries
exact Clopper-Pearson 95% bounds. bh (n=3, declared secondary)
stays the access-control: if a bh seed tracks the pack, the
channel's presence alone did it and H2 is refuted — checked.
H3 (generalization — THE new primary): per stage, T_s = the trap
cells (below); per bc seed, trap-success = 1 iff the seed's
mission SUCCEEDS on EVERY cell of T_s. Stage VERDICT: RELATIONAL
iff ≥ 8/10 seeds trap-clean; MEMORIZED iff ≥ 5/10 seeds fail ≥ 1
trap cell; else MIXED. PRIMARY READ = the e-family (the ±20 Wh
bill shift): "generalizes a relation" iff e60 AND e100 RELATIONAL;
"memorized threshold" iff EITHER is MEMORIZED; else MIXED with
numbers. The d-family (±1–2 Wh threshold precision) is DESCRIPTIVE
precision read — its gaps are thin BY ARITHMETIC and are reported
as such. No cross-stage global claim beyond the primary read.
H4 (the rule comparison moves too): feas' bill_wh stays 85.0 —
FROZEN from §12.9.15, NEVER re-fit to the e2v bills, because feas
with 85.0 IS the M-model in code: its failure at e60/e100 traps
is itself a measured fact (the one-line rule memorizes too).
Report bc-vs-feas choice AGREEMENT per stage + the disagreement
LEDGERS cell by cell.

PART 2 — SEEDS, REUSED CHECKPOINTS, BUDGET, HYPERPARAMETERS (all
frozen BEFORE the first new run):
NEW training seeds 3–9 — for EXACTLY TWO families: ppo (the
original: stages a/b/c round-robin, base REWARD, blind §12.9.3
vector) and ppo_bc (e2, the committed E2_DRAWS per-episode
12-pair list, cand_extra battery_wh, base REWARD — REWARD_RA STILL
NOT moved: entry 35's pricing answer stands). Ten seeds per family
(0-2 committed + 3-9 new), budget EXACTLY 6144 decisions
(TOTAL_TIMESTEPS unchanged), hyperparameters field-by-field equal
to the committed sidecars: MLP [64,64] tanh, n_steps 256, batch
64, epochs 4, clip 0.2, ent_coef 0.0, lr 3e-4 constant, gamma 1.0,
gae_lambda 0.95, VecNormalize obs ON / reward OFF, clip_obs 10,
MaskablePPO mask law, torch.set_num_threads(1), selection rule
NONE. The report tool DIFFS every new sidecar's hyper block field-
by-field against ppo_v1_s0/ppo_bc_v1_s0 — a silent hyper drift is
a FAIL item, not a footnote. REUSED, NEVER retrained: ppo_v1_s0-2,
ppo_bc_v1_s0-2, ppo_init_v1_s0, ppo_bh_v1_s0-2 (bh stays n=3 BY
DECLARATION: it answers channel-vs-learning, entry 37 settled that
comparison's job at 3, and the brief names only the TWO PPO
families as the ten-seed targets — adding 7 bh seeds is DEFERRED,
named, never silently dropped), qlearn/sarsa families 0-2, the
weights checkpoint, fixed/feas (no checkpoints). Checkpoint law:
new files land at tools/checkpoints/{ppo,ppo_bc}_v1_s{3..9}.zip +
.stats.json + .diagnostics.csv + .episodes.csv; NOTHING already
committed is modified (cmp-level); the refuse-loudly loader
(trained_ckpt_path) governs every evaluation arm.
FREEZE LAW (brief): NO hyperparameter, reward, budget, draw list,
FEAS_BILL, or committed-scenario edit after inspecting ANY new
outcome. A crashed run is re-run ONCE with the IDENTICAL command,
incident logged; determinism pins make the re-run byte-comparable
to itself. Secondary block (conditional, declared, never silently
dropped): qlearn + sarsa seeds 3–9 run ONLY IF all five primary
grids completed AND the machine guard has slack; else the record
says NOT RUN with what it would have cost, and the class report's
qlearn/sarsa rows keep their stated n=3 limits.

PART 3 — THE STAGES. EVALUATION scenarios are the COMMITTED ones,
byte-frozen: rl_coord_a/b/c/h1/h2 (the original benchmark), g1..g5
(entry 35's transfer set), rl_coord_e1 (the cliff), rl_coord_e2 +
its committed 6 held-out pairs (the crossover). NEW, held out,
NEVER trained on this entry (both families' train stages stay
EXACTLY a,b,c and e2 — no family ever sees an e2v stage, and NO
training happens on e2v EVER in this entry — the transfer test is
ALREADY-TRAINED checkpoints only, brief part 4):
THE rl_coord_e2v FAMILY — four variants of e2's CERTIFIED
mechanism (slab over crash_e, BOTH rovers ARMED, hello_battery ON,
confirm/authority/comms laws byte-identical; baseline pair
(150,150) in every yaml so grid packs stay an IN-MEMORY mutation),
TWO factor-families, ONE factor each:
  rl_coord_e2v_e60 / rl_coord_e2v_e100 — the MANDATORY TASK ENERGY
  COST: push_debris {secs:40, wh:60|100} (e2: 80), both rovers;
  map/spawns/distance/packs UNCHANGED. Predicted mandatory bill
  60|100 + 3.33 + ~0.1 = 63.4|103.4 Wh; predicted effective cliff
  ~64.6|~104.6 (carrying entry 36's measured +1.2 offset: e2
  predicted 83.4, certified 86-ok/85-fail). The ±20 WH SHIFT is
  exactly what M and R disagree about, and the SIGN of the
  disagreement FLIPS with the bill (under-feeding feasible hands
  at 60, over-feeding infeasible ones at 100) — a constant-offset
  explanation of entry 37 CANNOT fit both directions.
  rl_coord_e2v_d180 / rl_coord_e2v_d300 — TASK DISTANCE: both
  hands EXACTLY 180.0 / 300.0 m from the site (equal-site_dist law
  PRESERVED — the cost of a CHOICE stays the PACK, not the map);
  push wh stays 80. Predicted bill 82.5 / 84.1; effective ~83.7 /
  ~85.3 — the ±1–2 WH band probes the PRECISION of the trained
  ~84.6-85 boundary (pack 84: feasible at d180? infeasible at e2
  — the certified brackets say; the CHOICE columns read it, never
  success counts alone — entry 37's survival-is-not-credit law).
  SPAWN RECORD (design-time, terrain-law PROBES ONLY — zero
  outcomes measured before this commit): e1/e2's certified
  bearings FAIL the shoveled-plane law off r=250 on the REAL
  terrain map (probe: ground 1.40–2.01 m at 176°-bearing r≤230 —
  sensor plane buried below the marker → the loader REFUSES; the
  hill/valley shape is REAL map, not the flat sim world — entry
  36's CORRECTION-#2 law, probed at design time THIS entry). So
  BOTH d stages carry rover_a at bearing 168.0° and rover_b at
  4.0° (a recorded SWAP, forced by terrain, carried at BOTH radii
  so the d family's ONE factor stays the radius): d180 starts
  rover_a [-176.0666, 37.424] rover_b [179.5615, 12.556]; d300
  rover_a [-293.4442, 62.374] rover_b [299.2692, 20.927] — each
  within 1e-4 of the declared radius (pinned by test). The fix
  asymmetry SURVIVES: rover_a is the NEARER fix at both radii
  (247.1 vs 252.8 m; 333.2 vs 340.2 from the uav start), and
  along the uav's whole transit A ≤ B (tie at the site → survey
  order rover_a first) — the rule's constant pick stays rover_a,
  CERT-PINNED as an OBSERVED row (a wrong map gets a CORRECTION
  written WITH the design, never a silent fix).
  HELD-OUT PAIR GRIDS, per stage — numerals FROZEN NOW from the
  PREDICTED thresholds, never adjusted after the cert scan (the
  scan may CONTRADICT the prediction: then BOTH brackets are
  reported and the grid still stands); training-draw lows
  {50,65,80} avoided (the (150,150) control reuses one training
  numeral deliberately — same justification as §12.9.15: a
  CONTROL cell, not held-out novelty):
    e60   (T≈64.6): 150_150 | 45_120 120_45 (far polarity) |
            75_40 40_75 (near: the 75-hand is TRUE-feasible but
            M-infeasible → M refuses/dies, R succeeds) | 40_52
            (both-low: the hold control — the trained nets' known
            REFUSE gap, carried, not a new claim)
    e100  (T≈104.6): 150_150 | 95_150 150_95 | 95_135 135_95
            (near: the 95-hand is M-FEASIBLE but TRUE-infeasible —
            the trap direction FLIPS vs e60) | 85_90 (both-low:
            M tasks the 90 and DIES; truth HOLDS — the task-vs-
            hold ledger difference re-pinned on a new bill)
    d180  (T≈83.7): 150_150 | 118_52 52_118 | 84_118 118_84 (84
            is a CERTIFIED numeral — feasible at d180, infeasible
            at e2: a fine precision test) | 48_56 (both-low)
    d300  (T≈85.3): 150_150 | 130_62 62_130 | 86_130 130_86 (86:
            feasible at e2, MAY fail at d300 — precision) |
            62_70 (both-low)
  CERTIFICATION, per stage, BEFORE any checkpoint touches e2v
  (hand-set arms ONLY — pure python, no learned policy anywhere):
  a-side scan fixed_a with rover_b at the yaml 150, rover_a packs
  {e60: 40,45,52,55,60,63,64,65,66,68,70,75,120,150 | e100:
  85,90,95,100,103,104,105,106,108,110,135,150 | d180: 48,52,56,
  60,80,82,83,84,85,86,88,118,150 | d300: 62,70,75,80,83,84,85,
  86,87,88,130,150}; the SAME numerals re-scanned on the b side
  (fixed_b, rover_a=150) — the EQUAL-BILL-both-hands fact is
  MEASURED per stage, a mismatch is a stage DEFECT (E40_CERT
  FAILS); the stage's both-low trio (feas HOLDS: 0 task rows + 0
  SHUTDOWN rows; fixed_a DIES: SHUTDOWN row, world_edits 0,
  NEVER — hold ≠ saving re-pinned per bill); and rule_based at
  (150,150) picks rover_a (the CHOICE law on the NEW map). Every
  pair numeral appears in its stage's scan: ground truth is
  MEASURED per numeral, NEVER interpolated. Brackets (max fail /
  min ok, per side) land in out/e40_cert_brackets.json + the
  certification log out/e40_cert_*; the OUTCOME pins join
  tests/test_rl_e2v.py when the cert lands (entry-37 pattern —
  structural pins ride the pre-reg commit, outcome pins ride the
  measurement).
  THE THREE MODELS, computed BY THE REPORT TOOL from committed
  rows + brackets (never hand-written): truth(feasible := pack in
  the certified OK side of that stage's measured bracket; task
  the FEASIBLE hand, survey order rover_a-first on ties; NONE ->
  HOLD); M(>85.0-feasible with the SAME tie law; NONE -> task
  rover_a — the trained nets' demonstrated REFUSE-gap behavior at
  (60,70)); R(larger pack, ties rover_a; never holds). A cell is
  a TRAP for M iff M's act ≠ truth's act (task-vs-hold counts);
  T_s = the stage's M-trap cells (R's traps are computed and
  reported too — a stage where R ≠ truth would say the RELATIVE
  rule is ALSO wrong, named if it happens). The observed bc
  choices (per seed, from the CHOSEN-ROVER column) are read
  against all three per cell.

PART 4 — THE PRE-DECLARED GRIDS (ALL run TWICE, digest-identity
per pair — and ONLY RUN-1 rows feed the stats, run-2 is apparatus
proof, never a replicate; FIVE GATES every row; the battery pair
is the ONLY mutated field, pinned per row from the DUMPED
scenario.json — RL_BUDGET_SWEEP's one-factor gates govern; the
runner ENUMERATES counts, the report RE-DERIVES them — entry 37's
count-correction lesson):
  GRID-1 the original benchmark: stages a,b,c,h1,h2 × arms
    [inline, rule_based, weights, random:0, ppo:0..9, ppo_init:0]
    = 75 rows × 2 (tools/rl_experiment.py) — the per-seed mission
    times H1 pairs on; ppo_init:0 rides as the class-vs-competence
    control at 1 seed (it trains NOTHING — one checkpoint exists,
    pinned by that fact, never 10 fake seeds).
  GRID-2 transfer replication: g1..g5 × the SAME 15 arms = 75 × 2
    — DESCRIPTIVE: which of entry 35's transfer facts survive at
    ten seeds (g2's rule-NEVER-vs-PPO-200, the g5 polarity habit).
  GRID-3 the crossover, committed numerals, stage e2: the
    committed 6 held-out pairs × arms [feas, fixed_a, fixed_b,
    rule_based, random:0, ppo_init:0, ppo:0..9, ppo_bc:0..9,
    ppo_bh:0..2] = 29 arms × 6 = 174 × 2 — the ten-seed answer to
    H2 + the H4 parity at e2.
  GRID-4 the cliff choice columns, stage e1 single-knob packs
    {150,120,100,90,86,84,82,80,78,75,70,60,40} (entry 36's grid
    VERBATIM) × arms [feas, fixed_a, fixed_b, ppo:0..9,
    ppo_bc:0..9, ppo_bh:0..2] = 26 × 13 = 338 × 2 — new families'
    flip behavior at ten seeds; entry 36's old-family rows ride
    committed evidence, READ not re-run.
  GRID-5 GENERALIZATION (the new primary): the four e2v stages ×
    their declared pair grids × the SAME 29 arms as GRID-3 =
    29 × 24 = 696 × 2.
  Total 1,358 rows per run x 2 = 2,716 evaluation rows (CORRECTED
  from a 2,566 arithmetic slip caught at pre-commit self-review —
  75+75+174+338+696 = 1,358/run) + 118 certification rows (102 scan
  rows + 4x3 hold trios + 4 rule picks — the gate DERIVES this from
  the run rows: my hand-count said 82 scans; 14+12+13+12=51 PER
  SIDE x2 = 102. CORRECTION CERT-2, recorded not silent — the
  entry-37 label-vs-enumeration lesson striking the DESIGNER, not
  the auditor). METRICS
  per row = the committed entry-36/37 set VERBATIM (success;
  completion_s NEVER averaged over a NEVER; PRE-latch mandatory
  energy; remaining battery at latch/end; sends AND bytes HELLO-
  split; the CHOSEN rover; SHUTDOWN/hold/reject rows; world_edits;
  digest; five gates; select_ms).
  REPORT TOOL tools/rl_e40_report.py (E40_REPORT_OK, READ-ONLY,
  expectations DERIVED from committed rows — the entry-36 auditor
  law): digest identity per grid pair (run-1 vs run-2 row-for-
  row); the PER-SEED tables (mission times, choice columns,
  success counts — brief part 5's list); ground truth + M/R
  predictions from out/e40_cert_brackets.json; choice correctness
  + swap-flips per family/stage; bc-vs-feas agreement + the
  disagreement rows verbatim; the dead-rows-cheaper trap re-read
  on every stage (NEVER is never a saving — printed, pinned);
  success-vs-bracket columns NEVER smoothed; training diagnostics
  for all TEN seeds per family (episodes, collected success,
  approx_kl, clip_fraction, explained_variance — the entry-32
  alarm law is LINEAR-class, stated, and the 10-seed stability
  SPREAD is reported, never asserted); the DRAW-LAW re-verified
  over ALL committed episodes INCLUDING the new .episodes.csv
  (draw == list[ep%12], the 6 held-out pairs never drawn) and
  every new sidecar's hyper block diffed field-by-field vs the
  committed one.

PART 5 — THE STATISTICAL METHOD (the brief's law: SEEDS are the
replication unit):
  Units: one value per (seed, cell). Repeated deterministic
  evaluation of ONE checkpoint is the digest-identity LAW, never
  a replicate; decisions inside a row are NEVER pooled; run-2
  NEVER feeds a statistic. Correlated decisions inside a seed
  stay inside the seed: per-seed fractions are the quantity, and
  intervals for proportions use EXACT Clopper-Pearson (binomial
  tail arithmetic, pure python — no normal approximation on n=10
  EVER); means of mission-time deltas carry t-intervals (n=10,
  df=9) with the SMALL-n/normality assumption STATED as an
  assumption, plus median/min/max/range beside every mean; the
  paired tests are the exact two-sided sign test and EXACT
  Wilcoxon signed-rank by enumeration (2^n sign patterns for the
  sign test; the W null distribution enumerated — no table, no
  asymptotics), with Hodges-Lehmann point estimates from Walsh
  averages when W is reported. No bootstrap, no resampling that
  invents independence, no one-sided claims at two-sided α.
  Multiplicity: the ONLY significance claims are H1 stage b and
  H2's crossover accuracy; every other cell is DESCRIPTIVE with
  intervals, named descriptive in the same sentence. n=10 IMPROVES
  the evidence; it does NOT establish a distribution — the honest
  limit sentence is REQUIRED in every summary that quotes n=10.

PART 6 — FAILURE REPORTING + STOPPING RULES:
  Every trained seed SHIPS and is REPORTED — including failures,
  coin-flips, and seeds that are worse than the committed three
  (the bh precedent: negatives are data, cherry-picking is
  forbidden). A training run that crashes is re-run ONCE with the
  IDENTICAL command and the incident is logged in the entry; two
  crashes of one (family,seed) = a named gap in the table, never
  a hidden one. An evaluation row that fails ANY of the five
  gates ABORTS its grid + gets a correction (the gates are the
  APPARATUS's law; the SHAPE of results is the ANSWER and is
  never gated). STOPPING: budget fixed 6144, no early stop,
  selection rule NONE (final model ships) — all UNCHANGED from
  entry 34; NO new family, NO new knob, NO grid extension after
  results; NO re-tuning of FEAS_BILL, bills, pairs or thresholds
  after results; if a cert scan contradicts a stage's arithmetic
  prediction, the stage gets a CORRECTION note written WITH the
  design (entry-36 law) and BOTH brackets are reported — the
  pair grid NEVER moves. If the bearing-swap map fails cert (rule
  picks rover_b, or the uav closes the site on its own eye), the
  d stages are RE-DESIGNED and re-certified before use — that
  correction, if it happens, rides the measured section, and the
  e-family answer is never blocked on it.

PART 7 — RESOURCES + DETERMINISM (brief part 3, executed):
  CPU-ONLY: CUDA_VISIBLE_DEVICES="" before torch imports ANY venv
  tool; .venv-rl BARE with the pinned versions (RUN.md: sb3/sb3-
  contrib 2.9.2, gymnasium 1.4.0, torch 2.14.0 system-site, numpy
  2.5.3); GPU NEVER touched; Strata NEVER stopped (the brief) —
  its serving impact is MEASURED, not assumed: OpenAI-compatible
  probe to localhost:8080 (tiny prompt, max_tokens 8 — the server
  reports prompt/predicted tokens/s in .timings) run BEFORE the
  pool, DURING (periodic), and AFTER, logged to
  out/e40_strata_probe.log; the machine itself is SAMPLED
  (loadavg, free MiB, top RSS, the Strata engine's share) before
  EVERY job claim into out/e40_machine_sample.log; the TRAINING
  POOL starts at TWO concurrent workers (the brief's initial
  bound) and the guard REFUSES a new job while available < 2 GiB
  OR loadavg > 20 on 24 cores; RAISING concurrency past 2 happens
  ONLY on the logged samples (never on vibes), and reducing to 1
  fires the same guard from the other side. Wall time per run
  lands in out/e40_train_summary.log + the sidecar wall_s (the
  committed costs: ppo_v1 ~1677 s, ppo_bc_v1 ~3607 s each — the
  14 new runs ≈ 37,000 s of CPU at 6144 decisions each; the cost
  of THIS entry is reported as numbers, brief completion item 6).
  DETERMINISM: torch.set_num_threads(1) + fixed MaskablePPO seed
  + zero-RNG sim — contention-INVARIANT, pinned by the PPO_TRAIN
  self-check determinism item; the new checkpoints are therefore
  reproducible on any core schedule. Determinism law: NO pinned
  scenario/digest/threshold/evidence-check moves; the committed
  checkpoint tree is never rewritten (new files only); the
  DRAW-LAW + sidecar-diff checks above cover the new files.

PART 8 — WHAT LANDS WHERE (deliverables + the PRESERVATION law):
  The CLASS SUBMISSION is NOT touched: submission/, its PDF +
  figures + checkpoints + REPRODUCE/CHECKLIST/CHECKSUMS,
  deliverables/class_rl_report.md (+appendices), the 5-pp render,
  the historical tag — ALL frozen (brief part 7: the finished
  package is the FALLBACK). An UPGRADED candidate is built ONLY
  if the new numbers MATERIALLY change what a class report claims;
  the PRE-DECLARED expectation: the class body's claims are n=3-
  era results that the class rubric already accepted; a 10-seed
  replication + an e2v generalization verdict belong in the
  RESEARCH paper/appendix, so the DEFAULT is LEAVE IT ALONE and
  the decision (both directions) is RECORDED with numbers in
  §12.9.18b — never a silent replacement of a working package.
  deliverables/research_results.md + research_paper_draft.md gain
  the ten-seed rows, the intervals, the generalization verdict,
  and the distinction the brief demands: EMPIRICAL findings vs
  ALGORITHMIC novelty (PPO itself: NOT novel, stated) vs SYSTEMS
  contributions (the certified crossover/cliff machinery +
  refuse-loudly loading) vs BENCHMARK contributions (the e1/e2/
  e2v certified-scenario family + five-gate apparatus); the
  learned-vs-rule TIE stays a MEASURED result, never inflated
  into superiority; improved replication is NEVER presented as
  publication-readiness; the paper gains the ONE next experiment
  the entry points at (declared now, before the outcome): if R
  wins, the natural next move is the POLARITY-INVARIANT fork
  (g5's carried failure — polarity metadata the B-lesson never
  received); if M wins, the next move is BILL-CONDITIONED
  training (the bill as an OBSERVED lawful field — the beacon
  already carries Wh per message; the stage bills per push) or
  the REFUSE-case gap — whichever the measurement points at,
  decided at close, NOT pre-committed.
  FIGURES: tools/rl_e40_figures.py (E40_FIGURES_OK — the brief's
  seven priorities: ten-seed time-vs-rule; ten-seed choice
  accuracy; the crossover behavior; the e2v generalization panel
  (the trap cells VISIBLE); per-seed uncertainty + failure cases
  (forest + NEVERs labeled); the bc-vs-feas head-to-head;
  training stability across ten seeds — negatives and dead rows
  DRAWN not hidden; palette RUN through the dataviz VALIDATOR,
  hues reused from the e35/e36/e37 VALIDATED set where they fit,
  NEVER re-stretched) + tools/rl_e40_figcheck.py (E40_FIGCHECK_OK
  — rebuilds from committed inputs, expectations DERIVED FROM THE
  DATA — the auditor's-own-bug law, three receipts already in the
  series). THE EYEBALL PASS stays OWED if this session has no
  image encoder — ATTEMPTED and REPORTED, never glossed.
  DOCS by role: DESIGN pre-registration + measured; RUN the e40
  block (every command verbatim — entry 38's reproduce-menu law:
  BARE-venv python for ppo arms, named logs); SCENARIOS the e2v
  family with its FACTOR + measured brackets; PROGRESS /
  NEXT_SESSION / README. tools/run_train_e40.sh +
  tools/run_grids_e40.sh + tools/run_cert_e40.sh (entry-38's
  SCRIPT-FILE law — no fragile background chains).

PART 9 — WHAT THIS ENTRY DOES NOT DO (each is a named boundary,
not an omission): NO g5 POLARITY training campaign (carried); NO
REFUSE-case extension (carried); NO new multi-agent authority
laws and NO simulator expansion (brief); NO new scenario KNOB
beyond the four e2v yamls' declared fields; NO hyper/reward/bill
edit after outcomes; NO GPU; NO Strata stop; NO touch to the
class submission or any historical tag; NO training on e2v;
NO new eval scenario beyond the committed + e2v sets; NO claim
that ten seeds make a distribution.

CERT MEASUREMENT (milestone 2, 2026-11-30 — the ONLY part of 18b
written BEFORE close because TWO corrections must ride WITH the
measurement, never silent): E40_CERT_OK (25 items), 118 hand-set-arm
rows, every row five-gates OK (out/e40_cert_*.log, manifest
out/e40_cert_dirs.txt, ground truth out/e40_cert_brackets.json).
MEASURED brackets (a-side == b-side at EVERY stage — the equal-bill
law re-certified by measurement on all four new maps): e60
65-fail/66-ok (predicted ~64.6, midpoint 65.5, +0.9), e100
105-fail/106-ok (predicted ~104.6, +0.9), d180 83-fail/84-ok
(predicted ~83.7, -0.2), d300 86-fail/87-ok (predicted ~85.3, +1.2).
FREE CROSS-CHECK the design never claimed: the e-family brackets sit
EXACTLY +/-20 Wh around e2's committed 85/86 — the energy factor
moved the MEASURED cliff by exactly the declared push Wh, same +0.5
offset-over-hand-arithmetic as e1/e2's ~84.6; the geometry factors
moved it by -2.0/+1.0 as the shorter/longer legs imply. Rule pick at
(150,150) OBSERVED task:rover_a + world_edits 1 at EVERY stage — the
bearing-swap spawn geometry is licensed by OBSERVATION. Both-low
hold!=die re-pinned at every UNSEEN bill.
CORRECTION CERT-1: the both-low cert fact was written "feas HOLDS"
for EVERY stage — a blanket expectation the design's OWN sign-flip
logic contradicts at e100: (85,90) sits with rover_a EXACTLY on the
frozen 85.0 bill while the true bill is ~106, so M tasked its
believed-safer hand (OBSERVED: rover_b, the larger pack) and EVEN
THAT DIED (SHUTDOWN 1, world_edits 0, NEVER) — the pre-declared H4
M-death CONFIRMED at cert time, before ANY checkpoint evaluated an
e2v stage (the evaluated grids had not run). The refusing gate was
the gate WORKING; the fix is a per-stage expectation (registry
FEAS_HOLDS_AT_BOTHLOW) — and while fixing it the gate assert
over-pinned WHICH rover M sends (arm-internal pick law is NOT part
of the fact), the same third bug family the pre-commit review
caught twice. (85,90) STAYS in the G5 grid as the measured M-death
demo cell. CORRECTION CERT-2: cert-row hand-count 98 -> 118
(derived, above). Nothing pinned moved; NO hyper/reward/bill edit.

12.9.18b MEASURED — entry 40 close (2026-12-01). The design above is
FROZEN; this section APPENDS, never edits. Every number below is the
report tool's committed output (out/e40_report_run.log +
out/e40_report.json), gate-checked at E40_REPORT_OK (10 apparatus
items) BEFORE the verdicts were read.

TRAINING (PART 2 executed exactly): 14/14 new runs (ppo, ppo_bc x
seeds 3..9) at the FROZEN 6144-decision budget, TWO workers, guard
NEVER fired (guardwait 0 on all 14), Strata NEVER stopped — tok/s
69.0 baseline / 64.0 pre-pool / 65.3 mid-pool / 57.9 post-pool /
68.0 mid-grids. Cost 34,996 s contended wall (ppo 10,422 + ppo_bc
24,574; ~9.7 CPU-h). Verification law: a seed is complete only by
ARTIFACTS + exit-0 + validation (E40_TRAIN_VERIFY OK): decisions
IDENTICAL 6144 both families; no train_stages touches e2v (all 20
sidecars: a/b/c/e2 only); draw law clean over 52,105 bc + 19,142 ppo
episodes; hyper law (after correction VERIF-1: the law is TWO-Era —
frozen config identical where present in both sidecar generations,
FULL identity within each, cross-era tool-schema GROWTH named:
battery_draws/cand_extra/heldout_note + reworded selection_rule;
nothing VANISHED; VERIF-2: my NOTE-law fix itself over-pinned the
bc note's WORDING — same fact, different family-words). INCIDENT:
the queue-claim fix's VALIDATION re-join used an ls exit-status as a
match test -> a no-op re-run re-queued 14 completed jobs, two
ppo_bc retrains SIGTERM'd at 216 s; checkpoints UNTOUCHED (writes
only at run END; mtimes verify); the exit-143 lines STAY in the
summary log as incident records; resources() now distinguishes
aborted-attempt-of-completed-seed (incident) from orphan non-zero
(fatal) from double exit-0 (fatal). ~432 s wasted CPU, recorded.

GRIDS (PART 4): 2,716 rows/run x 2 runs, 16 dirs, row counts DERIVED
from the registry exact (G1/G2 75 each, G3 174, G4 338, G5 4x174),
FIVE GATES all-ok on EVERY row of BOTH runs, digest identity
run1==run2 ROW-FOR-ROW on all 8 grid dirs, cross-era e1 hand-arm
rows digest-IDENTICAL to entry-36/37 committed rows. CERT brackets
rode as measured at M2 (E40_CERT_OK 25 items, 118 rows).

H1 — TEN-SEED RELIABILITY: ESTABLISHED at n=10. All ten paired
deltas ppo-rule at stage b are IDENTICAL at -20.0 s (every ppo seed
60 s; rule 80 s): sign-test p=0.00195, exact Wilcoxon p=0.00195,
HL=-20.0, mean -20.0 (t-CI degenerate at zero spread), median
-20.0, range [-20.0, -20.0], 10/10 deltas<0 CI(0.6915, 1.0). The
entry-30 3-seed result REPLICATES without a single seed breaking
step — cross-seed consistency, stated as magnitude-and-spread, not
as a distribution claim.

H2 — HEURISTIC PARITY / CROSSOVER AT n=10: LEARNED-at-n=10 (the
pre-declared band, 10/10 >= 9): every bc seed scores 4/4 on the
crossover pairs, CI(0.6915, 1.0). Untrained-context ppo stuck at 2/4
on ALL ten seeds (knowing b/c does not transfer the RELATION); bh
coin-flip twin 2/4 (n STAYS 3 BY DECLARATION). REFUSE gap re-
measured: 0/10 bc seeds HOLD the truth-HOLD (60,70) — entry-37's
named gap carried into n=10, NOT quietly fixed. feas-parity 4-5/6
per bc seed (disagreements live at the REFUSE cells); feas-vs-ppo
2/6 x10 (entry-37's 6/18 re-measured = 6/18).

H3 — GENERALIZATION (the entry's PRIMARY question): the trap verdict
SPLITS BY FACTOR, exactly what the two-factor design was built to
discriminate. Per stage (DESIGN-labeled traps, frozen pre-run):
e60 10/10 trap-clean RELATIONAL; e100 0/10 (10/10 fail >=1 trap)
MEMORIZED; d180 10/10 RELATIONAL; d300 8/10 RELATIONAL; e-family
(PRIMARY, energy factor) clean-across-ALL-traps 0/10 -> MEMORIZED;
d-family (geometry factor) 8/10 -> RELATIONAL. DECOMPOSITION printed
WITH the verdict (descriptive; does NOT overrule the frozen rule):
the bc nets were CLEAN on EVERY sign-flip crossover trap of e100
(95_150/150_95/95_135/135_95 — exactly the pairs constructed so a
memorized 85.0 MUST flip sign and fail) — the ONLY e-family trap
failure at EVERY seed is the BOTH-LOW (85,90) REFUSE cell, where bc
tasks the larger hand (its relational law) and dies mid-push; the
pure-relational R fails the SAME cell (R can NEVER refuse); the
training draw E2_DRAWS never contains a both-infeasible pair. So the
e-family MEMORIZED label fires on the REFUSE GAP — the named,
pre-run, n=3-to-n=10-re-measured gap — not on relational
pack-reading, which generalized on every pair where SOME action was
correct. On the geometry factor (d180/d300, brackets 83/84 and
86/87 — the bill moves barely at all) the nets act truthfully on
the traps: relational reading transfers; what does NOT transfer is
the act of DECLINING when neither hand can pay.
Honest ceilings ride every number: n=10 seeds = ten points, not a
distribution; CI printed with every k/10.

H4 — THE FEASIBILITY HEURISTIC (bill FROZEN at 85.0, NEVER re-fit —
the pre-declared freeze law): its e2v failure IS the measurement,
and it came out in the PRE-DECLARED DIRECTION with signs flipped by
stage: e2 6/6 correct (committed bill UNTOUCHED); e60 wrong 2/6 —
REFUSED payable work (lost work, 0 deaths — the 66-84 Wh packs are
truly feasible at that stage's ~66 bill); e100 wrong 3/6 — TASKED
AND DIED x3 (95_150, 95_135, and the cert-observed 85_90: it sent
its believed-safer 90-Wh hand and that hand died mid-push at the
true ~106 bill); d180 0/6 wrong; d300 1/6 (86_130 death). No
p-values (descriptive law). A memorized threshold cannot know
whether its error COSTS A LIFE OR COSTS NOTHING — the two e-stages
differ in the SIGN of the same mistake, and that is precisely the
measurement the design promised.

SECONDARY BLOCK — qlearn/sarsa seeds 3..9: NOT RUN, by the author's
standing instruction (no further training experiments this entry).
What it would have cost, from committed entry-30 logs: ~685 s per
seed-run (out/rl_train_sarsa_20261127.log: 682.6/688.8/687.7 s for
sarsa seeds 0-2) x 14 runs ~= 9,600 s contended wall (~2.7 h at 2
workers), plus 14 eval passes over G3/G5. The pre-declared condition
(all five primary grids finished first) WAS satisfied; the author's
entry-scoping instruction outranks it; the block rides entry 41+ if
ever run, and NOTHING in this entry's verdicts depends on it (bh
n=3 and the tabular learners' committed n=3 rows carry as declared).

FIRST-RUN BUGS (all caught before any number was QUOTED,
corrections carried WITH the measurement): g2_block float(None)
crash on DEAD rows (rule_based DIES on g2 — entry-35's carried
negative; a tool that crashes on the truth reports nothing) -> X/
FAIL printing + honest dead-seed exclusion; brackets["stages"]
spelling in three tools; family_rows SCENARIO-COLLAPSE near-miss —
H1 rode the LAST scenario's row (h2) and was RIGHT ONLY because
rule=80/ppo=60 coincide at b AND h2 (at stage c, rule=140, the same
code pairs silently FALSE deltas); figcheck's own bugs nos.8-9 (F7
footer text lives on fig.texts — axes-only parsing calls a PRINTED
debt HIDDEN; closed-figure canvas has no renderer -> attach Agg);
figures layout: place_footer raised bottoms KEEPING HEIGHT (the
clearance loop CREATED the off-figure class — fix keeps the TOP),
suptitle va=top + measured top-clearance loop, f7 set_axis_off
leaves tick LABELS visible in mpl 3.11 (the mystery "10" was a stray
ytick), f7 table top headroom (suptitle vs row-1 extents intersect
— hand-measured, so the auditor GREW A CHECK: supt-collision).
E40_FIGCHECK_OK (20 checks) at close; EYEBALL PASS on the
entry-35..40 figure corpus STAYS OWED (no image encoder this
session — no PNG was ever SEEN; the auditor measures marks, counts,
hues, extents).

SUBMISSION DECISION — recorded BOTH directions (PART 8): the class
package and historical tag stay UNTOUCHED. (a) Why NOT upgraded:
the class report's claims were measured at n=3 and REMAIN TRUE; the
new evidence adds EXPERIMENTS outside the class questions rather
than correcting anything submitted (the entry-39 qlearn-table erratum
already rides that package); re-issuing the PDF churns a graded
artifact for content the class did not ask for. (b) What an upgrade
WOULD look like if the author later chooses it: replace §5's ppo/
qlearn tables with the ten-seed H1 row (delta -20.0 s IDENTICAL x
10, exact p=0.00195), add the e2v family + F3/F4 as the generaliza-
tion figure pair, and re-render under the entry-39 page-count law —
the content EXISTS in this section + report.json to do it in one
pass. The research paper draft and research_results.md take the
upgrade INSTEAD (they are the living documents).

PAPER-CLAIM CHANGES (deliverables/research_paper_draft.md updated to
match): H1 "consistent at n=3" -> "ESTABLISHED at n=10, all paired
deltas identical at -20.0 s, exact Wilcoxon p=0.00195"; crossover
claim -> "LEARNED-at-n=10 (10/10, CI 0.692-1.0)"; NEW generalization
claim worded EXACTLY as measured: relational pack-reading transfers
across energy-factor and geometry-factor maps (10/10, 10/10, 10/10,
8/10 trap-clean); the energy-family MEMORIZED verdict is the REFUSE
gap (both-infeasible pairs never in the training draw), named BEFORE
the run; the frozen 85.0 heuristic fails e2v in the sign-flipped
pre-declared direction (lost work vs death) — the heuristic-vs-
learned contrast is about REFUSE, not about pick-quality where some
action is right; NO learned-beats-reading claim (rule_based remains
the readable, cheap baseline and WINS where its single law is
correct); n=10 = ten points, never a distribution.

NEXT EXPERIMENT (preview only, NOTHING implemented): the REFUSE gap
is now the named blocker for the energy factor — a draw containing
both-infeasible pairs (with the cert brackets licensing truth) is
the obvious fork; the g5 polarity fork (why ppo keeps finishing the
inverted stage at 270 s) stays open from entry 35; both are design-
gated (entry-32 law: DESIGN committed before any run).

### 12.8 research roadmap — the six stages, in the author's order (DOC ONLY, entry 20; NOTHING here is implemented)

the author's sequence (2026-11-23): (1) Isaac-in-the-loop
perception, (2) collaborative crash-site discovery/verification
(40 s camera confirmation), (3) comms-constrained coordination,
(4) adaptive autonomy / rule of primacy, (5) dynamic replanning,
(6) resource/configuration experiments — "the areas overlap; reuse
the environment… For now, do not implement these future experiments.
We are finishing the foundation." The order is a DEPENDENCY ladder,
not six silos; what each stage needs that already stands, and what
it must still EARN:

1. PERCEPTION (isaac-in-the-loop): gate = the entry-19 re-render —
   SATISFIED (entry 21, 88/88 GREEN); stage A = §12.6's detections-
   ONLY replay compared against the recorded saw/REPORT rows —
   OPENED and CPU-GREEN (entry 22: isaac/isaac_observations.py,
   88/88 AGREE on the pinned arms, seam-shaped REPORT candidates
   written but NEVER fed; the scope line says what the pixels
   prove: TARGET-PLACED visibility, not object detection). The
   viewer session RAN (2026-11-24) and reported its defects;
   entry 23 measured all four out and fixed them WITHOUT touching
   the validated evidence — and BUILT the missing encode step
   (isaac/encode_video.py: the recording now becomes a playable
   H.264 video whose sidecar maps every frame to its sim t,
   uneven spacing MEASURED not smoothed) — the viewer track is
   CLOSED by the author's law (the one remaining checklist window
   stays a GPU formality, RUN.md). The PRESENTATION-EVIDENCE layer
   LANDED on top (entry 25, CPU-executed): title + closing research
   cards burned as video segments (video_presented.mp4, raw stays
   raw), event stills carry the RECORDED callout, and every package
   writes an evidence_index.md — what a moment tests, its exact sim
   t, its video t, its screenshot and its ledger pointer — so a
   paper can cite frames it never had to hunt for. stage B IS
   OPENED (entry 24,
   2026-11-24, CPU-GREEN): the brains CONSUME the seam-shaped
   observations LIVE — isaac/live_seam.py + the isaac_eye knob —
   first loop MEASURED on the adaptive arm (pixel@245 lights the
   belief AT 245; c2's acceptance CITES the report that pixel
   caused; d0 re-digests the pinned hash byte-exactly; feed-off /
   +10 s / forged-pixel controls PROVE reactivity). Its gate law
   held: seeded, stamped, NEVER rebaselined; headless still
   actuates; the pinned scenario untouched. GPU owes the render of
   the two pinned live capture plans, then isaac_observations +
   package on them (RUN.md's Stage-B procedure, exact). Stage B's
   own next step is stage 2's experiment: isaac eyes on BOTH camera
   agents, so a SEVERED camera leg makes the goal isaac-bearing —
   measured at delta=+10 the goal is NOT yet isaac-bearing (the
   uav's own headless chain wins the race; the fed chain lands at
   295, after goal). THAT step is RUN (entry 26, 2026-11-25,
   CPU-MEASURED): both camera agents fed re-digest the pinned arm
   byte-exactly; withhold ONE eye and the mission still closes on
   the survivor; withhold BOTH and it NEVER ends — the goal is now
   genuinely isaac-bearing, and the two-source verification variant
   makes even ONE severed sensor mission-fatal (see §12.6's TWO-
   CAMERA ADDENDUM). The GPU window for the ten live capture plans
   (d0, d10 + the eight cells) RAN 2026-11-26
   (out/isaac_batch_20261126_135853): every demanded frame painted,
   env agreement, and ONE audit FAIL in the batch — cam2_d0
   uav@246 — root-caused to RENDER STATE, not the world, the
   detector or the ledger (three cells sharing manifest digest
   414f5168… rendered blob 0 / 27 / 16 of the SAME capture; §12.6's
   EVIDENCE-INTEGRITY ADDENDUM, entry 27). The warm-law re-render
   RAN (out/isaac_batch_20261126_175638): ZERO verdict flips —
   uav@246 now measures 37 / 30 / 37 — but the guard's OWN stopping
   test was below the measured RTX noise floor and marked 170/173
   captures UNRESOLVED; entry 28 RETOOLED it to the consumer's
   axis (verdict + freshness, per-step numbers in the ledger;
   LAW_CHECK 11 -> 13). THE WINDOW THEN RAN, SMALL-FIRST as
   ordered: --probe + a solo cam2_d0 batch (191811) audited CLEAN,
   and the ten-dir re-render (out/isaac_batch_20261126_192426)
   came back 7/10 GREEN with ZERO verdict flips — the THREE
   remainders all ONE capture (rover_b/crash_w_t00243.00.png),
   root-caused by its OWN per-step rows to a DEAD RENDER PRODUCT
   (30 consecutive identical all-zero reads, byte-identical across
   render sessions), NOT world content: the capture is a declared
   negative control measuring blob 0 everywhere it was ever
   painted, and every cell's goal time stands. Entry 29 named /
   bounded / woke the guard (dead feed: named by a TRAILING-run
   classifier, stopped at WARM_DEAD_FEED_READS 4, ONE product
   rebuild on the same camera prim; LAW_CHECK 13 -> 16) and added
   --probe-capture so the author measures THAT capture targeted,
   not a batch. The GPU now owes: --probe-capture on the dead-
   feed shape, then --only x1_adaptive_live + batch_check +
   isaac_observations per live dir + the TEN packages, and this
   stage CLOSES there (RUN.md's STAGE-B block). The author's
   2026-11-26 order for what comes AFTER that close: the FIRST RL
   COORDINATION experiment — a LEARNED arm for the coordination
   laws, kept honestly separate from the Rule-Based Baseline:
   every artifact's DECISION ENGINE field labels the shipped arms
   "Rule-Based Baseline" and an RL arm its OWN model stamp; the
   baseline's labels, digests and gate-scored results NEVER move
   onto a learned arm, and the learned arm is scored by the SAME
   check.py five gates. The
   KNOWN DIFF (stage mesh vs sampled grid, pixel vs pinhole) is
   now MEASURED, not just described: 88/88 agreement + the pixel
   flip BRACKET that resolves the sim's flip only to the capture
   grid.
2. DISCOVERY/VERIFICATION: s2's 40 s continuous-lock law is SHIPPED
   and gate-scored (CONFIRM_LAW); the experiment is MULTI-agent
   confirmation under bounded observation on the SAME world/sites —
   scenario data, not new laws. The discovery events are now INDEXED
   (key_events), so verification studies read off the package; the
   isaac-CONFIRMED variant (camera evidence inside the 40 s lock)
   is MEASURED for ONE agent since entry 24 (the fed rover's dwell
   rode PIXEL VERDICTS end to end, CONFIRM_LAW green); the
   MULTI-agent form — both camera agents fed, one leg severed,
   who-then-confirms — is RUN (entry 26, CPU): both fed re-digest
   the pin byte-exactly; one eye withheld still closes (290) on the
   survivor; BOTH withheld NEVER closes; and the verification
   POLICY is now a measured variant (confirm_required 2 + relay
   provenance): the two-source accept cites both reporters, the
   policy alone turns one blind sensor into a mission that never
   ends, and per-eye delay / comms-cut cells shift the close by
   exactly what was booked. The 40 s continuous lock law was NEVER
   changed (the author's law; verification changes WHO confirms,
   never HOW LONG one looks). stage A's scope line still binds it:
   confirmation of a DECLARED marker, not open-world finding.
3. COMMS-CONSTRAINED COORDINATION: the 30-cell sweep (interval /
   freshness / patience axes) is RUN and pinned; the package's
   compare.txt makes arm reading a one-glance table. FIRST
   fault-FAMILY x policy cell beyond the shipped pair is RUN (entry
   26's v2_cut: uplink_cut [c2,uav] over the accept window delays
   BOTH confirm deliveries +14.3 s and the two-source close +20 —
   the injected fault is a scenario-declared GROUND-TRUTH row, and
   the world-fingerprint law keeps the cut cell honestly OUTSIDE
   the closed family) — same run_cell path, same axes machinery.
4. ADAPTIVE AUTONOMY / RULE OF PRIMACY: §12.7's three handoff rules
   are MEASURED-INFORMED (band + REVOKE prototype), the CHOICE is
   the author's and still open; the issue-time double-tasking probe
   stays the queued price of (b). This stage runs the CHOSEN law as
   an arm against the pinned trio — never silently rebaselined.
5. DYNAMIC REPLANNING: needs nothing built yet beyond what the
   card/package already expose (events, candidates, whys, rejections
   — the replanning SUBJECT is already recorded); a replanning
   MECHANISM would be new policy code and must arrive as a measured
   variant behind its own gate, seeded scenario data first. s4's
   tasking laws (retry/timeout/revoke) are its seed.
6. RESOURCE/CONFIGURATION: draw knobs, batteries, the energy split
   and the tx Wh are gate-scored today (ENERGY gate); a config sweep
   is the x1_sweep axis pattern re-pointed at resource knobs —
   charts (energy_wh_left) and per-agent tallies already read from
   the package.

rules that hold across ALL six (already laws, not new ones): ONE
shared environment — world/sites/fleet are scenario DATA reused
across stages, nothing re-invented; each stage OPENS with a
falsifiable question + pinned controls (the entry-19 lesson: never
measure on a stage you have not PROVEN — the gate comes before the
experiment); GPU only in the author's Strata-down sessions via the
three EULA launchers; live isaac runs are SEEDED, stamped, and NEVER
rebaselined against the six shipped digests (§12.6.5); every stage's
artifact rides the SAME package layer (ledgers + notes + events +
charts + hashes), so results from different stages are readable by
ONE procedure.

what is NOT decided here: the ordering itself stays the author's;
no stage's scenario, knob or law is written below this line.

12.9.19 — ENTRY 41 (2026-12-01): MAKE THE SYSTEM VISIBLE — mission-
control HUD, offscreen isaac replay, three evidence-bound demos, ONE
authorized Strata-down GPU window. This section is written BEFORE any
GPU cycle (entry-32 law), and it commits ZERO research experiments:
the author's brief for this entry says NO PPO/qlearn/sarsa/g5/REFUSE
training, and the demos ride ONLY committed run dirs. A recording is
REVIEW, never evidence (the pinned offline batch remains the only
GPU-evidence path); nothing here moves a pinned digest, a checkpoint,
a class artifact, or a law.

WHAT PHASE 1 FOUND (entry points, what works, what is owed):
playback has TWO isaac modes — the pinned headless BATCH
(./isaac/offline_batch.sh -> isaac/batch_check.py latest; the only
evidence maker; 14 dirs pinned, ALL demanded frames on disk: the
four arms from the 193341 generation + the ten live dirs from the
220543 generation, capture counts == pins) and the VISIBLE window
(./isaac/visual.sh, author-run; HUD + cams + recorder over the SAME
law_world; visual_recording dirs exist only under the two x1 base
arms). Cameras: /EvidenceCams/<agent> (renders aim_at the marker —
the audit's premise) and the window's overhead + eye:<agent> cams
(eyes look ALONG THE MOTION; the ledger holds no heading, so the
window never restages a look). Scene assets: the map + the 778
law-cube occluder SWAP + marker cubes on the loader's z law —
imported from render_playback (law_world), never re-faked.
KNOWN BLOCKERS: (B1) the cam2_blind_u dead render product
(rover_b/crash_w_t00243.00.png, all-zero buffer; the warm law's
rebuild wake ran, bytes stayed dead — guard BOUNDED, not
eliminated): that one capture keeps PIXEL_AUDIT/BATCH_CHECK/
ISAAC_DETECTIONS honestly FAILED, and the targeted --probe-capture
window RUN.md has owed since entry 29 is STILL owed; (B2) THIS box
has NO USER DISPLAY (only the GDM greeter's X sockets exist) — the
visible window can never open FROM THIS SESSION; the author's eyes
are the Streaming Client or an on-box display; (B3) this session has
NO IMAGE ENCODER (Read returns "[image omitted]") — every "look at
it" verdict stays the author's; mechanical audits only.

THE HUD LAW (Phase 2): the overlay, console ticker and burned
caption ALREADY read ONE text law (isaac/replay_law.hud_lines over
the run's OWN ledgers; the M-card knowledge view delegates to
src/observe.py — one knowledge law). Entry 41 EXTENDS that law, it
does not fork it. Every new field cites a record that exists; where
a record does not exist the line says NONE/UNKNOWN — inventing a
thought, a capability or a link is the one unforgivable HUD move.
New fields (source in parens): scenario id + variant (scenario.json
scen); objective = the c2 goal/target_site rows + site kinds
(scenario.json fleet/sites); decision ENGINE (notes.jsonl
engine_label via presentation.engine_fields — the RL arms stamp
their own; the default stays the Rule-Based Baseline line);
mission STATUS (goal_met row -> SUCCESS @ t; shutdowns.jsonl ->
FAILED/DEATH (agent @ t); no goal by t_end -> NEVER-ENDED, the
blind_both/v2_blind_r law shown, not hidden); per-agent POSITION
x,y from positions.jsonl (pose_at), BATTERY wh_left (same rows),
TASK (task chain state, already the law), CAPABILITY = the agent's
kind + declared work/roe (scenario.json fleet); COMMS: which pairs
are LINKED at t (observe.links_at — the run's own net law) + active
faults (scenario-declared GROUND TRUTH windows — a window is never
a live comms state) + last non-HELLO message (observe.feed);
VERIFICATION: beliefs/REPORT rows per site with the confirm_required
N the run used (observe.site_beliefs + scen confirm knobs — the
entry-26 policy's counters, printed as ROWS); a compact TIMELINE
line: the decision-event index (observe.key_events) crossing at and
near t — the same index the event screenshots and chapters ride.
The PLAYBACK honesty line stays on EVERY HUD render (existing pin).
REPLAY_LAW_CHECK_OK grows from 30 with a pin PER new field class
(NONE-honesty pins included).

PRESENTATION HUD (Phase 2, viewer aid, labeled): the mission-control
SIDE PANEL for presented video/stills is generated by the SAME laws
(replay_law text + observe knowledge view) and rendered CPU-side by
isaac/presentation.py next to the existing cards; isaac/
encode_video.py gains --hud to composite that panel (and a decision
-event timeline strip, key_events law) into a LABELED copy (video
-hud.mp4 etc.) while the raw video.mp4 stays BYTE-IDENTICAL (the
--present law). The panel is a VIEWER AID named as such; the burned
4-line PLAYBACK caption law is untouched; meta.json names the mode.

OFFSCREEN WINDOW MODE (Phase 4 enabler, B2 answer): visual_playback
boots headless (headless:True) when a NEW --offscreen flag is
given; the recorder needs NO window (it rides rep render products +
orchestrator.step — the proven render_playback fill law), the
overlay/viewport/keyboard paths ALREADY degrade with named NOTEs
(unattended law: the mission plays at --speed and the ticker
narrates). This is the smallest honest fix: ONE flag chooses the
app dict; every existing lifecycle/caption/recording law holds;
--self-check pins the flag + the guards (48 grows). A recording
from --offscreen is a REVIEW recording (burned PLAYBACK caption,
meta clean_exit, --present-light mode named) — it makes NO
evidence claim; evidence stays the batch.

GPU WINDOW PROTOCOL (the brief AUTHORIZES it; run ONLY after every
CPU preflight is green: the isaac gates, --ui-check, --stream-check,
--gfx-check (pxr venv, no Isaac), the pinned-config pytest subset,
AND a Strata-idle check — tools/e40_strata_probe.sh healthy + the
log shows NO request in flight + the GPU process list shows ONLY
Strata + the desktop; a request in flight = WAIT, never interrupt).
Sequence, in THIS order: (1) tmux kill-session -t strata; nvidia-
smi VERIFY (~0.3 GiB used, not 15.2); (2) the targeted debt test:
isaac/run.sh out/x1_adaptive_live_cam2_d0 --probe --probe-capture
rover_b/crash_w_t00243.00.png -> out/render_probe_* — EITHER a
CONVERGED wake (WARM_FEED_REBUILT then converged) OR the freeze
REPRODUCES: both are answers, NEITHER moves a pinned frame (the
probe writes ONLY its own dir); (3) ./isaac/offline_batch.sh --only
x1_adaptive_live (the ten live dirs re-render as ONE generation;
the four arms KEEP their 193341 frames — test_position_law's
pinned px ride those bytes); (4) isaac/batch_check.py latest —
expect ZERO UNRESOLVED + all_ok; if the dead product recurs the
FAILED line STAYS and the fact rides the record, again; (5) isaac/
isaac_observations.py over the ten live dirs + the four arms, then
tools/experiment_package.py over the ten — when green, STAGE-B
VALIDATION CLOSES (the entry-26/29 owed block, at last); (6) the
demo recordings (below) via ./isaac/visual.sh --offscreen --record
(+ --present-light N as a NAMED presentation aid for readability;
evidence renders stay raw); (7) tmux new -s strata -d ~/Strata/
run-iq3_s.sh IMMEDIATELY after (6), THEN tools/e40_strata_probe.sh
— a healthy tok/s line is the restore proof; if ANY step dies,
strata comes back FIRST, then the failure is written down —
"NEVER leave Strata stopped because rendering failed" is law here,
and the stop window is kept as short as the seven steps above.

THE THREE DEMOS (Phase 3 — committed run dirs ONLY): a PHASE-1
discovery FORCES the split: the rl_coord_* stages run on EMPTY-BAR
worlds (`world: {empty: true, boxes: [...]}`), and isaac/manifest.py
demands the world_v1 terrain/geom caches (:162, usd_for) — NO RL run
dir has EVER carried an isaac_manifest (verified: none exists under
any rl_experiment_/e40_/e36_/sweep dir). Making the manifest law
support empty-box worlds is REAL new render-adjacent code + new
certification — OUT OF SCOPE here (the brief: no architecture
rebuilds); it rides on as a NAMED blocker. So:
D1 PPO vs rule-based coordination: the entry-40 committed stage-b
pair (ppo:0 vs rule_based, grid rows completion 60 vs 80 s) played
as the ALREADY-SHIPPED labeled 2-D ledger replay
(tools/ppo_demo.py — "REPLAY of SIMULATOR LEDGERS", side-by-side,
every frame labeled; the class submission's own ppo_b_hold_divert
mp4 is this same machinery) — 2-D from the ledgers, honestly LABELED
NOT-isaac, regenerated fresh from the entry-40 committed runs.
D2 hierarchy + comms failure — THE isaac 3D demo: x1_adaptive_base
(control, goal 290) vs x1_adaptive_live_v2_cut (uplink_cut [284,
300) over the two-source accept — +14.3 s deliveries, goal 310) with
the NEVER-ENDED v2_blind_r headline; faults print GROUND-labeled;
these dirs ALREADY carry pinned frames + research blocks — this
demo doubles as the stage-B close-out payload and supplies the ONE
genuine isaac motion footage of the entry. D3 battery-aware PPO +
the feasibility heuristic: the e2 crossover pair (ppo_bc reads the
pair; the readable-85.0 feas rule + fixed_a) at the CERT-bracketed
packs, AND the failure cell (60,70): bc tasks anyway (its known
REFUSE gap — carried, not hidden) while feas HOLDS — plus the e2v
(85,90) feas DEATH cell (cert-observed H4) as the "the heuristic
fails differently, and it can cost a life" shot — 2-D labeled
replay like D1. A REAL policy failure is REQUIRED by the brief and
these two cells ARE real, committed failures. Every clip is LEVEL 2
PLAYBACK labeled; the distinction the brief asks for is printed on
each artifact: isaac videos are RENDERED REPLAYS of headless
decisions (live_seam cells = CPU-seeded closed loops on rendered
evidence; fully-online isaac control = NOT BUILT, EULA). No NEW
pins go into offline_batch.json — the isaac demo family (x1 arms +
live cells) is ALREADY pinned, prepped and rendered.

VERIFICATION (Phase 6): (V1) the batch audits (pixel_audit /
batch_check / isaac_observations) PROVE the rendered frames agree
with the ledgers for every pinned capture; (V2) a NEW tool
tools/e41_hud_audit.py re-derives, for every recorded frame, the
EXACT HUD caption from the ledgers at that frame's t and compares
it BYTE-FOR-BYTE against the caption the recording BURNED (the
recorder's sidecar rows carry it) — displayed telemetry == recorded
evidence, mechanically, not by eyeball; it also re-derives the
panel fields (battery/mode/goal/timeline) at sampled frames and
re-checks every demo-manifest row (scenario/checkpoint/ledger/
outcome + digests) against the dirs on disk. HUD_AUDIT_OK(N).
(V3) NO EYEBALL CLAIM: this session has no image encoder; the
eyeball pass over the new stills/clips (AND the entry-35..40
corpus) STAYS OWED with its checklist (submission_audit §5).

WHAT MOVES / WHAT DOES NOT: gates that GROW (expected, with reasons
named): REPLAY_LAW 30->N, VISUAL_PLAYBACK 48->N (offscreen pins),
PRESENTATION 10->N (panel law), ENCODE 13->N (--hud); pytest gains
pins in tests/test_isaac.py + a new tests/test_e41_hud.py; the
close battery re-runs the whole isaac CPU set + the pytest pair.
NOTHING moves: scenario digests, the 14 existing batch pins, the
four arms' 193341 frames, checkpoints, class package, laws, bills,
hyperparams. GPU: only steps (1)-(7). Strata: stopped ONLY in that
window, restored with probe proof; its config/state untouched (the
same tmux pair as always).

12.9.19b — ENTRY 41 MEASURED (2026-12-01, same day as the spec above):
THE HUD LAW NOW HAS FOUR RENDERERS AND AN AUDITOR — and the auditor's
first targets were SHIPPED footage and my own claims.

GATES AS PREDICTED, with reasons: REPLAY_LAW 30->44 (scenario/objective/
engine/status/net/verify/timeline lines + their pins, incl. three
engine_note tiers — scenario block verbatim / PARENT GRID results.json
row / run-dir-name label, NEVER a guess about a model); VISUAL_PLAYBACK
48->51 (--offscreen: headless SimulationApp, unattended END law, no_hud
decided ONCE in main); PRESENTATION 10->19 — includes the panel law
(render_hud_panel + compose_hud_copy, side-by-side, equal-height
refusal) AND ITS TEETH FOUNDING A REAL ENTRY-25 BUG (below); ENCODE
13->18 (--hud: video_hud.mp4 copy, refusal when un-PREPPED, sidecar
hud_out + video_t_hud columns, pres_hud dir fix pin); NEW
HUD_AUDIT_SELFCHECK_OK (5) and E41_DEMO_MANIFEST_OK (30 build /
VERIFIED 21 re-check); NEW tests/test_e41_hud.py (6 tests: 4 run on
system python, the 2 ffmpeg bodies ALSO EXECUTED manually through the
isaacsim venv's python against REAL bytes incl. panel-ink checks — the
entry-23/25 convention).

THE MEASUREMENTS:
(V2 LANDED) HUD_AUDIT_OK (366): the ONLY real recording on disk
(x1_adaptive_base_20261122_134046/isaac/visual_recording/20261123_
221210 — the two other visual_recording dirs are EMPTY aborted
sessions, honestly refused "nothing to audit") — all 366 recorded
caption rows BYTE-IDENTICAL to the hud_lines the LEDGERS imply at
their recorded t, audited against THE LAW OF THEIR ERA (git 80eee2b's
replay_law extracted to out/e41_era/ — --law-module flag; auditing
2026-11-23 captions against entry-41's EVOLVED layout would convict
the footage for a law change: the current layout differs from line 2
up — scenario|engine replaced the authority map line — while line 1
is IDENTICAL, and the audit says so). ONE of the 366 matched only
inside the stated +/-0.0006 s rounding window (caption burned at the
unrounded t, row stores round(t,3)); the NOTE prints, stated not
hidden. THE AUDITOR'S TEETH PROVEN: one-character caption edits are
caught and named to the differing line.
(REVIEW COPY, ADDED not MUTATED) out/e41_d2_x1_adaptive_base =
ledger+frames COPY of the pinned run (pinned dir untouched; every raw
frame sha-verified IDENTICAL to the original); encode --present --hud
on the copy: video_presented.mp4 (41.1 s, lead_in 40) + video_hud.mp4
(same law, HUD side panel per frame at each row's OWN sim t; sidecar:
hud_out header, video_t_hud offset exactly +4.0 s = the card lead-in,
intro/outro_hud card rows; decoded mid-clip frame: 1920x720, panel
carries 6860 distinct ink colors, footage half untouched).
(DEMOS D1/D2/D3, all 2-D LEDGER replays via tools/ppo_demo.py + NEW
honest extensions: --label-left/--right (a feasibility arm must not be
titled "rule-based baseline"), optional world.boxes (live_seam worlds
have terrain, not boxes), GROUND-labeled scenario fault bands, and
SHUTDOWN marks (red X at the dead hand's LAST recorded pose + t +
declared capacity — "a demo of a policy failure that cannot show the
failure is a demo of the wrong thing"): D1 = TRUE stage-b pair out/
e40_g1_run1/runs/rl_coord_b/{rule_based,ppo_0} goal_met 80.0/60.0;
D2 = live-family v2_d0 vs v2_cut (c2<->uav uplink cut 284-300,
scenario-declared); D3 = e2 REFUSE cell (60,70): PPO-BC tasks a 70 Wh
hand and LOSES IT (SHUTDOWN rover_b@146.4 rides the panel) while the
85 Wh heuristic holds (145 holds, 0 tasks); D3b = the frozen bill's
SIGN-FLIPPED pair: same feas arm, stage e100 (85,90) PAYED and DIED
(rover_b@147.9, the believed-safer 90 Wh hand) vs stage e60 (40,75)
HELD payable work (lost work, 0 deaths).
(DEMO-1, the manifest caught MY claim-text) first D1 pointed at
out/e40_g2_run1/runs/rl_coord_g2 (rows: 200.0 / never) while the
title CLAIMED 60-vs-80; tools/e41_demo_manifest.py RE-DERIVES every
outcome fact from the ledger rows, so typed prose and measured facts
collided on the first build — corrected to scenario rl_coord_b in the
G1 grid (80.0/60.0 exactly), stale renders DELETED from deliverables,
reel + manifest rebuilt. Lesson (guard-series rhyme, provisional): a
manifest that RE-DERIVES facts is a gate on the manifest-writer too.
(PRESENT-1, a REAL entry-25 bug the static gate could not see)
render_card's body slice lines[2:] when lines[1]==CARD_NOTE silently
DROPPED the NOT-footage disclaimer from the DRAWN rows (its grey-fill
branch was dead code) — for 6 entries every card claimed the label in
code but NOT in pixels; requirement 6's self-labeling survived review
because no test read rendered text. Fixed to lines[1:] in card AND
panel; permanent teeth = the pair-render (with-note vs without-note
renders MUST differ in bytes). The new pin ITSELF then hit the repo's
oldest trap: it quoted the forbidden string "body = lines[2:]" and
made the exclusion self-satisfy — re-spelled in PARTS.
(NEW-TOOL FIRST-RUN BUGS, all fixed before any claim rode them)
build_presentation run TWICE per encode (--present AND --hud) shared
one tmp "pres" dir -> FileExistsError on the real first dual run
(pres_hud separate); main never PASSED the new hud kwargs to
write_sidecar (the venv-python execute probe caught what 15 static
pins missed); audit failure sentinel overloaded the count 1 (FAIL
read as "1 row passed") -> None; audit generator (p, *d.parents)
shadowed its own loop var; "first diff at char" reworded to the
caption-LINE index (it indexes lines, not characters); the rounding
window was UN-exercised by the first fixture (the %.1f clock hides
sub-ms t in line 1) — a pre-SHUTDOWN boundary frame (burned 149.9996,
stored 150.0) now forces a genuine nudge.
(GPU WINDOW — NOT RUN HERE, and the reason is a FACT not an excuse)
On this box the agent conversation is SERVED BY STRATA (model
qwen3.8-flash-next-iq3_s = ~/Strata/run-iq3_s.sh; the tmux pane shows
this session's own "[strata] writing a tool call: Bash:" lines).
Killing Strata from inside the conversation INTERRUPTS AN ACTIVE
REQUEST — the session's own — and severs the agent before the restore
step could run; the brief's own law ("check that Strata is idle — do
not interrupt active requests") therefore CLOSES the in-session
window, and isaac/run.sh / offline_batch.sh / visual.sh say the same
about who pulls the trigger. Phase 4 DELIVERED as the one-command
author-side window tools/e41_gpu_window.sh: preflight (probe healthy
+ no Isaac already running + state snapshot) BEFORE any kill, trap
that RESTARTS + verifies strata on ANY abort ("never leave Strata
stopped because rendering failed"), then the owed targeted probe
(entry-29 debt: render_playback --probe --probe-capture on the dead
feed capture), offline_batch --only x1_adaptive_live (stage-B re-
render), THREE --offscreen --record D2 sessions (no display needed),
strata back up VERIFIED before the CPU aftermath (batch_check,
isaac_observations x10, packages x10), and the encode/audit reproduce
lines printed at the end. Pre-window baseline probe logged:
"pre-e41-gpu-window: wall 0.73s predicted 104.8 tok/s".
NO GPU CLAIM IS MADE: no Isaac launched by entry 41; the isaac 3-D
clip in the demo package rides CAPTURED footage from the author's
2026-11-23 window (labeled as such in every manifest row); the D2
offscreen re-render awaits the author running the script.
DEMO PACKAGE: deliverables/entry41_demo/ = combined_demo.mp4 (5
clips, ~2.1 min, scaled 1280x720, no re-timed content) + 5 component
clips + isaac_hud_review_clip.mp4 + 6 event stills + source_manifest.
{json,md} (every artifact + linked ledger sha256'd; outcomes derived
from rows; capture provenance named; --verify re-hashes everything).
EYEBALL PASS STILL OWED (no image encoder in-session) — now covering
the demo clips + stills + hud panel alongside the 25-figure corpus.
WHAT MOVED: gates above, isaac/ additions (allowed), out/e41_era +
out/e41_d2_* copies (gitignored), deliverables/entry41_demo (NEW).
WHAT DID NOT MOVE: any pinned digest/ledger/frame — the review copy's
raw frames sha-verified identical; class submission, checkpoints,
bills, hyperparams untouched; NO new training (brief law); Strata
NEVER stopped this entry.

12.9.19c — ENTRY 41b (2026-12-01, same day): THE VISUAL CORRECTION —
"NOT ACCEPTABLE AS A HUMAN-UNDERSTANDABLE SAR DEMONSTRATION", SAID THE
AUTHOR WHO WATCHED THE mp4s; THE FIX IS A CAMERA LAW + A QUIETER HUD,
NOT A NEW SIMULATOR, AND THE GPU RUN STAYS THE AUTHOR'S TRIGGER.

(the brief, verbatim where it stings: "the camera is fixed far
overhead… robots are tiny markers… enormous yellow debug text
obscuring the scene… we cannot visually follow rover assignment,
movement, debris clearing, discovery, or confirmation… Do not
generate false robot movement or fake work… Do not stop Strata from
the current Claude session… Provide an exact GPU-window execution
procedure." The recordings reviewed were the author's 2026-12-01
--offscreen sessions in out/x1_adaptive_live_v2_cut/isaac/
visual_recording/20261201_140127 (150 frames, ALL _overhead, burned
4-line technical caption at width//40 px, encoded at the encoder's
1 fps floor = ~2.5 min of near-still wide shot + 4 s dense cards).
Every one of those facts was TECHNICALLY honest; none of them was
watchable. Honest review is necessary; it is not sufficient.)

WHAT LANDED (CPU-side law + wiring; zero pixels burned by this entry):
(1) isaac/cine_law.py — THE REVIEW-CAMERA LAW, CPU, --self-checkable
    (CINE_LAW_SELFCHECK_OK, 37 items incl. a pass over the REAL
    v2_cut key-event ledger and a PIXEL pass): segment_plan derives an
    edit plan from observe.key_events — first authority_change and
    mission_complete -> wide (angled aerial, 25 deg elevation over the
    ledger's own action fit, not the 1000 m stage bounds); task rows ->
    follow the HAND the order was GIVEN TO (a task aimed at the DEAD
    node rover_a keeps the camera ON the dead node: the tasking
    failure is watchable, not narrated away); work_started /
    debris_cleared / discovery / confirmed -> the SITE (the manifest's
    own marker position) and SITE SHOTS ARE STICKY (the t=235
    authority edge and the same-hand re-task at 240 do NOT yank the
    view off the debris-clearing shot); comms rows -> follow a cam
    agent among the row's endpoints, preferring whoever is already in
    shot. Zero-width same-instant shots are refused (mission-start
    bookkeeping rows narrate, they do not cut); candidate shots under
    5 s are dropped (comms-flap rows must not strobe the edit) and the
    previous shot persists — while EVERY crossed row still rides the
    bottom HUD band + events.jsonl. THE CAMERA MOVES; THE ROBOTS DO
    NOT: positions come ONLY from pose_at rows (nearest-row law, no
    interpolation) and marker positions; every cut's `why` names its
    ledger row; the whole plan rides meta.json — the edit is auditable.
(2) --cine in isaac/visual_playback.py (additive; WITHOUT the flag the
    file behaves byte-law-identically to the entry-41 recordings):
    one extra camera /PlaybackCams/cine driven per frame from the
    plan; COMPOUND geometric bodies (uav = quadrotor: body + crossing
    arms + 4 rotor discs; rover = chassis + cabin + forward BLADE (the
    push_debris specialist recognizable BY its tool) + skirts; c2 =
    post + mast) on ONE heading Xform (visible heading on the derived-
    yaw law; hiding the body prim covers its subtree, so the eye-black
    law survives compound shapes); name tags PROJECTED through
    cine_law.cam_basis — which MIRRORS render_playback.look_at_orient,
    and --gfx-check item 7 EXECUTES that agreement (quaternion -Z/+Y/
    +X vs the pure basis) to 1e-4 on the installed pxr, strata up,
    zero Isaac. Recording cadence becomes a stated SIM cadence
    (--cine-dt 0.5 nominal; wall capture times still ride every row).
(3) THE HUD, as the brief asked: the enormous 4-line technical caption
    is REPLACED IN THE PIXELS by a minimal mission HUD (3 slim top
    rows: PLAYBACK+engine / mission+t+objective / task+net; bottom
    band: newest recorded events + outcome-when-it-exists), on slim
    TRANSLUCENT strips (the solid black band was half the obscuring),
    edges-only by law. THE AUDIT CHAIN DID NOT MOVE: the 4-line
    technical caption law still rides EVERY events.jsonl row under
    "caption" (the entry-41 auditor's byte target — HUD_AUDIT_OK (198)
    re-executed on the reviewed recording after this change), the
    burned text rides beside it as "hud_burned", and the PLAYBACK
    line is HUD ROW 1 — smaller, never absent (the pixel test READS
    BACK the amber row; PRESENT-1's class pinned on the new burn).
(4) --compact-cards (encode_video/presentation): the SAME cited
    lines from intro_lines/summary_lines, FILTERED to a handful
    (+engine +playback rows; a stamped-model scenario defers rather
    than paraphrase), CARD_NOTE kept at index 1 with a pair-render
    must-differ-bytes pin. EXECUTED on a COPY of the reviewed
    recording (out/e41b_probe_rec; pinned dir untouched): 16+150+16
    frame presented copy, 2 s cards, 22.8 s total — compare the old
    dense 4 s cards.
(5) tests/test_e41b_cine.py (9): the plan on the REAL v2_cut ledger
    matches the brief's beat list (wide -> uav at the comm cut ->
    rover_a through the tasking failure -> rover_b reassignment ->
    site from work_started through confirmed -> wide at goal_met),
    every cut cites a row, tiling exact; camera math from recorded
    rows only; HUD on the real run carries PLAYBACK + Rule-Based;
    pixels in/out tests; sidecar readers tolerate the new keys while
    "caption" stays verbatim; compact-card cited-line + note-row +
    byte-pair laws. PYTEST (system python) 315 passed / 8 skipped in
    627.52 s (entry 41: 306+8; +9 here). VISUAL_PLAYBACK_CHECK now
    58 items; VIEW_GFX_CHECK 13 (executed with the venv python,
    strata UP); --ui-check 20. The ffmpeg/encode skips EXECUTED with
    the venv python on REAL bytes (the copy encode above). The venv-
    RL pair NOT re-run: no RL file moved.

THE BATCH-CHECK / OBSERVATION "FAILURES" — INVESTIGATED SEPARATELY,
SUPPRESSED BY NOTHING, VERIFIED FROM THE LEDGERS IN-SESSION:
(A) BATCH_CHECK FAILED (out/isaac_batch_20261201_135643/
    batch_report.json, verified by re-reading it): all_ok=false from
    EXACTLY two entries — out/x1_adaptive_live_d0 and out/
    x1_adaptive_live_cam2_blind_u, each fails=1, each
    unconverged=[rover_b/crash_w_t00243.00.png] — the SAME capture,
    the SAME frozen feed hash (771fa16b… present in both dirs'
    render_convergence.jsonl, and identical to the 2026-11-26
    defect per entry 29: bytes that match across sessions are bytes
    never written). NEW FACT, and the docs were stale on it: entry
    30-era DESIGN said "THE ONE REMAINING FAILURE (cam2_blind_u)";
    this batch d0 joined it (2/173 captures, same victim index —
    step right before the t=245 world edit, random victim dirs =
    entry 29's "cross-run GPU flakiness, not content" reading,
    strengthened). The capture itself is a declared NEGATIVE CONTROL
    (sim never resolved crash_w for rover_b before 245) and re-
    renders CLEAN in the targeted probe (out/render_probe_x1_adaptive_
    live_cam2_d0/warm_probe.jsonl: converged:true, 3 fresh hashes).
    So: (a) real render-pipeline flakiness, guarded not eliminated;
    (b) the validators are RIGHT — pixel_audit refuses from the
    ledger BEFORE pixels, isaac_observations keeps the frame out of
    brackets/candidates and FAILS LOUD (entry-27 author law executing
    as specified). NO threshold, law, pin or FAILED line was touched.
(B) "observation-validation failures" in the same window = the SAME
    two rows surfacing as ISAAC_DETECTIONS_FAILED (1/22 in d0, 1/11
    in cam2_blind_u; counted by re-grepping the jsonls: d0 21 AGREE+1
    RENDER_UNCONVERGED, blind_u 10+1). out/x1_adaptive_live_v2_cut —
    the dir the video is made from — is CLEAN: 23/23 AGREE, no
    unconverged ledger row (verified directly).
(C) A NEW one this session FOUND AND FIXED HONESTLY (not a sim bug):
    tests/test_experiment_package.py::test_presentation_layer_answers_
    and_agrees failed after the author's window — the packager now
    indexes EVERY recording dir a run carries (its md has one section
    per stamp, headers name them) while the test hardcoded the ONE
    pinned stamp 20261123_221210 for BOTH the sidecar consistency and
    the every-still-exists loop, so the 12-01 recording's real stills
    looked like phantoms. Fixed by parsing each section's stamp and
    running the teeth per-section (sidecar check on sections that
    HAVE a sidecar — asserted at least one; existence check against
    the dir THAT section indexed). A test that fails on a workflow
    SUCCESS (a new recording landed) was the bug; the packager and
    the index were right. 7/7 green after; full suite above.
OPEN follow-ups this investigation LEAVES STATED, not quiet: the
targeted A/B probe for BOTH this batch's casualties is now scripted
into tools/e41b_cine_window.sh step 2 (probe both dirs; writes only
out/render_probe_*); a full stage-B re-render (all ten dirs, ONE
render generation) remains the author-window decision (it would
legitimately flip d0/blind_u green only if flakiness does not recur —
and if it DOES recur at the same step, the prim-hide swap at t=245
becomes the prime suspect and gets its own probe); DESIGN's older
"one remaining failure" sentences should be read as of batch 11-26,
this section is the 12-01 state.

GPU — NOT TOUCHED, AGAIN BY LAW: tools/e41b_cine_window.sh (NEW,
author-side, E41B_AUTHOR_WINDOW=yes guard — the same lesson as the
41b predecessor: a health preflight PASSES in exactly the wrong
place, the agent session IS the healthy requester, so the flag is the
guard) does, in one trap-guarded run: CPU preflights of the NEW code
(cine self-check, 58-pin window gate, ui-check, venv gfx-check)
BEFORE any kill; the two-dir A/B probe; then the ONE targeted
recording ./isaac/visual.sh out/x1_adaptive_live_v2_cut --offscreen
--cine --speed 8 --cine-dt 0.5 (~800 frames ~10-13 min at the
measured ~0.7 s/frame); strata BACK + verified; then CPU encode
"$VENV/bin/python isaac/encode_video.py <newdir> --fps 12.5 --present
--compact-cards --card-seconds 2" (= ~64 s of demo for the 400 s
mission, a STATED ~6.2x presentation acceleration, frame->sim-t rides
the sidecar) and tools/e41_hud_audit.py on the fresh rows (HUD_AUDIT_OK
expected — if the presentation HUD drifted the audit chain the entry
is NOT done). NO --cine pixels exist until the author runs it; no
GPU claim is made here. EYEBALL PASS STILL OWED (no image encoder
in-session) — it now covers the cine reel when it exists.
WHAT DID NOT MOVE: every pinned digest/ledger/frame/mp4 (the reviewed
recording untouched; the encode executed on a COPY at out/e41b_probe_
rec); class submission + checkpoints + bills/hyperparams; the 4-line
caption law; the validators and their FAILED lines. tools/e41_gpu_
window.sh's --speed 40->10 line (the author's, uncommitted at session
start) rides this commit — it is the parameter the reviewed
recordings actually rode.

12.9.19d — ENTRY 41c (2026-12-01): THE PRE-FINAL-VIDEO DIAGNOSTIC
GATE — FIVE STILLS, MECHANICAL VERIFICATION ONLY, HUMAN INSPECTION
PENDING, AND THE FINAL VIDEO WAITS.

(the author's correction, verbatim where it binds: "Your Strata-backed
session cannot visually inspect image pixels... Do not attempt to judge
whether screenshots or videos look good using tools that cannot provide
actual pixels. Do not claim visual verification based on successful
rendering, file existence, checksums, or metadata." The brief's eight
items: five named close-up views; programmatic camera/clip/bbox/
visibility verification; projected px sizes ("not a tiny dot"); asset<->
agent association; stills + LABELED CONTACT SHEET to an accessible dir;
exact paths + mechanical results reported; PENDING marked explicitly;
"Stop before generating another final video.")

THE CPU LAW (isaac/diag_law.py, DIAG_LAW_SELFCHECK_OK 45): the five
requested views are FIVE STATES of the entry-41b --cine review camera
at plan-derived t (wide shot rides the first wide segment's own t0 =
the first recorded row; a follow rides its segment MIDPOINT; the site
shot rides the site segment's t0 = the work_started instant, pile
present, clear-edit not yet). shot_plan returns ONE entry per REQUESTED
shot — a ledger-unbacked view is a REFUSAL naming why, never an
invented t. AUTHOR_LABELS map the brief's words ("camera rover",
"push/pull rover") onto the plan's GROUND-CUT ORDER because this x1
fleet holds NO such class (scenario blocks give BOTH rovers a camera
rig AND push_debris — the in-session fleet-role table + why-rows are
the truth, not my labels). The v2_cut plan (REAL rows) pins subjects
[None, uav, rover_b, rover_a, crash_w] at t = 0.1/42.55/83.55/112/205
— my early draft assumed rover_a first and THE ROWS OVERRULED IT (the
partition recut at 75.1 precedes the dead-radio tasking cut; the
75.0 node_down cut is dropped by MIN_SEG). THE MINIMUM-SUBJECT LAW:
subject projected bbox max-dim >= 8% of the frame long side + center
inside the middle band (follow/site) — arithmetic, thresholds stated
in meta so the recheck re-derives identical verdicts; the rejected
v2_cut footage sat ~9x under it. Occlusion = Liang-Barsky vs the
MANIFEST's occluder boxes with the site pile EXCLUDED (its blocking
the marker IS the mission's physical claim); terrain height field NOT
modeled — stated in every result, never a silent pass. report.json +
report.md carry the PENDING line, the refusal rows, a column-meanings
legend written for a reader with no repo access, and luma REPORTED
with NO verdict attached (dark-but-watchable is a human call).
frustum_ok REDEFINED before any window ran: front-of-cam (every AABB
corner renderable), NOT in-frame — the subject of a multi-object shot
is the UNION AABB whose corners are EMPTY SPACE, so a correct wide
shot legitimately overruns the frame (onframe_frac reports the
overflow, unscored). A law a CORRECT wide shot must fail is a wrong
law, and the honest fixture caught it WITHOUT a GPU minute.

THE IN-SESSION INSTRUMENT (visual_playback --diag, ONE path inside the
ONE session, forcing --cine + --offscreen + record OFF — five stills,
no mission mp4, no stray empty visual_recording dir): per shot, set
state["t"] and run the SAME apply() the recording loop runs, step the
orchestrator, take the annotator frame (None -> a NOT-RENDERED verdict
row, never a black stand-in), burn the 41b HUD + name tags, save the
png with sha256+bytes, then VERIFY against the installed bindings:
camera ops vs the law-recomputed state (pos <1e-2 m, orient aims its
look-at target <0.5 deg, optics exact, frustum nearFar == the
clippingRange attr); the camera prim's OWN frustum matrices mirrored
against cine_law.project (p * V_frustum * P_frustum row-vector;
EXECUTED agreement 0.000 px; matrix-vs-law <=2 px per shot + a
behind-cam AGREEMENT count so the None paths can't disagree silently);
SUBJECT boxes measured by measured_world_aabb over REAL prims (the
BBoxCache child-prims local-range trap pinned by --gfx item 8; the
body box stands ENTIRELY ABOVE its origin under heading_orient — the
41b cone_orient toppling bug measured out of the shipped law);
framing/centered/clip/frustum re-derived per shot; occlusion vs the
manifest; ASSOCIATION by arithmetic (expected parts exist, carry the
material:binding relationship, the body ops equal THAT agent's own
positions.jsonl row at t <1e-4 m, heading equals heading_orient(derived
yaw); site shot: /Markers/ prim really in the measured set + WHO is at
the site from the rows). meta.json + report + the session print ALL
carry human_visual_inspection PENDING and final_video "NOT RENDERED —
brief item 8"; the static gate pins that encode_video.py still appears
in EXACTLY its three pre-41c places — --diag adds NO fourth encode
site, so there is no final-video button in this path. events.jsonl
rides diag_frame rows (byte-comparable technical caption -> the
entry-41 HUD auditor runs on the diag dir UNCHANGED) and key_event
rows with row-kind and EVENT-kind APART (the first draft's
{**e, "kind": "key_event"} would have EATEN observe's own kind —
the very index those rows exist to carry; pinned both sides).

THREE PHANTOM APIs + ONE NAME ERROR, ALL CAUGHT CPU-SIDE (the --gfx-
check law pays for itself a third time): (1) this build's GfCamera has
NO GetProjectionMatrix and Xformable NO ComputeWorldToLocalTransform —
both AttributeError'd while probing; the frustum accessors
(ComputeViewMatrix/ComputeProjectionMatrix) are the REAL path, and the
phantom spellings are pinned ABSENT by the static gate so a future
edit cannot re-introduce an API that does not exist HERE; (2) frustum
nearFar is a Gf.Range1d (GetMin/GetMax), not the Vec2f the
clippingRange ATTR uses — subscripting AttributeError'd on first run;
(3) --diag's row-writing block referenced len(tags) that NOTHING in
the file bound — a NameError that would have died AFTER saving the
stills, at the evidence-writing line, at GPU time, past every
preflight. The static answer: diag_law.lint_never_bound (ONE law,
both 41c tools + visual_playback ride it; teeth pinned in diag_law's
self-check: names a never-bound LOAD, passes names bound elsewhere,
FAILS LOUD on a renamed gated function, ClassDef-has-no-.args trap
fixture-pinned). The lint caught the recheck tool's OWN first draft
(math) the same session — the class is real twice, not once.

THE CPU AUDITOR (tools/e41_diag_report.py, DIAG_RECHECK_SELFCHECK_OK
17): re-derives EVERYTHING the report claims that the ledgers can
reach — the plan (key_events -> segment_plan -> shot_plan), cameras
(camera_for_shot), px sizes/center/depths/overflow from the stored
AABB through the tag law, the framing/centered/clip/frustum VERDICTS
from stored px + meta thresholds, the whole-shot verdict as the AND of
its own stored flags, occlusion vs the manifest with stored
exclusions, association AND-chains from stored per-agent fields, the
site marker inside the stored subject_prims, png sha256+bytes, the
PREP manifest DIGEST, meta<->report identity, events cross-links
(diag_frame <-> report entries; key_event rows RECONSTRUCTED to
observe rows), and the PENDING/final-video law in BOTH meta and
report.md. Ten NAMED perturbations prove the teeth (px sizes edited,
framing/clip verdicts flipped, png hash edited, camera moved 40 m off
the ledgers, t drifted, PENDING erased in meta, threshold zeroed to
pass everything, verdict hardened on a passing still, key_event row
that ate its event-kind, PENDING erased from report.md); the fixture
is built from the REAL v2_cut ledgers BY the diag law itself (never
hand-stamped), and the fixture must itself pass >= 3/5 — a fixture
that manufactures failures everywhere trains the auditor on fakes.
The overview-box lesson rode WITH the measurement: the first fixture
bracketed cluster_lists (every recorded t) — a box the stage never
holds at ONE instant — which inflated the subject until a correct
wide shot read SEE-CHECKS.

THE SHEET (tools/e41_diag_contact_sheet.py, CONTACT_SHEET_SELFCHECK_OK
12): labeled 3x2 mosaic (640x360 tiles, aspect-fit NEVER stretched) +
PENDING banner INK + per-tile captions read EXCLUSIVELY from
report.json (zero new claims); refused/unrendered cells are LABELED
dark panels, never black holes or stand-ins. PRESENT-1 teeth: labeled
vs UNLABELED renders DIFFER IN BYTES, and every caption band /
refusal panel / banner has MEASURED light-on-dark ink, proven against
an ink-free unlabeled control. Sidecar contact_sheet.meta.json hashes
every tile source png (== the report's hashes, pinned in pytest) and
the sheet itself. Primary font == presentation._CARD_FONTS[0]
(one house face across the documents the author uploads).

WHAT THE CPU SIDE PREDICTS (fixture over the real ledgers, NOT stage
measurements): all five shots ledger-backed, t = 0.10/42.55/83.55/
112.00/205.00, subject spans 9.9-135.2% of the long edge (uav 3-m box
9.9%, rovers 13.6%, site marker+pile 63.5%, cluster wide 135.2% with
on-frame overflow REPORTED) — vs the rejected footage's ~1%. ALL FIVE
MECHANICALLY-OK at law level. THE PIXELS DO NOT EXIST: GPU NEVER
touched, Strata NEVER stopped (it serves this conversation — the
window is author-side BY LAW, guard refusal EXECUTED and logged), NO
--diag still was rendered by this session, and no claim here says any
still LOOKS acceptable.

THE WINDOW (tools/e41c_diag_window.sh, ONE author command):
E41C_AUTHOR_WINDOW=yes guard (refusal EXECUTED, rc 1, nothing killed)
-> EIGHT CPU preflights with Strata UP (cine/diag/visual self-checks,
ui-check, gfx-check on the venv pxr, recheck self-check, sheet
self-check, hud_audit self-check) -> pre-kill probes -> kill + TRAP
restart/verify on ANY abort -> ./isaac/visual.sh
out/x1_adaptive_live_v2_cut --diag -> STRATA_VERIFIED_UP BEFORE any
CPU step -> DIAG_RECHECK + HUD_AUDIT on the fresh rows (a FAIL means
the audit chain drifted and the entry is NOT done) -> copy stills +
reports to deliverables/entry41_diag/<stamp>/ + contact sheet THERE
-> print exact paths + PENDING. encode_video.py appears NOWHERE in
the script (pytest pins the invokable spelling absent; the honesty
line saying so stays). The FINAL VIDEO render is authorized ONLY
after the author's ChatGPT/eyeball feedback on these stills and the
corrections they demand.

tests/test_e41c_diag.py (x11): executed self-check gates x3, real-
ledger shot law + minimum-subject arithmetic on v2_cut, the frustum
redefinition both ways, the guard refusal EXECUTED (its log read as
evidence then removed — a test that litters out/ teaches people to
ignore out/), no-final-video-path + strata-law pins on the window
script, font law, recheck->sheet CHAIN on one fixture dir (hashes
cross-bound after swapping real 1280x720 PNGs — the recheck never
decodes, the sheet decodes), and the never-bound lint over every 41c
production path. (SYSTEM pytest 326 passed / 8 skipped in 710.14 s —
and the FIRST full-suite attempt was KILLED at ~74%: Strata alone
holds 47.5 of 59 GiB RSS, an OOM-class kill; my compound wrapper
reported "exit 0" because that was TAIL'S exit — entry 40's "a
notification is not a completion" rhyme caught ME this time; the
re-run logged PYTEST_RC INSIDE the log (out/e41c_pytest_system_
2.log; the killed first attempt rides on as out/e41c_pytest_system_
OOMkill_incident.log).)

ENTRY 41c POST-MORTEM (same day, the author's failure report + a
second CPU session): THE WINDOW RAN AND PRODUCED NOTHING. The author
ran the guarded window; out/e41c_diag_window_20261201_215934/ carries
eight GREEN preflights, the law swap ("778 map prims hidden behind
778 cubes; 0 names unresolvable"), then a dead python and NOTHING
ELSE: no diag dir, no deliverables/entry41_diag, strata restored by
the trap (STRATA_VERIFIED_UP). (1) THE FIRST REAL EXCEPTION, read out
of visual_diag.log rather than assumed — the libxml2 asset_converter
errors are the DOCUMENTED startup noise (pinned NOTE, on no playback
path), and the "law swap" line was NOT the cause, it SUCCEEDED:

    File "…/isaac/visual_playback.py", line 2630, in main
      rc = _session(app, mission, args)
    File "…/isaac/visual_playback.py", line 697, in _session
      rp = part(UsdGeom.Cylinder,
    File "…/isaac/visual_playback.py", line 657, in part
      g = geom_cls.Define(stage, path)
    pxr.Tf.ErrorException: … UsdStage::_IsValidPathForCreatingPrim …
      'Path must be an absolute path: <>'

(2) FAILURE STAGE: stage creation, lighting and the law-swap all
completed; the death sits in 41b's --cine ROBOT-BODY CONSTRUCTION
(the uav rotor loop), BEFORE the cameras, before the --diag setup,
before the first annotator frame — i.e. no diagnostic work of any
kind had begun, let alone rendering. (3) ROOT CAUSE, SdfPath rules:
the 41b loop interpolated FLOATS into the prim NAME — "rotor_" joined
with sx,sy -> "rotor_-1.6_-1.6" — and in an SdfPath a '.' is a
SEPARATOR while a segment may not START with '-' or a digit, so pxr
Tf WARNS "Ill-formed SdfPath … at character 27 ('-'): expected end of
path" (omni.usd MUTES warnings — the window's log shows only "USD
Warnings … currently muted") and the path COLLAPSES TO EMPTY; Define
then refuses the empty path, several frames away from the f-string
that caused it. (4) WHY EVERY PREFLIGHT PASSED: the --cine body block
had NEVER executed anywhere before this window — no --cine pixel ever
existed — and the --gfx item that touched compound bodies built a
fixture named a plain "rotor": PRODUCTION naming was never executed
by any check (the entry-41 auditor's lesson, "the check must run on
the production path or it certifies a fiction", re-earned — this time
at GPU-session cost instead of figure cost).
(5) REPRODUCED CPU-ONLY on the installed pxr (venv python, in-memory
stage, no Isaac, strata up, seconds): Sdf.Path of the 41b spelling
-> isEmpty, not absolute; Define raises the window's EXACT error
text; the Tf warning prints visibly outside Kit. (6) THE FIX, as
small as the bug is wide: names are index-based now (CINE_ROTORS =
rotor_0..3 zipped with CINE_ROTOR_XY in the ORIGINAL 41b order —
geometry identical to the millimetre, no cinematic change); ONE
part-name law CINE_PARTS is read by the builder, by --diag's
association check and by the --gfx assertion; diag_law gained
illegal_path_segments (pure-CPU SdfPath segment law, teeth both ways:
"rotor_-1.6_-1.6"/"-x"/"6bad"/"b.c" flagged, "rotor_0"/"/" legal);
the builder Defines THROUGH a _legal() guard so a bad name fails
with the LAW NAMED at the call site.
(7) THE CHECK NOW RUNS ON THE PRODUCTION PATH: the whole --cine body
block is extracted into module-level build_cine_bodies (+ module-
level ground_ring); _session's --cine branch CALLS it and --gfx-check
item 11 CALLS IT on an in-memory stage: built children EXACTLY equal
CINE_PARTS, all 15 parts material-bound, the ops/mops/marker_prims
driver contract intact, every produced prim path passes
illegal_path_segments, and the ill-formed spelling is executed as a
CONTROL (collapse + raise). REGRESSION PROOF, EXECUTED:
out/e41c_crash_regression/visual_playback_buggy.py is the shipped
file with the 41b loop RESTORED; running the preflight gfx-check on
that copy dies rc=1 at the guard ("ILL-FORMED prim path '…
rotor_-1.6_-1.6' … This exact bug killed the author's 2026-12-01
--diag window…" — gfx_check_ON_buggy_copy.log), i.e. the author's
retry aborts at preflight C (static spelling pin) and E (executed
call) with NOTHING killed. (8) THE LAUNCHER, the author's item 7:
isaac/visual.sh is CLEAN (it ends in `exec`, so its rc IS the
python's); the conversion risk was THIS window's own line —
`./isaac/visual.sh … --diag 2>&1 | tee log || say "…"` — a pipeline
whose exit belongs to TEE plus an `|| say` that CONTINUED after a
dead Isaac process; the failure then only "ended" because step 4
happened to find no diag dir. Now: NO pipe on the Isaac line,
VIS_RC=$? captured and ISAAC_PROCESS_RC echoed into the log, a
nonzero rc ENDS the window (the EXIT trap still restores strata), and
every CPU step is gated on its OWN rc=0 AND its named verdict token
(DIAG_RECHECK_OK / HUD_AUDIT_OK / CONTACT_SHEET_OK) with RC= echoed
inside each log, the deliverables copy cmp-verified byte-identical,
zero stills = FAIL, and WINDOW COMPLETE printable only after all of
them (bash -n EXECUTED in pytest; pins in test_e41c_diag.py). (9)
THE CLASS BIT TWICE MORE, CPU-side and cheap, worth recording as the
same lesson as the 41c phantom APIs: my new gfx item first wrote
IsEmpty() then isEmpty() — both caught by the EXECUTED gate (the
property/method split is this build's truth, now a comment); and my
new "the buggy f-string is absent" static pin SELF-SATISFIED because
my own explanatory comment reproduced the buggy literal — the repo's
PARTS lesson, first time it has bitten a PIN. Gates after the fix:
DIAG_LAW 45->48, VISUAL_PLAYBACK_CHECK 68->76, VIEW_GFX_CHECK
21->28, e41c tests x11->x13; all eight window preflights re-run GREEN
in sequence (out/e41c_preflight_rerun_223500/); the retry command is
UNCHANGED: E41C_AUTHOR_WINDOW=yes tools/e41c_diag_window.sh. NO
still exists yet; no visual claim; NO final video; the brief's chain
(five stills -> author's ChatGPT upload -> their feedback -> the
corrections they ask -> then the video) is exactly as binding as
before, one fixed prim name away from starting.

WHAT DID NOT MOVE: every pinned digest/ledger/frame/mp4 (the diag
stills, when they exist, are NEW files beside the pinned dirs — the
run dir's ledgers/manifest are READ, never written); class submission
+ PPO checkpoints; the 4-line technical caption law; the --cine
camera/HUD/tag laws of 41b (--diag RIDES them, adds no fourth
renderer — build_cine_bodies is a RELOCATION, its geometry,
materials, ops and print text are byte-identical to 41b apart from
the rotor NAMES); validators/thresholds/FAILED lines; NO training, NO
RL number consumed, NO hyper/reward/bill/draw moved; NO Entry 42
started (brief law). GPU NEVER touched by this post-mortem session;
NO claim of GPU execution; Strata NEVER stopped (the author's own
window stopped it once, and the trap brought it back verified).
EYEBALL PASS STILL OWED — it now starts at the contact sheet the
author uploads.

12.9.19e — ENTRY 41c ROUND TWO (2026-12-01 23:17 window): THE RETRY
REACHED THE PIXELS AND DIED ON A DICT KEY — AND THE EXIT CODE IT
NEVER RETURNED. NO NEW SCIENCE; THE FIVE-STILL GATE FIXED CPU-SIDE:
THE AUTHOR'S FACTS, READ FROM THE WINDOW LOG, NOT ASSUMED (the item-7
law held: no pipe, single writer, the log IS evidence): eight CPU
preflights green -> Strata stopped clean -> Isaac LAUNCHED -> still
#01_overview.png RENDERED -> `KeyError: 'assoc_ok'` ->
VISUAL_SESSION_FAILED printed -> **ISAAC_PROCESS_RC=0** -> no
report.json/meta.json -> trap brought Strata back VERIFIED. (1) THE
TRACEBACK (complete, out/e41c_diag_window_20261201_231719/
visual_diag.log): visual_playback.py:2718 main -> :2216 _session ->
_diag -> **:2124 `if entry[k + "_ok"]:` -> KeyError: 'assoc_ok'**.
The entry is built at :1832-2092 and names that field
**association_ok** (:2092) — the tally loop CONCATENATED "assoc" +
"_ok" into a key NO dict in the repo ever constructed. Root cause:
SCHEMA MISMATCH on a constructed name, not initialization order (the
field is set before the tally for every rendered shot) and not a
failure-path swap. Why eight preflights missed it: the line runs ONLY
inside the GPU window, and no --diag attempt had EVER reached it
(attempt one died at body construction). The phantom-API family's
dict cousin — constructed, not remembered — for the THIRD time in
this entry. (2) THE FIX, smallest and named: the check-field names
became ONE DATA law in diag_law (**RENDERED_CHECK_KEYS**: framing/
clip/frustum/occlusion/assoc -> framing_ok/clip_ok/frustum_ok/
occlusion_ok/association_ok), with pure-CPU functions
missing_rendered_checks / rendered_verdict_ok / tally_rendered_checks
— the verdict+tally half of the in-window summary is now ARITHMETIC
the CPU pays for FIRST: diag_law --self-check EXECUTES the crashed
window's EXACT shape (phantom present, real field absent -> NAMED
missing, verdict explicitly failed, tally counts NOTHING — brief
item 4's "no assoc_ok=True patch" honored: absence never defaults,
it FAILS and is NAMED); the recheck gained a schema gate BEFORE any
field read (absent association/luma/check fields -> named failure,
never a KeyError that buries the other four shots) and now re-derives
verdicts through the SAME rendered_verdict_ok the window scored with
— a second hand-written AND-chain was the same drift risk waiting;
its self-check grew an 11th perturbation: delete association_ok from
the fixture (the crashed shape) -> caught and named. _diag counts-init
and the summary print ride the constant (an absent field prints FAIL,
never crashes mid-window); a ZERO-planned-shot plan now returns 1
instead of "succeeding" over an empty dir; write_report renders
MISSING for an unbuilt check cell — one hole never costs the whole
uploaded report. (3) THE EXIT-0 MYSTERY, solved against the
INSTALLED source (read, never imported — probe the interface before
the process depends on it): this build (isaacsim 6.2.0-rc.14)
defaults fast_shutdown=True and its simulation_app.py says so
verbatim — "app.shutdown() under fast shutdown exits the process with
status 0; preserve the caller's exit status instead". The interpreter
is TERMINATED inside close(); sys.exit(main()) NEVER RAN; the process
status is close()'s exit_code argument (default 0). main() had ALREADY
set rc=1 in its except — it just died unexported. Fix: the ONE close
call now reads `app.close(exit_code=rc)` (the build's own documented
argument); sys.exit(main()) kept for non-fast-shutdown paths;
--self-check probes the installed file for BOTH halves (signature +
the status-0 comment); test_isaac's stale bare-close() pin updated to
the new law. NOTE kept honest, path NOT touched (brief scope):
isaac/render_playback.py still holds SIX bare close calls — the same
masking on the evidence-render path; those chains fail by
artifact/PREP absence, and no brief authorizes changing them. (4)
WINDOW SCRIPT GATES (brief items 8/9): nonzero rc already ENDED the
window (worked as designed — it is why this post-mortem has a clean
story); now ALSO: all FOUR evidence files (report.json/report.md/
meta.json/events.jsonl) required — the 23:17 dir held ONE orphan png
and none of them; contact_sheet.png + .meta.json must be NON-EMPTY
(a printed verdict token is not an artifact); and completion needs
EXACTLY 5 still PNGs — the old gate ">= 1" would have passed the
orphan png with the audit chain never run. The orphan dir
20261201_231733 stays as evidence; the retry writes a new stamp dir,
and the orphan can never be audited into a claim (recheck refuses
without report.json). (5) GATES + RUNS, all CPU, Strata UP the whole
investigation, GPU NEVER touched: DIAG_LAW_SELFCHECK_OK 48->53,
VISUAL_PLAYBACK_CHECK_OK 76->87 (the installed-build exit probe runs
--self-check itself; _venv_sp adds its 5 verified probe items to the
count — every item checked, none padded), DIAG_RECHECK_SELFCHECK_OK
17->18, VIEW_GFX_CHECK_OK 28 (item 11 still EXECUTES the production
builder; its Ill-formed-SdfPath control line rode the log again), UI
20, sheet 12, HUD_AUDIT 5, CINE_LAW 37; targeted pytest over EVERY
file that touches the edited modules (e41c x13->x16, e41b, e41 hud,
encode, isaac, presentation, visual-keyboard): 71 passed / 7 skipped
(the ffmpeg/venv skips are the documented ones). (6) WHAT DID NOT
MOVE: pinned digests/ledgers/frames/mp4s, class submission, PPO
checkpoints, simulator/venv files (the venv was READ only), scenario
ledgers, --cine/HUD/tag laws, NO training, NO RL number consumed, NO
final video (brief item 8 — nothing re-rendered, and the 23:17 run
produced NO video either: the encode call exists nowhere in the
path), Entry 42 NOT started, NO visual claim anywhere — the one
png that exists (still #1 of a crashed session) is NOT a claim: no
report/meta backs it, and HUMAN VISUAL INSPECTION remains PENDING.
THE BRIEF'S CHAIN UNCHANGED, the retry command UNCHANGED:
E41C_AUTHOR_WINDOW=yes tools/e41c_diag_window.sh — then the author
uploads contact_sheet.png + five stills + report.md; only THEIR
feedback authorizes corrections and the final video.

lesson (guard series 48th rhyme candidate, provisional): a name
CONCATENATED into a dict lookup is a CALL on an interface you never
verified — pair it with the entry-41c law re-earned the SECOND time
in one entry: a preflight can only gate code that RUNS in the
preflight, so when the risky lines cannot be executed early, make
their ARITHMETIC a function the CPU CAN execute (names as data, the
verdict+tally as pure calls) and pin the SPELLINGS statically; and
the exit code rides the same law — a status main() computed but never
exported is a success LINE from a dead process, so probe the shipped
shutdown API (READ its source) the same way phantom APIs were
probed, before the author's GPU minute depends on it.

12.9.19f — ENTRY 41c ROUND THREE (2026-12-02): THE FIRST REAL FIVE-
STILL BATCH PASSED EVERY MECHANICAL CHECK AND WAS REJECTED IN FULL —
FIVE BAD PICTURES AT GREEN VERDICTS MEANS THE LAW WAS THE DEFECT.
EVERY REJECTION TRANSLATED TO ARITHMETIC, CPU-SIDE, GPU NEVER
TOUCHED; AND THE ROUND'S FIERCETEST AUDITS WERE ITS AUTHOR'S OWN
EARLIER CLAIMS:
THE AUTHOR RAN THE WINDOW (09:17, out/x1_adaptive_live_v2_cut/isaac/
diag_shots/20261202_091747 — window gates all green: 5/5 stills,
5/5 MECHANICALLY-OK) and ChatGPT's eyes returned brief edc2: NOT
ACCEPTED — 01 robots tiny/site unclear; 02 "simple blue disk"; 03
"heavily obstructed by tree branches"; 04 "glowing yellow box",
manipulation invisible; 05 "excessively close to a huge glowing
yellow object", wreckage unrecognizable; plus the doubled 'engine:
engine:' HUD row. The batch's own numbers agree with the eyes: close-
ups 13-15% of the long edge UNDER even the old 8% floor's replacement,
05 at 63.5% OVER anything a close-up should be, camera ops float32,
occlusion tested against 778 boxes only. An honest test of the wrong
world. (1) THE LAWS MOVED, ALL AS DATA in diag_law (the brief's
"minimum necessary changes", executed on the REAL composed USD before
any gate believed them): the framing BAND [0.30, 0.62] with ONE
framing_ok carrying both edges (BOTH edges were rejected in one
review); the WIDE is a BISECTION to <=92% (place_wide replaces the 41b
fit formula, which overflowed 135% with framing_ok TRUE — the union-
AABB-corners-are-empty-space lesson one notch up; fit_ok requires
frustum_ok first, since an unprojectable box reports frac 0.0);
the close-ups ride a DETERMINISTIC LADDER (d0 = focal*span/(apw*0.42),
DIST_CANDS x AZ_CANDS, first full pass WINS, best-partial carries the
NAMED failed check — never a hidden default); CAM_ABOVE_GROUND_M 6.0
lifts lenses computed under their own hill (lift_m rides the report);
CLOSE_ELEV_DEG {follow 22, site 28}. (2) VISIBILITY BECAME A SCAN
PLUS A FIELD: scan_visible_blockers walks the STAGE (measured 1490
VISIBLE prims where the manifest knew 778; 220 law-hidden; the
whole-map TERRAIN MESH is skipped from the BOX set ON PURPOSE — one
prim swallowed every ray including the winner, and terrain lives in
its own arithmetic instead): the 9-ray rayset_clear (subject CENTER +
all 8 corners), terrain SAMPLED at 2 m ONLY BETWEEN cam and subject —
sampling clips at the subject box's own entry parameter (_seg_box_-
entry, full slab test pinned four ways) and subject points UNDER the
field are EXCLUDED AND COUNTED as buried (a ray to a buried corner is
a ray underground; all-buried => ok False with SUBJECT-BURIED NAMED) —
"the ground a subject stands in never convicts its own shot". The
whole row list is COMMITTED into meta.visibility_scan so the CPU
recheck replays the IDENTICAL rays with no stage: the window's
visibility verdict became auditable arithmetic. (3) THREE PHANTOM
APIS DIED IN MY OWN FRESH CODE, caught by EXECUTING it on the real
USD before any preflight saw it (the discipline re-earned, not
assumed): the BBoxCache ctor wants a UsdTimeCode, not a TfToken
(my first draft passed UsdGeom.Tokens.default_ — Boost.ArgumentError);
GetVisibilityInherited does not exist (ComputeEffectiveVisibility
does); BBoxCache.GetLocalToWorldTransform does not exist (Xformable's
ComputeLocalToWorldTransform + Gf.Vec4d(x,y,z,1)*M, the ONE composition
item 8 already proved). And CINE_NOMINAL_BOX's hand-written numbers
were caught TWICE by the executed gate: the uav top is the cone's
CIRCULAR base (r 0.6) not the 0.475 discs, the eye rover's x-hi is
the +X WHEEL (1.95) not the cam head (1.15) — "I wrote the interesting
part and forgot the boring one", exactly what measurement is for.
(4) A SAMPLE-LOOP INDENT BUG: x,y,z,g computed OUTSIDE the sample loop
meant only the LAST 2 m sample ran per ray and break escaped the RAY
loop; every flat/hill/off-grid fixture passed anyway — a fixture
cannot catch a law that only runs at the point the fixture already got
right — so the mid-sample ridge tooth was added (dip at 12<=y<=18
convicts despite the last interior sample being clear), and the entry-
clip fixture survived two wrong drafts before it was honest (a corner
sunk in a FLAT high field really does fly through ground: the clip
fixture needs a low RIDGE that overtakes the ray only inside the
subject footprint). (5) THE AUTHOR'S CLAIMS AUDITED FIRST (the 45th
rhyme, re-earned): my OWN round-two comments cited "veg_forensics.log
— branch boxes at z 40.6-44.8 on ALL FOUR rejected rays, lenses
0.1-1.7 m UNDER the canopy". Re-run on the installed build,
veg_forensics.py CRASHES at its BBoxCache ctor BEFORE PRINTING A
SINGLE NUMBER (out/e41c3_probes/veg_rerun.log) — the numbers were
evidence from a probe that never ran. The type census (veg_names.log)
shows RuralNE holds NO Trees/Canes prims at all (two Tree-family prims
under Urban), and the honest corridor probe run with the SHIPPED row-
builder (veg_honest.log) names Church_Roof 2.5 m from the 04 ray, the
pile's own House_6 boxes on 05 (subject content), and NOTHING within
6 m of the 03 ray the author read as branches. Every veg_forensics
citation in the law files was STRICKEN to the verified story (the
tree-fixture is now /Fixture/Obstacle/Column_1 at roof height, with
its tooth message saying OUT LOUD that it proves the LAW, not the
scene); the 03 branch pixels remain HUMAN-PENDING, never asserted as
arithmetic. The scan set is structurally complete (ZERO
PointInstancers — nothing hides from the traverse). The author's look
stays sovereign; the law tests the world, not the story. (6) THE
DEAD-LITERAL CLASS, TWICE MORE: the PLAN's mode string for the
overview is "wide", and a compare against "overview" sat LIVE one
branch over in the window's association block — a dead comparison that
left the overview shot associating ZERO agents silently (caught by the
negative pin this class already owned; fixed with the law, not by
deleting the pin); the same literal was pinned dead IN THE RECHECK too
("the literal must die in BOTH halves or the drift half-wins"). (7)
ONE provenance string: diag_law.OCCLUSION_LIMITS_NOTE is read by the
rayset result, the window, meta, and the recheck compare — a paragraph
restated per call site is a law that drifts. (8) THE RECHECK REBUILT
as the round-three auditor (DIAG_RECHECK_SELFCHECK 17->29):
placement-replay DOUBLE-SIDED — inputs re-derived from the ledgers
(nominal/site/cluster box, ONE optics table, base bearing behind the
row's OWN heading / named site bearing), THEN the ladder replayed bit-
exact from the stored inputs over the STORED scan set + the sim's OWN
src/world.py ground_at (paths named in meta, digest-bound); the
stored camera pos is the USD ops (float32) so ONLY that compare gets
T_C=1e-4, with teeth BOTH ways: the clean fixture stores the float32
round-trip itself (a 1e-6 compare would convict HONEST storage — the
09:17-era false-failure class) while 1 cm and 40 m tampers MUST fail;
occlusion re-run over the stored rows (rays/buried/tested/terrain_hits
compared); expected_parts re-derived from the ONE parts law
(body_kind -> CINE_PARTS | ground_parts); and an ERA REFUSAL (the HUD
auditor's lesson) names round-two dirs — pointing this auditor at the
REJECTED 09:17 batch prints 'predates ROUND THREE', not a mystery
failure. The fixture caught TWO of MY slips by failing on them:
placement px comes from the FLOAT64 candidate while subject_px comes
from the FLOAT32 cpos (0.9199999619 != 0.92 at 1e-9 — my fixture had
collapsed two productions into one number), and visibility rides SIBLING
to chosen, not inside it — the phantom-key family living by ASSUMING a
shape instead of READING one. (9) TESTS MOVED WITH THE LAWS: the
minimum-subject pin was rebuilt (its hand-approximated 3 m cube framed
a box the ladder never framed — the 25.6% conviction was the TEST
being wrong, fixture-not-production in pytest clothes; now nominal
box + band + centered, all from the ledgers + real terrain), the
CINE_PARTS slice pin ([4:] -> [5:], gimbal entered the law), the
rotor-layout pin now CARRIES the round-three growth honestly
(r1.35 at +-1.8: the rename fix did not redraw, THIS brief did, and
--gfx re-measured built-vs-nominal after it), the e41b camera-position
pin rebuilt against the placement laws (follow_cam/site_cam are dead
and pinned absent; the original claim survives: NO INVENTED POSE —
nominal boxes hang off pose_at ROWS, the site box brackets the
manifest marker and SHRINKS when its edit row says the debris is
gone), and test_isaac's Usd.Stage.Open pin moved SCOPE not law
(forbidden on the session path; the --gfx preflight MUST contain
EXACTLY ONE read-only open of the real map — the production-input
law enforced positively). (10) GATES + RUNS, all CPU, Strata UP
throughout, GPU NEVER touched: eight window preflights green IN
SEQUENCE (out/e41c3_probes/pf_rerun/: CINE_LAW 37, DIAG_LAW 48->76,
VISUAL_PLAYBACK 87->99, UI 20, VIEW_GFX 28->35 — items 12/13 EXECUTE
nominal-vs-BUILT on the real stage, the full stage scan, ALL FIVE
production placements on the real composed USD (overview 92.0%, uav
48.5%, camera_rover 47.0%, push_rover 36.0%, crash_site 61.8% — all
fully passing), determinism re-place equality, and a phantom probe
pinning the two DEAD spellings absent while the two REAL ones present
— plus the installed-build exit-law probe), DIAG_RECHECK 17->29,
CONTACT_SHEET 12, HUD_AUDIT 5; targeted pytest over every file
touching the edited modules 71 passed / 7 documented skips; the FULL
system suite in HALVES with RC logged INSIDE each log (Strata-loaded-
memory OOM law); the .venv-RL pair NOT re-run (no RL file moved).
(11) WHAT DID NOT MOVE: pinned digests/ledgers/frames/mp4s, class
submission, PPO checkpoints, simulator/venv files (READ only — the
terrain sampler and manifest were read, never written), scenario
ledgers, the 4x110 caption law and HUD technical laws, NO training,
NO RL number consumed, NO final video (brief item 8 still holds: the
23:17 run produced none and this round rendered nothing), Entry 42
NOT started, NO visual claim ANYWHERE (this session still has no
image encoder — every number here is mechanical; HUMAN VISUAL
INSPECTION: PENDING on every layer), the rejected 09:17 batch KEPT as
evidence of exactly what was rejected, Strata NEVER stopped.
THE BRIEF'S CHAIN UNCHANGED, the retry command UNCHANGED:
E41C_AUTHOR_WINDOW=yes tools/e41c_diag_window.sh — one author-side
window, then ChatGPT's eyes on contact_sheet.png + five NEW stills +
report.md; only THEIR feedback authorizes further visual corrections
and the final video.

lesson (guard series 49th rhyme candidate, provisional): an auditor's
evidence INCLUDES ITS AUTHOR'S OWN EARLIER PROSE — three families
converged in one round: numbers quoted from a probe that never ran
(phantom ctor again), a mode string no dict ever writes (dead literal
one branch from a pin that existed precisely for it), and a recheck
re-deriving against an input set the production code never saw
(fixture-not-production again). The correction is uniform: EXECUTE
every probe before QUOTING it, pin forbidden SPELLINGS as data in
every half that reads them, and make every stored claim REPLAYABLE
from committed inputs. And the fixture lesson inverted one more
time: when a fixture fails on the arithmetic, suspect YOUR
transcription of production FIRST — twice this round the fixture was
right and I had collapsed two different stored quantities (float64
candidate px vs float32 cpos px) into one number.

12.9.19g — ENTRY 41c ROUND FOUR (2026-12-02, commit 776bf30): THE
TRANSCRIPTION RHyme CAUGHT AT THE LAW ITSELF. THE FULL RECORD LIVES
IN THAT COMMIT MESSAGE — this section was never written mid-round, so
it is RECOVERED HERE (a doc gap, own-slip, logged): the wreckage
half-extent law had been checked ONLY algebraically (dbg5/dbg6
compared my contract against Gf's matrix UNDER MY OWN CONTRACT, so
the probe could NEVER fire), and only gfx item 14 — EXECUTING
BBoxCache on the built stage — convicted it: the half-extent along
world axis i is the i-th COLUMN sum Σj|M[j][i]|e_j, not the row sum.
chunk_a is transpose-SYMMETRIC under pure Rz and measured a perfect
0.0000, hiding the slip a whole run; the transpose candidate scored
0.0000 against the stage, and beam_b's real z half-span (1.2528 m
vs the row contract's 0.2929 m — a yawed-then-tilted long axis dips
sin(rz)*sin(rx) into z) now pins the law to the STAGE number. The
SAME round: my OWN round-three prose was probed — "the GROUP is a
Scope — NOT imageable" is FALSE here (Scope IsA(Imageable) == True;
ComputeEffectiveVisibility returns 'invisible'/'visible' TOKENS,
never bools, so `not effvis` is False for ANY token — the draft
failed LOUD instead of nodding), and Prim.IsImageable does not exist
(phantom family, pinned absent). RECHECK 29->40: the wide inputs box
= wide_box (cluster_lists died with the c2-node lesson); the
measured-vs-nominal WIDE EXEMPTION was DELETED WITH ITS EXCUSE (one
body law, one tolerance, all five — an exemption that outlives its
excuse is where drift hides; the dead spelling pinned absent in the
recheck too); base-bearing extended to wide (SUN_AZ_DEG) and close-up
inputs MUST carry sun_az_deg == the law (the walk's ORDER is an
input); meta.wreckage_prims (site -> /Wreckage/<site> + earliest
clear_t) re-computed from the manifest's OWN edits through edit_site;
the ERA is now a PRINTED stamp (meta.laws_era == diag_law.LAWS_ERA
compared FIRST, so pointing this auditor at the rejected 09:17/15:51
dirs prints "predates ROUND FOUR" and NAMES the stored era — executed
rc=1 tooth; a hand-edited stamp caught by the same compare); 7 NEW
perturbations; the fixture moved WITH the laws (fixture-not-production
re-earned). HUD item 6 finished HONESTLY: row 3's THIRD rung — even
the net_min clause overflowed at real widths (t=112/205 clipped
"… ORDER…" / "…ANSWER rover_b->…" in the 15:51 class), so the
AUXILIARY net clause leaves WHOLE, the task row stays, and band rows
ladder whole -> first clause -> t+kind ALONE: ZERO ellipses reachable
at second-and-below widths BY CONSTRUCTION (teeth pin all three
rungs). Gates now: CINE_LAW 37->45, DIAG_LAW 76->90,
VISUAL_PLAYBACK self 102, VIEW_GFX 35->41, UI 20, DIAG_RECHECK 40,
CONTACT_SHEET 12, HUD_AUDIT 5; targeted pytest 71 passed / 7
documented skips (52 + 19) — the FULL suite NOT re-run per the
brief's targeted-only allowance (no core sim file moved); NO RL file
moved; GPU NEVER touched; Strata UP throughout; NOTHING rendered.
THE ROUND-FOUR POINT: an ALGEBRA-vs-ALGEBRA probe certifies NOTHING.
dbg6 proved my half-extent contract agreed with Gf's matrix while
BOTH were wrong against the renderer, because BOTH sides used MY
TRANSCRIPTION. The gate that mattered MEASURED the stage. The
transpose hides in plain sight: every upright box has |M| = |Mᵀ|, so
the slip betrays only under tilt — symmetric cases are exactly where
index bugs go to die. And the author's own comments are EVIDENCE:
"Scope is NOT imageable" was my un-executed prose, and the new tooth
convicts it by RUNNING IsA.

12.9.19h — ENTRY 41c CLOSED + ENTRY 41 ACCEPTED (2026-12-02, the
author's VISUAL REVIEW brief): THE 18:47 AUTHOR WINDOW RAN END-TO-END,
CHATGPT'S EYES ACCEPTED ALL FIVE LOOKS **WITH LIMITATIONS**, THE
MECHANICAL RUN IS 4/5, AND THE ONE FAILING GATE IS REPORTED, NOT
CHASED. THE AUTHOR'S ORDER NOW BINDS THE VISUALIZATION PHASE SHUT:
"Do not spend more time improving cameras, geometry, or HUD
appearance" and "the priority is distributed multi-agent
intelligence, not more visualization development."

(1) THE WINDOW, READ not assumed (out/e41c_diag_window_
20261202_184719/window.log): eight CPU preflights green in sequence
(CINE_LAW 45, DIAG_LAW 90, VISUAL_PLAYBACK 102, VIEW_GFX 41, UI 20,
DIAG_RECHECK 40, SHEET 12, HUD 5), pre-kill probes OK, strata
stopped, the ONE --diag run (ISAAC_PROCESS_RC=0, single writer, no
pipe — the 41c exit law holding on its first live use), STRATA_
VERIFIED_UP, then every CPU gate green ON THE FRESH DIR: DIAG_RECHECK_
OK (273 items re-derived from committed rows), HUD_AUDIT_OK (5
caption rows byte-clean), four evidence files cmp-verified into
deliverables/entry41_diag/20261202_184719/, CONTACT_SHEET_OK, 5/5
stills, WINDOW COMPLETE with strata up. The run's dir is
out/x1_adaptive_live_v2_cut/isaac/diag_shots/20261202_184737/ and it
carries meta.laws_era == "2026-12-02 ROUND FOUR" — the era stamp
accepted the NEW batch exactly as it refuses the rejected ones.

(2) THE MECHANICAL RESULT IS 4/5, AND THE FAILURE IS NAMED, NOT
HIDDEN: meta.all_mech_ok == False. Shots 02_uav / 03_camera_rover /
04_push_rover / 05_crash_site are MECHANICALLY-OK on ALL six checks.
Shot 01_overview fails EXACTLY ONE: occlusion_ok. Its numbers, from
the report row: 6 rays tested, 3 BURIED, 1496 prims tested, hits =
["/Occluders/Box0569"], terrain_hits = 0. That prim is the manifest's
occluders[569] = "/root/World_v1/RuralNE/Pads/Pad_H6" (lo
[68,269,27.69] hi [82,281,33.19]) — a PAD slab that belongs to the
crash site's OWN footprint: the wide overview camera at
(145.6, 320.3, 105.1) looking at the union cluster AABB
(lo [70.7,233.3,31.8] hi [92.7,279.3,94.0]) has the site's own pad
inside its own subject box, so rays to the subject's OWN corners are
hit by the subject's OWN ground furniture. This is the exclusion law
under-specified: the site-pile exclusion is written for the pile, the
WIDE subject's own pad is not excluded, and the buried/corner ray set
points AT the pad. Every other check on that shot is green
(framing_ok, clip_ok, frustum_ok, association_ok, placement, camera
pos 5.7e-6 m, optics exact, orient 1.7e-6 deg, projection agreement
2e-5 px). So: the LAW of shot 01 is right, the CHECK is wrong about
what counts as a blocker FOR a wide subject. The author's brief says
verify-and-report-or-name-the-gate, NOT investigate further, so it is
REPORTED here and the visualization phase CLOSES with it ON THE
RECORD — the honest state of the accepted batch is FIVE accepted
PICTURES and a known wide-shot occlusion-check artifact, and the
final demo is NOT blocked on it (the stills and the reel ride the
same placement laws, which are green).

(3) THE HUMAN VERDICT, VERBATIM FROM THE BRIEF: "HUMAN VISUAL
VERDICT: ACCEPTED WITH LIMITATIONS. The UAV and rovers are
recognizable, the mission environment is understandable, and the
visualization is sufficient for our class project." The three
rejection classes of 09:17 (tiny robots / blue disk / branch
obstruction / glowing-box framing / too-close pile) are NOT present
in the 18:47 batch per the reviewer; the doubled 'engine: engine:'
HUD row is gone (45-item CINE_LAW engine_short + HUD_AUDIT_OK 5).
This session STILL has no image encoder: the ACCEPTANCE IS THE
REVIEWER'S EYES, recorded here, and NO visual claim is made by this
session — HUMAN VISUAL INSPECTION of the final mp4 stays the
author's pass (owed since entry 35).

(4) THE FINAL DEMONSTRATION — the brief's "generate the final
demonstration using the existing pipeline" means the 41b
E41B_AUTHOR_WINDOW=yes tools/e41b_cine_window.sh window (ONE
--cine recording + CPU encode --present --compact-cards + HUD
audit). It is an AUTHOR-GATED GPU minute by law, so this session did
NOT run it and does NOT claim a video exists; it made the pipeline
safe to run in the author's ONE window and left the trigger theirs.
Two REAL defects fixed in that script, both of which would have
burned the author's GPU window: (a) THE 41c EXIT LAW WAS NEVER
PORTED — the recording line was still `… | tee log || say "meta will
tell whether it ENDED or was cut"`, which RENAMES a dead Isaac's exit
and CONTINUES into encode_video on the corpse (the exact 23:17 class,
at the step where a lost final video costs a whole window); now NO
pipe, rc -> VIS_RC, ISAAC_PROCESS_RC echoed INTO the log, nonzero rc
ENDS the window. (b) THE STALE-DIR CLASS: the encode target was
`ls -1dt … | head -1` — after a FAILED render that line picks the
PREVIOUS recording dir and the window would launder a PINNED older
recording into a success line. Now the chosen dir must sort STRICTLY
newer than the window's STAMP AND its meta.json must show
clean_exit=true with frames>0, else the window ends. (c) encode and
hud_audit moved onto the same run_step the e41c window uses (OWN rc
0 AND the named verdict token ENCODE_OK / HUD_AUDIT_OK present in
its own log). The script's header now states these laws. bash -n
green; tests/test_e41b_cine.py + tests/test_e41c_diag.py = 25 passed;
the four CPU preflights the window runs were RE-EXECUTED standalone
this close (out/e41b_window_repreflight/: CINE_LAW_SELFCHECK_OK 45,
VISUAL_PLAYBACK_CHECK_OK 102, UI_COMPAT_CHECK_OK 20,
VIEW_GFX_CHECK_OK 41) — the author's window starts green.

(5) THE EVIDENCE COMMITTED: deliverables/entry41_diag/20261202_184719/
(8.5 MB: contact_sheet.png + five stills + report.json + report.md +
meta.json + events.jsonl + contact_sheet.meta.json) is the ACCEPTED
state, committed as a checkpoint the brief asked for. The rejected
09:17/15:51 batches stay on disk as evidence under the era refusal.

(6) WHAT DID NOT MOVE: pinned digests/ledgers/frames/mp4s, class
submission, PPO checkpoints, scenario ledgers, simulator/venv files
(READ only), the 4x110 caption law and the HUD attribution laws
byte-UNMOVED, NO training, NO RL number consumed, NO final video
rendered BY THIS SESSION (still none exists — the author's window
produces it), no camera/geometry/framing/visibility/HUD law moved
this close (the author's stop order; the wide-occlusion finding is
RECORDED, not "fixed"), NO new visualization probe, Entry 42 is
started ONLY by the sections below. Strata NEVER stopped by this
session (it served it throughout).

(7) THE ENTRY 41 PHASE LEDGER, CLOSED: entry 41 (HUD law + auditor +
demo, §12.9.19/19b), 41b (cinematic camera law, §12.9.19c), 41c
(five-still diagnostic gate, §12.9.19d/19e/19f/19g/19h). What the
phase COST and what it PROVED, plainly: two author GPU windows were
needed to get FIVE ACCEPTED stills (the first died at a float in a
prim name, the second at a concatenated dict key), and every one of
the four CPU rounds found its defect by EXECUTING against the stage
or the installed build — never by reasoning about it. The
visualization layer is now FROZEN by author order. The ONE open
visualization act is the author's own:
E41B_AUTHOR_WINDOW=yes tools/e41b_cine_window.sh (reel + encode +
audit), then THEIR eyeball pass on the mp4s.

## 12.10  Entry 42 — distributed LLM intelligence (A: PPO, B: all-LLM, C: hybrid) (2026-12-02)

THE BRIEF (author, 2026-12-02): Entry 41 CLOSED by the author's eyes
("ACCEPTED WITH LIMITATIONS"; visual layer frozen); Entry 42 = three
coordinator architectures on ONE map — A PPO baseline (existing
checkpoint + deterministic rover controllers), B all-LLM (independent
small models for UAV + both rovers), C hybrid (PPO keeps task
allocation; LLM advises/reports; EXPLICIT arbitration) — on
PhDMachine + DIRECT Lab HPC (SLURM `debug`, docs
github.com/DIRECTLab/SLURM; smoke test first); preserve the rule
baseline, the 40-s confirm rule, battery, outages; NO scripted model
conversations, NO mock inference claimed, simulator NOT rewritten, no
new robot types, no foundation-model training, protected PPO
experiments read-only; ECE 5510 due Mon 2026-12-07; "a working,
measurable experiment over additional infrastructure".

(1) SEAMS, NOT FORKS (every arm keeps the six-ledger digest contract):
src/llm_client.py — the ONLY network door (stdlib urllib, OpenAI-shape
chat, transport-injectable, retries TRANSPORT-only: a badly answering
model is a RECORDED fact, never retried away; LLM_CLIENT_CHECK_OK).
src/policy.py — POLICY_NAMES += llm, hybrid: LLMPolicy (LIVE posts
role prompt cards — tasker survey vs rover ladder, read from the
OBSERVATION SHAPE — + recent own decisions + the legal mask + a strict
JSON contract; every call LEDGERED {t, agent, legal, obs_sha, raw,
parsed_ok, fallback, action, confidence, latency_ms, tok_in/out};
malformed answers get ONE stated content retry then the SHIPPED law's
own pick, fallback-flagged; REPLAY re-serves a live run's rows and
RAISES if the re-run's legal mask or obs_sha moved — replay confirms,
never invents). HybridPolicy: PPO proposes, the advisor answers with a
STATED confidence; the override law is DATA — chosen=llm only if legal
AND confidence >= conf_min (0.8); every other outcome (silence, low
confidence, illegal, malformed, endpoint down) keeps the ppo action;
every arbitration row names its verdict. src/agent.py — the rover
grows ONE knob (target_policy, None = shipped roe-2 law byte-unchanged).
The four x42 yamls are x1_adaptive.yaml PARSED-BODY-IDENTICAL except
policy knobs + instrument (tests/test_e42.py pins it, printing the
diff KEY; the arms' identity was earlier MEASURED against the pinned
base run, all six ledgers cmp-IDENTICAL).

(2) THE MODEL FLEET, EXECUTED facts: Qwen3-4B-Instruct-2507 GGUF
Q4_K_M (lmstudio-community — the OFFICIAL Qwen GGUF repo HEADs 401
gated; the mirror is ungated and the file URL returned 200 + exactly
2,497,280,448 bytes BEFORE the download was trusted), sha256
8cdb57cbb880d313736a9bc4e3d3d2485f145b5e19cf33783746e753e82641fc.
llama.cpp master built CUDA sm_120 (conda cuda-toolkit 12.8 + gxx 12;
system gcc 14 too new for nvcc 12.8; system has NO nvcc, NO git, NO
module on compute nodes). THREE INDEPENDENT llama-server processes
(separate ports 8001/8002/8003, -c 8192 -ngl 99 -np 4, same verified
GGUF) — the brief's "three independently running instances", proven by
BENCH, not asserted: 1 instance p50 140 ms / 247 tok/s; 2 instances
p50 ~295 ms; 3 concurrent p50 ~445 ms, aggregate ~243 tok/s, GPU
12.5 GB used at 100% util (RTX 5090, node adrian). bench.json + the
slurm logs are committed under deliverables/entry42_hpc/.
SLURM trail (every failure READ from the log, never guessed): smoke
1781/1783/1790 (adrian RTX 5090 32 GB; bowser RTX PRO 6000 96 GB;
driver 615.71.10; debug partition MaxTime=UNLIMITED, 9 idle GPU
nodes); FS law — /scratch is NODE-LOCAL (jobs 1782/1785 lost their own
logs; markers from adrian AND bowser into /home READ from login prove
/home NFS-shared from kenmasters): every e42 path lives in
/home/mgrajera; shared conda cache CORRUPT (krb5) + cuda-* LICENSE
ClobberError — fixed by AVOIDANCE (private pkgs_dirs +
CONDA_ALLOW_CLOBBER via env; CONDA_CONFIG_FILE alone loses to the
system rc), the lab install byte-untouched; conda's activate/deactivate
run IN the job shell and VIOLATE set -u — under set -u the shell dies
mid-conda with NO rc and NO token (a silent-death launcher, the exact
41c class) — NO set -u in conda-using job scripts, every step still
rc+token gated (run_step, the 41c law ported); -ngs is a PHANTOM flag
(probed --help on the built server: real is -np) — the phantom-API
family re-earned at a new interface. setup 1799 E42_SETUP_OK ends with
ONE REAL completion through the sim's own door ({"action":"wait",...}
1.34 s cold, PROBE_SERVE_OK). Mission job 1802 = THREE_SERVERS_UP +
BENCH_OK inside the allocation; the ARM died on the class terrain
snapshot (world.py np.loads an absolute PhDMachine path — the sim body
lives on PhDMachine, and mutating the byte-identical arms to chase the
asset would break the matched-conditions law): so the BRIEF'S OWN
"sim runs locally OR within one allocation" resolves to LOCAL sim +
HPC inference — hold job 1803 kept the three servers up and
`ssh -J mgrajera@usu-hpc -L 800X:localhost:800X mgrajera@adrian`
(port-forward THROUGH the login jump; login cannot reach compute
directly: curl rc=7 EXECUTED) made the same x42 yamls'
127.0.0.1:800X endpoints real from PhDMachine. The endpoint IS the
config switch: zero sim-code change between placements.

(3) THE REAL MISSIONS (E42_RUN_OK = all five shipped gates green +
audit clean; digests ride scenario.json; llm_decisions.jsonl +
hybrid_rows.jsonl beside the six; full compare in
deliverables/entry42_compare/compare_20261202_231039.{json,md}):

  arm        goal (by@t)   digest8   model traffic
  x42_rule   c2@290.0      cf50e659  — (shipped law; == PINNED base, six ledgers cmp-IDENTICAL)
  x42_ppo    c2@290.0      cf50e659  — (checkpoint consulted twice, picks == the inline law on this map: MEASURED)
  x42_llm    c2@250.0      f0ec22ae  uav 1 call 425 ms 87 tok out, 0 fallbacks
  x42_hybrid c2@250.0      f0ec22ae  uav advisor 1 call 462 ms 78 tok; arbitration: llm_override x1

THE FINDING, stated carefully: at the t=92 tasking the SHIPPED law and
the trained net both pick the NEAREST hand (rover_a, 42.7 m, fix age
22.0 s); the LLM picks rover_b — its own recorded reason: "fresher fix
(2.0 s vs 22.0 s)… outdated fix reduces reliability despite proximity"
— a lawful choice (inside the mask, both hands cap-declared,
unbanned) that AVOIDS the hand whose radio dies at t=75 (the node_down
fault this map has always carried): the mission CONFIRMS at 250 s
instead of 290 s. Nothing was tuned toward that: the rule baseline,
the 40-s dwell law, the batteries and the outages are byte-identical
across arms (the arms are the SAME scenario + knobs, pinned); the
difference is ONE decision the model reasoned differently about,
traceable in the ledgers (decisions/comms/energy all gate-checked;
uav battery differs by 0.10 Wh exactly where its airtime differed).
Hybrid arbitration, exactly as the law intends: the advisor PROPOSED
rover_b, PPO held rover_a, stated confidence 0.85 >= conf_min 0.8 ->
OVERRIDE, and the mission lands on the all-LLM trajectory
(f0ec22ae) — C = A's mechanism + B's moment of insight, arbitrable
row-by-row.

(4) THE CONTRACT LESSON (the round's own defect, caught by EXECUTING
the first hybrid mission): my strict-JSON contract asked ONLY for
{action, reason}; the advisor obeyed — it argued "higher confidence"
IN PROSE (raw text on record) and emitted NO number, so the gate
("STATED confidence >= conf_min") could NEVER open: a green-armored
law whose required input the prompt never requested. Contract fixed to
ask for confidence (one line, all roles), arms re-run: the model
states 0.85 and the override fires. The pre-fix hybrid run
(digest cf50e659, conf=None x2, law correctly refusing) stays in out/
as evidence of BOTH halves: the refusal works, AND the input law
mattered.

(5) THE NO-FAKERY LAW, honored and test-pinned: no scripted
conversations exist anywhere in the repo; stub transports live ONLY in
src gates and pytest, clearly labeled; every mission row carries the
model's raw text; the DETERMINISM gate re-runs each LLM mission with
NO network from the replay rows its own scenario.json carries (the
isaac-feed precedent) and the re-run matches byte-for-byte
(f0ec22ae85a3 == replay) — a replayed row whose mask/obs moved RAISES
(the no-recorded-answer / moved-mask / moved-obs triad pinned
individually, each with its OWN replay object — exhaustion-check-first
lesson).

(6) HONEST LIMITS of what this map measures: the uav tasking seam is
the ONLY decision the map offers the models with more than a
forced-mask choice, so each mission records 1-2 model calls (rover
target_policy consulted 0 times — on a single-site map the roe-2 rung
never faces a real choice; the seam exists and is law-tested, but this
map cannot exercise it). n=1 per arm, one map, one seed — the entry
proves the ARCHITECTURE and the PIPELINE (real distributed inference,
measured latency, auditable decisions, arbitrated hybrid), NOT a
statistical claim about LLM coordinators. Three independent servers
ran and answered real prompts for the ROVER endpoints too (the bench
and health checks exercised 8002/8003; the mission armed them at
127.0.0.1:800X and simply never had a non-forced question to ask them
on this map).

(7) CORRECTION owed from the Entry 41 close: the failed 01_overview
occlusion gate named /Occluders/Box0569, which the SIM's OWN
world_edits push-lane row (boxes [537,538,539,569]) classifies as a
PILE box removed by the edit the shot frames — the round-four site
exclusion was written for the pile's OLD extent. Recorded here for the
frozen visual layer's record; the author's stop order forbids chasing
it, and the acceptance stands as the author's.

(8) WHAT DID NOT MOVE: sim semantics beyond the new seams (every
shipped path byte-unchanged — rule/ppo digests still == the pinned
cf50e659…, re-executed after every edit this round), pinned
digests/ledgers/frames/mp4s, class submission + five-page report, PPO
checkpoints (READ only), scenario ledgers of prior entries, Entry-41
visual laws (FROZEN), hyper/reward/bill/draw; NO training, NO RL
number consumed, NO new robot types; Strata NEVER stopped (the arms
need no local GPU; the models live on HPC). HUMAN VISUAL INSPECTION:
PENDING unchanged — nothing visual claimed. Entry 43 NOT started, per
order. Tests this round: tests/test_e42.py 15 items + targeted set
(policy/run_mission/rollout/comms/check/determinism/e42) green;
POLICY_CHECK_OK 44 (transport-down item pins both halves: mission
survives a hiccup via the shipped law; the HYBRID advisor's failure is
SILENCE, never a fallback dressed as advice).

(9) HPC ACCOUNTING AUDIT (2026-12-03, the author's sacct review of jobs
1781-1803 + this session's verification; per-job table and the seven
answers in deliverables/entry42_hpc/audit_20261203.md): the 23 IDs
reconcile 9/13/1 EXACTLY; IDs 1784/1786/1796, missing from my own trail,
are pinned by accounting (1786 bowser smoke + 1796 `--help` probe = the
phantom-flag probe, both COMPLETED; 1784 an early --wrap-family probe
killed at 0 s, exit 0:39). NEW CLUSTER LAWS, each EXECUTED not assumed:
(a) THIS cluster's sacct ReqTRES/AllocTRES NEVER carry a gres token —
not for our 23 jobs (whose submitted copies all DO request --gres=gpu:1)
and not for a fresh control (job 1805); the request IS live (squeue %b
shows gres/gpu:1) but the accounting DB drops it, so GPU use can only
ever be proven by RUNTIME evidence inside the job (bench gpu_samples
12.55 GiB @ 99-100 %, setup nvidia-smi + CUDA-graph timings, p50
degradation 140/295/445 ms across 3 instances on ONE device) — the
serving scripts now print nvidia-smi device + --query-compute-apps
per-PID VRAM lines EVERY run; (b) the whole-node RAM in AllocTRES is the
REPORTED default (debug is the ONLY partition, DefMemPerNode=UNLIMITED,
no --mem passed; CR_CORE_MEMORY tracks-not-enforces memory: node
AllocMem=0 at rest) — explicit --mem now on all four scripts (smoke 4G;
setup/arms/hold 16G), verified by control 1805 showing mem=4G; (c) this
login's sacct rejects -j 1781-1803 RANGE syntax ("Bad job/step") — list
IDs explicitly (that is why a range query returned silently empty once);
(d) hold 1803's CANCELLED+ exit 0:0 at 30:41 of a 150-min hold is OUR
own post-mission release (commit 3a20418's record; scancel ran via
non-interactive ssh, hence absent from .bash_history), not a cluster
kill. Both arms failures READ per log: 1800 = env lacked pyyaml (fixed;
HPC env now imports yaml+torch+sb3 — executed probe ENV_DEPS_OK), 1802 =
the class-terrain asset law. FIX, NOT RETRY: serve_run.slurm now guards
its mission steps — it asks the loaded world.py where the world lives,
checks those files exist on the node, and exits CLEAN after the bench
with E42_ARMS_SIM_BLOCKED + the pointer to the measured green path
(hold+tunnel) when they do not; guard executed BOTH ways (PhDMachine
blocked=0, HPC blocked=1, same paths printed). Audit's own
responsible-use ledger: one held probe cancelled unseen-runtime + one
~10 s control job, queue verified empty; no pinned artifact moved.

## 12.11  Entry 43 PROBE — the cooperative SAR stage, validated BEFORE any LLM arm (2026-12-03, CPU-only, scenario + tool ONLY: zero src/ files touched)

The author's brief: establish that x43 makes UAV + camera-rover +
push-rover GENUINELY cooperate, before any arm work; "smallest
geometry adjustment" was the author's hypothesis for closing the
crash_v shortcut — MEASURED WRONG, the closing lever is capability
(runs B/C below), and that honesty is the point of a probe.

THE STAGE (x43_base.yaml, planted world): crash_p (0,0) under a 20x20x3
pile slab, task_cap push_debris; crash_v (140,180) open, task_cap
survey; c2 ORDER target_site=crash_p (tier-1 knowledge); ONE armed
shovel (rover_b, lane_r 12; rover_a DECLARES push, keeps NO lane ->
honest `unarmed` reject is the ledgered fact, run D proves the
requester learns by reject); rover_a hello_s 40 (untaskable until
~40.4 — the never-heard law IS the incomplete information), rover_b
hello_s 5; faults: none; authority: shipped CONTROL map.

TWO CONFIG CHANGES ONLY (brief): (1) confirm.need: one -> two_agents —
the SHIPPED entry-26 machinery (loader -> fleet.c2.confirm_required=2 +
arms relay_provenance on the uav; loader refuses N>2 without a stated
law; c2.py rule 3 semantics UNTOUCHED — only the counted number).
(2) rover_b's work block DROPS survey (+ its draw entry): the shovel is
BUILT without the look capability. capability.py's requester-side pick
then never even sends it a look-order ("sending an order a robot must
reject is not graceful degradation, it is fiction"), which is what
makes agent.py's replace law (a SECOND accepted TASK silently evicts a
held-but-UNSTARTED one — s4's busy law protects only started joules)
unreachable through lawful tasking on this map.

FIVE probe runs (tools/e43_probe.py, rule arm = all knobs OFF, every
digest byte-stable across re-runs):
  A stage-as-configured: goal 'crash_p' c2@120.0 accept2:crash_p,
    confirmers {crash_p: [rover_b, uav] (relay_provenance names the
    shovel through one relay), crash_v: [rover_a] only}; edit t=76
    (work_start 36, 40.0 s joule, 80.00 Wh billed), BOTH crash_p
    confirms at edit+40.0 EXACTLY (the 40 s dwell law measured, not
    assumed); crash_v confirmed 53 by rover_a (locked from its t=13
    grant) — one reporter, never accepted. digest 973256f0…
  B knob ONLY (survey restored): uav double-tasks the shovel
    (task:rover_b:crash_p + crash_v at 12.00), both accepted 13.00 —
    survey EVICTS the push, ZERO world edits, two distinct reporters
    land on the OPEN site: accept2:crash_v, goal@70. digest 8c107d95…
    The capability gate, not the confirm count, is what closes the
    shortcut. NEVER re-declare rover_b survey in an arm.
  C GEOMETRY ONLY (crash_v -> (295,105), out of rover_b's spawn cone;
    survey restored): the SAME shortcut, merely later — goal@90, zero
    edits. A tasked rover walks to any open marker and its eye
    confirms. digest 2c564baf… And the camera-DOMINANCE lemma (measured
    on a ±240 m grid, step 20): the uav camera (res 2x, same optics)
    resolves EVERY point rover_a's eye resolves (worst case 220.2+171.2
    = 391.4 m < 440.3 m max; the ONE failing cell is the pile's own
    shadow). Hiding crash_v from the coordinator's lens while keeping
    it scout-discoverable is geometrically impossible — the belief
    reaches the uav via its own eye OR via the scout's REPORT.
  D COUNTERFACTUAL without the push (rover_b disarmed): NO goal row
    through t=300. The shove is GENUINELY NECESSARY: 0/81 resolving
    hover vantages pre-shove, every rover plane LOS blocked, and the
    honest capability rows on record (none_eligible:crash_p, then
    reject_task:unarmed:push_debris:crash_p). crash_v still got its
    one honest reporter — the scout role survives unchanged. 31128d06…
  E RENAMED stage (buried site sorts AFTER the open one): the SHORTCUT
    RETURNS by NAME ALONE — goal 'crash_a'@70, before the (late) shove.
    uav.py's hover-chase takes sorted(beliefs)[0], so run A's safety
    quietly depends on crash_p < crash_v. KEEP the names, or wire a
    visibility-aware chase seam; every future map edit must know this.
    0e67ad31…

FINDINGS for the arm work (measured, not fixed — no new law this
step): (1) the eviction trap is masked by capability, not deleted from
the sim; (2) hover-stare is name-ordered (E); (3) rover_a's granted
walk to crash_v leaves it 228.3 m from crash_p — OUT of its 220 m cone
— so the scout never even saw crash_p post-shove; stay-vs-walk near
the open site is a genuine leeway seam the arms will face; (4) the
uav's late crash_v confirm (t=158, after the goal latch) is ignored by
rule 3's not-goal_met guard — the counter never runs post-hoc;
(5) each specialist carries the mission lawfully: uav accepts the
ORDER, tasks with work_ok only for the authorized site, and is the
SECOND crash_p confirmer; rover_b is the only hand that can shove and
is the FIRST confirmer; rover_a discovers, asks, and is the sole
crash_v reporter.

MINIMUM ADDITIONAL WORK for the x43 arms (NOT done, per brief): the
four arm yamls (x43_base + policy knobs only, parsed-dict identity
test — entry-42 precedent), uav.task_policy live on day one; the
rover-side seams are SMALLER than claimed earlier: target_policy is
LIVE only at roe==2, so either raise rover_a to roe 2 (scenario
config, seam already shipped) or extend the same masked choice to the
roe-1 ASK rung (a few lines behind the same knob-behind-the-law
shape); a rover TASK-ANSWER seam does not exist yet at all. HPC
endpoints ride the entry-42 tunnel + serve_hold recipe unchanged (the
planted world needs NO terrain asset — the entry-42 in-allocation
blocker dies here by construction).

WHAT DID NOT MOVE: every src/ file (zero edits — gates re-executed
green on the shipped code: RUN_MISSION_CHECK_OK 45, C2/UAV/AGENT/
ROLLOUT/CAPABILITY_CHECK_OK), all pinned digests/ledgers/frames/mp4s,
class submission, PPO checkpoints (READ-only), Entry-41 FROZEN visual
laws, x1/x42 scenario yamls and their digests; NO arms built, NO HPC/
GPU jobs, NO training, NO RL number consumed, NO new robot types, NO
new simulator law (the two_agents machinery is entry-26 shipped). NO
visual claims anywhere (HUMAN VISUAL INSPECTION: PENDING unchanged).
Stopped at the probe per the author's order — full Entry-43 evaluation
awaits review.

## 12.12  Entry 44 — FINAL CLASS PACKAGING: results roll-up verified, submission built, every gate re-executed (2026-12-07 deadline; CPU-only; NO new experiment beyond the gap-fill grids already run this entry)

SCOPE LAW: finish the existing work — no new policy, model,
physical law, scenario or HPC infra; the protected baseline
(submission/ + deliverables/class_rl_report.md + every pinned
digest) stays UNTOUCHED as fallback; entry numbering unchanged.

(1) THE GAP-FILL GRIDS (run TWICE per the digest-identity law at
10:41–10:43 this morning, tools/run_grids_e44.sh, apparatus
VERBATIM entry-40: bare .venv-rl python, CUDA hidden, zero-RNG,
seeds 0–9): out/e44_g1_run{1,2} = 44 rows (ra_c + g4b × 4 arms,
the never-run battery-visible cells under a comms cut),
out/e44_g2_run{1,2} = 16 rows (confirm-dwell probe: the two new
ONE-KNOB scenario copies rl_coord_e2_l20/_l60 = e2 baseline
(150,150) with confirm.lock_secs 40→20/60 — labeled NOT-benchmark
in the yaml header). ALL 120 rows gates_all_ok; run1≡run2 digest
identity TRUE for both grids. run-2 is the identity re-verification
apparatus, NOT an independent sample — the report and tables say
so in those words.

(2) THE ROLL-UP + THE VERIFICATION PASS (tools/e44_report.py ->
deliverables/final_20261207/RESULTS_TABLES.md): every TABLE cell
independently RE-COMPUTED from the raw JSONs by an inline audit
(cell-by-cell match). TWO PROSE CLAIMS FOUND WRONG AND FIXED in
the tool (then re-run): (a) "4/10 pay +20/+110 s" at ra_c — the
LEDGERS SAY 5/10: seeds 2/3/5 land on 140 s (+20, riding the rule
arm's OWN digest 31adf457), seeds 6/9 land on 230 s (+110); the
other 5 close at 120 s — three on the blind digest, 7/8 on their
OWN 120 s digest 59c449a0 (different sends, same clock); (b) the
blind-twin citation "rule 140 / ppo 120 at c, g4 low pack" — g4's
committed twins are 80/60, not 140/120; line rewritten to state
each stage's verified values. A THIRD defect was caught in MY OWN
CORRECTION: I first wrote "(VERIFIED here:" into a tool that does
not verify — tools may not claim verification they do not perform;
fixed to "(committed:". Also re-derived row-count keys: g1=44
(22 arms × 2 stages), g2=16 (8 arms × 2) — my first glance at
summary.txt (40 lines) mis-added; results.json is the authority.

(3) THE ENTRY-34 HEADLINE GRID RE-VERIFIED ROW-FOR-ROW (the §5
table rides into the final report): out/rl_experiment_20261127_
ppo_eval{1,2}, 100 rows each, all gates OK, run1≡run2 digests —
rule 80/80/140/80/80, weights 60/270/120/60/60, ppo ×3 ALL
60/60/120/60/60, ppo_init 190/80/140/80/190, qlearn family rides
the arm names rl:0/1/2 = {1/5, 0/5, 5/5@360} EXACTLY as the
entry-39 erratum states, sarsa 570/570/550. My own check script
briefly "found" a sarsa:2 mismatch — it was MY transcription of
the table (60/60 vs 80/80 at h1/h2), the report was RIGHT; the
near-miss is recorded so the auditor can trust the pass.
G5 NOW AT n=10 (entry-40 certified G2_descriptive): 6/10 PPO
seeds close at 60 s, 4/10 (0/5/6/7) pay the inverted-habit 270 s
vs rule 80 — the earlier n=3 record understated the split; the
final report prints the n=10 numbers and §8 says the mechanism is
ledger-attributed, not ablation-separated.

(4) THE PACKAGE: deliverables/final_20261207/ — THE submission
(protected baseline kept beside it). class_rl_report.md/.pdf: NEW
body (10 sections: framing + declared-physics disclosure FIRST —
80 Wh/40 s push = ASSUMED 7200 W, 40 s confirmation dwell
declared-not-measured, synthetic-not-accident framing up front;
§4 FOUR reward experiments (γ/λ NULL, energy-pricing ppo_ra,
seeing-vs-using ppo_ev + ppo_bc); §6 three robustness families
with exact n (comms n=10 incl. the ra_c staleness mechanism +
g5 split; battery: e1 0 deaths, e2 4/4×10/10, refuse gap 0/10;
work-energy: measured cliff moves EXACTLY the declared Δ —
85.5→105.5 at 100 Wh, trap-clean 0/10 MEMORIZED vs geometry 10/10
+ 8/10 RELATIONAL; dwell-invariance) + entry-42 LLM kept as
n=1/arm preliminary future work; §8 limitations carry the honesty
ceilings). RENDERED + MEASURED: E39_RENDER_OK 5 pages @ 11pt/
1.0in Letter, weasyprint count == pdfinfo count; the bound is
ASSERTED by the tool — an intermediate render hit 6 pages and was
TRIMMED, not re-sized around (one -I-strips-user-site interpreter
miss on the renderer itself: weasyprint lives in USER site; the
fix, not the flag, was shipped). figures/: 6 entry-39 ppo_* +
2 e44 figures RE-RENDERED in the venv and sha256-BYTE-IDENTICAL
to the shipped copies (c9f91a85…, 695761b8…). checkpoints/: 31
zip+stats+diagnostics triples (ppo s0–9, ppo_bc s0–9, ppo_ra/
ppo_ev s0–2, ppo_g99/ppo_l100 s0–1, ppo_init s0) — every file
byte-identical to tools/checkpoints/ (sha-compared), zipfile
testzip 31/31 clean; READ+COPY only, training NEVER re-run.
demo/: the six accepted clips + 6 stills + source_manifest —
`e41_demo_manifest.py --verify` RE-RAN: E41_DEMO_MANIFEST_
VERIFIED (21 items). evidence/: both e44 grids' results/summary/
meta/surfaces, the ra_c mechanism ledgers (ppo_bc_0/6/9), the
D1 stage-b pair ledgers, e40_report.json + cert brackets + the
e40_g3 lock-40 sweeps, the entry-42 compare table, and ALL 25
tested rl_coord_*.yaml scenario configs. CHECKSUMS.sha256 over
185 files: `sha256sum -c` CLEAN (an xargs space-splitting slip
dropped one bracket-in-filename still from the first pass —
caught by file count, redone NUL-safe). REPRODUCE.md carries
every command; CITED_ARTIFACTS.md maps every report claim to its
committed rows; CHECKLIST.md maps package->the brief's EIGHT
requirements + the human-eyes list.

(5) THE FINAL GATE BATTERY (repo logs out/e44_gates_full_
20261203_120130.log + the four pytest logs, PYTEST_RC inside
each): CHECK 19, OBSERVE 21, RUN_MISSION 45, POLICY 44, AGENT/
UAV/C2/COMMS/ROLLOUT/LLM_CLIENT OK, CAPABILITY 11,
RL_EXPERIMENT 18, RL_TRAIN 16, RL_BPROBE 7, PPO_TRAIN_CHECK 20,
E40_REPORT_SELFCHECK 18, E41_DEMO_MANIFEST_VERIFIED 21,
REPLAY_LAW 44 (the demo label law), E44_REPORT_OK, E44_FIGURES_OK,
E39_RENDER_OK. pytest: SYSTEM interpreter in HALVES (entry-41c
law kept: Strata holds 47.5 GiB, suite stays halved, RC inside
the log): 324+22 passed / 8 skipped, rc=0+0; THE .venv-RL PAIR
DEBT FROM ENTRY 41c NOW PAID: full suite on the venv 365 passed,
rc=0. ONE RC=1 sits in the log honestly: MY `python3 -I
tools/e44_figures.py` attempt — the tool imports matplotlib and
needs the BARE VENV (its own docstring said so; my REPRODUCE line
carried the wrong interpreter — fixed in the package text; the
phantom-interpreter family strikes a fourth time: I re-earned the
lesson by executing it). NOT re-run with reason: E40_FIGCHECK
(20) — it audits e40 research figures NOT shipped in this package;
it was green at entry-40 close, and the package's OWN figures are
proven by identical re-render. NO GPU/HPC/Isaac job run for
packaging (the isaac clip rides as the accepted artifact with its
HUD audit recorded in the manifest).

(6) WHAT DID NOT MOVE: every src/ file; every pinned digest/
ledger/frame/mp4; submission/ + deliverables/class_rl_report.md
(the fallback baseline, git-clean); every pre-existing scenario
yaml (the two e2_l20/_l60 files are NEW one-knob probe copies,
labeled NOT-benchmark, never mixed into a benchmark claim); all
PPO checkpoints (READ+COPY); hyper/reward/bill/draw constants;
NO training, NO new law, NO new robot type, NO HPC job, NO RL
number consumed by anything outside the class packaging. Run
grids NOT re-run (completed runs stand; experiments already
green are not repeated). NO VISUAL CLAIMS: the PDF, the 8
figures, the 6 clips and 6 stills need the author's eyeball pass
(CHECKLIST §4) — HUMAN VISUAL INSPECTION: PENDING.

## 12.13 Entry 45 — the held-out SAR generalization grid: frozen PPO vs an unfamiliar mission (2026-12-03; CPU-only; ZERO src/ changes; NO training)

THE QUESTION (class brief, entry 45): can the previously trained,
frozen PPO coordinators make effective task-allocation decisions when
a SAR mission combines unfamiliar uncertainty, comms disruption and
resource constraints? RL experiment first; demonstration second.

**THE CONTRACT FIRST (the brief's "do not assume" law, re-earned).**
`src/policy.py`: the ONLY decision any family gets is the uav tasking
seam — `wait` or `task candidate i` over at most PPO_CAND_SLOTS=2
candidate rows `(current?, outdated?, fix_age/60, dist_to_tasker/100,
site_dist/100, already_tasked)` + globals; eval = deterministic
argmax. NO navigation, NO rover reasoning, NO mission planning is in
the action space, and this entry NEVER touched the sim to pretend
otherwise. Battery level rides ONLY the `ppo_bc`/`feas` side
(§12.9.13 blind law: the channel changes none of blind ppo's numbers).

**THE HELD-OUT FAMILY: `rl_coord_e45` + pack twins `_la`/`_lb`**
(scenarios/rl_coord_e45*.yaml). crash_n under a planted slab (the
e1/e2 always-blocked law: unresolvable from ANY vantage until an
armed push); crash_s out of every eye at t=0 (691.4 m uav spawn /
403.6/418.7 m nearest rover approaches) whose belief ARRIVES only
when the committed chase law parks the uav over the primary (426.2 m
< 439.8 m pinhole radius; measured t=120) — a REAL secondary consult
with a committed hand (busy-reject branch AND free-hand branch both
ledgered). Hands 20 m vs 250 m (rover_b spawn VERBATIM e2-certified).
uplink_cut [c2,uav] 0..100: c2's ONE ORDER (rule 1, no nagging)
queues and FLUSHES at link reopen — deliver t=100.517 measured,
first consult t=102 where rover_a's fix is 42 s (outdated tier,
stale_task_ok 60 knob) and rover_b's is 2 s. Packs (150,150)/(65,150)/
(150,65) = certified E2_DRAWS members. `confirm.need: two_agents`
(entry-26 shipped law as CONFIG): c2 rule 3 latches goal_met on ANY
confirmed marker and a lone rover walking past crash_s CONFIRMED the
first smoke at t=210 with the only push still walking — two confirmers
make the PRIMARY site (hover dwell + shoveled-hand dwell, e43's
measured pairing) the only latchable one. No authority/confirm/energy/
comms LAW changed.

**THE ONE-KNOB TWIN LAW IS NOW MECHANICAL, not eyeballed (the entry's
hottest new law).** A hand-typed `_lb` silently shipped a `uav:` block
with ONLY `start:` — the loader DEFAULTED everything (rc=0!), the
ledger screamed it (zero uav traffic; goal never reachable), and only
a FLAT VALUE DIFF of the stored scenario vs the parent caught it. The
fix: twins are BUILT from the parent's bytes (header = twin's own,
body = parent's verbatim + exactly `variant:` + one `battery_wh`), and
`tools/rl_e45_cert.py` re-proves the flat diff (== {variant, one
battery leaf}) at EVERY cert run: E45_TWIN_OK. Comments NEVER prove a
twin; the diff does. (Parent headers themselves carried stale draft
numbers — 705/461/436 m era + "(250,-290)" + "12 s fresh" vs the
measured 691.4/454.1/426.2 m, (320,-270), 2 s — all corrected to
ledger-measured values, and a FALSE comment "rovers HELLO upward only
to the uav" died: comms.py HELLO is a broadcast to EVERY in-range
node; rover_b beacons reach c2 DIRECTLY at 200.6 m from t=15.)

**CERTIFICATION ORDER (entry-30/37 law honored, pre-registered):**
arithmetic + E2_DRAWS lock the trio -> fixed_a/fixed_b CONTROL ARMS
measure the hand bills ON the benchmark geometry BEFORE any learned
row: NEAR 81.70 Wh, FAR 87.66 Wh (`out/e45_scan1`; the bracketing
claim in the yaml headers became measurement, not hope) -> grid: 3
scenarios x 25 arms (inline, rule_based, feas, fixed_a/b, ppo:0-9,
ppo_bc:0-9; TRAINING seeds matched) run TWICE -> `tools/rl_e45_cert.py`
E45_CERT_OK: 75 rows x2 digest-identical row-for-row, all gates OK,
the PHYSICS LAW re-checked per cell (bill>pack ⇒ die+slab-stays+NEVER;
bill≤pack ⇒ no death), the feas crossover PROOF from ledgers (lb
beacons at the consult straddle FEAS_BILL 85.0: a 149.x vs b 64.x),
deaths ledgered (`la`/fixed_a 64.14/80 billed, SHUTDOWN t=143; `lb`/
fixed_b 58.45/80, SHUTDOWN t=233). Run-2 is the apparatus proof,
NEVER an independent sample — said in those words in every table.

**THE RESULT (deliverables/entry45_sar/): decision-level transfer is
perfect; the failure is structural.** Blind `ppo` tasks the NEAR hand
at the first crash_n consult in ALL 30 cells (10 seeds x 3 twins —
pick column, T3: every cell rover_a, `*` = stale-tier dispatch):
parent 10/10 @200 s (it BEATS the law's 290 s), `lb` 10/10 @200 s,
`la` 0/10 — every seed's 65 Wh hand dies mid-shove, slab intact,
NEVER. `ppo_bc` (never saw this map: e2 is single-site, all-fresh,
250/250, fault-free) flips exactly with the 65 Wh pack: 10/10 @290 on
`la`, 10/10 @200 on `lb`; where capacity is uninformative (parent) it
SPLITS 4@200/6@290 — the capacity lesson transfers, the speed lesson
does not uniformly. The shipped law is the mirror failure: fresh+near
-fix-first tasks rover_b on EVERY twin = the 150 Wh hand on two twins
(YES 290) and the 65 Wh hand on `lb` (NEVER + SHUTDOWN). `feas` alone
closes all three (200 s on lb) — with the honest wrinkle logged: its
committed 85.0 gate UNDER-calls this far bill (87.66) by 2.66 Wh (an
86 Wh pack would fool it and die — CERT-1's mis-margin family); the
measured crossover is safe because 64 << 85, not because the gate
matches the bill. The `fixed_*` bracket pins every outcome to the
HAND, never to cleverness; 90 s of mission time = pure travel cost.

**NEW vs TRAINED (the axis map, deliverable 5, grounded in the
training yamls):** a/b trained TWO beliefs, capability masks and
near/far SITE asymmetry (156.2 vs 408.5 m, names swapped between
stages); c trained the uplink_cut + stale-tier dispatch; so e45's
TRULY new axes for blind ppo are (i) battery capacity — structurally
invisible to it, training packs 600/600, zero deaths ever — and (ii)
belief ARRIVAL mid-mission (a/b/c seed everything at t=2). For
ppo_bc, the capacity lesson (incl. the exact 65/150 pairs) IS trained
but ONLY on e2's single-consult world; here it must act across a
cut uplink, a 42 s stale candidate, 20-vs-250 m speed asymmetry, a
second site and mid-mission arrival — it does, 10/10 per twin,
untuned. Mild feature-range extrapolation (fix/100 ~2.48-2.99 vs
trained ~1.04-2.35) is recorded, not smoothed. n=10 = deterministic
CENSUS of the training seeds: NO significance statistics anywhere,
per-seed rows printed so anything can be recounted by hand.

**DEMONSTRATION (deliverable 7, honest by construction):** two
LEVEL-2 ledger-driven PLAYBACK clips + 8 stills via `tools/ppo_demo.py`
(entry-34 pipeline, CPU): parent law-290-vs-ppo-200, and `la`
law-YES-vs-ppo-dies-at-143. `demo/manifest.json` pins every sha256 +
source row dirs. NO Isaac 3-D clip: `isaac/manifest.py` requires
MAP-based scenarios and this is a planted empty world — inventing
terrain for the renderer would violate the replay law; the map-twin +
GPU-window route is documented in `demo/README.md` as AUTHOR-RUN ONLY
(Strata law: this box serves the agent's own model; an in-session GPU
window self-severs). Figures `e45_1` (choice=consequence, per-twin
completions; laws INK, families house hues, NEVER = dark X —
palette validator ALL PASS, green contrast WARN relieved by letters +
table views) and `e45_2` (pick matrix) re-render sha-BYTE-identical
(E45_FIGURES_OK). HUMAN VISUAL INSPECTION: PENDING — no in-session
image encoder; zero visual claims.

**TOOLS (new, none retrain anything):** `tools/run_grids_e45.sh`
(GRID_RUNS_DONE), `tools/rl_e45_cert.py` (E45_CERT_SELFCHECK/
E45_TWIN_OK/E45_GRID_IDENTITY/E45_CERT_OK + `out/e45_cert_facts.json`
= the ONLY bill/death source), `tools/rl_e45_timeline.py` (per-row
ledger timelines: ORDER queue/deliver, beacon-drop counts, every
consult with the considered candidates as the LAW saw them, busy-
reject/ban/none_eligible chains, SHUTDOWN rows, energy exact-sums,
the "blind observation carried NONE of these numbers" note),
`tools/rl_e45_tables.py` (T1 bracket / T2 laws / T3 seeds+picks /
T4 identity), `tools/e45_figures.py`. GATES executed: RL_EXPERIMENT_OK
x2 (75+75), RL_EXPERIMENT_CHECK_OK, E45_* as above, REPLAY_LAW_CHECK_OK,
PPO_DEMO_OK x2, bash -n, py_compile; pytest in the gate battery below.
Session trivia kept honest: `tail -8` -> `tail -n 8` (flag law, again).

**WHAT DID NOT MOVE:** every `src/` file; the Entry-44 submission
(`deliverables/final_20261207/`, `submission/`) and every pinned
digest/ledger/mp4/class report; the PPO checkpoints (READ-ONLY — no
training command exists in this entry); hyper/reward/bill/draw;
x1/x42/e43 yamls; the Entry-41 FROZEN visual laws; NO new robot type,
NO new simulator law, NO new LLM interface (brief: LLM optional-
secondary — NOT built), NO HPC/GPU/Isaac job, NO Strata window.
The only NEW scenarios: the e45 trio (the e45p_* probe idea was
SUPERSEDED by fixed-arm control rows on the benchmark itself — the
yaml headers say so). The class `submission/` fallback stays
UNREPLACED; entry-44 remains the submitted package, entry-45 is
committed SEPARATELY per the brief.

## 12.14 Entry 46 — independent specialist intelligence and selective communication (2026-12-03; CPU grids + THREE LIVE llama-server arms on the lab HPC; src/ = decision/accounting interfaces ONLY)

THE QUESTION (brief): can RL/agents help a team decide HOW to
coordinate when a specialist holds local feasibility information the
coordinator cannot see? Effect A = centralized tasker +
deterministic specialist executors + automatic reporting; B = the
same seams driven by small MODELS + automatic reporting; C = models
+ SELECTIVE reporting; rule/PPO baselines matched. The stage: e45's
held-out SAR map with the COORDINATOR'S BATTERY CHANNEL DARK
(hello_battery FALSE) — packs live only in the owning hand's gauge.

SEAMS SHIPPED (all default-OFF; zero-src-identity preserved — the
x46 fixed-arm bills land within 0.003 Wh of e45's):
* rover `task_answer_policy` {feas_answer|llm}: consulted ONLY when
  capability.judge physics says YES (physics-NO answers ride
  shipped VERBATIM, ledgered by ABSENT select note — the llm runs
  show the t=121 why:"busy" ANSWER with no call behind it); mask
  accept/reject(+ask-once); reject why in {energy,judgment};
  feas_answer PRICES its own bill from its OWN datasheet (raise on
  missing gauge/dist/speed/draw — "a claim without a mechanism is
  never a 0"); Ctx.battery_left() takes NO name argument (fuel-gauge
  law: an agent cannot read another's pack, structurally).
* rover `report_policy` (llm): OPTIONAL-voice only — contact_report
  [report,hold] and status_disclosure [state,withhold] after an
  ENERGY reject; mandatory comms (ANSWER handshake, CONFIRM, HELLO,
  relays) NEVER in any mask; check.py pairs disclosure rows both
  directions + 3 new tamper catches (forged exec why / forged hold
  row / forged battery ANSWER).
* ask protocol: ONE QUERY per site (q_task), four re-decision
  triggers, grace max(grace_s,20); unit-measured cost 95 vs 90 s;
  NEVER exercised live in 91 missions (labelled, not hidden).
* uav `rejected_whys` kept from ANSWER payloads; the obs key rides
  ONLY llm-kind taskers AND only non-empty — pinned TWICE by
  machinery (pytest test_ppo_vector caught the training-obs widening;
  the x42 obs_sha replay guard REFUSED an always-key version on
  committed traces; and the full suite later caught the first uav
  read of .kind breaking a duck-typed spy -> getattr, missing label
  = NOT-llm). uav refuses a feas_answer task_policy at load (no
  gauge to price with — theatre guard).

MEASURES: grids x46{,_la,_lb} and x46_*_fa {inline,rule,fixed_a,
fixed_b,ppo x10} ran 2x (+3rd pass post-uav-fix, digest-identical);
tools/e46_cert.py E46_CERT_OK (twin/chain FLAT VALUE diffs —
phantom-config family law; hidden bills re-measured 81.697/87.663;
per-cell physics: accepted-unaffordable MUST die, feas-accept-on-
seam = apparatus bug, an LLM accept-die is a REPORTED bad decision
not a gate failure; HELLO-battery wire scan zero hits in 91 rows;
contrast + negative-control existence gated); telemetry (payload
bytes only, never-sent vs dropped counted apart, energy by mode,
inference per seam: 21 calls, 0 fallback, per-seam tokens/latency).

HEADLINE (T1-T3): physics-only death cells re-derive EXACTLY under
the hidden channel (lb rule/fixed_b/inline die mid-push; la ppo
census 10/10 die); the executor seam converts EVERY death to
survival — la ppo 10/10 death -> 10/10 ok@290; lb rule NEVER+death
-> ok@200 (refusal 63.37 Wh on air + ban-law re-task). NEGATIVES:
la_fa/fixed_a NEVER w/ 99 holds (rigid requester relocates failure
death->non-completion; physics says that tasking was unwinnable
anyway — no single-message blame); llm arm never offered the push
on la; ask never live; withhold never live.

LIVE ARMS (HPC route reused; job 1853 adrian RTX 5090, runtime
nvidia lines + sacct CANCELLED+ trail committed; first-from-this-box
tunnel needed adrian host key pinned THROUGH the jump): 7 missions,
n=1, E46_RUN_OK each (participation: selects x calls x fallbacks;
NOT_EXERCISED labelled). §9 ATTRIBUTION (measured): the NEVER->200
gain is IDENTICAL in the rule ablation -> attributed to seam+local
information, NOT to model reasoning; the llm coordinator's 3
reasoning texts made the inline law's picks (digest BYTE-equal);
the llm refusal SAVED the mission but put "energy" in reason, not
why -> wire why=judgment -> the battery number was computed and
NEVER SENT (never-sent, not lost — exactly the brief's distinction,
in our own arm). Model arithmetic wrong-but-action-right on la
(64.38 Wh "covers 30+80"); raw texts committed verbatim.

PACKAGE: deliverables/entry46/ (BRIEFING / INTERFACE / RESULTS
(tables generated from machine facts) / CONCLUSIONS / REPRODUCE;
configs = the 13-family yamls; evidence = 4 grid row-sets + run-3,
5 cited cell ledger-sets, 7 llm run dirs (llm_decisions raw text
incl.), telemetry/cert/tables JSON+MD, HPC hold evidence). NO
figures/clips (nothing visual to inspect; HUMAN VISUAL INSPECTION:
nothing owed). final_20261207/ + submission/ UNTOUCHED.

GATES: policy66 agent59(+14) uav60(+1 consumer-law update) c2
comms rollout check22(+3) run_mission; E46_BUILD_OK E46_CERT_OK(6
runs) E46_CERT_SELFCHECK E46_TELEMETRY_OK E46_TABLES_OK E46_RUN_OK
x7; venv pytest FULL 365 passed post-fix (the one failure the suite
CAUGHT and I fixed the same day); system-halves + bash -n +
py_compile clean. WHAT DID NOT MOVE: energy/comms/authority/confirm
laws, every pinned digest/ledger/report (spot + run-3 digest
identity re-proved after the uav getattr fix), checkpoints
(read-only, never retrained), no new robot types/world engine/
training/HPC infra; Strata untouched.

## 12.15 Entry 47 — selective communication made DECISIONAL: the hangar stage makes the optional REPORT the only lawful knowledge path, and a one-number local criterion beats unconditional reporting where a choice exists (2026-12-03/04; CPU-only; live-LLM stage BLOCKED by cluster outage and CLOSED OUT per author instruction — zero inference claimed)

STAGE (scenario + policy arms ONLY + two loader fixes): x47 family
(20 yamls, tools/e47_build.py from x46 bytes; flat diffs re-proved
at cert time from the DUMPED scenario.jsons). crash_t planted under
a 50x50 m hangar (roof band z 3..10): loader-verified rover_only_lock,
re-swept 5 m by tools/e47_scan.py (E47_SCAN_OK: blindness on strict
aerial grid; rover_b spawn eye resolves at 111.8 (near)/200.2 m
(far, 19.7 m margin); rover_a never untasked (355/429 m); antenna z
3.5 IS inside the roof band so any radio leg through the footprint
dies — scan proves the decision legs never cross it). The ONLY
lawful path from "a hand knows" to "the fleet acts" is the OPTIONAL
contact REPORT — exactly the entry-46 seam's channel. Mandatory
channels untouched BY CONSTRUCTION and by measurement (goal_met at
EXACTLY 290.0 s in 16/16 cells).

LOADER LAWS LEARNED (src/run_mission.py, RUN_MISSION_CHECK_OK 45->47):
(1) a rover_only_lock claim on a PLANTED map must be checked against
the scenario's OWN world.boxes — _wreck_check now mirrors
rollout.py:312 (World.empty() + planted-boxes injection); my own
scan's first version used bare World() and "found" LOS failures from
the REAL wrecked-site terrain (phantom-world costume); (2) gate
pair: honest planted hangar at the real map's box-free corner passes,
hangar-removed raises.

ARMS (src/policy.py, POLICY_CHECK_OK 66->76): auto_report /
silent_report / selective_report (raises without select_dist_m;
disclosure mask raises — no criterion = apparatus bug, never 0);
A = no knob (shipped auto-send). Inline coordinator EVERYWHERE; no
answer seam (the shipped TASK-accept ACK {yes,q_mid} is NOT the
seam — my first cert gate conflated them; the seam speaks why:/
battery_wh). Zero shutdowns (energy is not this axis).

THE RESULT (16 cells x 2 runs, E47_GRID_OK + E47_CERT_OK +
E47_AUDIT_OK — tables+prose re-derived from RAW ledgers):
- INTERFACE EXERCISED BOTH WAYS: 19 report rows / 17 hold rows
  (entry-46's "4 consults, 0 withholds" closed); auto arm
  wire-IDENTICAL to no-knob default (byte-multiset equality) — the
  seam costs ZERO.
- SOLO maps: report -> belief@2 -> task:rover_a:crash_t:stale@102
  -> walking resolve@saw158/188 -> walking-dwell CONFIRMED@198.0/
  227.0 (before arrival); hold -> ZERO wire (audited), c2 never
  told. c2 relay timeline: spawn-eye contact delivered 100.22
  (through the whole cut), walking contact 160.3/188.3, confirm
  200.3/228.3 — never latched (one lawful ground eye per hangar
  site: two_agents structurally cannot fire there — stated limit).
- CONTESTED maps: the premature-report cost is REAL but SMALL and
  lands on the SURVEY site: crash_s first-confirm 247.0/245.0 vs
  235.0 (+12.0/+10.0 s) + 45 m wasted leg (+1.0 Wh); the replace
  law (sorted-belief + holds(assignment) + walking-not-busy)
  pre-empts the mid-walk crash_t task at 121-122; nobody ever
  confirms crash_t there. THE STACK, not the communicator, prices
  the report — communication advantage is CONDITIONAL on the
  coordinator's clock.
- B130 (report iff sight<=130, criterion in config AND in every
  decision row reason): never worse than A, strictly better on BOTH
  far maps (hold: 0.00 vs 5.54-6.63 Wh drive, ~760 fewer
  non-HELLO bytes, survey 10-12 s earlier); IDENTICAL to A on both
  near maps (the only consult sits at 111.8 m — reported as a
  null result). HONEST CONFOUND stated: 130 m was calibrated by me
  against the planted 111.8/200.2 (58 m margin) — the experiment
  shows a matched local criterion reproduces the situationally
  better choice at zero behavioral cost; the UN-calibrated chooser
  (arm C) is the open gap.

OPEN GAP (loud): ZERO live LLM evaluations. usu-hpc unreachable
(TCP 22/4242 "Network is unreachable", 100% packet loss) from
2026-12-03 into 2026-12-04, probes spanning ~45 min; watcher
stopped per author close-out; NO job ever submitted (queue never
touched); NO model substitution attempted or permitted in this
comparison. Resume = one command: E47_HOLD_MIN=75
bash tools/e47_hpc_llm.sh (entry-42/46 route UNCHANGED; self-
cleaning trap; participation+isolation law in tools/e47_run.py;
T3/T4 wired into tools/e47_tables.py --llmrun). The deterministic
ablation (T4) compares the model's per-consult decisions against
the four fixed patterns — entry-46's "the seam, not model
reasoning" is the pre-registered expectation, reportable either way.

GATES: policy76(+10) run_mission47(+2) agent uav c2 comms rollout
check22; E47_BUILD_OK E47_SCAN_OK E47_CERT_SELFCHECK E47_GRID_OK
E47_CERT_OK E47_AUDIT_OK E47_TABLES_OK TRACE_OK x16; venv pytest
FULL 365 passed rc0; system halves 204+6/142+2 rc0+0; bash -n +
py_compile clean. FIRST GRID SILENTLY SHRANK TO 24/32 CELLS
(word-split ate the empty A-arm suffix) — caught by the manifest
row-count guard, FULLY RE-RUN; cert self-check caught the flat-key
leading-dot fixture bug (third member of that family); audit caught
my own relay/driver/row-filter definitional slips before commit.
WHAT DID NOT MOVE: every sim law, all pinned digests/ledgers/
checkpoints, final_20261207/ + submission/ (UNTOUCHED), e45/e46
packages; no new robot/world law/RL training/Isaac infra; NO GPU
used anywhere; Strata NEVER touched. PACKAGE deliverables/entry47/
(146 files, CHECKSUMS.sha256 -c CLEAN). HUMAN VISUAL INSPECTION:
nothing owed (no visual artifact ships).

## 12.16 Entry 48 — WHO MAY DECIDE when higher command is unreachable: fixed authority arrangements vs bounded delegation on one matched SAR stage (2026-12-04; CPU-only; ZERO src/ changes; NO LLM/HPC/Isaac — per brief and the entry-47 close-out)

QUESTION (brief): rule of primacy under comms failure — who is
authorized to decide when higher-level command is unavailable, and
what does each arrangement COST. STAGE: the x47_c hangar/SAR map
bytes; 18 scenarios x48_{e,l,n}_{A,A0,B,C,D,D2} built by
tools/e48_build.py (counted-anchor edits + parsed guards +
flat-VALUE diff inside the declared set — E48_BUILD_OK). Conditions
are FAULT-TWINS (only the [c2,uav] uplink_cut block moves: e [0,100)
over tasking, l [100,220) over the work/confirm chain, n NONE).
ARMS are all knob-level on the SHIPPED authority layer
(authority.py UNCHANGED): A/A0 centralized map (rover roe 1 +
grace_proceed:hold vs roe 0); B shipped delegated map (= x47_c,
the pinned anchor); C = B's map BYTE-IDENTICAL + rover roe 2; D
policy adaptive base centralized + ONE declared grant window
[0,105) (assignment+work_action->uav); D2 = D + revoke_on_unseat.
GAP the brief anticipated, DOCUMENTED not faked: authority.py's
ALLOWED_OWNERS REFUSES "agent" for assignment/work_action (the s3
stub was never built) — a true rover-delegation map is NOT
representable, and NO permission framework was added; arm C rides
the shipped agent-side leeway ladder instead, making B-vs-C a pure
counterfactual while the joule-instant issuer check still bars
arm-C work it was never delegated (it executed ZERO work at e).

GRID: 18 cells x 2 runs (run-2 digest identity = apparatus proof;
manifest row-count guard; E48_GRID_OK/E48_CERT_OK 36 rows). check.py
AUTHORITY gate PASSED per run (it re-scores every task/answer/
revoke seat FROM THE DUMP — the enforcement claim certified, and
tests/test_x48.py proves it BITES: relabeled seat, forged revoke,
flipped work basis all FAIL the gate; clean dump passes). ANCHOR:
x48_e_B (variant-only twin) digest EQUALS the pinned entry-47 x47_c
grid digest (cert prints it; test re-runs BOTH yamls in-process
unconditionally).

RESULT (all GENERATED, tools/e48_tables.py; every RESULTS claim
re-derived by tools/e48_audit.py — 116 claims):
- GOAL MATRIX (e/l/n): A/A0 200.0/270.0/200.0; B 290.0/270.0/200.0;
  C UNMET/280.0/210.0; D 200.0/270.0/200.0; D2 200.0/280.0/210.0.
  confirm_accept=c2 is the ONE class no arm moves; every goal row
  replays the two_agents pair (>=2 distinct confirmed:crash_n).
- THE DECISION + ENFORCEMENT: under e the ORDER queues to ~100.5;
  the delegated tier idles 90 s; c2, seated with DIRECT rover
  HELLO fixes (rover_b 200.6 m, margin 299.4 m — e48_scan), tasks
  rover_b at t=10 on the c2->rover link and the goal lands 90 s
  earlier. The uav emitted ZERO task/answer rows in EVERY A/A0 cell;
  B/C emitted ZERO c2 tasks. Authority, not information: the scan
  shows rover_b's eye saw crash_t from t=1 in EVERY arm; under A/A0
  crash_t was NEVER lawfully actionable (rule-4 tasking is
  target-scoped; the uav unseated; the ONE answer_yes:crash_t@110
  arrived 99 s after the asker's comply cleared its query and was
  never acted on — ZERO pursue rows in all A cells).
- COUNTERFACTUAL B->C at e (roe ONLY): 290.0 -> UNMET. rover_b
  pursues its own eye at t=1, dwelling-confirms crash_t@41, parks
  UNDER the roof — the planted box puts its antenna (z 3.5) inside
  the roof band, killing every LOS (scan claim 5) — 278 comms drops,
  fix goes stale, the staleness law never re-tasks it, and the
  replace law pulls rover_a off crash_n at 120-121: ZERO work_start,
  ZERO confirmers, mission UNMET at 400 s. Broader rover freedom
  converted success into total failure; costs measured on the wire.
- COSTS of broader authority, loud: ask rung (A vs A0, physics and
  goal IDENTICAL in all 3 conditions): +5774/+5240/+5774 non-HELLO
  bytes, 22/20/22 asks, 21/20/22 answer_no (denial law: site in
  c2.tasked), zero benefit. Bounded-delegation mid-flip (D at e):
  one refused_work_ok@204.0 (joule check re-scored from the scenario
  window by the trace tool) PREVENTED a duplicate ~80.48 Wh shove;
  the wasted leg is 4.60 Wh drive. D2 revoke@105.0 saves it (0.09
  Wh) BUT NEGATIVE, asserted: under l/n the re-seated c2 re-tasks
  the SAME hand at 110 (pick note: EXACT 20.0/20.0 as-heard tie,
  freshness 5 s vs 50 s wins; joule@114 4 s later) — l/n drive Wh
  D vs D2 equal to the cent, and D2's GOAL COSTS +10 s there.
- LATE OUTAGES RIDE RELAY GEOMETRY: all six l cells shovel and
  confirm; the c2 latch waits because by t=220 the relay sits 809.9 m
  from c2 (crash_s park, 837 m per scan) and 6-8 held uav->c2
  REPORTs release at 263.3..273.4 exactly on horizon re-entry
  (448.4 m measured; trace asserts both distances per cell); goal
  = next c2 cycle. Under n (NO faults) 1-5 messages STILL queue —
  ALL sent at/after the goal tick (assert per cell): REACH and
  OUTAGE are separate axes; the no-outage counterpart needed ZERO
  queued messages.
- APPARATUS honesty: caught BEFORE claims — uav-geometry helper
  min(key=t) vs max (the 287 m spawn fiction, caught by its OWN
  assert against 809.9 m real); comms_queued counted every deliver
  row (t_queued ~= t_sent serialization stamps ALL messages; backlog
  = lag>1 s; caught by the "n has no faults, why 320 queued?"
  assert); builder allowed-set carried the leading-dot bug (FOURTH
  bite: declared ".authority.*" vs normalized diffs — x48_e_A
  REFUSED for its own knobs); self-check probe first tested a LEGAL
  l-member window move; my pre-compaction "6 cm margin" note was
  FALSE against the committed pick notes (exact 20.0/20.0 tie) —
  the ledger is the citation; the push cost is PER-HAND (rover_a
  80.06, rover_b 80.48), caught by the audit when I wrote one
  number. LOUD margins: relay park rides 15.4 m inside the 450 m
  horizon (the whole e-flush geometry); c2<->rover_a rides 54 m and
  walkers LEAVE it (834 m at crash_s — why c2 fixes age fix_age 50);
  arm-A claims rest on the rover_b link only.
- NOT RUN / NOT CLAIMED: zero model inferences (no token/latency
  row anywhere; the entry-47 LLM arm stays an OPEN GAP, no HPC
  connection attempted per brief); no rover-tier delegation map
  (documented gap above); NO figures/clips (HUMAN VISUAL
  INSPECTION: nothing owed).
PACKAGE deliverables/entry48/ (BRIEFING/INTERFACE/RESULTS/
CONCLUSIONS/REPRODUCE/CHECKLIST + configs 18 yamls + evidence:
grid/cert/scan/trace/tables/audit/gates/pytest logs, manifest,
cert facts, tables verbatim, 18 trace.md, 7 cited run dirs
{e_A,e_B,e_C,e_D,e_D2,l_A0,n_D}, CHECKSUMS.sha256). final_20261207/
+ submission/ UNTOUCHED.

## 12.17 Entry 49 — bounded delegation made REAL: named grant records close the entry-48 capability gap, and the ROVER tier acts on paper it can cite (2026-12-04; CPU-only; NO LLM/HPC/Isaac; Strata untouched)

QUESTION (brief): close entry 48's DOCUMENTED gap — a genuinely
bounded agent-level delegation — with the SMALLEST
backward-compatible extension, and run the matched SAR experiment
where only AUTHORITY moves. The contribution claimed: a real,
ENFORCEABLE distinction between following orders and exercising
delegated autonomy. src/ CHANGED this entry (authority/agent/check/
run_mission), every change ADDITIVE: shipped digests never move
(proved three ways below).

MECHANISM (authority.py, ~55 new lines, NO framework):
- `authority.agent_grants`: named RECORDS
  {id, agent, issuer, klass, sites, window_s} — GRANT_KEYS exactly
  those six, so a TRIGGER key (comms-gated grant) is UNBUILDABLE
  (NotImplementedError): comms can never open or close a grant,
  entry 48's law stated in the schema. LAWS, enforced at PARSE and
  again at RUN and a THIRD time from the DUMP: grantee must be a
  NAMED agent of kind rover (tiers refused); klass in DELEGABLE =
  {assignment, work_action} only (mission_goal/confirm_accept/
  route/discrimination cannot be delegated — the confirm chain
  stays c2's in EVERY cell, measured); issuer must be SEATED for
  that klass at the window open (a grant CANNOT EXCEED ITS
  ISSUER'S OWN SEAT — hand-writing the flat map to seat both legs
  on c2 + a uav-issued record = ValueError); a rover can never
  ISSUE (self-grant refused — same law as entry 48's tier stub);
  sites non-empty + declared; windows half-open [t0,t1), never
  reversed, never OVERLAPPING per (agent,klass) — decision rows
  CITE grant ids, two live records under one (hand,class) make the
  citation mean nothing; duplicate ids refused for the same reason.
- ADDITIVE LAW (the digest guarantee): `Policy.holds()` NEVER
  consults grants; delegation is a SEPARATE capability checked at
  the ACT point. map_at is byte-identical with/without records —
  the A/B digest anchors re-state this at scale (x49_*_A digests
  EQUAL x48_*_A0, x49_*_B EQUAL x48_*_B, all against the COMMITTED
  entry-48 facts JSON, and again in-process in test_x49).
- the FLAT-map form carries records too (x48 B's shape +
  agent_grants): resolve() strips the key, builds the flat map,
  seats the issuer law on the map itself. (Caught at FIRST LOAD:
  the block form alone accepted records — a map that cannot parse
  its own stage is a phantom-config-family slip; fixed BEFORE any
  run, gate pair added.)
- agent.py (delegated rung): `self_task:<site>:delegated`
  (basis GRANT, cites the RECORD, never a mid) when a live record
  covers agent+site; the joule belt RE-SCORED AT THE JOULE INSTANT
  — window live? capability.judge YES? own gauge > own datasheet
  bill (the spec `work:` sheet — a MISSING sheet is a refusal, "a
  claim without a mechanism is never a GO")? Refusal rows
  refused_delegated (physics/pack NO with the grant LIVE) vs
  refused_grant_expired (window dead), latched once. release_grant
  fires at the first act no live record covers. DUTY LAW
  (measured, then designed): at work completion self_task CLEARS
  UNLESS an assignment-class grant still covers the site — "WORK
  BUYS THE SHOVEL, ASSIGNMENT BUYS THE EYES": keeps_eye_on is a
  COMMAND law, so without assignment authority the dwell/CONFIRM
  chain never lights even though the shove happened.
- run_mission loader validates records against THIS fleet at LOAD
  (grantee exists + kind rover, every site declared) next to the
  rover_only_lock law; check.py re-scores EVERYTHING from the dump:
  record structure + issuer seats re-derived, `joule_payable()`
  re-derives lane + datasheet + capability + wh_left FROM THE
  ENERGY LEDGER, and a basis=grant row must not cite mids. Four
  new tamper catches -> CHECK_CHECK_OK (26 checks, 23 catches).

STAGE/GRID: x49 family 12 yamls (tools/e49_build.py, E49_BUILD_OK;
byte-identity to x48 twins + flat diffs inside DECLARED + parsed
guards re-proved at cert): x49_{e,l,n}_{A,B,C} + probes
x49_p_{cap,exp,batt}. A = x48 A0 bytes (centralized, roe 0 — the
A0 reparenting makes A->B->C a SINGLE-VARIABLE chain), B = x48 B
bytes (uav-delegated map, zero records), C = B BYTE-IDENTICAL +
THREE records (watch_n assignment rover_a crash_n; clear_n
work_action rover_a crash_n; watch_t assignment rover_b crash_t —
windows [0,400)); roe 0 FAMILY-wide (leeway OFF: entry 49 moves
PAPER, not the shipped leeway ladder). Probes = x49_e_C + ONE
knob: p_cap (watch_t -> test_t work_action on a task_cap:survey
site — a grant that cannot buy capability), p_exp (clear_n window
[0,6) — shorter than the walk), p_batt (rover_a pack 150->65 Wh
against an 80 Wh bill). GRID 12 cells x 2 runs (E49_GRID_OK 24
rows; run-2 digest identity = apparatus proof, the tables say so;
zero seeds, no significance statistics). E49_CERT_OK: per-cell
dumped-map + dumped-records laws, zero shutdowns EVERYWHERE (the
p_batt law's expected SHUTDOWN never fired — measured replace-law
starvation instead, see below, and the law text says MEASURED not
predicted), A/B zero delegated rows, four per-cell record
forgeries must raise, ANCHORS vs committed entry-48/47 facts.
tools/e49_scan.py (E49_SCAN_OK): the INVISIBLE-MARKER law —
crash_n is NOT resolvable from rover_a's, rover_b's or the uav's
spawn on the unedited world (the slab hides it; 20/250/289 m), so
the t=1 self-tasked walk is NOT eye-driven: position rides the
scenario's site DECLARATIONS, the same lawful knowledge source an
ORDER payload uses; AFTER the ledgered shove (remove_boxes on a
FRESH world copy — the e47 loader law) the parked eye DOES resolve
it (1.40 m, px 314.1): the dwell the assignment grant keeps has a
REAL opening. crash_t stays aerial-blind (5 m grid + exact spawn
plane); rover_b's STATIONARY spawn eye resolves crash_t at 111.8 m
(margin 108.1 m LOUD — the watch_t grant moved WHO may act on that
eye, never the eye); the parked-at-hangar antenna (z 3.5) sits
INSIDE the roof band: los FALSE to c2/uav@spawn/uav@crash_n/
rover_a (entry 48's 278-drop law, inherited honestly); and the
ISSUER'S links are NOT suppressed (brief §3): rover<->uav spawn
legs los TRUE with margins 151.2/190.0 m inside the 450 m horizon
while the e-cut pair is [c2,uav] ONLY. The relay margin stays
LOUD: uav over crash_n 434.6 vs 450 m (15.4 m).

RESULT (out/e49_cert_facts.json is the ONLY number source; tables
GENERATED by tools/e49_tables.py; traces tools/e49_trace.py
TRACE_ALL_OK 12 with per-cell ASSERTS — every grant-basis row
re-checked against the dumped records, half-open):
- GOALS (e/l/n): A 200.0/270.0/200.0 (x48 A0 rows, digest-
  identical); B 290.0/270.0/200.0 (x48 B rows); C **150.0/100.0/
  100.0** — bounded rover delegation BEATS BOTH entry-48 arms in
  EVERY condition. e_C: rover_a self-tasks at t=1 ON PAPER (no
  eye), walks, SHOVELS 9-49 under the clear_n grant (basis grant
  cited to the RECORD), and — duty law — KEEPS the eyes on its own
  site: confirmed:crash_n@89 is the hand that shoved; uav pairs it
  @142; c2 latches @150, 90 s before delegation-by-tier needed.
  l_C/n_C: the uav's EARLY dispatch re-tasks rover_a off crash_n
  before its dwell closes — the PAIR law still lands (rover_b's
  hangar-side eye 89 + uav 90 -> goal 100, the first tick of l's
  fault window): delegation does not depend on the delegated hand
  surviving the fleet's own replace law.
- THE PAIRS, as enforcement not description: same body/map/world,
  ONLY the record differs -> self_task@1 + walk + grant-basis
  work_start + ONE ledgered world edit vs NOTHING (zero decisions,
  zero joules, wheels never move); capability NO with the grant
  LIVE -> one refused_delegated, zero edits; expired window ->
  refused_grant_expired at the shovel point (assignment record
  live) vs release_grant at the window EDGE (work-only: the intent
  dies before the walk — TWO measured shapes, both pinned in
  tests); 80 Wh pack vs 80 Wh bill -> the GAUGE refuses with the
  grant live. Capability/battery laws NEVER consult authority —
  and authority's own belt re-runs them at the joule instant.
- PROBES (single-knob, single-refusal each, NEVER goal, ZERO
  shutdowns): p_cap rover_b refuses at 46.0 (physics no_cap, grant
  live — a grant cannot buy capability); p_exp refuses at the
  shovel point (paper died at 6.0, walk ends at ~9 — shorter
  window than the LEG); p_batt refuses (gauge 65 < bill 80).
  MEASURED SURPRISE, on record: the p_* order chains ACCEPT the
  crash_n work (work_ok TASK@102, accept@103) but the uav's
  three-site dispatch/replace law STARVES the shove — no rover
  ever joules — so the entry-45-style death my probe header
  predicted never happens: ZERO shutdowns, mission NEVER anyway.
  The delegation episode failing is what prices the probe, not a
  battery death; headers rewritten to ledger truth BEFORE commit.
- A/B ROW CENSUS: delegated rows ZERO across all six grant-free
  cells (rung inert without a record — the nondelegation claim is
  a COUNT, not a promise); protocol/bytes/drops/energy by MODE in
  T4/T5; computational energy: ZERO rows, ZERO inferences, stated.
ENFORCEMENT, three layers, each proven to BITE: (1) runtime — the
sim refuses out-of-authority rows at the act; (2) dump-side —
check.check_authority re-scores records + every delegated row +
the joule ledger; tests/test_x49.py FORGES five things into REAL
dumps (delete the record behind a real grant-basis work_start;
relabel an issuer to the grantee; forge a self_task into the
GRANT-FREE B dump; forge a release_grant; dress a grant basis with
a mid) and the gate REFUSES all five while both clean dumps pass;
(3) parse-side — the record laws refuse BEFORE the mission starts
(the 9-case matrix in test_x49: self-grant, mission_goal klass,
empty/undeclared sites, overlap, dup id, reversed window, trigger
key, tier grantee). Plus the family cert re-runs four forgeries
per cell every grid.
TRACE-TOOL ANOMALY, kept on record (law, not defect): p_cap's
rover_b self_task rides the WORK_ACTION record — the RUNG matches
agent+site+window with NO klass filter; the record licenses the
LEG, the klass licenses the ACT (the joule belt and the
confirm-chain duty law are where klass bites). Consistent side:
p_cap has no release_grant row — rover_b never held an assignment
grant to expire.
SELF-CAUGHT, on record: the flat-map loader refusal (above); the
agent-gate fixture had NO `work:` datasheet — the honest belt
refused a HEALTHY rover first, and the fix was the fixture (add
the sheet), never the belt; ctx.note is a no-op without
instrument=True so the note asserts moved to instrumented
fixtures; release rows are klass ASSIGNMENT (my first check.py
branch put the law under work and the forgery walked through);
the cert's B clause wrongly assumed rover_a shoves (B-e's real
shove is rover_b's, basis order, t=204) and the C confirmer law
wrongly required rover_a in EVERY cell (l/n: the uav re-tasks —
rover_b+uav carry the pair) — both rewritten to MEASURED laws
before any claim shipped; e49_scan's remove_boxes SHIFTED w.name
(stale-index phantom box) -> build_world() factory + names
captured pre-edit; the probe predictions were wrong and the
builder PROBE_TXT rewritten from the ledgers; pytest through
"`| tail`" hid the rc again — PIPESTATUS halves.
PACKAGE deliverables/entry49/ (BRIEFING/INTERFACE/RESULTS/
CONCLUSIONS/REPRODUCE/CHECKLIST + configs 12 yamls + evidence:
build/scan/cert/selfcheck/grid/cert logs + 24 grid logs + cert
facts + tables verbatim + 12 trace.md + cited run dirs + gates +
pytest logs, CHECKSUMS.sha256 NUL-safe). NOT RUN / NOT CLAIMED:
zero inferences (no token/latency row; no LLM-directed delegation
— the architecture stays READY for one: records are config data an
LLM/RL chooser could emit, nothing was built for it this entry);
no HPC connection attempted (entry-47 arm C stays unrun); NO
figures/clips (HUMAN VISUAL INSPECTION: nothing owed).
final_20261207/ + submission/ + entry-41..48 packages + every
pinned digest/ledger/checkpoint UNTOUCHED.

## 12.18 Entry 47B — the live-LLM communication experiment entry 47 left unrun, RUN: an independent small model at the selective-report seam reports 12/12, matches the auto arm byte-for-byte, and contributes MEASURED ZERO of judgment (2026-12-04; LIVE HPC via SLURM; ZERO src/ changes; the entry-42/46 serving route reused UNCHANGED)

THE GAP CLOSED: entry 47's arm C (llmC) had ZERO live evaluations —
usu-hpc was unreachable and the close-out law left a one-command
resume. Connectivity returned 2026-12-04; the FIRST bounded probe
passed (empty queue) and `E47_HOLD_MIN=75 bash tools/e47_hpc_llm.sh`
ran UNMODIFIED: hold 1887 (debug partition, adrian, RTX 5090;
THREE_SERVERS_UP with the runtime nvidia-smi trail — three llama-
server pids x 4170 MiB; same model file as entries 42/46,
Qwen3-4B-Instruct-2507-Q4_K_M.gguf 2497280448 bytes, unchanged —
NO substitution, NO rebuild), one instance PER AGENT (:8002
rover_a, :8003 rover_b; :8001 UP but NOT_EXERCISED — no uav seam in
this family, labelled never counted), four x47_*_llmC missions,
E47_RUN_OK x4, scancel, queue verified EMPTY, trap cleanup. Then
T3/T4 (E47_TABLES_OK), traces, and two NEW tools-only additions:
tools/e47b_prompts.py preserves the EXACT prompts (zero-network
reconstruction on the live code path; proof = per-call obs_sha +
mask + full ledger-row identity + digest equality vs the live dump;
E47B_PROMPTS_OK 12/12) and tools/e47b_compare.py emits T5/T6/T7 +
asserts the brief's laws per run (consult pairing report=>exactly-
1-send / hold=>ZERO bytes; rollout's shipped enabled_by delivery
law MIRRORED; crash_t tasked only after the relay lands; C==auto
digest identity; isolation; E47B_COMPARE_OK). tools/e47b_audit.py
re-derives every package number independently: E47B_AUDIT_OK
(121 claims).

MEASURED (census: n=1 per map, zero seeds, temperature 0 — no
significance statistics anywhere): THE MODEL WAS NEVER SELECTIVE:
12/12 reports, 0/12 holds; it reported at every distance up to
218.64 m — every consult ABOVE the B130 arm's 130 m criterion that
B130 held back (6/6 such consults); confidences uniformly
0.95-0.99 ("immediate reporting ensures mission safety" is the
uniform reason prose). T4 fixed-pattern ablation: always-report
(A) reproduces its decisions 4/4 — and STRONGER, the live missions
are DIGEST-IDENTICAL to the committed auto arm on ALL FOUR maps
(512195b84a03 / 70f224f6c84e / 66a6bee341ae / 33b349f22e69): the
seam + the agent's own channels did the work; model reasoning
added a measured ZERO (entry-46 law, now on the comms seam). Costs
vs B130 (SIMULATED): non-HELLO bytes +226/+226/+705/+653
(sn/c/sf/f); sf drops 57 vs 9 (the t=1 report queued into the
declared [c2,uav] cut); rover_a drive 5.96 vs 0.00 Wh on sf.
goal_t 290.0 INVARIANT in all 16 arm-cells — reporting buys
KNOWLEDGE COVERAGE (relay delivered@100.220625 -> tasked@102.0 vs
never-known under silent), not clock time. Inference (MEASURED at
the server, kept SEPARATE from simulated energy): 12 calls,
5246/732 tok, 252.445-430.255 ms.

WHY the 4B never held, LEDGER-STYLE (stated as observation, not
theory): the contact_report prompt spells what HOLDING costs
(nothing else changes; the hierarchy learns only if someone
speaks) but not what REPORTING EARLY costs (replace law pulls the
dispatched hand mid-walk on contested maps); the prior fills the
gap. A chooser cannot select on a cost the observation never
shows — the 130 m criterion needs only site_dist_m, a field the
prompt DOES show (and entry 47 already flagged its calibration
confound). The cost-aware seam prompt is an OPEN question, NOT
started (no entry 50).

SELF-CAUGHT, on record: entry-47's committed REPRODUCE §3 printed
`--llmrun DIR DIR...` but the flag is action="append" (every dir
needs its own --llmrun) — caught on first execution, corrected in
this package's REPRODUCE, entry-47's file left byte-identical; the
hold's sacct Elapsed=00:00:33 vs the hold-log wall window
(11:47:25->11:51:35) recorded un-reconciled per the entry-42 audit
law (nvidia-smi trail is the GPU evidence here); the audit tool's
first run caught its OWN gguf-regex and wording-negative bugs and
a missing literal ("0/12 holds") before any claim shipped.

GATES/REGRESSION: 10-gate battery all RC=0 (POLICY 76, AGENT, UAV,
C2, COMMS, ROLLOUT, RUN_MISSION 55, CHECK 26/23, AUTHORITY 44,
CAPABILITY 11); offline re-score of all four live dirs SCORE_OK x4
(replay rows, NO network); venv pytest FULL 376 passed RC=0;
system halves 222+7skipped RC=0 / 135+1skipped RC=0 (PIPESTATUS
law — never bare "| tail"); py_compile clean. WHAT DID NOT MOVE:
every src/ file (git diff fdca3be -- src/ scenarios/ EMPTY), every
pinned digest/ledger/checkpoint, entry-44 final_20261207/ +
submission/ fallback, entry-41..49 packages (entry-47's package
byte-identical — this addendum supersedes ONLY its open gap); no
new robot/world law, no RL training, no new scenario; Strata NEVER
touched; entry 50 NOT begun. NO figures/clips/PDF (HUMAN VISUAL
INSPECTION: nothing owed).

## 12.19 Entry 50 — the COST-AWARE prompt entry 47B left as an open question, RUN ONCE AS AUTHORED: it changes ZERO of 12 decisions, is digest-identical to the C arm and the auto arm on all four maps, and costs +56% prompt tokens to change only the model's vocabulary — the always-report pattern is PROMPT-INVARIANT and the gap moves from the prompt to the OBSERVATION (2026-12-04; LIVE HPC via SLURM, ONE hold job; the ONLY src/ change is the NAMED report_prompt key + two frozen prompt constants in policy.py; the entry-42/46/47B serving route reused UNCHANGED)

THE QUESTION (author brief "Entry 50 — Cost-Aware Specialist
Reasoning and Communication"): entry 47B measured 12/12 reports /
0 holds at the contact-report seam and hypothesised WHY — the
prompt spells what HOLDING costs but not what REPORTING EARLY
costs; "a chooser cannot select on a cost the observation never
shows". Entry 50 tests that WITHOUT assuming improvement: give the
specialist the fleet's own consequence laws (traffic bytes,
battery draw, store-and-forward drops, the replace law pulling a
hand mid-walk, the duplication hazard) and see whether report/hold
decisions change.

FOUR CONDITIONS on the UNCHANGED x47 stage (maps/roles/comms/
authority/confirm/energy laws reused from entry-47's bytes —
x50 yamls are parsed-diff-guarded copies; 16 anchors: every
deterministic x50 cell digest-equals its committed x47 twin):
A auto, B = B130 UNCHANGED (never re-tuned; the brief §5
baseline), C = the committed entry-47B LIVE runs REUSED as evidence
(configs x50_*_llmC parsed-identical to x47_*_llmC; re-scored
green x4 here; labelled, no C re-run — the queue was spent on the
new arm only), D = x50_*_llmD = the llmC bytes + EXACTLY two added
keys (report_prompt: cost_aware per rover). The ONE new spec knob
(policy.py): report_prompt ∈ {standard, cost_aware}; default
"standard" keeps the 47B bytes; report_prompt on a non-llm wearer
RAISES. POLICY_CHECK_OK 76 -> 88 items.

THE ONE-SHOT LAW MADE MACHINE-CHECKABLE: both prompts are FROZEN
at pinned sha256 IN THE POLICY GATE (C: ca8aca851a18…b84b5947 —
proved equal to the 47B PRESERVED live stream, not a re-typed
literal; D: b20f76b590c1…04fb737); tools/e50_prompts.py
re-lives the 47B preservation proof (per-call ledger identity +
mission digest identity, zero network) and every preserved D
system message must hash to the pin — so "authored once, run once,
unchanged" is proved end-to-end and a mid-experiment re-tune could
not survive re-verification. No holdout exists in the fixed
family; the package does NOT call these maps held-out for any
future prompt (brief §5, stated as limitation).

MEASURED (census: n=1/map, temperature 0.0, deterministic arms,
NO significance statistics): 12/12 reports, 0/12 holds — the
cost-aware prompt changed ZERO decisions. (t,agent,site) menus
match C's 12/12 with IDENTICAL obs_sha and legal mask; the
SIMULATOR channels of the user block are byte-identical at every
consult; the one honest second-order channel (the arm replays its
OWN recent reason strings) is counted: 8/12 raw-identical, 4/12
diverge in self-text only — it flipped ZERO actions. digest(D) ==
digest(C) == digest(auto) on ALL FOUR maps (512195b84a03 /
70f224f6c84e / 66a6bee341ae / 33b349f22e69), distinct from B130
(fe55c5ac61f9/b2db9dee3870/d648baef2f57/aa617890cd52), silent,
base-A; goal_t 290.0 in all 24 T5 cells. T9 ablation: D's pattern
is report-all == condition A's own arm law — digest identity
D==auto 4/4; entry-46 attribution law now shown PROMPT-INVARIANT
(two prompts, same pattern, same digest as the fixed pattern both
times). Costs vs the UNCHANGED B130 are IDENTICAL for D and C
(asserted equal exactly): non-HELLO bytes +226/+705/+226/+653
(sn/sf/c/f), drops 69=69 / 57 vs 9 / 26=26 / 26 vs 25, rover_a
SIMULATED drive 4.98/4.96, 5.96/0.00, 6.63/6.61, 6.58/5.54 Wh.

WHAT THE PROMPT DID CHANGE (T8, measured AT THE SERVER, kept
separate from simulated energy): confidence FLATTENED to a
uniform 0.95 (from C's 0.95-0.99); reason strings adopted the
cost vocabulary ("battery and radio costs are acceptable",
"avoids duplication risk") while ASSERTING "no prior belief"
against the beliefs line IN THE SAME PROMPT (the sighted site is
already in beliefs with seen_s == t at 12/12 consults — the
duplication cue is UNACTIONABLE in the shipped channels: a
recorded flaw of the authored prompt, kept, NOT re-tuned away per
the one-shot law); and the information's OWN price: prompt tokens
5246 -> 8198 (+2952 = +56.3%; +737..+740 per mission; first
consult 261 -> 508), completion 732 -> 813, latency band widened
(252.445-430.255 -> 305.274-486.816 ms). The model learned the
vocabulary, not the trade-off.

SELECTION EFFECT (apparatus finding): policies BUILD their own
menus — on sf B130 adds (245.0,rover_a,crash_n) and lacks
(187.0,rover_a,crash_t); on f it adds (195.0,rover_a,crash_s)
and lacks (205.0,…): an early hold deletes a walk and relocates
later sights. C-vs-D menus match 12/12 (same policy family, same
decisions); cross-POLICY per-event tables must print "NO EVENT"
rows. B130 held 6 of its own 12 events (2/1, 2/1, 2/1, 1/2) and
won the cost comparison on both far maps.

ENFORCEMENT, three layers each proven to BITE: runtime pairing
(report => exactly one send at the same t; hold => ZERO bytes)
re-scored from every dump (check.py); forgeries flipped a real
report to hold beside its send — check.score REFUSES x4 (cert) and
in tests/test_x50.py (tmp copy of a committed dump); cert
self-check caught a battery 150->140 knob as an undeclared change.
tests/test_x50.py 15 passed (variant-knob refusals; C pin vs the
committed 47B PRESERVED stream; D pin vs every preserved prompt;
variant moves ONLY the system message (obs_sha + user channel
identical); x50 anchors to entry-47; identity/distinctness; PER-
MAP OFFLINE REPLAY of each committed D dump to its own stated
digest; pairing + contamination per consult; forged hold refused).

HPC HYGIENE (entry-47 close-out law honored to the letter): ONE
bounded precondition probe (queue empty), serve_hold.slurm AS-IS,
model identity printed BEFORE sbatch (same 2497280448-byte gguf,
Dec 2 — no substitution), ports :8001-8003 free-checked locally
ON THE RECORD (47B ran it in-session only), Strata :8080 listed
and NEVER touched, ONE hold job (1889), participation census
selects==calls 12/12 EXERCISED (:8001 NOT_EXERCISED, labelled), 0
fallbacks 0 retries, scancel + queue verified empty + self-
cleaning trap. Live runs RE-SCORED offline (SCORE_OK x4 D + x4 C).

SELF-CAUGHT, ON RECORD: the builder's split_header cut at the
first `variant:` line and DELETED `scenario: rl_coord` (it sits
ABOVE variant) — its own parsed-diff guard aborted the build
before any bad yaml shipped (fifth family occurrence of the
flat-key leading-dot/anchor family of bugs; fixed by cutting at
the first CONTENT line); the compare tool's raw user-block
equality first FAILED at the four t=244 consults — root cause the
arm's self-replayed reason memory, met by COUNTING the channel
(norm_user split, simulator bytes asserted identical), not by
weakening the law; the audit's first run caught its own wrong
energy-field mirror (wh_move+wh_tx by mode), its event_sets tuples
(json stores repr-strings), its PROMPTS_OK substring double-count
(E50_PROMPTS_OK contains it), and a "+226++705" join bug; prose
caught a miscount BEFORE the audit wired it (B130 reports at 6 of
the llm arms' 12 events, not 4); an early rescore log was
ambiguously labelled — regenerated explicitly (liveD + liveC
labelled x4 each); REPRODUCE named the halves log by the wrong
file name until the audit's claim forced the fix.

GATES: battery 10/10 RC=0 (POLICY_CHECK_OK 88, RUN_MISSION 55,
CHECK 26/23, AUTHORITY 44, …); tests/test_x50.py 15 passed; venv
FULL pytest 391 passed RC=0 (376 at 47B + 15 new); system halves
222 passed+7 skipped RC1=0 / 150 passed+1 skipped RC2=0
(PIPESTATUS law, never bare "| tail"); bash -n + py_compile clean;
E50_BUILD_OK / E50_GRID_OK 32 rows / E50_CERT_SELFCHECK_OK /
E50_CERT_OK / E50_HPC_LLM_OK / E50_PROMPTS_OK (12/12 preserved) /
E50_COMPARE_OK / TRACE_OK x8 / E50_AUDIT_OK (88 claims).

WHAT DID NOT MOVE: every other src/ file, every prior scenario,
all pinned digests/ledgers/checkpoints (READ-only), entry-47/47B/
49 packages byte-identical (the C runs re-scored, never rewritten),
final_20261207/ + submission/ fallback (2026-12-07 = class-package
DATE; hand-in is an author action); no new robot/world/comms/
authority law, no new scenario/site/fault, no new LLM interface,
no RL training, no visualization infrastructure; NO HPC rebuild;
model never substituted; Strata NEVER touched. PACKAGE:
deliverables/entry50/ (BRIEFING with both prompts verbatim +
model config, INTERFACE, RESULTS (tables GENERATED verbatim from
e50_compare_facts + negative findings LOUD), CONCLUSIONS (6
findings + limitations), REPRODUCE, CHECKLIST, configs/ 24 yamls,
evidence/ (HPC console+holdlog, 4 live D run dirs with
llm_decisions+llm_prompts+trace.md, 4 B130 dirs, cert/compare/
prompts facts + all tool logs, gates, 3 pytest logs);
CHECKSUMS.sha256 NUL-safe, sha256sum -c CLEAN. NO figures/clips/
PDF (HUMAN VISUAL INSPECTION: nothing owed). THE OPEN GAP NARROWS:
"tell the model about costs" is REFUTED; what would move a chooser
is a USABLE LOCAL consequence signal (who reported what; does
command already know THIS site) — an OBSERVATION-side question;
the deterministic criterion (still author-calibrated, entry-47's
confound untouched) remains the only working chooser because it
reads a number the observation really carries.
