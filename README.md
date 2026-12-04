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
  runtime). what RAN 2026-11-22: **x1 itself** — the three arms
  on one map, scoreboard printed (SCENARIOS x1: centralized WON
  that stage by 110 s; DESIGN §12.5 entry 6). the arms' PARAMETER
  SWEEP RAN 2026-11-23 (entry 14's comms grid + three PARAMETER
  AXES + charts — SCENARIOS x1 carries the 30-cell table:
  centralization is INERT to the tasker's freshness/timeout knobs;
  the ANSWER timeout is a literal patience budget for the low
  tiers; and a slow rescue can collide with an authority handoff —
  the adaptive arm's honest NEVER at timeout40). that NEVER got its
  OWN falsification run (entry 16, same day): ONE scenario leaf —
  the grant window's END, 235 -> 340 — moves the goal from NEVER to
  330, and with no handover inside the mission's decisive span the
  adaptive arm's six ledgers are BYTE-IDENTICAL to delegated's: the
  HANDOVER BOUNDARY was the cause, the timeout only staged it
  (SCENARIOS x1). ENTRY 17 THEN MEASURED THE REST (same day): the
  window-END band {200..260} shows the flip is TWOFOLD — low ends
  rescue through a LAWFUL ISSUER SWAP (c2 seated AND in radio
  reach; its TASK lands mid-drive), the high end rescues by having
  NO handover in the flight, and the shipped 235 sits in the ONE
  band where NEITHER rescue reaches — and the HALF-OPEN window law
  behaves EXACTLY at the joule (seat GONE at 245.0 with the refusal
  firing AT 245.0; a closed-window reading would have called 245 a
  success). The SMALLEST release law prototyped next (fleet knob
  revoke_on_unseat, DEFAULT OFF, gate-scored by check.py's 11th
  tamper catch): the rover RE-RUNS THE SAME local ctx.holds seam at
  its own act, releases the invalid assignment AT the boundary
  (row at 235.0 citing the delivered TASK — no remote revoke
  assumed), and that RELEASE is itself what reopens the rescue:
  the refusing hand had parked inside the very radio shadow that
  hid its radio from the seated tier — NEVER -> goal 340, ten
  seconds behind the w340 arm, with authority moved, granted or
  negotiated by NOBODY. DESIGN §12.7 is now MEASURED-INFORMED; the
  handoff CHOICE stays the author's (issue-time still unprobed;
  explicit handoff NOT needed for scenario-declared windows — only
  if authority ever becomes a REMOTE runtime fact). what stays
  PLANNED: a comms-TRIGGERED
  adaptive arm stays forbidden by law — grants are declared time
  windows only.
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
  same run). CLOSED 2026-11-22 in C: the ANSWER timeout —
  `answer_timeout_s` on the tasker's fleet spec, ONE law at BOTH
  tiers: ONE retry (identical payload, fresh mid), then a
  timed_out row + ban + same-step re-pick; no shipped s1/s2/s4
  fleet sets the knob, so those digests stand. what stays PLANNED
  in C: "does clearing serve the mission" as a decision class,
  rover→rover lateral proposals, battery-aware judging.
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
  row naming a comms trigger refuses. an adaptive ARM HAS
  exercised a window now: x1's adaptive arm ran a real [10,235)
  grant on the real map 2026-11-22 and the re-seat landed mid-
  drive — the TASK queued behind the occluder that hid the
  rover's radio and delivered only after the shove reopened LOS
  (the MAP absorbed the predicted collision, zero extra work).
  what stays PLANNED here: s3's own fault variants. (the arms'
  parameter sweep RAN 2026-11-23 — the three axes and their comms
  findings are in SCENARIOS x1.)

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
                rollout, check, run_mission, observe (the KNOWLEDGE
                layer, entry 14 — pure read over one trace)) —
                see DESIGN.md for what each owns and what each will
    viz/        one script per chart — x1_charts.py BUILT 2026-11-23
                (completion/latency/comms-overhead from a sweep dir's
                rows, PIL only, palette validated with the dataviz
                skill's checker, honest NEVER bars) + run_charts.py
                BUILT 2026-11-23 (per-run PACKAGE charts: energy,
                fleet comms bytes, the key-events timeline with
                LINKS vs GROUND TRUTH lanes separate, authority
                seat steps — views through the SAME read layer,
                RUN_CHARTS_OK); mission map, who-decides, message
                flow, link health: still planned
    tools/      scenario sweeps, comparisons — anything that drives
                runs but is not the sim (incl. experiment_package.py
                BUILT 2026-11-23: the per-run PACKAGE layer — event
                index + human summary + hashed inventory + multi-
                run compare; audits RE-RUN live, forged ledgers
                exit 1)
    tests/      pytest battery, incl. the comms/authority wire audits
    scenarios/  one yaml per test case (s1 + s2 + s4 + THE x1 TRIO
                shipped — x1_centralized / x1_delegated /
                x1_adaptive; plus the EXPERIMENTAL
                x1_adaptive_w340 — the entry-16/17 experimental
                variant, ONE authority leaf moved, NOT an arm;
                s3/s5 stubs)
    out/        runs land here, gitignored
    isaac/      the evidence-frame bridge — manifest + pixel audit are
                CPU gates; isaac_observations.py (STAGE A, entry 22 —
                the audit's SIBLING DIRECTION: pixels -> associated
                observations -> compared with the recorded saw/REPORT
                rows + the unrouted REPORT-shaped seam candidates for
                stage B; gate + per-arm command, CPU) joins them;
                render_playback + run.sh are author-run
                (render_playback --law-check: a CPU guard in the venv,
                entry 19);
                offline_batch.{py,sh,json} + batch_check.py run the
                whole GPU session as ONE pinned offline command and
                check the saved results after; replay_law.py (CPU)
                + visual_playback.py + visual.sh (author-run, NEW
                2026-11-22) make the SAME law's world VISIBLE —
                watchable, pausable, inspectable, recordable PLAY-
                BACK, never live control; encode_video.py (entry 23,
                2026-11-24 — the CPU step the recordings always
                lacked: a recording dir -> playable H.264 video.mp4 +
                a frame->sim-time sidecar that MEASURES the uneven
                spacing instead of smoothing it; gate ENCODE_CHECK_OK;
                --present (entry 25) ALSO paints cards/intro.png +
                cards/outro.png research cards from scenario/ledger
                rows and writes video_presented.mp4 — the raw copy
                stays exactly as written);
                presentation.py (entry 25, 2026-11-24 — the
                PRESENTATION-EVIDENCE text laws shared by encoder,
                viewer and package: title/closing cards, event
                callouts, the RL/LLM model block, the evidence index
                — every line a row citation or UNKNOWN with its
                reason; gate PRESENTATION_CHECK_OK);
                live_seam.py (STAGE B, entry 24, 2026-11-24 — the seam
                FED at last: stage-A witness rows from the parent's REAL
                frames drive a Rover's eyes LIVE (the isaac_eye knob,
                default OFF), sim-time latency, the two-process pose
                guard, and the live dir's own capture plan for the next
                GPU window; gate LIVE_SEAM_CHECK_OK + the runner; the
                first closed loop MEASURED on the adaptive arm; ENTRY
                26's cell knobs --eyes/--blind/--delay/--fault/
                --verify/--cell grow the EIGHT-cell experiment family
                on that same runner — no second runner, no new log);
                --stream serves that same
                picture (HUD included) over WebRTC to the NVIDIA
                Isaac Sim Streaming Client for SSH sessions, paused
                until a client connects — the THIRD stream session
                (2026-11-23) played the mission THROUGH TO
                COMPLETION through the client: the remote viewer is
                REAL; Q's shutdown uses the supported post_quit
                (this build has no quit() — a session caught it,
                --ui-check 16->20 now pins the shutdown law up
                front); --gfx-check constructs the
                window's transforms against the installed pxr
                bindings before any GPU session (entry 13) (a
                validation track, not
                the critical path; both execution modes are in RUN.md)
    docs: README.md (this), DESIGN.md (the brainstorm + §12 the
          realignment), SCENARIOS.md (the test cases + x1), RUN.md
          (the menu — must stay honest), NEXT_SESSION.md (journal,
          newest first), PROGRESS.md (where we left off — written
          fresh each close)

