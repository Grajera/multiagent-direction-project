# direction-2-agent-sim

the research, named 2026-11-20: **adaptive hierarchical multi-agent
autonomy under communication constraints.** three robots and a
commander, radios with range, latency and scheduled failures, and the
question the baseline never asked: **who actually decided — and was
that agent ALLOWED to decide it?**

this repo starts 2026-11-09 as the sibling of
`~/projects/tri-agent-camera-sim`. that one is the foundation and stays
as it is: camera-only discovery, three peers, **no comms at all** — an
anti-hierarchy by design. this one turns the other question loose:
agents that talk, a command structure, and everything that goes wrong
between an order and the robot that finally acts on it.

on 2026-11-20 the user realigned the project around the research named
above: the recent sessions had drifted into render validation (the
isaac pixel audit) while the actual questions sat half-built. the
realignment touched NO code — DESIGN §12 is the map (four research
areas, what the sim already implements, what is missing), SCENARIOS.md
x1 is the first integrated experiment, and the isaac track steps off
the critical path for good.

## the four research areas (one line each; DESIGN §12 maps each to
what is SHIPPED vs PLANNED)

- **A hierarchical decision-making** — obey vs independent vs
  delegate, measured per decision. the decision ledger + its
  delivered-msg audit are REAL, `src/authority.py` LANDED
  2026-11-20 (the WHO-decides-WHAT map AS DATA, named policies
  control / delegated / centralized), and the SAME DAY the map
  became EXECUTABLE: every decision site in c2/uav/agent now asks
  its scenario's map before acting, so the same scenario under
  different maps genuinely changes WHO decides (the TASK moves
  uav→c2 under centralized; the rover REFUSES a work_ok flag whose
  issuer the map unseats; grant windows move the issuer mid-run at
  runtime). what stays PLANNED: the x1 arms-sweep itself, and a
  comms-TRIGGERED adaptive arm stays forbidden by law — grants are
  declared time windows only.
- **B multi-agent coordination** — cooperative search, shared
  information, task reallocation. the shared-info plumbing is REAL
  and audited, and SINCE 2026-11-21 (the s4 scenario) the
  coordination BEHAVIORS are REAL: an agent that finds something
  nobody tasked it to find REPORTs it; the receiver GRADES the
  information it would act on (the stale-fix law — current /
  outdated-behind-a-knob / insufficient) and either forms a NEW
  tasking decision or waits honestly (a `:stale` row carrying the
  age, or one wait row naming WHY); a redirect rule exists for a
  hand already working (busy NO -> reject cited -> ban + re-pick);
  and a discovery that reaches only a nearby agent + the UAV rides
  the relay queue to c2 exactly when an outage ends (measured on
  the REAL map with the fault injected). what stays PLANNED:
  cooperative search as its own decision class, lateral
  agent→agent proposals, and the hello_s/R sweep that would turn
  the stale-tasking-vs-waiting trade into a measured curve.
- **C capability-based task delegation** — a UAV finds debris blocking
  a site: does clearing it support the mission? is it authorized?
  which agent HAS the capability? then delegate → accept → complete,
  the robot owning the local execution decisions. the s2 work law is
  REAL, and since §12.5 step 3 (same day) the CAPABILITY half is
  REAL behavior too: `src/capability.py` DERIVES each hand's capset
  from the fleet's own work/work_action declarations (a simple
  registry — no discovery service), a site tagged `task_cap` makes
  BOTH tasking tiers pick by declared capability (a nearer
  declaring-nothing rover is SKIPPED, capability not proximity),
  the executor accepts or rejects a capped TASK over the existing
  ANSWER kind (no_cap / unarmed / busy), a reject triggers
  ban-and-retry, and no eligible hand means the site WAITS (one
  none_eligible row) — while capability and authority stay
  separate questions, proven in one trace (accept + refuse in the
  same run). what stays PLANNED in C: "does clearing serve the
  mission" as a decision class, rover→rover lateral proposals, an
  ANSWER timeout, battery-aware judging.
