# direction-2-agent-sim

the hierarchy experiment. three robots and a commander, radios that
break, and the question the baseline never asked: **who actually
decided?**

this repo starts 2026-11-09 as the sibling of
`~/projects/tri-agent-camera-sim`. that one is the foundation and stays
as it is: camera-only discovery, three peers, **no comms at all** — an
anti-hierarchy by design. this one turns the other question loose:
agents that talk, a command structure, and everything that goes wrong
between an order and the robot that finally acts on it.

## the three questions (the user's words, kept verbatim where possible)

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
  the baseline's rollout brain. Isaac is an optional later phase
  (author-run only, Strata-down windows).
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
                hider, work, authority, rollout) — see DESIGN.md for
                what each will own
    viz/        one script per chart (mission map, who-decides,
                message flow, energy, link health, scoreboard)
    tools/      scenario sweeps, comparisons — anything that drives
                runs but is not the sim
    tests/      pytest battery, incl. the comms/authority wire audits
    scenarios/  one yaml per test case (five stubs today)
    out/        runs land here, gitignored
    docs: README.md (this), DESIGN.md (the brainstorm), SCENARIOS.md
          (the five test cases), RUN.md (the menu — must stay honest),
          NEXT_SESSION.md (journal, newest first), PROGRESS.md (where
          we left off — written fresh each close)

## status

2026-11-09: scaffolded. design written (DESIGN.md), five scenarios
stubbed (SCENARIOS.md + scenarios/*.yaml), sim NOT built yet. RUN.md
is honest about exactly this.
