# NEXT_SESSION.md — journal, newest first

## 2026-11-09 (latest) — check.py exists: the five gates score a trace
from its OWN dumps — and it caught a real determinism bug on day one

what happened: the user asked "ok so what is next?", I pitched
check.py, the answer came back "ok give me the commands then to do
that". `src/check.py` scores FIVE gates from an out dir ALONE (5
.jsonl ledgers + scenario.json — dump() gained shutdowns.jsonl and
run() now writes scenario.json, so the trace is self-contained; the
scen dict now carries the `authority` map that was in force):
DETERMINISM (re-runs the saved scenario and demands the replay
digest == the sha256 rebuilt from the dumped rows), COMMS_AUDIT
(every enabled_by cites a deliver row that LANDED first), AUTHORITY
(klass owners match the saved map, basis ∈ order|standing|own|vote,
basis=order cites ≥ 1 msg, no local_distinction by a camera-less
agent), CONFIRM_LAW (every confirmed: re-detected by site_visible at
EVERY tempo-grid position sample of its credited window [tc−lock, tc]
— grid samples, not every tick, because the agent only samples at its
own acts; plus the sight+lock corollary and a no-vacuous-window guard
so a fabricated row at an uncovered t cannot pass), ENERGY (row-by-
row balance, never negative, wh_move == draw[mode]*dt/3600, wh_tx ==
tx_n*rate, summed tx_n == ledger send rows). CLI: `python3 -I
src/check.py out/<stamp>` exits 1 on any failure; no args runs
CHECK_CHECK_OK (clean s1 + 3 tamper catches — a gate that never
fails is decor). the gate initially MISSED its own tamper test: I
stole "the first decision" from rover_a, but the first row is a
local_distinction and a rover CAN see — the tamper must target the
klass the map actually governs.

the catch of the day: the first fresh s1 run FAILED check.py's
DETERMINISM — replay a75cc32a vs trace 77c0a327. every ledger
matched row-for-row except the comms ORDER at the same tick. the
cause: `for pair in links - self.links_prev` iterates a FROZENSET OF
STRINGS — hash order is seeded per process. the mission had run
without -I (random seed), check.py replays under -I (PYTHONHASHSEED
0): same events, different ledger order, different digest. no
in-process double-run could EVER see this (one process, one order) —
which is why comms' own gate, rollout's digest test and 53 pytests
all missed it; a second process found it. fix: sort the set diffs in
comms.step (the comment in the code says exactly this). s1's
CANONICAL digest is now a75cc32a478c… — old 77c0a327 was a one-
process artifact, don't chase it. regression test added to
test_determinism.py: two FRESH subprocesses with PYTHONHASHSEED 3 vs
998244353 must print the same digest line.

state: eight gates green (world/comms/rollout/agent/uav/c2/
run_mission/check), pytest 53 -> 65 (test_check.py: clean s1 passes
all five, every gate catches its tampering incl. a tx_n row that
invents sends the ledger never saw, + the seed test).

next session, in order:
1. s2 (wreckage: AABB occluders placed to CUT the aerial dwell —
   confirm FAILS from the air, which is what makes rover
   `work.push_debris` load-bearing; the inert `work:` yaml blocks
   need work.py)
2. authority.py + the s3 variants (vote/explore, need:two_agents) —
   the loader still refuses them, and check.py's AUTHORITY gate is
   already written to score WHATEVER map the variant chose
3. first chart (who_decides) — load the dataviz skill first; PIL only.