- **D communication-constrained autonomy** — range R, lost uplink,
  delays, reconnect, under EXPLICIT autonomy policies. the fault
  model is REAL in `src/comms.py` (s1/s2 run fault-free; s4's
scheduled uplink_cut + reconnect RUNS and its mission completes
through it — reconnect→next-lawful-command is on the ttf clock);
the policy
  law the realignment adopts — **losing comms changes what an agent
  knows, never what it may decide** — is REAL by CONSTRUCTION since
  authority.py landed: no Policy method even accepts comms state,
  grants are scenario-declared `[t0,t1)` windows only, and a grant
  row naming a comms trigger refuses. what stays PLANNED is an
  adaptive ARM ever exercising a window.

## the questions that started it (the user's words, kept verbatim
where possible — the realignment re-forges them as area lines above,
it does not replace the originals)

1. **leeway** — "when am I given the leeway to operate on my own or am
   I a pure extension of the higher level intelligence." modeled as a
   rules-of-engagement ladder per agent (extension / ask / act), swept
   against the same world so the difference is MEASURED, not argued.
2. **C&C and local distinctions** — "if the command gives the
   instruction and each robot makes its own distinctions, how does
   that work." modeled as a 40 s camera-lock CONFIRM law under a C2
   order: the ORDER is common, the JUDGMENT (is this the crash site,
   is it confirmed, when do I break off) is each robot's own.
3. **no uplink, mesh alive** — "it thinks it found the crash site —
   does it make sense for ALL the systems to respond? mission times
   should be longer and more energy. what if there is a second crash
   site we don't know is the right one — vote? explore? each agent
   have its own authority?" modeled as scenario variants: all-respond,
   nearest-N, vote, uav-commands — same world, different authority,
   scored on time-to-correct-confirm and Wh.

plus the broken-comms question: "when a UAV finds something it should
communicate in a range R to a nearby rover that it needs it to do
something. But how does it find that rover in real life?" — modeled as
beacon/hello discovery: a robot you have no fresh fix on is a robot
you cannot lawfully task. time-to-first-command is the metric.

and the interactive one: "something that does not want to be found" —
a Hider class: silent when observed, beacon battery that dies,
occlusion-seeking, decoys.

## what is NOT here (on purpose)

- **no zone/area system.** the user said so: "we really don't need the
  different areas now." navigation is continuous terrain, not a graph
  of zone slabs.
- no PhysX in the core sim. kinematics + geometry, pure numpy, like
  the baseline's rollout brain. Isaac is a SEPARATE validation and
  visualization track (author-run only, Strata-down windows) — as of
  the 2026-11-20 realignment its pixel audit is explicitly NOT a
  blocking dependency: the research never waits on a GPU.
- the core sim runs **CPU-only** — Strata owns the GPU most of the
  time and this project must never wait on it.

## cast (v1)

    C2      the higher-level intelligence. off the map, never sees
            anything directly. its "knowledge" is exactly the radio
            traffic that has arrived, stamped when it was SENT.
    UAV     the middle man the user picked for the job: relay,
            dispatcher, the fleet's eye. flies, retransmits, tasks.
    rovers  rover_a, rover_b — the hands: slow, battery-heavy, and the
            only ones who can push wreckage aside or drive into small
            spaces under it.
    sites   crash_a (hidden under a wreck, needs a rover look),
            crash_b (looks the same from the air — decoy or second
            site, scenario-dependent).

## folder discipline (the user's rule, enforced)