## status (2026-11-26; STAGE-C RL lines re-measured 2026-11-28 at
entry 34 — every line re-measured the day it was written)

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
the policy and REFUSES every knob whose law has no code yet. s1, s2,
s4 and THE x1 TRIO are MEASURED scenarios (SCENARIOS.md carries
their chains, corrections and counterfactuals); canonical digests
s1 f9c1cde0… / s2 056dce25… — RE-VERIFIED after the policies became
executable, after the discovery law AND again after x1: all twelve
ledger files BYTE-IDENTICAL (whole fresh out dirs diff clean vs the
20261120 captures), the only scenario.json deltas the digest-
invisible `authority_policy` / `authority_grants` keys; s4
adhoc_tasking 8d73528fa79d… double-run, its out dir scoring CLEAN
incl. the stale-flag law audited from the dump; **x1 ran 2026-11-22
— the first research comparison**: three yamls byte-identical
except the `authority:` block, first REAL fault injection
(uplink_cut [c2,uav] [10,90) + rover_a node_down @75), digests
centralized 2d091e6918e2… / delegated 87173d8e68a8… (== the
control map) / adaptive cf50e65936ef… — double-run whole-dir
BYTE-IDENTICAL, pairwise distinct, every out dir ALL GATES OK; the
new ANSWER-timeout law (`answer_timeout_s`, both tiers) rides the
x1 arms ONLY — no shipped s1/s2/s4 fleet sets it, so every new
branch stays unreachable there; all
nine law self-checks (rollout 19, capability 11, agent 44 (+2 since
entry 17: the RELEASE law — ONE revoke row citing the delivered
TASK + a clean release, zero joules/edits after; +6 since entry 24:
the ISAAC-EYE cells — eyes ON + empty feed is BLIND, a fed row
lights the belief at the first act >= t_arrive, and the note beside
it never moves the digest), uav 51
(+7 since entry 26: relay provenance — a relaying uav's REPORT
names its original reporter — and the pin that WITHOUT it a
need-two policy STALLS because c2's distinct-reporter count steals
the rover's voice),
c2 27 — +3 that step, the mirror timeout law now GRADED at c2's
own tier, and +4 entry 26: `confirm_required=N` counting DISTINCT
reporters per site, the single acceptN cite carrying every counted
mid, and the `c2.rule3_multi` note (required / confirmers /
reporter mids / counted_at); authority 26, run_mission 45 (+1
entry 26: `confirm.need: two_agents` now LOADS and translates onto
those laws instead of refusing), `src/check.py`'s five
research gates (its AUTHORITY gate now also scores retry/timeout
rows behind their knob — and since entry 17 also revoke_task rows
behind `revoke_on_unseat`; its forged-timeout catch was the 10th,
forge_revoke the 11th; since entry 24 the COMMS_AUDIT reads the
EARLIEST landing of a per-flow mid — mids COLLIDE at a shared
recipient in the shipped ledgers (6 in the pinned adaptive arm), and
the last-write-wins map had made a legitimate cite look un-landed
when the isaac-fed d10 run shifted the send order: the AUDIT was
wrong, not the world; both teeth re-pinned; since entry 26 its
AUTHORITY gate SCORES the two-source PAIRING — a need-2 accept must
cite N distinct reporters, each owning a confirmed: row, and
goal_met may only follow an accept the policy can support — and a
`relayed_from` without the knob is CAUGHT as forgery) plus its own 18-check
self-check (on a fresh
dir too) and the 227-test pytest battery green — RUN.md's menu reproduces every
claim, CPU-only, in seconds. **entry 14 LANDED 2026-11-23 — the
KNOWLEDGE layer + the x1 PARAMETER SWEEP** (the directive: "we need
visibility into the decision process, not just the final result"):
an OPT-IN `instrument: true` scenario knob grows a SEVENTH ledger,
notes.jsonl — the ACTUAL rule evaluations (candidates weighed, fix
ages, distances, caps, bans, grades) recorded at the six real
decision sites — and it is NEVER hashed by `digest()`: the s1/s2/s4/
x1 pinned digests are BYTE-IDENTICAL with the knob ON or OFF
(pinned twice — module gate + tests). `src/observe.py` answers the
seven WHY-questions from the ledgers ONLY (replaying each brain's
own consumption law for beliefs; ages graded by the agent's OWN
window; scenario faults labeled as ground truth, never as agent
knowledge; unknown when nothing was recorded — no invented
thoughts, and an uninstrumented run answers UNKNOWN, not a guess).
`isaac/replay_law.py` gained the per-agent knowledge panel + the
merged timestamped feed (HELLO keepalives ride the fix view, not
the feed), and the visual window gained TAB (focus agent), V (clean
view — the overlay only; the burned caption still shouts PLAYBACK),
panel/feed on I/L, and a recording EVENTS SIDECAR. The sweep
(`tools/x1_sweep.py`, 3 arms × 4 comms conditions, all audits
clean, the three shipped cells re-digesting the pinned trio exactly)
MEASURED what ONE setting could not: centralized finishes t=180 in
ALL FOUR conditions (its ORDER was pre-authorized — comms cost it
NOTHING); delegated/adaptive shipped 290 vs cut_only 200 vs
dead_a_only 120 vs clean_sky 120 — the two faults COMBINE for
+170 s; adaptive is byte-identical to delegated EXCEPT under the
shipped pair. Two laws found on the way and FIXED (both pinned): a
NAMED fleet kind with no registered brain now RAISES instead of
silently scripting (digest must never depend on import order); the
decision audit accommodates the known HELLO mid-reuse quirk by
scoring the EARLIEST landing, not the last (it had turned honest
citations into false violations on the dead_a_only cells).
**entry 15 LANDED the same day (2026-11-23) — the stream WORKED,
the sweep grew THREE AXES, and the charts were EARNED**: the
author's THIRD stream session connected, switched cams and played
the mission THROUGH TO COMPLETION in the client — level-2 remote
viewing is REAL, and it handed back exactly two log lines, both
answered with evidence: Q's AttributeError (SimulationApp has no
quit() in this build — Q now calls the supported
omni.kit.app.get_app().post_quit(), and --ui-check 16->20 reads
that shutdown law off the installed stubs BEFORE the next session;
the lesson: guards 9/10/13 caught names/returns/our-calls — the
shutdown path was the one they had not covered) and NVST_R_BUSY
(NVIDIA's own changelog downgraded it to disconnect-spam;
DOCUMENTED, stack untouched — the author's law). The sweep: 12
cells -> 30 — the shipped fault pair stays under every cell and
three PARAMETER AXES go SAME-value-into-every-arm: the centralized
digest is BYTE-IDENTICAL under age15/60 + timeout10/40 (the
tasker's knobs cannot move an arm that tasks on its OWN fix —
freshness only moves its ORDER: 170/180/200 at hello_s 5/10/30,
priced by tx bytes 6.8k→37.6k); delegated's timeout axis is a
LITERAL patience budget (270/290/330 at 10/20/40, medlat
11.4/21.4/41.4 ≈ timeout+1.4 — the doomed-hand detour IS the
medlat jump); age15 SKIPS the doomed task and lands 250 (stricter
freshness FASTER — a measured accident of this fault pair,
reported as found, not tuned); adaptive ≡ delegated on 29/30
cells EXCEPT timeout40 = honest NEVER: the slow rescue delivers
uav-issued work AFTER the [10,235) grant window closes, the work
law obeys the issuer's CURRENT hold, the rover refuses its own
accepted task, and c2's follow-up rescue hits the BANNED stale
hand — slow handovers colliding with authority handoffs is a
STRUCTURAL finding, stated from the rows, exactly as the author's
"Don't adjust policy behavior just to make adaptive autonomy win"
demands. `viz/x1_charts.py` (the §10 charts, first chart written
after loading the dataviz skill — its palette validator FIXED an
amber that failed 3:1 contrast) draws completion/latency/comms
from summary.json only; unfinished cells are NEVER bars, never
gaps. Observability closed its two honest gaps: the merged feed
carries NON-HELLO LANDINGS and the panel's heard line cites what
actually LANDED (observe 10→12); TAB/I/L/V were audited against
the six viewer requirements and were ENOUGH — nothing else was
added. And DESIGN §12.6 now WRITES the live-Isaac integration as a
PROPOSAL ONLY — one isaac-side seam feeding the SAME REPORT/HELLO
shapes through the comms net (rows never change, so audit/observe/
digest keep working), the is_running loop as the brain clock,
stage A = isaac-in-the-loop REPLAY with detections only and NO
brain running — because the author's constraint stands: Isaac and
Strata never run at once, and any future Isaac test must work
WITHOUT the model. Nothing of §12.6 is built.

**entry 16 LANDED the same day (2026-11-23) — the GRANT-WINDOW
FALSIFICATION run** (the author: establish whether the [10,235)
authority transition actually CAUSED the timeout40 failure, before
anything else moved; "Don't modify the authority implementation or
force either scenario to succeed"). ONE experimental scenario
(`scenarios/x1_adaptive_w340.yaml`: the adaptive body with ONE
authority leaf moved — the grant window's END 235 → 340; the tool
GATES the parsed-yaml parity, checked not trusted), ONE tool
(`tools/x1_window_falsify.py`: three cells — baseline adaptive,
variant w340, the delegated arm as REFERENCE — through the SAME
`x1_sweep.run_cell` and the SAME timeout40 axis, every comparison
read back through `observe.Trace`: task/work rows, TASK delivery
truth per mid, the rover's OWN work-authority notes, and the seat
REPLAYED at the issue/handover/joule instants 172/235/245; exit 0
requires the baseline cell to re-digest the entry-15 hash AND the
variant to collapse to the delegated reference), ONE pinned test
(`tests/test_x1_window.py`; pytest 173→174). MEASURED
(`out/x1_window_20261123_122829`): goal NEVER → 330, and the ONE
row that inverts is at t=245 — `refused_work_ok` (its own note:
flag TRUE, the issuer had LOST the seat) becomes `work_start` (the
SAME accepted task, the SAME instant, the uav still seated) — and
the variant's SIX LEDGERS are BYTE-IDENTICAL to delegated's
timeout40 cell (aea8db40…): remove the handover boundary from the
decisive span and the two declared maps trace the SAME run. The
patience knob was the STAGE; the HANDOVER BOUNDARY is the CAUSE —
the queue's falsifiable claim, confirmed as TIMING. The honest
other half, in the same breath: w340 only OUTRAN the boundary by
the luck of this stage's drive time — the law is NOT made safe for
a window ending mid-flight, the failure stands untouched in the
baseline cell (zero policy code; the author's law), and DESIGN
§12.7 weighs the three HANDOFF rules — execution-time (today's
law; measured failure band), issue-time (in-flight survives;
revocation goes toothless), explicit handoff (safe but buys comms
cost AT the boundary — and the ledgers already hold everything a
handoff needs; no law reads across the boundary) — DISCUSSION
ONLY at that session's close; entry 17 then RAN the two probes it
queued (below).

**entry 17 LANDED the same day (2026-11-23) — the band MEASURED
and the release MEASURED** (the author: finish investigating
BEFORE changing the authority system — run the window-END band
{200, 220, 235, 244, 245, 260} and check the boundary against the
HALF-OPEN definition, then prototype the smallest revocation:
execution-time rule KEPT, stop AND release the invalid assignment,
RECORD it (task, previous issuer, reason, time), reassignment only
through an AUTHORIZED decision-maker, comms failure NEVER grants,
existing records REUSED, NO negotiation protocol, the original x1
experiment PRESERVED with revocation as a separate variant;
"don't assume it knows about a remote decision unless that
information is actually available"; "I don't expect revocation
alone to make the mission succeed"). BUILT: `tools/x1_sweep.py`
gains COMPOUND axes ("timeout40+win245", "timeout40+revoke") and
two mutators (window END — scenario DATA, loud refusal without
exactly ONE declared grant; the fleet knob — the same value into
every arm, no per-arm favor); `tools/x1_window_falsify.py` gains
`--band` (six cells; each REPLAYS the half-open seat at the joule
instant from its OWN dumped map; win235 is an in-band anchor that
must re-digest 3723de5d…; X1_BAND_OK + BAND_PIN) and `--revoke`
(three cells; baseline MUST re-digest 3723de5d…, w340+revoke MUST
re-digest the collapse cell aea8db40…; structural stuck-condition
reads from rows; REVOKE_PIN; X1_REVOKE_OK — pins filled from
MEASURED rows, never assumptions); ONE small auditable law in
`src/agent.py` behind a fleet knob `revoke_on_unseat` (DEFAULT OFF
— every shipped digest stands BY CONSTRUCTION): a rover holding an
accepted, not-yet-started work_ok task RE-RUNS THE SAME
`ctx.holds` seam against the CURRENT map at its OWN act; if the
issuer is unseated it emits `revoke_task:<site>` (klass work,
basis order, citing the DELIVERED TASK mid) + its own note
(issuer, flag, why `issuer_unseated_under_current_map`) and
RELEASES the assignment — LOCAL detection, no remote revoke
assumed; it NEVER aborts a running push, never touches a completed
site, re-seats NOBODY. `src/check.py`'s AUTHORITY gate REQUIRES
the knob behind every revoke_task row (11th tamper catch; the
checks 12→13; the agent gate 36→38: exactly ONE revoke row citing
the TASK, and a CLEAN release — no refused row, zero
edits/joules/confirms after it). MEASURED: the BAND
(`out/x1_window_band_20261123_145132`) — the flip is TWOFOLD
(ends ≤220 SUCCESS via a lawful ISSUER SWAP — c2 seated AND in
radio reach, its TASK lands mid-drive; 235/244/245 NEVER — the
hand parks ~244.5 INSIDE the pile's radio shadow before c2's next
grid act; 260 SUCCESS — uav seated AT the joule), and the
HALF-OPEN law holds AT the boundary (seat uav@244.999 → GONE
@245.0, refusal AT 245.0; win244 ≡ win245 byte-identical 47418054…).
The REVOCATION (`out/x1_window_revoke_20261123_145142`) — rover_b
releases the uav-issued task AT 235.0, its FIRST act after the
half-open close, citing m000107; the wheels stop OUTSIDE the
pile's radio shadow; c2's next grid TASK (240) LANDS (accept 241,
work 251–291) and the mission COMPLETES at 340 — NEVER → SUCCESS,
ten seconds behind the w340 arm's 330, with authority moved,
granted or negotiated by NOBODY; and INERT where nothing breaks
(w340+revoke: zero revoke rows, byte-identical aea8db40…). The
author's prior was "don't expect success" — the measurement says
the OPPOSITE here, reported as found: THE STUCK CONDITION WAS
ITSELF THE RADIO BLOCKER (a refusing hand keeps its assignment AND
parks inside the shadow; a released hand parks where a lawful
rescue can reach it). `tests/test_x1_window.py` 1→3 (contrast,
band, revocation — the last scores the live revoke dump through
`src/check.py`'s five gates); pytest 174→176.

**entry 18 LANDED the same day (2026-11-23) — the FOURTH stream
session: every keystroke died on a local `carb` SHADOW, and the
guard series' hole finally got a name: the CALLBACK itself must be
INVOKED** (the author: the Streaming Client produced a flood of
`UnboundLocalError: cannot access local variable 'carb'` at
`on_key`'s first line — inspect all of `on_key()` for a local
import shadowing the module-level `carb`, fix the SCOPING, don't
rewrite the keyboard system; add a CPU regression test that
actually INVOKES the callback, because the existing checks passed
green right through a runtime error; TAB/I/L/V/C/Space/Q must work
exception-free; preserve streaming/cameras/HUD/playback; leave the
asset-importer noise alone; check the USD timecode-range warning's
actual blast radius without expanding scope). The cause was exactly
as the author guessed: the Q handler's fallback inside `on_key`
carried a bare `import carb.app` — an import binds the ROOT name,
so `carb` became a local of the whole function and the KEY_REPEAT
check (line 659, runs on EVERY event, long before the Q branch
could) read an unbound local on EVERY keystroke. One-line fix:
`import carb.app as _carb_app` — the `as` form binds only the
alias; a comment at the site now teaches the class. The proof is
EXECUTED: `tests/test_visual_keyboard.py` (3 tests) ast-extracts
the SHIPPED `on_key` (the real source, never a copy), wraps it with
the closure names as parameters, and INVOKES it — KEY_REPEAT first
(the crash line), then RELEASE/CHAR and a PRESS for EVERY bound key
(TAB, I, L, V, C, SPACE, Q on BOTH shutdown paths, plus F, step,
seek, speed, R) with fake isaac modules in sys.modules ONLY: no
Kit kernel, no GPU, NO Isaac launch. RED-VERIFIED: re-injecting
the bare import fails all three with the author's VERBATIM error.
A fourth pin asks the COMPILER directly (`on_key`'s co_varnames
must not hold `carb`; `carb` stays a co_freevar). The fourth
rhyme, now etched: the guards read NVIDIA's NAMES (9), the
RETURNS + loop ownership (10), EXECUTED our pxr calls (13) — and
all four guards stayed GREEN while the fourth session's keys died,
because NOTHING had ever invoked the keyboard callback (18). The
USD timecode warning, answered with evidence and NO scope creep:
isaac/ + src/ hold ZERO timeCode references — playback writes
attributes by direct `.Set()` per frame and never samples the USD
timeline — so current playback is untouched; only a sensor-driven
level 3 (§12.6) would have to set the range deliberately, noted
there. The asset-importer error stands pre-existing, untouched, as
ruled. Gates UNCHANGED: VISUAL_PLAYBACK 29, UI_COMPAT 20,
STREAM_COMPAT 16, VIEW_GFX 9, all ten src gates; pytest 176→179.

**entry 19 LANDED the same day (2026-11-23) — the batch AUDIT is
RUN: the pinned offline frames had NEVER been audited; now they
have, and all four arms FAIL on occlusion, the cause EXECUTED out
of the occluder op order** (the author: run
`python3 -I isaac/batch_check.py latest` against the completed
offline GPU batch — do Isaac's rendered camera observations agree
with the Python simulation for visibility, debris occlusion, and
post-clearance observations? if anything fails, IDENTIFY THE CAUSE
before modifying code; keep validation results separate from the
authority-policy experiments; never claim visual playback proves
physical correctness). `batch_check` (out/isaac_batch_20261123_
161133; re-ran clean, identical verdicts): render 4/4 (22/22
frames each, rc 0, 19.7-28.3 s), ENV AGREEMENT true, cross-arm max
blob diff 21 px — but the PIXEL AUDITS FAIL: s2 11/22, centralized
11/22, delegated 8/22, adaptive 9/22. EVERY failure is a
PRE-SHOVE control showing the marker where the law demands
occlusion; EVERY post-clear (resolvable) capture PASSES. THE
CAUSE: `law_world` listed the occluder ops [Scale, Translate] —
pxr POST-multiplies, so the LAST-listed op acts FIRST: the
translate moved the cube, the scale then MULTIPLIED its center, and
all 778 law cubes landed at center×size ~10x off-map: the swap hid
the map meshes yet occluded NOTHING (far "blind ok" controls passed
only by pinhole size-luck). The trap-4 commit had shipped that
order WITH a comment asserting the opposite composition law, and
CPU-verified only the REMOVAL-TIME law — never the TRANSFORM. Fix
= [Translate, Scale] + the true law taught at every site; guard =
`--law-check` (venv pxr, in-memory stage, `LAW_CHECK_OK 8`:
EXECUTES law_world and MEASURES the real corners; RED-VERIFIED —
re-injecting the bug fails exactly the 2 occlusion-cube checks;
pytest wraps it with a clean venv-skip + an always-on op-ORDER
pin). The fifth rhyme of the installed-API lesson: 9 NAMES, 10
RETURNS, 13 OUR CALLS, 18 the CALLBACK, 19 the TRANSFORM. What the
frames DO prove: the renderer boots, paints, runs near-
deterministically across arms, and the marker/chroma and post-
clear side of the law AGREES with sim. What they do NOT:
occlusion — the on-disk frames are INVALID for visibility claims,
and a fresh author re-render with batch_check GREEN on 4/4 arms is
the precondition BEFORE the §12.6 isaac-in-the-loop experiment
starts. The separation holds as demanded: the audit scored the PRE-
experiment pinned arm runs (2026-11-22), so it says NOTHING about
the entries 16-17 authority findings; and visual playback NEVER
proved physical correctness — it imports the SAME law_world, so
its law cubes were flung too (every window proved WATCHING only).
Gates: LAW_CHECK_OK 8 NEW; the four visual guards re-measured
UNCHANGED (29/20/16/9); all ten src gates UNCHANGED (src/
untouched); pytest 179→180.

**entry 20 LANDED the same day (2026-11-23) — the viewer becomes a
RESEARCH INSTRUMENT and every run gets its PACKAGE** (the directive:
finish the visualization/observability/experiment-data foundation;
"all of it must come from real simulation records… UNKNOWN for
missing information… a clean camera mode and a detailed research
mode… do not create duplicate ledgers… charts only where
measurements support them"). Built on top of what already worked,
one law per job:
* the KNOWLEDGE law (`src/observe.py`, read layer only):
  energy_at/energy_split — two independent billing paths MEASURED
  equal on the pinned rover_b (wh_left delta 85.405 Wh == 83.585
  move + 1.82 tx); comms_tally (tx/rx/dropped msgs + BYTES + last
  delivery with its MEASURED latency); key_events — ONE event law
  for the whole stack (decision rows, first-contact discoveries
  with relays excluded, authority edges replayed through the
  declared half-open windows and labeled GROUND TRUTH, link cuts,
  faults, debris clears, shutdowns); research_card — the focus
  agent's ~30 labeled lines where every label has a ROW behind it
  or wears the UNKNOWN tag with its reason (model version: "NO
  model runs in this sim" — the six-ledger digest instead of an
  invented version; camera labeled WINDOW state; the next RECORDED
  action labeled a LEDGER FUTURE, never an intent).
* the WINDOW (`isaac/visual_playback.py`): M RESEARCH MODE swaps
  the ONE overlay between the mission HUD and that card (V stays
  the clean-camera cut; M over a clean cut brings the overlay
  back), and AUTOMATIC EVENT SCREENSHOTS — while recording, every
  key-event crossing captures the current view under the SAME
  burned caption law into rec_dir/events/, named by kind/t/agent,
  sidecar pairing the frame's crossing t with the event ROW's t.
* the PACKAGE (`tools/experiment_package.py`): per run,
  package/{events.jsonl, summary.txt, files.txt} — hashed
  inventory, frames checked against isaac_manifest's demanded
  list; the FIVE gates re-run live and a forged ledger exits 1.
  Multi-run compare.txt carries each run's six-ledger DIGEST + a
  WORLD fingerprint: the x1 trio prints SAME WORLD ×3 — goals
  180/290/290 directly comparable without opening dozens of logs.
* the CHARTS (`viz/run_charts.py`): energy, fleet comms bytes, the
  event timeline (measured LINKS vs scenario-declared GROUND TRUTH
  on SEPARATE lanes), authority seat steps — all VIEWS through the
  same read layer, palette validated all-pairs with a three-series
  cap, and a chart whose rows don't support it prints SKIPPED
  instead of drawing.
The physical-validation P1 half was NOT rushed: no Isaac was
launched, the re-render commands go to the author, and physical
visibility stays UNCLAIMED until 4/4 pixel audits pass on the
corrected renderer (entry 19's gate). The new window features are
CPU-guarded (--self-check 29→34; the keyboard harness EXECUTES M;
--ui-check's BOUND_KEYS walk now proves KeyboardInput.M exists in
the installed enum) — their live-session check rides the author's
next Strata-down window. pytest 180→189; gates: OBSERVE 12→21,
REPLAY_LAW 25→30, VISUAL_PLAYBACK 29→34; everything else
re-measured UNCHANGED. No scenario touched.

**entry 21 LANDED the same day (2026-11-23) — the SECOND audit
round, and what disagreed was the AUDITOR, not the world.** The
author re-rendered the batch on the fixed law (out/isaac_batch_
20261123_193341: render 4/4 arms, 22/22 frames each) and the
first audit on those frames still failed 0/4 — 26 of 88 captures,
every one a pre-clear control "showing a marker" the Python law
says is occluded (worst: delegated uav t=100.66, a 45-pixel
blob). Diagnosed BEFORE any code changed, exactly as asked: the
occluder prims' world bounds verify 778/778 against the real
manifest (the entry-19 transform fix genuinely shipped); every
failing camera→marker ray slab-hits pile boxes on the ray;
every capture aims_at its marker (88/88), so the marker projects
exactly to the frame's principal point — and there the pixels
show a grey law cube (213,210,207) or terrain, never red. The
"blobs" were the map's own rust rocks — not occluder AABBs, so
the swap leaves them visible — whose RGB (~(150,95,50),
(210,136,123)) pass the chroma mask ~510 px away from center.
The smallest correct fix is a POSITION law in isaac/pixel_audit.
py: a component counts as the marker only if its bbox overlaps a
±2 px window at the principal point (the aim premise is CHECKED —
a manifest that stops aiming at the marker FAILs with AUDIT
PREMISE MOVED); chroma thresholds, min_px, geometry and the
scenario are untouched. batch_check's cross-arm probe likewise
now gates on VERDICT agreement, not byte-equal blob pixel counts
(two render sessions of one scene jitter ≤3 px at the anti-
aliased boundary; a resolvable/blind FLIP is the renderer lying
to itself). The verdict, CPU-side on the existing frames: all
four arms PIXEL_AUDIT_OK 22/22 — 88/88 agree, zero verdict flips,
BATCH_CHECK OK. The §12.6 stage-A readiness gate is SATISFIED;
opening stage A is the author's call. A confirmation re-render of
one arm is `./isaac/offline_batch.sh --only x1_delegated` (the
launcher's "$@" passthrough already existed; frames did NOT need
re-rendering — the detector law re-scores them). pytest 189→190
(test_isaac.py gained the disagreement reproduced on the pinned
real frames — phantom 45 px pinned, centered window 0, rover_b
t=245 centered 144, premise asserted per capture); PIXEL_AUDIT
gate 7→12 items; everything else re-measured UNCHANGED.

**entry 22 LANDED the same day (2026-11-23) — §12.6 STAGE A
OPENED: isaac pixels became OBSERVATIONS, and the recorded
observations were asked whether they agree.** The same pinned
frames, no new GPU render: a new isaac-side observer
(`isaac/isaac_observations.py`) derives, per capture, an
observation from the PIXELS ALONE — five honest verdicts
(detected / not_detected / below_min_px = insufficient image
evidence / unavailable = missing frame / premise_moved = the aim
law moved, fails loudly with the audit's own words) — and only
THEN reads the sim's claim: 22/22 AGREE in every arm, 88/88 total,
0 below_min_px, 0 unavailable. Every observation carries its
association — agent, site, sim t, pose+yaw, source frame + sha256
of the exact PNG bytes, blob bbox — and the compare rows explain
every timing difference BY NAME: the pixel-supported flip bracket
(last non-positive, first positive] contains the sim's world_edit
flip; the contact REPORT shares the saw row's act; delivery adds
the measured +0.4 s latency; the confirm REPORT rides the 40 s
dwell law; the 1 s rover/uav saw difference is the agents' own
tempo grid. Positives ALSO become REPORT-shaped CANDIDATES —
payload keys and byte count mirror the live comms law exactly
(87 B, byte-equal to the sim's own contact rows) — unrouted,
labeled, NEVER fed: stage A replays decisions from the ledgers;
NO brain acts on isaac pixels yet (that is stage B). The scope
honesty line rides every output: this is TARGET-PLACED marker
visibility from recorded poses — NOT object detection, NOT
classification, NOT independent discovery. Writes go only into
isaac/{observations,observation_compare,observation_candidates}
.jsonl — the six ledgers + scenario + manifest stay byte-frozen
(teeth executed; pinned digests cannot move). pixel_audit gained
the ONE shared marker law (`centered_marker` — size AND bbox;
`blob_maxdim` is its scalar face; the equality is pinned) so the
audit and the observer can never disagree about one frame
(gate 12→14); the new gate `ISAAC_DETECTIONS_CHECK_OK` (17 items)
carries all three forgery classes (a painted control FAILS as a
DISAGREE that tracks the pixels; a missing demanded frame is
NAMED; a moved aim trips AUDIT PREMISE MOVED). experiment_package
reports the derived evidence (verdict counts, AGREE/DISAGREE,
flip brackets, the seam line, the scope line; UNKNOWN + the one
command when not derived) and hashes the three new files; the
research card gained the one field the author's checklist asked
that no ledger measures — `processing : unknown (not in ledger),
no CPU/processing-cost row exists` — UNKNOWN with its reason,
never silent absence. pytest 190→191 (stage-A's whole chain
pinned on the REAL adaptive-arm frames, skipping cleanly without
the gitignored out/); gates: PIXEL_AUDIT 12→14, ISAAC_DETECTIONS
17 NEW, everything else re-measured UNCHANGED (inside src/ only
observe.py's card grew a line). The GPU still owes stage A ONE
live window — the M-card/recording checklist, exact commands in
RUN.md; nothing GPU-dependent was claimed from CPU tests. No
scenario touched.

**entry 23 LANDED 2026-11-24 — the STAGE-A viewer session RAN and
reported its defects; all four were measured out, then FIXED, and
the visualization work STOPS here.** The author's live session
reached the goal and shot screenshots but produced NO playable
video, and one frame (rover_a eye at t≈399.3) was a dark view with
tiny yellow text. Each complaint was MEASURED before code: (1) the
encode step NEVER existed — the recording header itself said
"encode later with ffmpeg if wanted" and nothing ever encoded. Fix
= the smallest reliable step, not a new recording system:
`isaac/encode_video.py` — a CPU tool that reads a recording dir
as-is and writes H.264 `video.mp4` + a `video_sidecar.jsonl` with
ONE row per frame mapping it to its sim t, plus MEASURED dt stats
(pause holds and seek steps NAMED; the author's law: no constant-
interval claim when frames rode uneven times — the sidecar's own
law line says so). ffmpeg resolves --ffmpeg/$FFMPEG/PATH/then the
imageio-ffmpeg wheel (static ffmpeg + libx264, pip-installed into
the user env WITHOUT sudo; the system stays untouched). Chapters
embed ONLY when the rows are monotonic; `--sim-paced` rides the
SIM clock and REFUSES a non-monotonic ride unless `--segments`
splits AT the seek; mixed rig sizes letterbox onto one canvas —
the source PNGs ride untouched. EXECUTED on the real 331-frame
recording (sim t 37.2→399.3, dt 1.0–3.316): 6.6 MB H.264 + 331
sidecar rows + chapters. (2) the tiny text was TWO laws: the
burned caption drew with PIL's DEFAULT bitmap font at a fixed 16 px
on 640 px frames, and the overlay ran at 13 px. Fix: `_burn_caption`
(TrueType, sized max(12, width//40), wrapped, ≤6 rows) +
`--rec-res` 960 (640 under-sampled the 960/1920 rigs) +
`--hud-font`; the M card is SECTIONED into the author's field list
(== MISSION / SELECTED AGENT / CURRENT ACTION / AUTHORITY /
OBSERVATIONS / DECISIONS / COMMS / ENERGY & DATA / RECENT EVENTS),
V still clean-cuts, and every new label still has a row behind it
or wears UNKNOWN with its reason. (3) the darkness is the WORLD:
the map lights are the asset's own sun-4000/dome-1000; even the
PINNED evidence blind controls sit at luma 4.2–13.5, and
rover_a@399.3 is parked facing +X with the marker 110.6° off-axis
— a valid agent perspective, NOT an exposure bug, so the geometry
and raw evidence are UNTOUCHED; a labeled default-off
`--present-light` (ONE /PresentationAmbient DomeLight, constructed
in --gfx-check first, lesson 19) exists for presentation only and
the window SHOUTS when it rides, naming the stage lighting in
meta.json. (4) the event shots rode the VIEWER's camera (the
discovery shot didn't show the discovery) and a single instant
could produce 15 pixel-identical twins. Fix: batch the crossings —
ONE shot per instant from the EVENT AGENT's own eye cam when one
exists — names carry agent + camera + view + t, and twins keep
their own rows with `shares_shot`. Building chapters exposed a
SILENT entry-20 bug: the sidecar wrote `{"kind": "key_event",
**e}` — every event's own `kind` OVERWROTE the label, so the real
recordings carried 45 unlabeled rows while the source-text pin sat
GREEN; fixed, and the encoder reads both shapes honestly. The
package now REFERENCES the video (summary.txt prints frames@fps,
the sim span, the measured dt spread and the mp4 sha; UNKNOWN +
the one encode command when absent) and hashes mp4 + sidecar in
files.txt — no duplicate logs. pytest 191→197 (test_encode_video.py
+5 executing the encoder on synthetic recordings — pause, seek,
mixed sizes, holes, both paced modes — skipping cleanly with no
ffmpeg; package video-line both directions); gates: ENCODE_CHECK_OK
9 NEW, VISUAL_PLAYBACK 34→45, VIEW_GFX 9→10; the audited evidence
(ISAAC_DETECTIONS 17, PIXEL_AUDIT 14), the six ledgers, every
pinned digest and the streaming stack UNCHANGED. The GPU still
owes the same live-window checklist, now WITH the encode step in
it (RUN.md). No scenario touched. **After this the viewer is
DONE — the author's next move is §12.6 STAGE B (closed-loop:
pixels feed a decision), not more visualization.**

**entry 24 LANDED 2026-11-24 — §12.6 STAGE B OPENED: the isaac
pixels BECOME an agent's LIVE EYES and the first closed loop RUNS +
MEASURES** (the author's directive: freeze the viewer, begin stage
B's ten-point milestone, "This must be genuinely closed-loop. Do not
precompute the entire mission and replay decisions afterward." —
deterministic + seeded, latency accounted WITHOUT confusing wall
clock with sim time, CPU-side first with the exact GPU commands
handed over, NO Ollama/LLM/RL/moving targets/new scenario
complexity): `isaac/live_seam.py` + the INERT `isaac_eye`/`isaac_feed`
knobs on the Rover (`src/agent.py`, default OFF — every shipped
digest byte-identical; deliberately NOT a new brain kind, so
check.py's DETERMINISM can still replay a live dir from its
scenario.json alone — the feed rides the scenario as DATA; and
live_seam REFUSES to attach isaac eyes to a brain that has no
isaac-eye law: the UAV's eye stays the headless algebra this
milestone, DEFINED not built). THE SEAM: feed rows = the parent
dir's isaac frames scored by the SAME stage-A witness law
(derive_observation → centered_marker; expect/px_pred never in
scope); a row lands at the FIRST act ≥ t_capture +
scenario-declared `isaac_sensor_latency_s` — SIM seconds, the honest
booking of render+derive cost, the wall clock printed once as
bookkeeping and NEVER in a decision; the last verdict HOLDS between
captures; only "detected" is positive; below_min_px lights NOTHING;
a missing frame or a moved aim REFUSES the whole run. THE
TWO-PROCESS POSE GUARD (CPU and GPU can never coexist — the frames
were painted in ANOTHER session from the parent's recorded poses):
a fed frame lights a belief ONLY where THIS run's ledger says its
agent stood at that frame's pose (measured max 0.0003 m on the real
arm); a diverged frame → LIVE_SEAM_STALE_EVIDENCE, the dir marked in
its own stamp and its GPU capture plan REFUSED. THE FIRST LOOP,
MEASURED (`out/x1_adaptive_live_d0`, Δ=0): 11 isaac rows derived
from the pinned parent's PNG bytes; the pixel at t=245 (blob 145 ≥
rig floor 2, sha 97139238…) lights `saw:crash_w` AT 245.0 — the
contact REPORT the SAME act (m000138, 87 B billed, +0.4 s to the
uav, relayed m000140); the 40 s dwell rides the PIXEL LOCK (five
credited-window frames) → `confirmed:crash_w`@285.0 → confirm
REPORT m000158 → uav m000159 → c2's `accept:crash_w`@290 CITES that
very report → `goal_met`@290; and the sim's reaction the pixels
witness: world_edit@245 (4 boxes removed) sits between a BLIND
control frame at 243.0 and a POSITIVE credited frame at 245.0 — the
same pixels stage A certified, now CAUSING. All FIVE check.py gates
score the live dir UNCHANGED and d0 re-digests the pinned adaptive
hash cf50e65936ef… BYTE-EXACTLY — a MEASUREMENT that pixel witness
and law agreed at every act, not a replay mechanism. THE REACTIVITY
CONTROLS that make it closed-loop, not scripted: feed-OFF on the
same eyes leaves the fed agent BLIND (zero belief rows though the
geometry is clear — the isaac observation is LOAD-BEARING); Δ=+10
(`out/x1_adaptive_live_d10`) shifts the ENTIRE fed chain EXACTLY +10
(saw 245→255, confirm 285→295) while the un-fed legs do not move;
and a FORGED positive pasted onto the real BLIND control frame
195.42 → belief@196.0, confirm@236.0, REFUSED by the shipped
CONFIRM_LAW (41 grid samples in the credited window do not resolve
crash_w — pixels cannot lie about geometry); double runs
byte-identical. THE HONEST LIMIT, measured: at Δ=+10 the goal stays
290 — by the UAV's OWN un-fed chain (c2 now cites uav's own confirm
m000158) — while the fed rover chain lands at 295, after the
mission ends, relayed to nobody's use: the fed leg is rover-load-
bearing, NOT yet goal-load-bearing, because only one camera agent
has isaac eyes — which is EXACTLY the author's named next
experiment (isaac eyes on BOTH camera agents, comms failures, the
40 s camera confirmation). The auditor that this run FORCED open:
`check_comms_audit` read last-write-wins over per-flow mids that
COLLIDE at a shared recipient (6 collisions in the pinned adaptive
ledger) and called a legitimate cite un-landed — the AUDIT was
wrong, not the world (entry 21's law); it now reads the EARLIEST
landing, teeth re-pinned both ways. The manifest grew the
`live_eye_t` overlay (a live shove BEFORE the fed belief adds
resolvable RESPONSE-WITNESS samples across [edit..saw) and moves
the evidence controls before the edit; edit==saw → the plan is
BYTE-IDENTICAL to the shipped one — and the four pinned manifests
rebuild digest-equal, the shipped evidence provably untouched). The
live dirs pin in `isaac/offline_batch.json` (the shipped four
UNTOUCHED): d0's plan is byte-identical to adaptive's — ZERO new
frames; d10 names ONE frame the shipped batch never demanded,
rover_b/crash_w_t00295.00.png, plus the resolvable response witness
at 245. gates: LIVE_SEAM_CHECK_OK 16 NEW, AGENT 38→44, MANIFEST
13→15, CHECK 13→15; everything else (ISAAC_DETECTIONS 17,
PIXEL_AUDIT 14, OFFLINE_BATCH 9, BATCH_CHECK 7, LAW_CHECK 8,
REPLAY_LAW 30, VISUAL_PLAYBACK 45, ENCODE_CHECK 9, UI 20, STREAM
16, VIEW_GFX 10, OBSERVE 21, the src layers) RE-MEASURED
UNCHANGED; pytest 197→203 (tests/test_live_seam.py NEW: 6 tests on
the REAL arm — digest equality, the whole cited chain, the exact
PNG-byte sha, the +10 shift and the goal-race contrast, feed-off
blindness, the forged pixel DYING at CONFIRM_LAW, the pinned live
plans + the new witness frame named). THE GPU owes ONE window:
`./isaac/offline_batch.sh --only x1_adaptive_live` in a strata-down
window, then CPU `isaac_observations.py` on both live dirs (the
SUBSEQUENT observation in isaac pixels — d10's t=295 frame is the
witness that the sim RESPONDED to a decision the pixels caused) and
`tools/experiment_package.py` (exit 0 only post-render; pre-render
it exits 1 naming the demanded frames, honest by design) — RUN.md's
live_seam menu entry carries the procedure EXACTLY. No scenario
touched — SCENARIOS.md carries NO change (a live dir is a stamped
DATA-variant of the pinned run's own saved scenario); no pinned
digest rebaselined; no Isaac launched from chat, Strata untouched.

**entry 25 LANDED 2026-11-24 — the PRESENTATION-EVIDENCE layer
(DESIGN entry 25)** (the author's ask, no feature creep: "someone
watching a video or looking at a screenshot can understand what the
experiment is testing, what each agent is trying to accomplish, what
decision was made, and why the event matters" — built ONLY on the
encoder, recordings, cards, charts and package that already exist):
`isaac/presentation.py` NEW is the ONE module of text laws, read by
`encode_video.py`, `visual_playback.py` and `experiment_package.py`:
TITLE CARD (scenario name/variant, agents, mission goal + target
site from the fleet spec, authority seats + grant windows, comms
faults GROUND-labeled, success = the goal_met row — and the research
question/hypothesis honestly UNKNOWN: scenario.json carries no such
field; the pointer to SCENARIOS.md prose is printed instead) +
CLOSING CARD (outcome REACHED t/NEVER, per-agent energy + tx/rx/
drops, key-event counts, and measured baselines — only dirs sharing
the package's WORLD fingerprint, goal times read from their OWN
goal_met rows; the card PRINTS the observation-vs-interpretation
split) + a MODEL BLOCK answering the future-RL/LLM schema (model
id/version/policy type/latency/tokens/compute — rule-based arms
answer UNKNOWN+reason; the schema reads a scenario `model` block if
one ever exists; nothing fabricated, no integration built) + the
EVENT CALLOUT (the recorded key_events text — the viewer now BURNS
it into every event still's BOTTOM band; the camera center stays
clear). The encoder's `--present`: cards + `video_presented.mp4` +
callout chapters — as an ADDED file; `video.mp4`, the recording PNGs,
events.jsonl and the isaac raw frames are NEVER mutated (pinned by a
test that hashes every evidence PNG before and after). The sidecar
stays ONE map with BOTH mappings (video_t raw, video_t_presented =
(lead_in+idx)/fps + labeled card rows), so pausing the presented
video lands ON the same ledger-frame the chapter names. The package
writes `evidence_index.md`: every key moment as (ledger sim t, video
t, screenshot, agent, camera, event, RECORDED caption, ledger
pointer) — pick slides from the index, never from frame review; raw
isaac frames are deliberately NOT indexed (they are evidence, pinned
by isaac_manifest.json). EXECUTED TODAY on the real 331-frame
recording (40+331+40 frames @10 fps, cards legible at 1280x720) and
on all four pinned packages. The one bug the layer FOUND: an event's
LEDGER t and the shot's FRAME t differ by the crossing lag
(goal_met row 290.0 vs the shot frame 290.7) — the index prints the
LEDGER time (the author's "exact simulation timestamps"); the
capture time stays in the recording's rows. gates:
PRESENTATION_CHECK_OK 8 NEW, ENCODE_CHECK 9→13, VISUAL_PLAYBACK
45→47; ISAAC_DETECTIONS 17 / PIXEL_AUDIT 14 / MANIFEST 15 /
LIVE_SEAM 16 / OFFLINE_BATCH 9 / BATCH_CHECK 7 / LAW_CHECK 8 /
REPLAY_LAW 30 / OBSERVE 21 / WORLD 17 / COMMS 11 /
ROLLOUT 19 / CAPABILITY 11 / UAV 44 / C2 23 / AUTHORITY 26 /
RUN_MISSION 44 / CHECK 15 / UI 20 / STREAM 16 / VIEW_GFX 10 /
RUN_CHARTS 4 ALL RE-MEASURED UNCHANGED; pytest 203→214
(tests/test_presentation.py NEW ×9 — world_fp mirrors the package
law, the model block supports-but-never-fabricates BOTH directions,
caption provenance in both on-disk row shapes, missing-metadata
UNKNOWNs, the full synthetic join, and the REAL-recording
consistency test: index video_t == the encoder's own sidecar number
for the same frame, every named screenshot exists, captions
verbatim; the ffmpeg-dependent probes skip CLEANLY under -I where no
ffmpeg resolves, exactly like entry 23's three). GPU verification:
ONE line owed — the callout band paints inside the viewer, so the
NEXT GPU window's checklist gains "SEE the green band on an event
shot"; cards/index/sidecar are CPU-executed TODAY and need NO GPU.
No scenario touched — SCENARIOS.md carries NO change; no pinned
digest or recorded frame re-measured; no new top-level doc, no
second recording system, no duplicate logs.

**entry 26 LANDED 2026-11-25 — STAGE B grows its FIRST EXPERIMENT
FAMILY: TWO isaac eyes + VERIFICATION-POLICY VARIANTS, eight cells
MEASURED on the pinned arm (DESIGN entry 26)** (the author's
directive: give BOTH camera agents isaac-derived observations and
run the cells — both feeds, each feed unavailable, both
unavailable, comms interrupted, one agent delayed, single- vs
two-agent independent confirmation as explicit policy variants —
while NOT labeling our agents LLM/RL ("they are deterministic
Python agents operating under our existing authority and
communication rules"), never fabricating model fields
(UNKNOWN-with-reason), keeping the 40 s continuous dwell unless a
policy explicitly changes it, and reusing the existing
presentation/package infrastructure). THREE LAWS, each behind a
default-OFF knob so every shipped digest stays byte-identical:
`uav.py` grew its OWN isaac eye (the uav earns its 40 s dwell
under the SHIPPED chase law once c2 carries a `target_site`, and
CONFIRM_LAW still certifies the dwell — at the telephoto perch
(focal 200 mm) the fed pixels and the pinned geometry AGREE: 2.44
px ≥ min_px 2 at 300 m; pixels that contradict geometry still
DIE there); `relay_provenance` (a relaying uav's REPORT payload
gains `relayed_from` = the original reporter — measured WITHOUT it
a need-two policy STALLS forever, because rover's up is uav and
c2's distinct-reporter count steals the rover's voice: the VOICE
rhyme); `c2.confirm_required = N` (default 1 = the shipped law
verbatim; N counts DISTINCT reporters per site, ONE `acceptN:<site>`
cite carries every counted mid, and the `c2.rule3_multi` note
records required/confirmers/reporter mids/counted_at_t). The yaml
loader TRANSLATES `confirm.need: two_agents` onto those laws
instead of refusing; verification changes WHO must confirm, NEVER
how long each one looks — the 40 s law rode UNCHANGED in every
cell. EIGHT CELLS CPU-RAN against the pinned adaptive arm (live
dirs `x1_adaptive_live_{cam2_d0,cam2_blind_r,cam2_blind_u,
cam2_blind_both,v2_d0,v2_blind_r,v2_delay_u,v2_cut}`, digests +
capture counts 23/12/11/0/23/12/24/23 pinned in
`isaac/offline_batch.json` with their research blocks; shipped four
+ d0/d10 UNTOUCHED): both eyes fed re-digest the pinned arm
BYTE-EXACTLY (cf50e659…, zero new captures at Δ=0); one eye BLIND
still closes at 290 on the SURVIVOR (the blind agent earns ZERO
belief rows — knowledge separates cleanly); BOTH blind the mission
NEVER ends; under the TWO-SOURCE policy a single blind sensor is
mission-FATAL (v2_blind_r NEVER — the same fault that barely
dentied the one-confirmer arm); a +10 s delay on the uav's eye
shifts ONLY that chain (goal 290→300, everything else unmoved); an
injected scenario-declared GROUND-TRUTH `uplink_cut` [284,300)
moves the deliveries +14.3 s and the goal to 310. Each cell's
`--cell` stamp puts the research block (question/hypothesis/
success criteria/cell knobs) INTO the dir's scenario.json, so
entry 25's cards, evidence_index and package fill AUTOMATICALLY —
and the package gains `package/experiment_meta.json` (per-agent
decision engine = **Rule-Based Baseline (deterministic python —
no LLM, no RL)**, model fields null WITH reason, the verification
policy, the live_seam block, the outcome gates) plus a decision-
engine column in the index; the honesty line rides every artifact:
these are CPU-side seeded runs consuming PREVIOUSLY RENDERED camera
evidence — the feed books the parent dir's real PNG bytes at
sim-time arrival — fully-online isaac sensing is NOT claimed.
gates: LIVE_SEAM 16→29, UAV 44→51, C2 23→27, RUN_MISSION 44→45,
CHECK 15→18 (+the two-source pairing + relayed_from-without-knob
forgery catches); EVERYTHING else re-measured UNCHANGED; pytest
214→226 (221 passed, 5 skipped — the SAME ffmpeg-under-`-I`
probes). The GPU still owes exactly what it owed: the render of
TEN live capture plans (`./isaac/offline_batch.sh --only
x1_adaptive_live`), then `isaac_observations.py` + the packages on
them (RUN.md's STAGE-B procedure, exact; a pre-render package
exits 1 naming the demanded frames — honest by design). No
scenario touched — a live cell dir is a stamped DATA-variant of
the pinned run's saved scenario, SCENARIOS.md carries NO change;
no shipped digest rebaselined; no new top-level doc, no duplicate
logs, no new visualization framework.

**entry 27 LANDED 2026-11-26 — the stage-B GPU window RAN, its one
FAIL was root-caused to RENDER STATE, and the renderer now ships
CONVERGED frames** (the author's order: investigate the single
pixel-audit disagreement before any verification conclusions or RL
work — `out/x1_adaptive_live_cam2_d0`, uav/crash_w t=246, expect
resolvable / px_pred 14.4, measured blob_px=0 — PIXEL_AUDIT_FAILED
1 of 23). Measured forensics, not assumption: the complete batch
verdict read whole (every frame painted, env agreement, 13/14 dirs
GREEN, the cross-arm probe naming the same frame as the batch's
ONLY verdict flip); the failing capture's pose/aim/occlusion/timing
all verified against the manifest (three cells share digest
414f5168… — byte-identical inputs — and rendered blob 0 / 27 / 16
of that SAME capture); the marker IS in the frame (blown emissive
core at the principal point); the ONLY difference is that the
renderer stepped the orchestrator ONCE per capture and RTX carries
accumulation/denoise/exposure state ACROSS steps — uav@246 was the
uav camera's FIRST step at its pose (30+ probe steps at the
unseeded origin first), and a fresh-pose first step ships the
PREVIOUS view: 35 chroma px in the center window against 100-269
in same-pose neighbors. Detector law, thresholds, min_px,
geometry, scenario, digests: UNTOUCHED (pixel_audit's own rule —
fix the RENDERER, never the thresholds). `isaac/render_playback.py`
grew the warm law: every camera seeds its own first capture pose
before the probe, and every capture steps to CONVERGENCE
(`warm_to_convergence`, consecutive denoised frames within 0.05
mean-abs, cap 12, `WARM_NOT_CONVERGED` printed LOUD and still
honest); pure python (step/fetch injected) so `--law-check`
EXECUTES it on synthetic sequences: **LAW_CHECK_OK 8 -> 11** +
`test_capture_warm_law_executes` (no venv, no GPU). The research
findings STAND: the run's uav belief at 246 rode the PARENT dir's
pinned frames (sha 95dfe5d3…, blob 26, detected), so discovery /
dwell / two-source / outcome never touched the bad frame; the
stage-A flip bracket on the live dir still runs (243, 245] and
CONTAINS the world edit. Defect bytes PRESERVED at
`out/isaac_batch_20261126_135853/defect_evidence/` (defect_note.json
carries every number). One test the GPU session retired honestly:
the package test pinned live-cell exit 1 "frames owed" — frames now
EXIST, and the test scores BOTH directions off disk (exit tracks
existence, never which session painted). FOLLOW-UP THE SAME DAY
(the author's added law: a `WARM_NOT_CONVERGED` frame must NEVER
silently count as a trustworthy positive or negative Isaac
observation): the warm-law renderer now writes its OWN per-capture
evidence-quality ledger, `isaac/render_convergence.jsonl`, and every
validation consumer refuses the frame it condemns —
`pixel_audit` scores a non-converged capture UNRESOLVED from the
LEDGER, before pixels (**PIXEL_AUDIT 14 -> 18**); `isaac_observations`
gives it a sixth verdict, `render_unconverged` — refused pre-pixel,
never a bracket edge, never a REPORT candidate (**ISAAC_DETECTIONS
17 -> 24**); `live_seam` REFUSES a cell whose feed frame the ledger
condemns (test-pinned); `batch_check` prints UNRESOLVED CAPTURES per
dir and flips the exit (**BATCH_CHECK 7 -> 11**). Dirs rendered
BEFORE the ledger (the 193341 batch) are REPORTED "pre-warm-law
render — no ledger", never guessed: convergence is never invented
from absence. pytest 226 -> 229 (224 passed, 5 unchanged ffmpeg
skips); the rest of the isaac CPU gates re-measured UNCHANGED
(MANIFEST 15 / OFFLINE_BATCH 9 / REPLAY_LAW 30 / LIVE_SEAM 29 /
LAW_CHECK 11).
THE GPU owes ONE short window: re-render the ten live dirs through
the warm law (`./isaac/offline_batch.sh --only x1_adaptive_live`),
then `batch_check.py latest` + stage-A observations + packages —
RUN.md's STAGE-B block, exact; the four pinned arms keep their
193341 frames (one family, one render generation). RL stays gated
behind exactly this trust question, unstarted.

**entry 28 LANDED 2026-11-26 — the warm-law re-render PROVED the
STEPS work and MEASURED the guard as the largest refuser of its
own evidence; the stopping test was RETIRED, not retuned, and the
zero-observation packager crash is fixed at BOTH ends** (the author's
order: investigate scientifically, keep explicit `WARM_NOT_CONVERGED`
handling, no ten-dir batch until a small targeted test passes, NO
threshold loosened to force green). The re-render RAN
(`out/isaac_batch_20261126_175638`): all 10 dirs painted, cross-arm
probes ZERO verdict flips — uav@246 now measures **37 / 30 / 37 px**
(entry 27's 0 / 27 / 16 flip family is GONE: the warm steps did their
job) — yet `batch_check` FAILED: the convergence ledger marked 170 of
173 captures UNRESOLVED, every refused row at the 12-step cap.
CPU forensics on that batch's OWN PNGs: across the three cells
sharing digest 414f5168…, the 23 pose-matched twin pairs differ by
mean-abs pixel **0.267 at best, 1.29 mean** (and v2_d0's render of
the SAME manifest sits 66.8 off — cross-render exposure alone
doubles frame brightness, mean_px 71 vs 128): `WARM_TOL 0.05` sat
**5x–3000x below the noise floor**, so its "two consecutive denoised
frames agree" test could ONLY be satisfied by byte-identical fetches
(mean-abs exactly 0) — and the batch's ONLY three "converged" rows
(3–5 steps, one capture, accepted in some dirs and refused in
others) are exactly that stale/duplicate-buffer signature. The
entry-27 law refused every fresh frame and accepted only possible
stale reads: INVERTED, and un-retunable — a threshold cannot fix a
test measuring the wrong quantity. THE RETOOL: `warm_to_convergence`
now stops on the axis the CONSUMERS judge — the SHIPPED
`pixel_audit` marker verdict (centered chroma blob >= min_px)
agreeing across CONSECUTIVE **FRESH** frames (consecutive content
sha256 must DIFFER: identical consecutive reads are ONE observation,
not two, and freshness is now MEASURED per step, never assumed);
`WARM_AGREE_PAIRS = 2` (three frames close — one agreeing pair
cannot prove the view is past entry 27's stale-first-frame lag);
`WARM_MAX_STEPS 12 -> 32` (12 was never measured; the measured
precedent at a fresh seat is the 30-step black probe — `--probe`
replaces precedent with distribution); every step records
`{step, sha8, mad, blob_px, fresh}` in the ledger row — the next
investigation reads numbers, not a flag; NOT-CONVERGED at the cap
keeps EVERY entry-27 refusal, now with the reason NAMED
(`verdict_never_agreed` / `consecutive_identical_reads` /
`no_frame`). `--probe` (author GPU, writes ONLY `out/render_probe_*`,
never a pinned dir): the three representative captures (blind
control, rover positive, uav@246) with a per-step table — the answer
to freshness (question 3) and to what the cap should be, on real
bytes. TWO honest shapes for the zero-capture control
(`out/x1_adaptive_live_cam2_blind_both`): `render_playback` now
EXITS 0 there (the cell that renders exactly what its manifest
demands — nothing — was reported as rc 1) and opens a header-only
ledger ("nothing had to converge" as a FACT; `batch_check` reads
EXISTS-vs-ABSENT, never conflating a zero-row ledger with a
pre-warm-law render); and the reported `JSONDecodeError` (line 2
column 1) traced to `isaac_observations` writing `"\n".join([])
+ "\n"` — a file whose only line is BLANK — which the packager's
line reader parsed: the writer now writes an EMPTY file for zero
rows (byte-identical otherwise; **ISAAC_DETECTIONS 24 -> 25**), and
`tools/experiment_package.py` gained `_read_jsonl_strict` — blank
lines skipped, empty controls package as 0 rows and SAY so, a
malformed line is CORRUPT JSONL named by file AND line and FATAL —
plus its candidate line-count, which quietly reported ONE candidate
for a blank-line file, now counts strict rows; tests pin legacy-
blank vs empty vs corrupted SEPARATELY. test_isaac EXECUTES the real
failure modes as regressions (noise-but-verdict-stable CONVERGES —
burning the 175638 over-rejection; duplicate pairs never close;
an identical feed is named; entry 27's false-blind first frame is
outlived and the settled frame ships; an oscillating verdict refuses
LOUD at the cap) plus the zero-capture subprocess test (no venv:
the zero branch returns before the isaacsim import): **LAW_CHECK_OK
11 -> 13**, pytest 224 -> 226 (231 collected; same 5 ffmpeg skips);
MANIFEST 15 / PIXEL_AUDIT 18 / BATCH_CHECK 11 / OFFLINE_BATCH 9 /
LIVE_SEAM 29 / REPLAY_LAW 30 / PRESENTATION 10 UNCHANGED.

**entry 29 — THE DEAD FEED (2026-11-26)**: the re-render through the
entry-28 law (`out/isaac_batch_20261126_192426`) came back 7/10
GREEN with ZERO cross-arm verdict flips, and THREE cells unresolved
on ONE capture — `rover_b/crash_w_t00243.00.png`. Its own per-step
ledger answered the author's five questions: no detected/not-detected
alternation (blob 0 at EVERY step; the twins converge at 3 steps at
blob 0; the same view measures 146/147 DETECTED at t=245, after the
edit); no unexpected marker/occluder change (same manifest digest;
the capture is a DECLARED control — "sim never resolved crash_w for
rover_b before t=245.0"); frames NOT genuinely fresh (steps 3–32 all
`sha8 771fa16b`, `fresh=False`); the convergence criterion had a
boundary-case defect (the rows said `verdict_never_agreed` while the
verdict AGREED 30 times — the classifier missed a frozen *tail*, and
the loop read a dead buffer 26 more times); and it was no camera/
exposure/world problem — the shipped PNG is `mean 0.000, uniq 1`,
byte-identical across three separate render sessions: an all-zero,
never-written buffer. A render product had *died* mid-capture (the
same dir solo-rendered 26 minutes earlier was clean; four twins of
the same capture rendered lit terrain in this very batch). The
observation itself is legitimately NOT-DETECTED — blob 0 everywhere
it has ever been painted — so no belief, report, goal time
(290×6 / 300 / 310 / never×2) or conclusion moved. The fix is
renderer-side only: identical reads counted as a *trailing* run
(`consecutive_identical_reads` never again blames a verdict that
agreed), `WARM_DEAD_FEED_READS 4` stops a dead feed early, and the
renderer gets exactly ONE wake — `render_product` + rgb annotator
recreated on the same camera prim (`WARM_FEED_REBUILT`, the attempt
rides the ledger as `feed_rebuilt`) — then the honest refusal if it
dies again. `--probe` gained `--probe-capture AGENT/FRAME` so the
author GPU-measures that single capture without a batch. **LAW_CHECK
13 → 16**, pytest 226 → 227 (232 collected; same 5 ffmpeg skips);
MANIFEST 15 / PIXEL_AUDIT 18 / ISAAC_DETECTIONS 25 / BATCH_CHECK 11 /
OFFLINE_BATCH 9 / LIVE_SEAM 29 / REPLAY_LAW 30 / PRESENTATION 10 /
VISUAL_PLAYBACK 48 UNCHANGED; failed frames + ledgers PRESERVED as
rendered. Stage-B evidence validation STAYS OPEN — one targeted
probe + one `--only x1_adaptive_live` window + batch_check +
observations + the ten packages close it (RUN.md's STAGE-B block) —
and only then begins the FIRST RL coordination experiment: a learned
arm for the coordination laws, scored by the SAME five gates, with
its OWN decision-engine stamp — the Rule-Based Baseline label never
moves onto it, and the Adaptive Authority policy stays a separate
axis from both.

**entry 40 — TEN-SEED RL EVIDENCE + FIRST HELD-OUT GENERALIZATION:
THE PRE-REGISTRATION PAYS OUT (2026-12-01)**: PRE-REGISTERED (DESIGN
§12.9.18) BEFORE any training row, executed to the letter: 14 new
runs (ppo + ppo_bc x seeds 3..9, FROZEN 6144-decision budget;
34,996 s contended wall; machine guard never fired; Strata measured
57.9-69 tok/s before/during/after, NEVER stopped) + FOUR new
certified held-out stages (rl_coord_e2v_*: energy-factor moves the
mandatory-push bill ±20 Wh, geometry-factor moves the legs — factors
separated BY CONSTRUCTION, traps built so a memorized 85.0 MUST
flip sign) + 8 grids x2 = 2,716 rows/run, five gates every row,
digest identity row-for-row, e2v NEVER trained on (PROVEN from all
20 sidecars), exact stats machinery SELF-VERIFIED against its
DEFINING identities BEFORE any result existed (E40_REPORT_SELFCHECK
_OK 18). THE VERDICTS: H1 ESTABLISHED at n=10 — every stage-b paired
delta ppo-rule_based IDENTICAL at -20.0 s (exact Wilcoxon/sign
p=0.00195, CI 0.692-1.0): the n=3 result replicates without ONE
seed breaking step. H2 LEARNED-at-n=10: 10/10 bc seeds 4/4 on the
crossover pairs; the pack-blind family 2/4 on ALL ten (the RELATION
is what training added); REFUSE gap 0/10 re-measured — carried, NOT
quietly fixed. H3 (the generalization question) FACTOR-CONDITIONAL:
trap-clean e60 10/10, e100 0/10, d180 10/10, d300 8/10; d-family
RELATIONAL (8/10); e-family MEMORIZED by the frozen rule — and the
DECOMPOSITION is the finding: EVERY sign-flip crossover trap clean
at EVERY seed, the ONLY failure is the both-infeasible REFUSE cell
(85,90) where bc tasks and dies and pure-relational R fails by law
— relational pack-reading TRANSFERS to unseen bills and geometry;
DECLINING does not (the draw never shows a pair nobody can pay).
H4: the frozen 85.0 bill NEVER re-fit; its e2v failure MEASURED in
the pre-declared sign-FLIPPED direction — LOST WORK at the low-bill
stage, DEATH at the high-bill stage (the heuristic and the nets
FAIL DIFFERENTLY, and only at cells training never showed). 7 new
figures (E40_FIGURES_OK + E40_FIGCHECK_OK 20; a NEW suptitle-
collision check BORN mid-entry when the class was found); E40_
REPORT_OK (10 apparatus items). INCIDENTS KEPT AS EVIDENCE: the
queue-claim "mv: cannot stat" noise was BENIGN (proven from ARTI-
FACTS+exit lines, never from markers — then fixed post-pool to one
atomic mv); a re-join bug re-queued completed jobs (retries killed
at 216 s, checkpoints UNTOUCHED by mtimes, exit-143 lines KEPT);
the close battery's first log spoiled by TWO concurrent batteries
(my process-watch raced the slow energy audit — entry-37's double-
writer rhyme; spoiled log KEPT, clean single-writer re-run rides).
qlearn/sarsa 3..9 NOT RUN per author scope (cost ~9,600 s recorded).
SUBMISSION + historical tags UNTOUCHED, keep-vs-upgrade decision
recorded BOTH ways (§12.9.18b). Class submission UNCHANGED — see
PROGRESS.md for the four scientific answers in one-liner form.

**entry 46 — INDEPENDENT SPECIALIST INTELLIGENCE + SELECTIVE
COMMUNICATION: the executor seams ship, the SEAM (not model
reasoning) converts every hidden-channel death, and the LLM arms'
own vocabulary failure is on record (2026-12-03, DESIGN §12.14;
deliverables/entry46/ committed SEPARATELY; CPU grids + three LIVE
llama-server arms on the lab HPC; src/ changes = decision/accounting
interfaces ONLY)**: the e45 stage re-cut as the x46 family with the
coordinator's battery channel DARK (hello_battery FALSE — packs live
only in the owning hand's gauge; Ctx.battery_left takes no name
argument, cross-pack reads are structurally impossible); 13 maps
generated by tools/e46_build.py and every flat VALUE diff re-proved
by tools/e46_cert.py (incl. the llmC-vs-llmB 11-key report_policy
set — the effect-B/C contrast IS that key set). SEAMS (default OFF):
rover task_answer_policy {feas_answer|llm} consulted ONLY on
physics-YES (physics-NO answers ride shipped verbatim — the llm runs
carry an unconsulted why:busy ANSWER as proof); rover report_policy
= optional voice only (contact report/hold; battery state/withhold);
mandatory comms NEVER in a mask; ask protocol law-tested (unit cost
95 vs 90 s) but NEVER chosen live in 91 missions; uav rejected_whys
obs key rides llm-kind taskers only — three independent guards
(§12.9.3 vector test, x42 obs_sha replay refusal, a duck-typed spy's
AttributeError caught by the FULL suite) each refused to let the
observation law widen. MEASURED: grids run twice + a third pass
after the uav fix, E46_CERT_OK over 6 runs; hidden-map bills
re-measured 81.697/87.663 Wh vs e45's 81.70/87.66 — the dark channel
moved no physics; death cells re-derive EXACTLY (lb rule/fixed_b/
inline die mid-push; la blind-ppo census 10/10 die) and the seam
converts EVERY death (la ppo 10/10 death -> 10/10 ok@290; lb rule
NEVER+death -> ok@200 via refusal + ban re-task); NEGATIVES kept
loud: la_fa/fixed_a NEVER with 99 holds (a rigid requester relocates
the failure death -> non-completion; that tasking was unwinnable
either way — no single-message blame), the llm hands were never
offered the push on la, zero live withhold/ask/status-disclosure.
LIVE ARMS: 7 missions, three independent llama-server instances
(Qwen3-4B-Instruct-2507-Q4, :8001-8003, hold job 1853 adrian RTX
5090 — runtime nvidia lines + scancel trail committed; NEW recipe
learned: from a fresh workstation pin adrian's host key THROUGH the
jump), E46_RUN_OK x7, 21 model calls 0 fallbacks, every run
replay-rescored OFFLINE (mask + obs_sha equality). §9 ATTRIBUTION
(measured, not narrated): the NEVER->200 gain is IDENTICAL in the
deterministic ablation -> attributed to the SEAM + local
information, NOT to model reasoning; the llm coordinator's three
reasoning texts made exactly the inline law's picks (digest BYTE-
EQUAL); and the llm refusal that saved the lb mission put "energy"
in reason, not why -> wire why=judgment -> the battery number was
COMPUTED AND NEVER SENT — the brief's never-sent-vs-lost
distinction, found in our own arm. Package: BRIEFING/INTERFACE/
RESULTS (tables generated from machine facts)/CONCLUSIONS/REPRODUCE
+ 13 configs + grid rows x6 + 5 cited cell ledger-sets + 7 llm run
dirs (raw model texts) + telemetry/cert/tables + HPC evidence;
CHECKSUMS clean. Gates: policy66 agent59(+14) uav60(+1 consumer-law)
c2 comms rollout check22(+3 tamper) run_mission; FULL venv pytest
365 passed (the suite CAUGHT the .kind assumption and it was fixed
same day; run-3 grid + spot digests re-proved nothing moved);
system halves green. No figures/clips ship (nothing visual claimed,
nothing owed). NO training, checkpoints read-only, final_20261207/
+ submission/ UNTOUCHED, Strata never touched.

**entry 45 — THE HELD-OUT SAR GENERALIZATION GRID: frozen PPO vs an
unfamiliar mission, decision-level transfer 100% faithful and 100%
fatal on the invisible axis (2026-12-03, DESIGN §12.13, CPU-only;
ZERO src/; NO training)**: `rl_coord_e45` + one-knob pack twins
`_la`(65/150)/`_lb`(150/65) — slab-hidden primary, secondary marker
knowable ONLY when the chase parks (426.2 m < 439.8 m; measured
t=120), uplink_cut queue-flush ORDER (deliver 100.517) opening the
first consult at t=102 where freshness (2 s vs 42 s) and feasibility
point at DIFFERENT hands, `confirm.need: two_agents` config knob
(kept the lone-walking-confirmer latch that closed smoke run 1 at
t=210 from stealing the experiment). THE TWIN LAW IS A GATE NOW:
a hand-typed `_lb` silently lost the whole uav parameter block
(loader DEFAULTED it, rc=0) — caught only by FLAT VALUE DIFF of the
stored scenario; twins are now BUILT from parent bytes and
`rl_e45_cert.py` re-proves {variant + one battery leaf} every run.
Pre-registered order: arithmetic+E2_DRAWS -> fixed-arm bracket on the
benchmark BEFORE learned rows (near bill 81.70 Wh, far 87.66 Wh;
FEAS_BILL 85.0 under-calls the far bill by 2.66 Wh — CERT-1-family
mis-margin, logged) -> grid 3 scenarios x 25 arms x2 runs: 75 rows,
E45_GRID_IDENTITY row-for-row, E45_CERT_OK physics law per cell.
RESULT: blind `ppo` tasks the NEAR hand in ALL 30 cells (10 seeds x
3 twins) — 10/10@200 s beating the law's 290 s on parent and lb,
0/10 deaths (64.14/80 billed, slab intact) on la; `ppo_bc` flips
exactly with the 65 Wh pack: 10/10 on both twins, 4@200/6@290 split
where capacity is silent; the shipped fresh-first law is the mirror
failure (NEVER+SHUTDOWN on lb); `feas` alone closes all three. n=10
= deterministic census, per-seed rows printed, NO significance claims.
deliverables/entry45_sar/ = briefing/results/comparisons/timelines(6)/
new-vs-trained/REPRODUCE/demo (2 LEVEL-2 replay clips + 8 stills,
Isaac 3-D law-excluded + author-run procedure)/conclusions + 16 MB
evidence; tools rl_e45_cert/timeline/tables + e45_figures (sha-
identical re-renders) + run_grids_e45.sh. Gates: RL_EXPERIMENT_OK x2,
E45_CERT_SELFCHECK, RL_EXPERIMENT_CHECK_OK, REPLAY_LAW_CHECK_OK,
PPO_DEMO_OK x2, pytest (battery log below). Entry-44 submission
UNTOUCHED; checkpoints READ-ONLY; entry-45 committed SEPARATELY.
HUMAN VISUAL INSPECTION PENDING (2 figures, 2 clips, 8 stills).

**entry 44 — FINAL CLASS PACKAGING (2026-12-07 deadline; CPU-only;
DESIGN §12.12)**: THE SUBMISSION IS BUILT AND VERIFIED at
deliverables/final_20261207/ — protected baseline (submission/) kept
untouched as fallback. Gap-fill grids run TWICE (out/e44_g1/g2:
battery-visible arms under the comms cut ra_c/g4b at n=10, plus the
confirm-dwell probe lock_secs 40→20/60 on the two one-knob copies
rl_coord_e2_l20/_l60 labeled NOT-benchmark): 120 rows, all gates OK,
run1≡run2 digests identical. The roll-up (tools/e44_report.py ->
RESULTS_TABLES.md) was audited CELL-FOR-CELL against the raw JSONs;
TWO prose claims caught wrong and fixed (ra_c delay-payers are 5/10
not 4/10 — seeds 2/3/5 at +20 riding the rule digest, 6/9 at +110;
g4's committed twins are 80/60 not 140/120). The entry-34 headline
grid re-verified row-for-row (qlearn rides the arm names rl:0/1/2).
g5 now certified at n=10: PPO splits 6/10 at 60 s vs 4/10 at the
270 s inverted habit — the report says the FAILURE transfers too.
Final report = NEW 10-section body, synthetic-SAR framing + the
80 Wh/40 s = 7200 W and 40 s dwell disclosures UP FRONT; PDF
MEASURED 5 pages @ 11pt/1.0in (two counters); 8 figures (2 e44
re-rendered sha-IDENTICAL); 31 PPO checkpoint triples copied
byte-identical (never retrained); demo = six accepted clips +
manifest re-VERIFIED (21 items), Isaac clip labeled ledger-driven
PLAYBACK; evidence/ carries grid rows + cited per-seed ledgers +
all 25 tested scenario yamls; 185 files sha256'd clean. Gates ALL
re-executed (14 src/tools self-checks, PPO_TRAIN_CHECK 20,
REPLAY_LAW 44, pytest halves 324+22 system + FULL .venv-rl suite
365 — entry-41c's unpaid pair-DEBT PAID); one RC=1 in the log is
MY -I-vs-venv slip on e44_figures, fixed not hidden. HUMAN VISUAL
INSPECTION of PDF/figures/clips STILL OWED to the author
(CHECKLIST §4) — no visual claims made.

**entry 42 — DISTRIBUTED LLM INTELLIGENCE: RULE / PPO / ALL-LLM /
HYBRID ON ONE MAP, THREE INDEPENDENT SMALL MODELS ON THE DIRECT LAB
HPC, AND AN ARBITRATED HYBRID THAT OVERRIDES — AND BEATS — THE
BASELINE BY 40 s (2026-12-02, DESIGN §12.10)**: the brief's three
architectures ride ONE seam (src/policy.py llm/hybrid + the ONLY
network door src/llm_client.py + the rover's single target_policy
knob), the four x42 yamls are x1_adaptive PARSED-IDENTICAL except the
knobs (test-pinned, diff KEY on failure), and the rule baseline keeps
its pinned digest (x42_rule/ppo six ledgers cmp-IDENTICAL to
out/x1_adaptive_base_20261122_134046). HPC: llama.cpp built sm_120 on
node adrian, Qwen3-4B-Instruct-2507 Q4_K_M (sha256 8cdb57cb…; the
OFFICIAL Qwen GGUF repo 401s gated — the mirror URL was HEADed 200
before trusting it), THREE independent llama-server processes
(8001/8002/8003) benchmarked 1→2→3 concurrent (p50 140/295/445 ms,
~243 tok/s aggregate at 100% util). SLURM trail 1781–1803 IS the
record (node-local /scratch vs NFS /home; corrupt shared conda cache;
conda functions kill `set -u` jobs SILENTLY — no rc, no token; phantom
`-ngs`; in-allocation run blocked only by the class terrain snapshot,
so the brief's "sim runs locally" branch ran the missions: local sim +
`ssh -J` port-forward to the hold job's servers — endpoints are the
config switch, zero sim change). RESULT (all gates green per arm,
compare in deliverables/entry42_compare/): rule/ppo confirm at t=290;
x42_llm and x42_hybrid at t=250 — the model tasked the FRESHER-FIX
hand instead of the nearest, avoiding the hand whose radio dies at
t=75; hybrid row names it: `llm_override`, stated confidence 0.85 ≥
conf_min 0.8. Every model call ledgered with RAW text + server-stated
tokens (NO-FAKERY law: stubs only in gates; determinism re-runs each
LLM mission OFFLINE from replay rows and the replay RAISES if the
sim's question moved — f0ec22ae replay == trace). One self-caught law
defect tells the round: the first contract never ASKED for confidence,
so the arbitration could never open (model argued confidence in
prose, obeyed the template) — contract fixed, override fires, the
pre-fix refusal run kept as evidence of both halves. Honest limits:
1–2 model calls per mission (this map's open decision is the tasking
seam; rover arms armed but never asked — §6 of the report), n=1 per
arm: architecture + pipeline PROVEN, statistics not claimed. Full
report deliverables/entry42_report.md; entry 43 candidates listed
there, NOT started (author order). ACCOUNTING AUDIT (2026-12-03,
deliverables/entry42_hpc/audit_20261203.md + DESIGN §12.10 (9)): all 23
jobs 1781-1803 reconcile 9/13/1 with every failure classified from its
own log; this cluster's sacct NEVER shows gres in Req/AllocTRES even
though the requests are live — GPU proof now rides each job's own
nvidia-smi samples (bench gpu_samples + setup CUDA-graph timings prove
the inference WAS on-device); full-node RAM in AllocTRES was the
reported default (DefMemPerNode=UNLIMITED, no --mem) — --mem now
explicit on every script (verified on control job 1805, mem=4G);
serve_run guards its mission steps (E42_ARMS_SIM_BLOCKED) instead of
re-paying an allocation to die at the known terrain landmine; hold 1803
was OUR deliberate post-mission release, not a cluster kill.

**entry 41 CLOSED (2026-12-02, DESIGN §12.9.19h)**: the 18:47 author
window ran end-to-end, the author's eyes ACCEPTED all five looks
WITH LIMITATIONS (the class bar), the batch's honest mechanical state
is 4/5 (01_overview fails EXACTLY occlusion_ok, named not chased; and
the correction now on record in §12.10: Box0569 is a PILE box by the
sim's own world_edits row), accepted evidence committed under
deliverables/entry41_diag/20261202_184719/, visual layer FROZEN by
author order; the ONE open act is the author's own
`E41B_AUTHOR_WINDOW=yes tools/e41b_cine_window.sh` (made safe to run:
no-pipe exit law + stale-dir launder guard + run_step tokens) then
the eyeball pass.

**entry 41c — THE PRE-FINAL-VIDEO DIAGNOSTIC GATE: FIVE STILLS,
MECHANICAL VERIFICATION ONLY, HUMAN INSPECTION PENDING, THE FINAL
VIDEO WAITS (2026-12-01, DESIGN §12.9.19d)**: the author's correction
binds: this session CANNOT see pixels, so it must not judge looks and
must not claim verification from rendering/checksums/metadata —
instead FIVE diagnostic stills (full overview, UAV, camera-rover,
push-rover, crash-site) with the camera/clip/bbox/visibility/px-size/
asset-association checks done PROGRAMMATICALLY, a labeled contact
sheet for the ChatGPT upload, and a STOP before any final video.
isaac/diag_law.py (DIAG_LAW_SELFCHECK_OK 45, 48 after the post-
mortem) makes the five views
FIVE STATES of the 41b --cine cam at plan-derived times (wide at the
first recorded row, follows at segment midpoints, site at the
work_started instant); a ledger-unbacked view is a REFUSAL, never an
invented shot; the brief's "camera rover / push-pull rover" labels
ride the plan's ground-cut ORDER because this fleet holds no such
class (fleet-role table prints the truth). THE anti-tiny-dot law:
subject bbox >= 8% of the frame long side, center inside the middle
band — the rejected footage sat ~9x under it; on the v2_cut ledgers
the five subjects span 9.9–135.2% at the law's cameras. visual_playback
--diag (VISUAL_PLAYBACK_CHECK 68→76, VIEW_GFX_CHECK 21→28 on the
installed pxr) verifies IN-SESSION against the live stage: ops vs law, the
camera prim's OWN frustum matrices mirrored against the tag law
(0.000 px), REAL measured AABBs (child-prim BBoxCache trap pinned),
clip planes vs corner depths, Liang-Barsky occlusion vs manifest
boxes (terrain relief stated, pile excluded AS subject content),
asset↔agent association by arithmetic (parts + material:binding +
ops == that agent's OWN rows <1e-4 m + heading under the upright
heading_orient law), and the minimum-subject verdict; PENDING rides
print + meta + report.md; luma is REPORTED with NO verdict. THREE
PHANTOM pxr APIs + ONE never-bound name were caught CPU-side BEFORE
any GPU minute (no GetProjectionMatrix / no ComputeWorldToLocalTransform
on this build — frustum accessors are the real path, phantoms pinned
ABSENT; nearFar is a Range1d; len(tags) with no binding would have
died at evidence-writing time) — answered permanently by
diag_law.lint_never_bound, which the recheck tool then applied to
ITSELF (it had committed the same mistake). tools/e41_diag_report.py
(DIAG_RECHECK_SELFCHECK_OK 17) re-derives the ledgers' half of every
stored claim from committed rows — plan, cameras, px sizes, all
framing/clip/frustum/verdict booleans, occlusion, association
AND-chains, png hashes, the PREP DIGEST binding, events cross-links —
and its self-check proves teeth with TEN named perturbations
(including a hand-HARDENED verdict and a key_event row that ate its
own event-kind) over a fixture built from the REAL v2_cut ledgers.
tools/e41_diag_contact_sheet.py (CONTACT_SHEET_SELFCHECK_OK 12):
labeled mosaic, captions read EXCLUSIVELY from report.json, refusal
cells labeled panels never black holes; PRESENT-1 byte-pair +
measured-ink teeth. THE WINDOW tools/e41c_diag_window.sh is ONE
author command (E41C_AUTHOR_WINDOW=yes — refusal EXECUTED): eight CPU
preflights before any kill, TRAP-guarded Strata restore,
./isaac/visual.sh out/x1_adaptive_live_v2_cut --diag (five stills,
NO recording, NO encode — encode_video.py appears NOWHERE in the
window), then recheck + HUD audit + deliverables/entry41_diag/<stamp>/
+ contact sheet, exact paths printed. THE FIRST AUTHOR RUN OF THAT
WINDOW FAILED, AND THE POST-MORTEM IS THE FIX (same day): eight
preflights green, law swap OK, then pxr 'Path must be an absolute
path: <>' at visual_playback.py:697→part():657 — 41b interpolated
FLOATS into a prim name ("rotor_-1.6_-1.6": '.' is an SdfPath
separator, a segment may not start with '-'), pxr collapsed it to the
EMPTY path (the Tf warning is muted inside Kit), and the stage died
in --cine BODY construction before cameras, diagnostic setup or any
render. No check had ever executed production naming — the gfx
fixture named a plain "rotor" (a check on a fixture that is not the
production path certifies a fiction). Fixed, all CPU, geometry
identical: index-based rotor names zipped over the original 41b
layout; ONE name law CINE_PARTS read by builder, association check
and gfx assert; diag_law.illegal_path_segments (pure CPU) + a
_legal() guard that names the law at the Define site; the whole body
block EXTRACTED to build_cine_bodies so --gfx item 11 CALLS it on an
in-memory stage (children == CINE_PARTS, 15/15 bound, the ill-formed
spelling executed as a control — the window's error reproduced with
zero GPU; the buggy-copy regression probe in RUN.md dies at the
guard BEFORE any kill). THE LAUNCHER, per the author's item 7: the
Isaac rc is captured OUTSIDE any pipe (ISAAC_PROCESS_RC in the log),
nonzero ENDS the window (trap still restores strata), every CPU step
gated on its own rc AND named verdict token, the copy cmp-verified,
WINDOW COMPLETE only afterwards. GPU NEVER touched by that session
either; NO still exists yet; NO visual claim made. The FINAL VIDEO
renders only after the author's human/ChatGPT feedback on these
stills. pytest +13 (NEW tests/test_e41c_diag.py, incl. the executed
guard refusal, the recheck→sheet chain on one fixture, the crash
class pinned WITHOUT pxr, and the launcher exit-code law with bash -n
executed). Class submission + checkpoints + pinned evidence
UNTOUCHED; NO Entry 42 started.

**entry 41b — THE VISUAL CORRECTION: A CAMERA LAW, A QUIETER HUD,
SHORTER CARDS — AND THE GPU TRIGGER STAYS THE AUTHOR'S (2026-12-01,
DESIGN §12.9.19c)**: the author WATCHED the entry-41-era v2_cut mp4s
and rejected them — technically honest, not watchable: fixed far-
overhead camera (robots are pixels), 4-line yellow burned text over
the scene, no visual follow of assignment/movement/debris-clearing/
discovery, cards longer than the footage. The fix is CPU law, not a
new simulator: isaac/cine_law.py (CINE_LAW_SELFCHECK_OK 37) derives an
EDIT PLAN from the run's own key_events — wide at authority edges and
the mission end, FOLLOW the hand each order NAMED (the camera stays on
the DEAD rover_a while the controller keeps tasking it: the tasking
failure is watchable, not narrated away), sticky SITE shot through the
debris work, sub-5-s cuts refused (the crossed row still rides the HUD
band); --cine in visual_playback (VISUAL_PLAYBACK_CHECK 51->58) drives
ONE added camera per segment and swaps spheres for COMPOUND readable
bodies (quadrotor uav; rover with a forward BLADE naming the push
specialist; c2 mast), name tags projected through a cam_basis whose
agreement with render_playback.look_at_orient is EXECUTED in --gfx-
check (10->13) on the installed pxr. THE CAMERA MOVES; THE ROBOTS DO
NOT — poses only from pose_at rows, every cut cites its ledger row,
the whole plan rides meta.json. The HUD: the enormous burned caption
becomes 3 slim rows + an event band on translucent strips, and the
AUDIT CHAIN DID NOT MOVE — the 4-line technical caption still rides
every sidecar row (re-confirmed HUD_AUDIT_OK (366, era law) and (198)
on the reviewed 12-01 recording itself, 2/198 stated rounding nudges);
the new text is an ADDED hud_burned field; PLAYBACK+engine is HUD row
1. --compact-cards trims the cards to cited lines (2 s each; an
EXECUTED encode on a COPY: 22.8 s vs the old ~2.5 min). One test was
itself the bug (test_experiment_package hardcoded ONE recording stamp
while the packager indexes every section — a workflow SUCCESS looked
like phantom files); fixed per-section, teeth kept. pytest 315/8
(627.52 s). BATCH-CHECK INVESTIGATED, SUPPRESSED NOTHING: the 12-01
batch's two FAILED rows (d0 + cam2_blind_u) share ONE victim capture
(rover_b/crash_w_t00243.00.png) and ONE frozen feed hash — the entry-
29 render-product flakiness class, now 2/173 and the "one remaining
failure" docs are STALE on it; v2_cut itself is clean (23/23 AGREE);
the validators refusing is the documented honest state; the A/B probe
is scripted into the window (writes only out/render_probe_*). GPU
NEVER touched, no GPU claim, Strata NEVER stopped; the whole session
is ONE author-side command (E41B_AUTHOR_WINDOW=yes
tools/e41b_cine_window.sh) — preflights before any kill, trap-guarded
strata restore, ONE targeted --cine recording, encode --fps 12.5
--compact-cards, hud audit. EYEBALL PASS still OWED, now on the cine
reel too. NO pinned digest/ledger/frame/mp4 moved; class submission
and checkpoints untouched.

**entry 41 — THE SYSTEM BECOMES VISIBLE, AND THE HUD IS AUDITED
AGAINST ITS OWN LEDGERS (2026-12-01)**: the author's visualization
brief, executed on CPU WITHOUT touching the pinned evidence — the ONE
HUD law (isaac/replay_law, now 44 items: scenario/objective/STATUS/
net/verify/timeline/engine tiers/agent pos+cap+SHUTDOWN) now feeds
FOUR renderers (in-window overlay, console ticker, burned caption,
NEW side PANEL via presentation.render_hud_panel + encode_video
--hud, side-by-side, never an overlay, REFUSED for un-PREPPED runs).
THE NEW AUDITOR (tools/e41_hud_audit.py) compares every recorded
caption BYTE-FOR-BYTE against what the ledgers imply at that frame's
sim t: HUD_AUDIT_OK (366) on the shipped 2026-11-23 isaac recording —
audited against THE LAW OF ITS ERA (git 80eee2b via --law-module;
today's layout evolved at line 2, so auditing old captions against it
would convict footage for a law change); one row needed the stated
+/-0.0006 s rounding nudge (printed); one-character caption edits are
caught to the differing line. PRESENT-1: the auditor's live pair-
render teeth FOUND a real entry-25 bug — the card NOT-footage
disclaimer was never DRAWN (a static-only gate missed it for six
entries); fixed with pixel-difference pins. Demos D1/D2/D3 (2-D
ledger replays via tools/ppo_demo.py, extended with honest arm labels,
GROUND fault bands, SHUTDOWN X marks) + isaac 3-D HUD review clip
(real captured frames, raw shas verified identical, panel ink proven
by decoding — NO eyeball claim, none possible in-session) + combined
~2.1-min reel + source_manifest.json where EVERY outcome fact is
RE-DERIVED from rows at build time (the tool caught my own mistyped
stage-b pointer — DEMO-1). The GPU window is NOT run here and no GPU
execution is claimed: Strata SERVES this conversation (killing it
would interrupt an active request — the agent's own) and the
launchers name the author's hands; the whole window is handed over as
ONE trap-guarded command (tools/e41_gpu_window.sh: preflight before
any kill, strata RE-STARTED + probe-verified on any abort, owed
targeted probe first, stage-B re-render, THREE --offscreen --record
D2 sessions). NO training, NO scenario/digest moved; eyeball pass
still OWED and now covers the new clips/stills too.

**entry 38 — CLASS SUBMISSION FINALIZED (8/8 AUDITED, TWO REAL
DEFECTS FOUND AND RECORDED), RESULTS CONSOLIDATED (30–37), NEXT
PHASE PROPOSED — NOTHING BUILT (2026-11-29)**: a finalization
entry — ZERO training, ZERO scenarios, ZERO laws moved. THE AUDIT
(deliverables/submission_audit.md, item-by-item evidence): all
EIGHT brief requirements stand on committed evidence — episode
reward + approx KL + clip fraction + entropy-loss GRAPHS exist
from the committed .diagnostics.csv columns (train/approx_kl,
train/clip_fraction, train/entropy_loss) via viz/ppo_charts.py
(no retrain needed or done); 29 checkpoint families committed
with full-hyper sidecars and a load path that REFUSES loudly
before any torch import (§9 now states the load instruction
explicitly); the demo mp4 decodes CLEAN as H.264 1100x560@30,
20.03 s ≈ 601 frames, sampled frames non-blank — MECHANICAL only:
THIS session's Read has no image encoder either, so the audit
lists EXACTLY the 24 figures + mp4 + rendered report that need
EXTERNAL eyes, with a review checklist (the eyeball pass, owed
since entry 36, now has a PROCEDURE). TWO REAL DEFECTS found —
both DOCUMENTS, not models: (1) class_rl_report.md's tail carried
THREE JUNK TAG LINES from the entry-37 file write (inside the
SUBMITTED report — every figure auditor passed because it measures
PNG renders, not report text; removed; erratum §12.5 added; repo-
wide tag scan: no other file affected); (2) the committed gate
battery invokes rl_energy_audit with a --self-check flag the tool
NEVER had — the usage error rode TWO committed logs because the
verdict grep greps capital-E "Error"; e38 re-ran faithfully, then
re-ran the audit CORRECTLY (default run = RL_ENERGY_AUDIT_OK (5),
entry 34's 100 rows byte-identical again) and corrected the script.
PAGE COUNT MEASURED: body §1–§9 = 2,029 words; 5 pages at ≤10pt/
0.9in, 6 at ≥10.5pt/1.0in — BORDERLINE vs the 3–5-page bound; the
trim (or the appendix-counting) call is the AUTHOR'S. Dependencies
pinned in RUN.md (sb3/sb3-contrib 2.9.2, gymnasium 1.4.0, torch
2.14.0, numpy 2.5.3, matplotlib 3.11.2, imageio-ffmpeg 0.8.2,
py3.14). CONSOLIDATION (deliverables/research_results.md): entries
30–37 sorted ESTABLISHED / NEGATIVE / LIMITED / UNRESOLVED /
THREATS / EVIDENCE-FOR-PUBLICATION, plus the experiment TABLE
(arms, baselines, eval, seeds, size-limited conclusions). PROPOSAL
(deliverables/next_phase_proposal.md): the minimum viable
COOPERATIVE DISCOVERY experiment — an accepted two-agent-verified
crash confirm under uplink cuts, with the x1 AUTHORITY block as
the ONLY treatment (centralized/delegated/adaptive, ROE rungs,
answer-timeout, need:two + auto-paired relay_provenance ALL
verified as EXISTING this entry; comms-triggered delegation /
mesh routing / VOTE / decoy law named as OWED author decisions —
their refusals are EXECUTED by the gates); 3 maps × 3 faults +
controls ≈ 24 rows, five gates each, certification tests FIRST;
NO learning claim (MVA-1 hand laws; the seam waits). Close
battery: every src gate + every isaac CPU gate UNCHANGED (the
documented cam2_blind_u honest-FAILED line and BATCH_CHECK FAILED
ride as always — Stage-B GPU debt never hidden), PPO_TRAIN_CHECK_OK
(20) re-run (class-critical), RL gates green + the corrected audit;
pytest pair verdicts in out/e38_pytest_system.log +
out/e38_pytest_rl.log. No pinned scenario/digest/threshold moved;
GPU never touched; Strata untouched.

**entry 37 — DOES PPO LEARN RESOURCE-AWARE SELECTION? YES — AND IT
TIES THE RULE THAT READS THE NUMBER (2026-11-29)**: DESIGN §12.9.15
pre-declared, then ran (§12.9.15b MEASURED). THE STAGE: e2 is e1's
CERTIFIED mandatory-push mechanism with rover_b's nominal pack at
150 Wh — which hand is pack-RISKY FLIPS with the battery PAIR, so
any constant (rule, fixed rover, blind net) is right on exactly
HALF the pairs — and e2h is its ONE-knob mirror (`hello_battery:
false`). TRAINING: ppo_bc draws the pair per episode from a declared
12-pair list on e2; ppo_bh trains the SAME draws blind on e2h — ONE
observation key apart, same class/reward/seam/6144-decision budget;
SIX pairs are HELD-OUT and never drawn (four crossovers at unseen
values + both-sufficient (150,150) + both-insufficient (60,70)).
MEASURED (6 trainings; grids A 150×2 + B 117×2 + C 21×2 = 576 rows,
ALL five gates OK EVERY row, digest identity per grid, ZERO
authority failures): (a) ppo_bc names the pack-feasible hand on 4/4
held-out crossovers at EVERY seed and FLIPS 2/2 on every mirrored
exchange; the blind twin does NEITHER and trains to 51.7/48.8/49.2%
— a COIN FLIP — vs ppo_bc's 90.2/89.5/90.1%: the channel is
CAUSALLY load-bearing; entry 35/36's SEEING-null stands, now
BOUNDED — it held because NO objective ever forced the read. (b)
The benchmark refuses to over-credit: on entry 36's UN-CHANGED
committed e1 cliff grid the new hand-set fixed_a reproduces
[86 ok .. 84 fail] while feas/fixed_b/ppo_bc/ppo_bh all "never
fail" — survival by CONSTANT again; CHOICE columns discriminate,
success counts do not. (c) vs the hand-set FEASIBILITY heuristic
that READS the number (fixed 85.0 bill, single source): NO WIN —
4/4 + 2/2 + identical cliff behavior, 13/18 per-cell agreement, and
bc's only systematic miss is the REFUSE case (60,70: feas HOLDS —
0 task/0 SHUTDOWN rows — bc tasks anyway at two seeds). The channel
costs +7513.3..+7570.7 bytes per matched row-pair, ALL HELLO bytes,
sends +0.0. DRAW LAW re-verified over ALL 27,606 committed episodes
(0 mismatches; held-out never drawn). Two GRID count-label typos
(B 7→9 arms = 117; C 18→21) and one SCENARIOS.md e1 wording error
(a doomed push ends in SILENCE — the uav never re-consults) rode as
CORRECTIONS WITH the measurement, never silent. Gates: POLICY 25→31
(the fixed/feas hand-set laws), RL_EXPERIMENT 15→18, RL_BUDGET_SWEEP
4→5 (pair mode mutates BOTH packs as ONE grid value; fields outside
the grid must equal the YAML), PPO_TRAIN 16→20; every src gate and
every isaac CPU gate UNCHANGED (the battery now runs --gfx-check
with the pxr-only venv — the gate's own refusal had been logged as a
FAIL); tools/rl_e37_report.py E37_REPORT_OK (7); tools/
rl_e37_figures.py E37_FIGURES_OK (7 new figures) + tools/
rl_e37_figcheck.py E37_FIGCHECK_OK (47) — and the auditor found its
OWN bugs again (marker paths at half canonical scale; a 6-vs-3
curve expectation; a placement mirror replaced by CALLING the
figure's own code). pytest 294 passed / 6 skipped; .venv-rl RL tests
(4 files) 51 passed. HONEST LIMIT: no image encoder this session
either — the eyeball pass on all EIGHTEEN figures stays OWED,
stated. NEXT (author's decision points, NOT pre-committed): seeds
beyond n=3 + intervals (the bc-vs-feas parity question deserves
more draws before it hardens into a law); the REFUSE-case gap (can
any training condition teach "nobody can pay"?) is the natural
next fork; the g5 POLARITY experiment; the Stage-B GPU debt.

**entry 36 — THE FIGURES REVIEWED WITHOUT EYES, AND THE FIRST
MANDATORY-LEG ENERGY CROSSOVER — WHICH EVERY EXISTING POLICY IS
PACK-BLIND FOR (2026-11-28)**: DESIGN §12.9.14 pre-declared, then
ran (DESIGN §12.9.14b MEASURED). FIGURE REVIEW first:
`tools/rl_e36_figcheck.py` REBUILDS all eleven figures (six e35 +
five new e36) from their COMMITTED inputs and measures RENDER
GEOMETRY — text collisions, off-figure text, legend/marker
distinctness, units, and honesty invariants DERIVED FROM THE DATA
(the NEVER set, SHUTDOWN markers, pre/post-latch splits recomputed
from committed rows). It caught 16 real e35 defects + 5 on the new
set (fixed PRESENTATION-ONLY, zero values touched) + 1 auditor bug
(honesty text in a panel TITLE — the audit followed the figure):
E36_FIGCHECK_OK (51 items); the author's EYEBALL PASS remains
OWED (no image encoder this session — stated, not assumed). THE
EXPERIMENT: `scenarios/rl_coord_e1.yaml` — a wreck slab over the
ONLY site blocks the uav's eye, and the ONLY way to open it is an
ARMED 80 Wh push (`push_debris {secs:40, wh:80, lane_r_m:12}`);
TWO lawful hands BOTH exactly 250 m from the site (the cost of a
choice is the rover's PACK, not the map), rover_a's `battery_wh`
the ONE knob, hello_battery ON so the pack is LAWFULLY visible.
Certification caught TWO design errors (lane-less survey is
UNARMED; an unoccluded site closes on the UAV's own eye) AND the
loader's own law (the shoveled-plane check runs against the REAL
map even for empty worlds — rover_b relocated, still 250.0 m;
DESIGN CORRECTIONS #1/#2). tests/test_rl_e1.py 6/6. GRID-4 (e1 x
16 arms x 2, all gates OK, pairs digest-identical): at pack 150
EVERY arm closes 200.0 s — no discrimination needed. SWEEP-e1
(rover_a pack {150..40} x 7 arms x 2 = 91 rows x 2, digest-
identical, NEW gate item "REMAINING BATTERY IS LEDGER
ARITHMETIC"): ENERGY NOW GATES THE MANDATORY OUTCOME — rule/
weights pick rover_a at EVERY pack and NEVER at <=84 (certification
cliff 86 ok / 85 fail; at 86 the pack drains to 0.00 AT the goal
tick) — the death IS the objective (world_edits 0, slab stays,
retry misses the clock; the doomed run spends FEWER Wh — never a
saving). AND THE STRONGEST NULL YET: random:0 and ALL FOUR PPO
families pick rover_b at EVERY pack, DIGEST-IDENTICAL per pack
INCLUDING untrained ppo_init — survival by CONSTANT, not awareness;
ppo_ev (battery-visible, mandatory decision) is digest-identical
to ppo EVERYWHERE: ev_choice_tracks_pack == FALSE. PRICING moved a
fork once (entry 35, n=3); SEEING moved this fork ZERO times.
Decision protocol (brief §5) answered in order: crossover EXISTS,
the battery-visible family does NOT track the pack, documented
LIMITATION + a PRE-DECLARED pack-augmented training proposal (§
12.9.14b) — NOT run, no tuning. Preserved results stand UNCHANGED;
e1 strengthens the paper's instrument claim and adds a MANDATORY-
LEG crossover + the pack-blindness of every existing policy at it.

**entry 35 — THE PPO WIN AUDITED, STRESSED ON NEW FACTORS, AND
PRICED: WHAT GENERALIZES AND WHAT DOESN'T (2026-11-28)**: DESIGN
§12.9.13 pre-declared three measurements BEFORE any run, then they
RAN (DESIGN §12.9.13b carries every table). THE AUDIT
(`tools/rl_energy_audit.py`, RL_ENERGY_AUDIT_OK): entry 34's 100
rows re-run BYTE-IDENTICAL, and the verdict is HONEST BOTH WAYS —
every successful arm latches EXACTLY ONE site-confirm by c2 (the
−20 s is REAL work on the SAME objective), and the 82.4-vs-36.4 Wh
invoice splits at the goal latch: stage a −1.7 Wh BEFORE the goal
(PPO arrives CHEAPER) vs **+81.4 Wh AFTER it** — the energy gap is
OPTIONAL post-goal push work, never the objective; stage b PPO is
both faster AND −89 Wh. GENERALIZATION (`tools/rl_experiment.py`
grids: 5 new stages g1-g5, one RECORDED factor each + the ra_*
energy-visible mirror family; 392 rows × 2 runs, all five gates OK
on every row, ALL digests identical across each pair): the −20 s
TRANSFERS where the rule pays (g3/g4) and g2 is the strongest
positive — **rule NEVER vs all three PPO seeds at 200** (the rule's
parking strands the confirm out of every radio); the FAILURE
TRANSFERS TOO — g5 INVERTS b's wait-vs-divert polarity and ppo
seed 0 pays 270 s: the b lesson carries NO polarity metadata.
THE RESOURCE PAIR, ONE VARIABLE EACH vs the committed ppo_v1:
`ppo_ra` PRICES energy (−0.02→−0.05/Wh, nothing else) — 7/10
stages digest-identical, the ONLY outcome change is g5: 3/3 seeds
divert at 60 s/16.8 Wh vs ppo's 2/3 — **n=3, SUGGESTIVE NOT
ESTABLISHED**, no abandonment (15/15 success). `ppo_ev` only
SHOWS energy (the `hello_battery` knob puts each rover's Wh in its
HELLO beacon — the MINIMUM lawful resource observation, at REAL
beacon-byte cost; half-knob states REFUSE both directions):
NEGATIVE IN ITS STRONGEST FORM — 18/18 stage×seed pairs DIGEST-
IDENTICAL to the BLIND nets: seeing energy changed BEHAVIOR ZERO
TIMES. THE BUDGET AXIS (`tools/rl_budget_sweep.py`, battery the
ONLY mutated field): {600..100 Wh} zero deaths; the declared
addendum {80,60,40} KILLS rover_b mid-push AFTER the latch for
every push-basin arm — success STAYS 1.0 at 60 s: SHUTDOWN degrades
OPTIONAL work, so success-vs-budget is FLAT — this family ranks
policies by OPTIONAL WORK BOUGHT, not by resource reliability.
SIX FIGURES (`tools/rl_e35_figures.py`, E35_FIGURES_OK; palette
run through the dataviz validator) incl. per-agent energy SPLIT AT
THE LATCH and the g5 decision timelines. POLICY gate 21→25 (the
cand_extra channel, base vector BIT-IDENTICAL when off), COMMS
11→14, UAV 54→57, RL_EXPERIMENT 11→15, PPO_TRAIN 11→16; every isaac
CPU gate re-run UNCHANGED (comms.py moved — every isaac digest
still byte-identical); pytest 280 collected / 274 passed / 6
skipped (5 ffmpeg + the sb3-only module honest skip), 25 passed
under .venv-rl (test_rl_ppo + test_rl_experiment); CPU-only, GPU NEVER touched, Strata untouched, NO
pinned scenario/digest/threshold moved; the ra_*/g* stages are NEW
and unpinned; entry 34's evidence re-verified, NEVER edited.

**entry 34 — THE PPO EXPERIMENT: FIRST MLP LEARNER, THE ENV IS THE
SIM PAUSED (NOT A WRAPPER), AND THE MASK IS THE LAW AT TWO PLACES
(2026-11-27/28)**: `tools/rl_ppo.py` (DESIGN §12.9.12) builds a
Gymnasium env that RUNS THE REAL ROLLOUT on a worker thread PAUSED
at every policy consult (queue rendezvous), so five-tuples are real
transitions of the sim, never narrated: a scripted sequence through
the env digests BYTE-IDENTICAL to the synchronous run, consult
times match one-for-one, Σ step-rewards == the entry-31/32 ledger
decomposition re-derived from raw ledgers (1e-6). MaskablePPO
(the dynamic candidate-indexed mask justifies it: b SHRINKS the
mask after the ban) enforces it at SAMPLING and Policy.choose at
EXECUTION (dead-slot step RAISES; all-wait FAILS at the clock,
−16.1 vs +8.1 — the loop cannot farm reward). γ=1.0 SAME law as
entries 31/32; budget 6144 decisions cut from the pre-declared
12288 by MEASURED wall-clock arithmetic ONLY before any run;
selection rule NONE. The norm-stats sidecar is plain-JSON
arithmetic, which is what lets a TRAINED net pass the DETERMINISM
gate (byte-identical replay through the shipped loader, pinned ×2).
TRAINING MEASURED (3 seeds, contended: wall 1613–1677 s each):
ep_rew_mean 7.1→~8.7, KL ≤7.8e-3, entropy_loss −ln3→−0.3 (policy
SHARPENS), value loss 45→~1; TRAINING SUCCESS SATURATED 1.00 from
the FIRST 50 episodes — even the random MLP closes a/b/c — success
is NOT the discriminative axis, TIME is. EVAL MEASURED (eval1 +
eval2: 100 rows EACH, 200/200 gates OK, 100/100 DIGESTS IDENTICAL
across runs, zero authority failures): ALL SEVEN PPO-family runs
(3 seeds + γ0.99×2 + λ1.00×2) DIGEST-IDENTICAL per stage, 15/15
incl. BOTH held-outs, stage sums 360 — PAIRED −20 s vs rule_based
at EVERY stage (460) and −210 vs the hand-set arm's stage-b trap:
the 270 s hole CLOSES to 60 (the MLP tasks the FARTHER armed rover
by the visible site_dist — the decision entry 33's audit proved the
OBSERVATION already covers and where the linear margin was 0.09);
a/h1/h2 digests EQUAL the hand-set parallel arm's (the MLP
re-learned the parallel law, without its b hole). ppo_init (same
net, learn() NEVER) is 5/5 but 680 + 269 holds — learning bought
−320 s, not feasibility. THE PRE-DECLARED ABLATION IS AN HONEST
NULL: γ/λ knobs moved NOTHING (episodes 2.5–3.7 decisions — the
"150 s late" consequence is INSIDE one short episode; the linear
gap was VALUE RESOLUTION, not horizon). Superiority is TIME-ONLY:
energy 82.4 vs 36.4 Wh (PPO pushes the buried chain the rule
skips), select_ms 0.40–0.56 vs 0.004 (~100× inference).
GPU NEVER touched: CUDA_VISIBLE_DEVICES="" set BEFORE torch (torch
probes the accelerator even for CPU tensors — a real crash caught
early); venv .venv-rl run BARE (−I kills --system-site-packages).
POLICY_CHECK 15→21 (ppo arm refusals run BEFORE any torch import;
hidden-key invariance at the vectorizer), RL_EXPERIMENT_CHECK
11→14, PPO_TRAIN_CHECK_OK (11) NEW; pytest 267 passed +
test_rl_ppo module (10) green under the venv.

**entry 33 — WHY B IS HARD, ANSWERED: THE OBSERVATION CANNOT SEE
ARMEDNESS, AND THE 190 s CLIFF IS A THEFT THE LEARNER COULD SEE
(2026-11-27)**: `tools/rl_b_probe.py` (DESIGN §12.9.11) — an AUDITOR,
not a learner: NOTHING retrained, no feature added, no law/scenario/
digest/threshold/checkpoint moved. It re-runs the committed 24-arm B
grid + the stage-a mirror through the shipped loader with a
transparent obs-spy (digest byte-identical — 24/24 B digests
re-verified against entry 31 AND 32 committed evals) and recomputes
each committed θ's per-decision scores (strict-> argmax reproduces
every recorded choice). ANSWERS: (1) at the pre-order crash_w
decision rover_a (unarmed — judge why='unarmed', armed None) and
rover_b (armed) are IDENTICAL in every observable field EXCEPT
dist_m/site_dist_m (104.4/156.2 vs 235.37/408.53) — the suitable
hand is strictly FARTHER on every visible axis — so the pre-order
distinction is UNAVAILABLE by law (capability.py: armedness learned
only by reject); the only channel is the POST-order reject, a 2.00 s
round trip that arrives as the mask (banned + ineligible + [rover_b,
wait]). (2) STAGE-A MIRROR: same feature multiset, names swapped,
armedness truth swapped — no observation-only policy can be right on
both (no stage identity exists). (3) completion on b = the FIRST
accepted crash confirm — crash_y the survey site, not the buried
crash_w (rover_a@71 → rule 80; rover_b@53 → 60; rover_b SPAWNS on
crash_y); the rule's wrong pre-order pick costs 2 s and the retry
law absorbs it (rule STILL closes 80). The 190 s cliff is ONE fork:
crash_w after the ban, mask [rover_b, wait], rover_b already tasked —
TASK diverts it off the cheap job (270), HOLD wins (60). Margins
(task−wait): hand-set +935.9, rl_sarsa:0 +0.0901 (HAIRLINE, 270),
rl_sarsa:1 +1.08, rl_sarsa:2 +2.18 (rule-law), rl:2 −0.3965 — rl:2
HOLDS every act (144 rows) and WINS at 60: the 8-parameter class
EXPRESSES the b-optimal answer and a committed trained θ EXECUTES
it. (4) VERDICT for the next experiment: NOT stability (entry 32),
NOT representation (this entry) — the remaining gaps are INFORMATION
AVAILABILITY for the pre-order choice (armedness: a SIM-LAW question,
never an observation patch — honesty scan now guards it at gate
level) and CREDIT ASSIGNMENT (the fork's facts — banned +
already_tasked + wait — are already visible; 1/6 trained thetas acts
on them; intercept ≈8 sits on every hand's score but not on the wait
bias, and the ~4.2-reward-unit advantage lands ~40-150 s after the
fork). Gates: RL_BPROBE_CHECK_OK (7) NEW (spy transparency; field
scan; non-distinguishability EXECUTED; greedy reproduction from
committed θ; identical fork state → opposite actions; the b-optimal
HOLD measured on rl:2; inline==rule on b). NEW tests/test_rl_b_probe
.py (10). pytest 258→268 collected (263 passed, same 5 skips); every
CPU + isaac-pxr gate UNCHANGED; policy.py sha stays 7e55fe12faad…;
SCENARIOS.md unchanged; no GPU; Strata untouched; evidence:
out/rl_b_probe_20261127_112500/ (48 replays + probe_decisions/probe_
facts/summary).

**entry 32 — THE PRE-DECLARED SARSA COMPARISON RAN: THE DISEASE
WAS THE MAX, AND FIXING IT DID NOT BUY WINNING (2026-11-27)**: the
same pipeline re-trained with the ON-POLICY SARSA target — `r + γ·
Q(s', the action ACTUALLY EXECUTED)`, recorded never resampled,
terminals bootstrapping under neither algo; **SARSA still boot-
straps** — the ONLY variable was `td_target` (`--algo sarsa`). The
DIVERGENCE ALARMS WERE PRE-DECLARED before any sarsa run (‖θ‖₂ >
100; TD updates/ep > 25 as a 20-ep rolling mean — replayed on entry
31's committed curves they flag all five diverged runs at ep
239–372 and NEVER the stable one; the monitor is observational and
FLAGS-KEEPS: loud print + origin stamp, zero runs stopped).
MEASURED (9 sarsa runs + 2×120-row evals, 240/240 gates OK, 120/120
digests identical across runs, entry 31's 75 digests re-verified
byte-identical): **diverged training runs 5/6 → 0/6** (‖θ‖₂ 8e20 →
≤8.9; updates 40–47k → 2.1–3.1k; eval hold-rows ~290 → 0). The
three SHUFFLED sarsa runs still tripped the STALL counter (ep
440–540) but stayed BOUNDED — stall ≠ divergence. All six sarsa
learning runs, controls included, eval **15/15 success** (qlearn
learned rows were 6/15) — but **reliability ≠ superiority**: stage
b paired [+190,+190,0] dominates the totals (570/570/550 vs rule's
460) and the random null still wins completions. THE LEARNED→KNOWN
result: **sarsa seeds 0/1 are digest-IDENTICAL to the hand-set
parallel arm on ALL FIVE stages** (they re-learned it, b-hole
included); seed 2 is digest-identical to the RULE law on 4/5
stages (c regressed 230). And with the target stable the SHUFFLED
control also hits 15/15 — the entry-31→32 gain is attributable to
the TARGET, not to learning about outcomes. GATES: RL_TRAIN_CHECK_OK
**11 → 16** (target law executed non-vacuously; a′ recorded-not-
resampled; alarm executed both ways + origin stamp; sarsa≠qlearn θ
with field-for-field identical config; the ALGO-FREE init control —
one byte-identical θ serves both families); pytest 252 → 258.
policy.py UNTOUCHED (sha stays 7e55fe12faad…); no scenario, digest,
threshold or isaac file moved. Next honest step (NOT pre-committed):
the b-stage discriminator says the remaining gap is COMPETENCE,
not stability — the observation/features themselves bound what any
law in this class can do about an unarmed near hand.

**entry 31 — THE FIRST RL TRAINING RUN RAN; THE ANSWER IS NO, AND
THE DISEASE HAS A NAME (2026-11-27)**: `tools/rl_train.py` trains a
masked Q-learning (off-policy TD, γ=1) arm over the SHIPPED
checkpoint class — the author's format check came back YES with NO
extension (WeightsPolicy.select already IS argmax of a linear
candidate-Q; pinned at digest level on all five stages: injected
greedy training policy == checkpoint arm, byte-identical). Six
training runs (3 seeds + 3 shuffled-terminal controls) + 3 untrained
init controls; eval = 14 arms × 5 stages × 2 runs, 75 rows each,
ALL FIVE GATES OK on ALL 150, ALL 75 DIGESTS IDENTICAL across the
two runs, ZERO authority failures. MEASURED, in plain terms:
**rule_based remains the only arm succeeding 5/5; the trained RL arm
succeeded 5/15 rows across seeds** — seed 2 stable (60/60/120 |
60/60 — matches or beats the rule on all five, generalizes to both
held-out stages, its curves IMPROVED over training: +8.2→+8.3 at
success 1.00), seeds 0/1 DIVERGED (θ to 1e1..1e21, eval NEVER, ~290
hold rows/mission); the SHUFFLED control diverged 3/3 too — the
reward is NOT the culprit: off-policy max-bootstrap through the
HOLD LOOP is (updates/episode 41k–47k diverged vs 3.6k stable: the
stalling policy manufactures ~60× its own training data). Paired
per-seed vs its own init: s0 REGRESSED 5/5→1/5, s1 REGRESSED
5/5→0/5, s2 IMPROVED 0/5→5/5 — on this pipeline training is a
VARIANCE source, not a reliable gain. NEVER is kept as a real
terminal (mission-clock end), never an invented completion time;
γ=1 is justified BY the termination pin (return == the research
metric; no value leaks past the end). Bookkeeping kept honest: the
first six runs crashed at a PRINT after their files wrote complete
(data kept); an accidental seed-0 retrain overwrote that checkpoint
with θ/updates/sim-seconds BYTE-IDENTICAL (new sha b15a368902db…,
determinism proven under load; only recorded wall_s 843.6→730.5 s).
Gates: **RL_TRAIN_CHECK_OK 11 NEW** (format identity, ledger-
independent reward decomposition, mask law at training time,
determinism, shuffle-multiset pin, held-out exclusion); RL_
EXPERIMENT_CHECK 11 re-measured; policy.py UNTOUCHED (sha stays
7e55fe12faad…); pytest 242 → 252 collected. **The held-out
comparisons do NOT support "RL is superior" and the docs say so
plainly.** Single most useful follow-up (pre-declared): the SAME
pipeline with the on-policy SARSA target (removes exactly the
overestimate-through-the-stall feedback this entry localized), with
|θ| and updates-per-episode as pre-declared divergence alarms.

**entry 30 — STAGE B CLOSES HONESTLY; STAGE C OPENS (2026-11-26/27)**:
the author's retooled re-render (`out/isaac_batch_20261126_220543`)
read **9/10 live dirs GREEN with ZERO cross-arm verdict flips** — the
uav@246 defect class is resolved — and ONE capture unresolved: the
dead render feed RECURRED at `cam2_blind_u rover_b/crash_w_
t00243.00.png`, and this time entry 29's ONE wake EXECUTED (the
`feed_rebuilt` row is in the ledger): the post-rebuild bytes stayed
byte-IDENTICAL to the pre-death frozen buffer and the shipped PNG is
the all-zero never-written buffer (`sha256 4d8482cc…`). Measured
fact, honestly limited: the wake restores the OBJECT, not the
WRITES — the dead-feed class is guarded and bounded, not eliminated
(1 capture in ~240; the dir solo-rendered clean 26 min earlier).
Per the author's order NO further GPU cycle ran; the CPU chain
closed instead: all TEN `isaac_observations` re-run (cam2_blind_u
prints ISAAC_DETECTIONS_FAILED for exactly its 1 unconverged capture
and KEEPS the `render_unconverged` REFUSE row inside
observations.jsonl — failing observations are NEVER silently
excluded), all TEN `experiment_package` exits 0, `batch_check
latest` STILL prints BATCH_CHECK FAILED. **Stage-B validation
status: 9/10 live dirs fully certified; the tenth certified EXCEPT
one named capture; the GPU evidence matrix is NOT declared whole;
RE-VERIFICATION of that capture is owed to a future author window.**
The rule-based research BASELINE summary stands on the validated
subset exactly as measured (goal 290×6 / 300 / 310 / never×2 rows
ride previously-certified frames — entry 29's numbers unchanged).
STAGE C OPENED — the FIRST RL coordination experiment (DESIGN
§12.9), CPU-only: `src/policy.py` lifts the UAV's task-SELECTION
half into a named, swappable, MASK-ENFORCED arm (rule_based = the
shipped law digest-identical, random = seeded null arm, weights =
the checkpoint SHAPE an RL arm arrives in — today's checkpoint is
HAND-SET and says so VERBATIM); observation honesty is field-exact
and hides battery/armedness/energy/link state BY CONSTRUCTION; five
stages `scenarios/rl_coord_{a,b,c,h1,h2}.yaml` (train/held-out,
comms-cut + stale-fix + capability + x-mirror axes; the planted-
wreck box exposed an AUDITOR bug — `check._world_from` rebuilt
terrain but not `world.boxes` — fixed per the entry-21 law, so
**CHECK 18 → 19**, no pinned trace moved); `tools/rl_experiment.py`
runs 5×6 arms × 5 gates + the decision-surface audit + engine
labels + measured inference cost. Measured (30 rows, all gates OK):
rule_based completes 80/80/140/80/80 s, the hand-set parallel
heuristic 60/270/120/60/60 — it beats the rule on FOUR stages,
LOSES BADLY on b, and a random seed beats both there: the honest
table, not a cherry-picked one. Causality pinned by tests: the arms'
scenario.json files are EQUAL in every field but `task_policy`.
Gates: **POLICY_CHECK_OK 15 + RL_EXPERIMENT_CHECK_OK 11 NEW**,
UAV 51 → 54, CHECK 18 → 19; MANIFEST 15 / PIXEL_AUDIT 18 /
ISAAC_DETECTIONS 25 / BATCH_CHECK 11 / OFFLINE_BATCH 9 / LAW_CHECK
16 / LIVE_SEAM 29 / REPLAY_LAW 30 / PRESENTATION 10 / VISUAL_
PLAYBACK 48 RE-MEASURED UNCHANGED; pytest 232 → 242 collected
(237 passed, same 5 ffmpeg skips). **THE RL ARM IS NOT RUN** — the
§12.9.8 training gate is measured GREEN (every train stage offers
≥2 lawful hands at ≥2 decisions; c at every decision with mixed
fix grades) so training is LICENSED, but the budget/algorithm call
is the author's, and no RL result is claimed anywhere; renderer
development STOPS at entry 30.

what is STILL planned, said plainly: the delegation LOOSE ENDS
(the ANSWER timeout LANDED 2026-11-22 — behind the tasker's
`answer_timeout_s`: ONE retry, then timed_out + ban + same-step
re-pick, both tiers, gate-scored; still open: judging ignores
battery headroom; rover→rover lateral proposals never run; "does
clearing serve the mission" is still not a decision class; and a
pinned comms QUIRK not fixed — a HELLO beacon right after a
point-send REUSES that mid (comms.py's increment order; inside
EVERY shipped digest, so fixing it means re-baselining them all));
the x1 arms RAN 2026-11-22 and `tools/x1_scoreboard.py` PRINTED the
seven metrics off the dumps (goals 180/290/290, first command
20/92/92 — centralized WON this stage on its DIRECT fix on
rover_b; the low tiers' doomed nearest-first tasking of the
radio-dead hand was rescued ONLY by the timeout law; the knob-
stripped twin pends forever, pinned; adaptive did NOT win); the
PARAMETER SWEEP HAS SINCE RUN — entry 14's comms grid (2026-11-
23) and then THREE AXES on 2026-11-23 (comms interval, fix
freshness, ANSWER timeout; 30 cells, SCENARIOS x1 carries the
table + the row-by-row WHY, tests/test_x1_sweep.py pins the
findings so they cannot drift); on the SHIPPED s1/s2 radios the
centralized arm still honest-STALLS because c2 can never reach a
rover radio — measured, not hidden; s3/s5 — and s4's own hello_s/R
SWEEP + gap/enter_gap variant (the discovery LAW RUNS on the real
map; the sweep never has); the
enter_gap law (only push_debris is shipped); the generic sweep tool
+ the REST of §10's charts (x1's three are BUILT —
viz/x1_charts.py);
and the isaac render's final verification — LANDED 2026-11-23.
the bridge and its CPU gates are real; the pinned offline batch
RAN on the FIXED renderer (out/isaac_batch_20261123_193341, 22
frames per arm) after entry 19 EXECUTED out the first cause
(law_world's reversed op order flung every law cube off-map);
the second audit round's 26 disagreements were MEASURED out by
entry 21 as the AUDITOR's whole-frame chroma law counting the
map's unhidden rust rocks far off center while the frame CENTER
where the marker projects showed law-solid grey — the fix was
the audit's POSITION law, thresholds/geometry/scenario untouched.
batch_check latest now reports PIXEL_AUDIT_OK 22/22 in EVERY arm
(88/88 captures agree, zero verdict flips) — the render's
occlusion claims are PAID FOR in pixels (for the LAW's solids;
the rubble caveat stands), §12.6 stage A's readiness gate is
SATISFIED, and the decision to open it is the author's. the
research track never waited on it, and now it is simply DONE. The isaac cycle is an
OFFLINE INSTRUMENT the author can run without the model:
isaac/offline_batch.sh (one pinned command — s2's trap-4
re-render + the three x1 arms) then isaac/batch_check.py latest on
the CPU; prepared, CPU-rehearsed, RUN — and the audit earned its
first real bug. LATER THE
SAME DAY (2026-11-22) the playback track got its VISIBLE mode:
`./isaac/visual.sh out/<prepped-dir>` opens an interactive isaac
window — 3D overview + agent-pov cams, pause/step/seek, a HUD that
names which agent acts, what task it has and WHO AUTHORIZED it (the
run's own dumped authority map at each decision's t), and optional
recording whose every frame carries the HUD burned in. Two
window runs on 2026-11-22 proved the stage law and the boot path on
the GPU (778 map prims swapped behind 778 law cubes — entry 19's
caveat: those cubes were flung off-map too, so windows proved
WATCHING, never physics) and exposed two
real bugs, each found by READING THE INSTALLED SOURCES and then
pinned: run 1 died on Isaac Sim 6.2 UI API drift (fixed to the
installed shapes — Label.text, the current keyboard law); run 2
died on the playback LIFECYCLE (this build's app-update call returns
None, and a truth test on it broke the loop on the first frame —
fixed: the loop lives on `is_running()`, the window STAYS OPEN at
the final frame until you quit, one frame's dt is clamped so warmup
stalls can't teleport the timeline, and the console states the ETA,
a t-heartbeat, PLAYBACK_ENDED and SESSION_ENDED COMPLETE/NOT
COMPLETE — CONFIRMED end to end by the author's latest run: the
clock reached t=400 and the window stayed open). A CPU `--ui-check`
probe re-reads the venv's own shipped API declarations BEFORE any
GPU session; main() owns one clean close
on every path; and a documented verdict stands on the pre-existing
asset_converter startup noise (a pip-wheel libxml2 mismatch, on no
playback path). And because SSH access means the author can never
SEE the window, `--stream` WebRTC-serves it: the livestream stack
this Isaac Sim 6.2 install ships (`omni.kit.livestream.app` etc) is
ENABLED — not rebuilt — so the ext that owns the framebuffer
capture streams the viewport (overhead + agent cams) AND the HUD as
ONE picture; client keys arrive as real keyboard events, so every
binding works from both sides; playback starts PAUSED and resumes
the moment the Streaming Client connects (signal TCP 49100, media
UDP 47998), and the headless SSH case works because the shipped
launcher already runs `--no-window` when no display exists. A CPU
`--stream-check` probe proves the shipped build carries those
events, that keycode mapping, and those call shapes — and the
author's first client run CONNECTED. What that session exposed was
the VIEW, now fixed and pinned: the rover eye cams were black
because each sat INSIDE its own single-sided body sphere (the
window's own paint hid its own cameras — now hidden in one's own
view), and the overhead cam framed the 1000 m stage instead of the
~350 m mission (now it fits the action box, and `F` follows one
agent); agents get distinct colors + heading cones + ground rings,
task sites ride green beacons, and the debris pile is painted amber
and announced as it clears. The SECOND stream session then crashed
before connect on OUR OWN transform code: the heading cones used a
`Gf.Quatf(axis, angle)` constructor the installed pxr bindings DO
NOT have — fixed via `cone_orient()` (degrees end-to-end; explicit
Quatf convert, since the orient op rejects the double quaternion),
and the probe became a gate: `--gfx-check` (venv python, pxr only,
NO Isaac launch — runs while Strata is up) CONSTRUCTS the whole
view surface against the installed bindings, because the
text-reading guards (`--ui-check`, `--stream-check`) were GREEN
while our call died — only executing the bindings catches that
class. All of the view work is paint on the recorded rows — the
simulation, decisions and digests never see it. Two execution
modes coexist — headless batch for automated validation, visual for
watching — and NEITHER needs Claude or the local model. the three
testing levels stay separate: pytest (never needs Isaac), isaac
PLAYBACK+validation (both modes above), interactive isaac
experiments (NOT built — isaac feeding observations to deciding
agents is level 3 and nothing pretends playback is it; the window's
own HUD shouts PLAYBACK, in-window and in every recorded frame).