constraints to keep: CPU-only always (Strata squats ~15.2/16.3 GB
VRAM — never launch GPU work through chat, never touch the strata
tmux session); one module per concern (the user's anti-monolith rule);
RUN.md edited in the same commit as any how-to-run change; commits end
with the Co-Authored-By line. no zones — the user killed that system.

## 2026-11-09 (earlier) — run_mission.py exists: scenarios/*.yaml are REAL,
s1 runs end-to-end on the real map, seven gates + 53 pytest green

what happened: the user said "yea go ahead with run_mission.py", and
the stub yamls became the interface. `src/run_mission.py` is the ONLY
yaml translator: `load_scenario()` maps the SCENARIOS.md knob names
onto the scenario dict Rollout eats — c2's `uplink:` radio fields
merge into `spec["radio"]` (comms reads one, c2.py's uplink.to reads
the other); the scenario-level `confirm:` block injects
lock_secs/lock_law onto every rover and uav spec unless the spec
states its own; `work:` passes through inert (nothing pushes yet);
2-D site pos hands Rollout the ground+0.6 law untouched. And the
loader REFUSES, loudly, for every knob whose law has no code yet:
seed non-null, `confirm.need: two_agents`, `authority:` diverging from
the control map, `beacon: true` on a site (it would skip the discovery
law), unregistered `kind` (hider) — an unregistered kind must never
fall through to Scripted in a real mission; a silently-fake run is a
lie. CLI: `python3 src/run_mission.py --scenario NAME [--variant v]
[--out dir]` -> out/<name>_<variant>_<stamp>/ four .jsonl + printed
summary (digest, goal_met, audit, decisions-by-klass, energy,
partitions); no args runs the RUN_MISSION_CHECK_OK gate (19 items),
which loads the REAL s1 file twice and demands digest equality, clean
audit, chain markers order->accept_order->task->confirmed->accept.

what s1 on the REAL map showed (720 s in ~2 s wall, CPU): goal_met at
t=60 by C2 accepting the UAV's own AERIAL confirm — the fleet eye won
the race; rover_b, tasked legally at ~t=11 (its HELLO heard at 10,
194 m), only arrives and confirms ~90 s later, after the goal latched.
rover_a sits radio-ISOLATED from tick 0.1 (partition event: [c2,
rover_b, uav] | [rover_a] — 394 m from the uav start, always beyond
the min(450,250) link, and 426 m from the site so never resolves it
either), so it is never heard and never tasked: the discovery law
working on a yaml-written fleet. ENERGY_HONEST caught the shouting:
rover_a burned 4.32 Wh of tx Wh (216 HELLO sends — beacons are
unicast per peer, 3 peers x 72 periods) every one dropped. s1 yaml
grew its last two contract keys with the loader: c2 `goal:` text and
uav `move_mode: hover` (else _spawn_z ground+2) + `max_fix_age_s`.

catches: the gate initially asserted "rover_b never tasked" — copied
from the mini-s1 where rover_b has hello_s 0; on s1's REAL geometry
rover_b is in range and the TASK is CORRECT — the law was fine, my
expectation was the bug. and the loader gate found nothing in the
mapping itself on first run: the six refusal paths + digest determinism
were the points that needed proving.

next session, in order:
1. `src/check.py` — the five gates printed from a run's own numbers:
   DETERMINISM / COMMS_AUDIT_OK / AUTHORITY_OK (authority.py + the
   decision-basis ledger — s3 variants still refuse at the loader) /
   CONFIRM_LAW_OK (re-run cam_sees over every credited window from the
   dumps) / ENERGY_HONEST (balance + tx Wh vs ledger sends).
2. s2 (wreckage: the AABB occluders must CUT the aerial dwell —
   confirm fails from the air, which is what makes `work.push_debris`
   matter) + authority.py + the s3 variants (vote/explore, need:two_agents).
3. first chart (who_decides) — load the dataviz skill first; PIL only.

constraints to keep: CPU-only always (Strata squats ~15.2/16.3 GB
VRAM — never launch GPU work through chat, never touch the strata
tmux session); one module per concern (the user's anti-monolith rule);
RUN.md edited in the same commit as any how-to-run change; commits end
with the Co-Authored-By line. no zones — the user killed that system.

## 2026-11-09 (earlier still) — the brains exist: agent.py, uav.py, c2.py — s1
runs end-to-end (as a scenario dict), all six gates + 40 pytest green

what happened: the user said "yea go ahead with c2.py uav.py and
agent.py", and the hierarchy now thinks. `src/agent.py` (tier 3): the
Rover acts on its tempo clock (Clocked), believes ONLY what its own
geometry resolves (`site_visible` = the resolve algebra + LOS, never
a map lookup), REPORTs a contact in the SAME act as the sight
(stamped at SEND), and holds the 40 s lock via `Dwell` (continuous:
any failed sample resets; cumulative: gaps are free, one tempo max
per act) — and the gate PROVES the law by re-running cam_sees at
EVERY tick of the credited window. The ROE ladder is three rungs with
the exact decision bases: rung 0 holds (basis standing) but STILL
reports contacts — ROE gates ACTION, never REPORTING, the eyes
belong to the hierarchy; rung 1 asks (basis own), and a grant makes
it act with basis order citing the ANSWER, while silence + grace
elapsing falls back to own; rung 2 pursues on own with no ask at all.
`src/uav.py` (tier 2): relay law (every forward cites the msg it
carries, basis standing — multihop is AGENT work, comms store-and-
forward alone could never bridge rover->c2 since no such link
exists), dispatcher law (a site is TASKed to the nearest rover with a
FRESH HELLO-fix; `fix_age` None = never heard = you cannot lawfully
task this robot — the user's range-R discovery question as code), and
its own fleet eye + aerial dwell (a hover point directly over the
marker keeps `keeps_eye_on` legal, so the same 40 s law runs from 80 m
up). `src/c2.py` (tier 1): radio-only by construction — ONE order
ever (basis standing; authority that repeats contradicts itself),
beliefs keep the EARLIEST `stamped_s` seen (the 25.0 the sender
stamped, never C2's ~30.7 arrival — latency cannot re-age knowledge),
and one confirm_accept (basis own, citing the delivered mid) latches
goal_met forever. the mini-s1 gate scenario proved the whole chain
live: rover REPORT queued at t=1 with no link and RODE the link up
(~t=14.2), uav relayed to c2, TASK only after the first HELLO landed
(rover_a) and NEVER to rover_b (hello_s 0 — fix None), rover comply
citing the TASK mid, CONFIRMED at t=41 relayed up, C2 accepting at
t=50 — audit clean, double digest. the SAME interruption scenario
separates the confirm law's flavors: continuous 92 s vs cumulative
72 s, and the 29 s decoy stare confirms nothing under either.

plumbing that landed with it: comms `Msg.to_row()` now carries the
PAYLOAD (confirm-vs-contact and the enabled_by audit are only
checkable if the trace says WHAT was sent); s1 yaml `crash_a` got a
`pos:` — 2-D pos is the loader contract (ground+0.6), and −150,250 is
chosen so the UAV parked over the site (z 80, r 450) still links c2
(360 m ground) at the moment of confirm. two doctrine catches on the
way: the UAV's own-eye `saw` row must be gated by `_seen`, NOT
`beliefs` — a net-edge rover reports first, but "believed via radio"
and "seen with my own lens" are different facts; and the agent-gate
helper's `**over` was leaking bare kwargs into the SCENARIO dict
(rung tests silently ran roe=2) — overrides are `rover={...}` /
`director={...}` now.

next session, in order:
1. `src/run_mission.py` — the REAL yaml loader: s1 yaml is the
   contract (fleet radio blocks -> Radio kwargs, `camera` -> the
   camera dict, `roe`/`confirm.lock_secs`/`law` -> the brains' knobs,
   `uplink.to` -> uav, sites pos 2-D -> ground+0.6). the
   `authority:` map and `need: two_agents` are NOT read by anything
   yet — authority-map divergence (s3 variants: vote/explore/etc.)
   is its own module + AUTHORITY_OK gate.
2. `src/check.py` — the five gates printed from a run's own numbers:
   DETERMINISM / COMMS_AUDIT_OK / AUTHORITY_OK / CONFIRM_LAW_OK /
   ENERGY_HONEST.
3. then s2 (wreckage: the AABB occluders must CUT the aerial dwell —
   confirm fails from the air, which is what makes `work.push_debris`
   matter) and the first chart (who_decides) — load the dataviz
   skill first; PIL only.

constraints to keep: CPU-only always (Strata squats ~15.2/16.3 GB
VRAM — never launch GPU work through chat, never touch the strata
tmux session); one module per concern (the user's anti-monolith rule);
RUN.md edited in the same commit as any how-to-run change; commits end
with the Co-Authored-By line. no zones — the user killed that system.

## 2026-11-09 (even later) — rollout.py exists: the mission loop, and the
determinism religion is now code

what happened: the user said "go ahead with rollout.py", and it exists.
`src/rollout.py`: the FIXED TICK ORDER is the law (comms step -> agents
act in sorted name order only when their tempo clock fires, collapsed
periods like the HELLO loop -> movement via world.step_toward ->
energy -> death -> recorder rows). `Battery` never goes negative: the
fatal draw is CAPPED to what remains and the cap is recorded
(ENERGY_HONEST); death writes a SHUTDOWN row, freezes the position and
appends a node_down fault (radio silent from the NEXT tick).
`Scripted` stand-in agents (route walk, periodic sends, relay_to) let
the loop, the relay chain and the energy law get TESTED before any
policy exists. `Ctx` is the thin agent surface: inbox = net.take(name)
is the ONLY window into other minds; send/decide the only side
effects. decision rows per DESIGN §3 (klass/chosen/basis/enabled_by +
a sha1 of the live-links snapshot); `audit_decisions()` rejects any
decision citing a msg not delivered by decision time (deliver row's
LANDING tick). `digest()` = sha256 over positions+energy+decisions+
shutdowns+comms ledger — two runs identical, the DETERMINISM gate
extended from comms-only to everything. `dump()` writes the four
.jsonl ledgers. gate: `python3 -I src/rollout.py` -> ROLLOUT_CHECK_OK
(12 items). pytest 20 -> 27 (tests/test_rollout.py: double digest in
the empty demo world AND the REAL 778-box map; balance + tx Wh == the
ledger's real sends; death capped/SHUTDOWN/frozen/silent; relay chain
c2->uav->rover_a + clean audit; tempo counts; dump files).

two bugs caught on the way: `Rollout` passed None paths POSITIONALLY to
World (fixed: only yaml-stated path keys are passed, so World's real-
map defaults apply when `"world": {}`); and the 0.5 Wh demo battery
died on a suspicious EXACT fit — every rover draw is a multiple of
1/2400 Wh, so the cap never fired and the death row said capped=False.
retuned to 0.513 Wh (not a whole number of draws): the fatal draw now
overshoots, is capped, and left lands on exactly 0.0 — the law path is
proven by both the gate and pytest. (demo consequence: rover_a now
dies ~29 s in, still MID-hike toward its far waypoint.)

next session, in order:
1. s1 end-to-end: c2.py/uav.py/agent.py + authority.py ledger
   (decision rows: {t, decided_by, basis: order|standing|own|vote,
   enabled_by}) + the CONFIRM_LAW gate for the 40 s lock. the agent
   contract is already fixed by rollout's docstring + Ctx. also still
   owed: run_mission.py's real yaml loader (full s1 contract incl. the
   open z policy for 2-D `start:` entries) and check.py's five gates.
2. first chart (who_decides) the day s1 runs — load the dataviz skill
   first; PIL only (no matplotlib on this box).

constraints to keep: CPU-only always (Strata squats ~15.2/16.3 GB
VRAM — never launch GPU work through chat, never touch the strata
tmux session); one module per concern (the user's anti-monolith rule);
RUN.md edited in the same commit as any how-to-run change; commits end
with the Co-Authored-By line. no zones — the user killed that system.

## 2026-11-09 (later) — world.py and comms.py exist and both gates are green

what happened: the user said "go ahead start with world.py and comms",
and they now exist. `src/world.py`: real terrain (201x201,
CELL 5, X0 −500 — the baseline D9 convention) + the 778 AABBs as
radio occluders + segment-vs-AABB slab LOS (fixed a real bug: rays
PARALLEL to a box face were miscounted) + terrain self-occlusion +
the pinhole camera law (focal_mm 8, apw 20.955, res_x 1920 -> ~440 m
resolve, matching the baseline's "uav past 450 m"; rovers get res_x
960 -> ~220 m). gate: `python3 -I src/world.py` -> WORLD_CHECK_OK.
`src/comms.py`: radios with range/bitrate/latency/hello period, links
= alive AND in range AND LOS clear, one-shot HELLO beacons (a beacon
describes NOW; no link at its instant = never heard — that's how "no
fresh fix" emerges), store-and-forward outbox with hold_s cap,
per-pair busy serialization, faults as scenario dicts (uplink_cut,
node_down), partition events, fix_age stamped at SEND time, and a
full ledger — every send/queue/deliver/drop/link/partition event.
gate: COMMS_CHECK_OK. `tests/`: 20 pytest (world laws incl. the
axis-aligned-ray regression + symmetry on fixed samples; comms laws;
double-run ledger byte-identical through the REAL world). all green
with `python3 -I -m pytest tests/ -q`.

also fixed the yaml stubs to the truth: the terrain path was missing
`environment_snapshot/`, bounds were ±900 (real map is ±500), c2 moved
to (−450,450), camera knobs renamed to the implemented law. RUN.md
un-marked the two self-checks + pytest as REAL, same commit.

next session, in order:
1. `src/rollout.py` skeleton + double-rollout determinism test FIRST
   (baseline religion: prove replay identical before tuning anything).
   comms.py already proves the ledger replays; rollout must extend
   that guarantee to positions/energy/decisions.
2. then s1 end-to-end: c2.py/uav.py/agent.py + authority.py ledger
   (decision rows: {t, decided_by, basis: order|standing|own|vote,
   enabled_by}) + the CONFIRM_LAW gate for the 40 s lock.
3. first chart (who_decides) the day s1 runs — load the dataviz skill
   first; PIL only (no matplotlib on this box).

constraints to keep: CPU-only always (Strata squats ~15.2/16.3 GB
VRAM — never launch GPU work through chat, never touch the strata
tmux session); one module per concern (the user's anti-monolith rule);
RUN.md edited in the same commit as any how-to-run change; commits end
with the Co-Authored-By line. no zones — the user killed that system.

## 2026-11-09 — kickoff: the scaffold exists, the brainstorm is written down

what happened this session: absorbed the baseline's .md corpus
(README / explain / HOW_AI_WORKS / RUN / NEXT_SESSION), then created
this repo from the user's new direction block. deliverables today:
README (the three questions + the range-R question + the hider),
DESIGN.md (the full brainstorm: three-tier hierarchy and tempos, comms
model with LOS through the 778-AABB cache, authority map + decision
ledger, ROE ladder, 40 s confirm law, cut-uplink variants, Hider
states, wreckage work, energy, determinism + five gates, folder map,
six PIL charts), SCENARIOS.md + five yaml stubs (s1 control, s2
confirm40, s3 uplink_cut with four authority variants, s4 ad-hoc
tasking, s5 hider), and this honest RUN.md.

state of the repo: docs + stubs only. `src/`, `viz/`, `tools/`,
`tests/` are empty by design; the yaml knob names are the contract.

state of the BASELINE at pivot, so we don't lose it (from its
NEXT_SESSION/RUN): camera-era offline battery GREEN (83 pytest,
AI_CHECK_OK, RESOURCES_CHECK_OK, mock-brain gate, golden match); first
camera-era Isaac `--fleet` pass verified (out/20261109_075433, 417
trace records, byte-identical to offline but one `#` header); NEURAL
retrench mid-flight — feature vector grew 16→18 (horizon_m, zone_n)
so the committed `models/neural_policy.npz` CANNOT load (RUN.md
migration caveat; `--policy neural` broken until retrain re-ships);
still owed in the baseline: a camera-era map_check pass and the first
live camera-era LLM mission (needs a Strata-down window — author-run).

the two genuine design choices for the user (defaults shipped, both
are knobs — see DESIGN §4): 40 s lock CONTINUOUS vs CUMULATIVE, and
ONE confirmer vs TWO. also confirm the scenario build order s1→s2→s4→s3→s5
when convenient.

next session, in order:
1. `src/world.py`: load terrain_heights.npy + world_v1_geom.npz
   (paths in s1 yaml), kinematics, LOS ray-vs-AABB, port the
   baseline's camera resolve law (focal/min_px/pixels).
2. `src/comms.py` + tests: hello/report/order queues, latency,
   bandwidth, store-and-forward, faults; the delivered-once law.
3. `src/rollout.py` skeleton + double-rollout determinism test FIRST
   (baseline religion: prove replay identical before tuning anything).
4. then s1 end-to-end: c2.py/uav.py/agent.py + authority.py ledger.
5. first chart (who_decides) the day s1 runs — load the dataviz skill
   first; PIL only (no matplotlib on this box).

constraints to keep: CPU-only always (Strata squats ~15.2/16.3 GB
VRAM — never launch GPU work through chat, never touch the strata
tmux session); one module per concern (the user's anti-monolith rule);
RUN.md edited in the same commit as any how-to-run change; commits end
with the Co-Authored-By line. no zones — the user killed that system.