"keep your tests and tools in separate folders and not make one
monolith of a system — it needs to be documented so you can find them
later."

    src/        one module per concern (world, comms, c2, uav, agent,
                authority + capability (both LANDED 2026-11-20),
                rollout, check, run_mission) —
                see DESIGN.md for what each owns and what each will
    viz/        one script per chart (mission map, who-decides,
                message flow, energy, link health, scoreboard)
    tools/      scenario sweeps, comparisons — anything that drives
                runs but is not the sim
    tests/      pytest battery, incl. the comms/authority wire audits
    scenarios/  one yaml per test case (s1 + s2 + s4 shipped; s3/s5
                stubs; x1's yaml lands the day x1 builds)
    out/        runs land here, gitignored
    isaac/      the evidence-frame bridge — manifest + pixel audit are
                CPU gates; render_playback + run.sh are author-run
                (a validation track, not the critical path)
    docs: README.md (this), DESIGN.md (the brainstorm + §12 the
          realignment), SCENARIOS.md (the test cases + x1), RUN.md
          (the menu — must stay honest), NEXT_SESSION.md (journal,
          newest first), PROGRESS.md (where we left off — written
          fresh each close)

## status (2026-11-21 — every line re-measured the day it was written)

the sim is REAL end-to-end: `src/world.py` (real terrain + 778
radio-cutting AABBs + the camera resolve law), `src/comms.py`
(links/latency/bitrate/store-and-forward/faults/partitions/fix-age +
its own ledger), `src/rollout.py` (fixed tick order, tempo clocks,
capped honest energy, the decision ledger + audit, the push_debris
work hook, six-ledger digests), the brains `src/agent.py` /
`src/uav.py` / `src/c2.py` (ROE rungs 0/1/2, own-pixels law, the 40 s
Dwell, fresh-fix dispatch law, send-time beliefs, tier-1 work
authorisation), `src/authority.py` (LANDED later the same day as
the realignment — DESIGN §12.5 step 1: the WHO-decides-WHAT map AS
DATA, named policies control / delegated / centralized, adaptive
grant windows obeying the comms law by construction, the
`may_delegate` seam — and step 2 the same evening made the map
EXECUTABLE: brains ask it, they no longer hardcode it; step 3 the
same day landed `src/capability.py` on the far side of that seam —
derived capsets, cap-aware selection at BOTH tasking tiers, and
the accept / reject / retry / wait laws over the EXISTING msg
kinds; step 4 LANDED 2026-11-21 — the DISCOVERY-RESPONSE law: a
REPORT of a site nobody was tasked to find becomes a GRADED
tasking decision at the dispatcher (CURRENT within max_fix_age_s /
OUTDATED taskable only behind the scenario's stale_task_ok_s knob,
with the age riding the TASK as stale_s / INSUFFICIENT = the site
WAITS, one row, no doomed order), and `uav.time_to_first_command`
measures contact→first-command INCLUDING the arms that never
command); and `src/run_mission.py` — the yaml loader that RESOLVES
the policy and REFUSES every knob whose law has no code yet. s1, s2
and s4 are MEASURED scenarios (SCENARIOS.md carries their chains,
corrections and counterfactuals); canonical digests s1 f9c1cde0… /
s2 056dce25… — RE-VERIFIED after the policies became executable AND
again after the discovery law: all twelve ledger files
BYTE-IDENTICAL (whole fresh out dirs diff clean vs the 20261120
captures), the only scenario.json deltas the digest-invisible
`authority_policy` / `authority_grants` keys; s4 adhoc_tasking
8d73528fa79d… double-run, its out dir scoring CLEAN incl. the
stale-flag law audited from the dump; all
nine law self-checks (rollout 15, capability 11, agent 36, uav 44,
c2 20, authority 26, run_mission 42), `src/check.py`'s five
research gates plus its own 11-check self-check (on a fresh dir
too) and the 143-test pytest battery green — RUN.md's menu reproduces every
claim, CPU-only, in seconds.

what is STILL planned, said plainly: the delegation LOOSE ENDS
(no ANSWER timeout — a lost answer leaves the delegate pending,
pinned not retried on a timer; judging ignores battery headroom;
rover→rover lateral proposals never run; "does clearing serve the
mission" is still not a decision class); the x1 sweep that
runs ONE scenario file under the three named arms and prints a
scoreboard — the arms themselves EXECUTE now (tests show the TASK
moving uav→c2 under centralized, delegated byte-identical to
control by definition, and a grant window moving the issuer
mid-mission; on the SHIPPED s1/s2 radios the centralized arm
honest-STALLS because c2 can never reach a rover radio — that stall
is measured, not hidden); s3/s5 — and s4's own hello_s/R SWEEP +
gap/enter_gap variant (the discovery LAW RUNS on the real map; the
sweep never has); the
enter_gap law (only push_debris is shipped); the sweep tool + charts;
and the isaac render's final verification — the bridge and its CPU
gates are real, 22 frames exist from the 2026-11-20 author renders,
but they predate the last renderer fix and the audit currently fails
10 of 22 on them (RUN.md's Isaac section carries the honest state).
the research track does not wait on it.
