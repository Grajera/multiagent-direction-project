# NEXT_SESSION.md — journal, newest first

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
