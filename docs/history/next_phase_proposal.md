# Next PhD phase — the minimum viable COOPERATIVE DISCOVERY experiment (entry 38 proposal, 2026-11-29)

STATUS: **PROPOSAL ONLY — nothing here is implemented, certified,
or measured.** This entry builds NO scenario, NO learner, NO new
law. Every "ALREADY" below was VERIFIED IN THE REPO during the
entry-38 audit (file/line or gate line named); every "OWED" is a
sim-law decision ONLY the author can make. When this experiment
eventually runs, the entry-32 law applies unchanged: the DESIGN
section is committed (pre-declared) FIRST, then the runs.

## 0. The move this proposal makes

Entries 30–37 measured ONE deciding hand (the uav's task
selection). The thesis question is collective intelligence under
bounded authority and partial communication — so the next
experiment stops varying the LEARNER and varies **WHERE AUTHORITY
SITS**, on a task that is IMPOSSIBLE for any one agent: a
cooperative verification a single sensor cannot lawfully complete.
No learning claim is made or needed for MVA-1; the seam (entry 34)
stays available for a later arm.

## 1. The research question, precise

RQ: **On a fixed world with declared comms faults, does the LAWFUL
location of tasking and confirm-acceptance authority —
centralized (c2 holds assignment), delegated (the UAV holds it),
or time-adaptive (a declared window re-seats it) — change whether
a heterogeneous team reaches an ACCEPTED, law-valid CONFIRMED
within the mission clock, at what comms-byte and energy cost, and
at what decision-provenance cost; and does the rover's ROE rung
(EXTENSION / ASK / ACT) trade mission time against
basis-of-decision (order vs standing vs own) and timed-out
taskings?**

Sub-hypotheses (each scored by named ledger columns):
* H1 (success/time): under uplink_cut, the centralized map cannot
  task the rover for the cut window (its ORDER has no lawful path),
  the delegated map completes via the mesh, and the adaptive
  window recovers IFF the window brackets the fault. Scored by
  verified success, time_to_dwell_start, time_to_accepted.
* H2 (ASK cost): the ASK rung buys basis=order provenance at
  QUERY/ANSWER byte cost, and under a cut the asking arm pays
  answer-timeout cycles (ONE retry, then timed_out + ban, the x1
  law). Scored by bytes-by-kind, timed_out rows, basis
  distribution.
* H3 (instrument claim, cheap): even where success is IDENTICAL
  across maps, the EVIDENCE CHAIN differs — who_decides divergence
  rows, enabled_by msg chains, basis mixes — i.e., the authority
  map is visible in the ledgers even when outcomes tie.
  A tie is a finding, not a failure (entries 34–37 pre-date this
  discipline).

## 2. Minimal agent roles (all fields EXIST)

| role | who | what it is LAWFULLY | existing mechanism |
|---|---|---|---|
| C2 | off-scene authority | goal, confirm ACCEPTANCE (class confirm_acceptance c2/uav/auto) | authority classes, decision ledger `decided_by` (DESIGN §3) |
| UAV | the discovering eye + relay | aerial discovery of the possible site; store-and-forward; may TASK if the map seats assignment=uav | uav.py RELAY LAW + relay_to; multihop law |
| rover_v | the INDEPENDENT sensor | must DRIVE and hold a 40 s camera dwell to make the site CONFIRMED — the second sensor the law requires; declares NO work capability (task_cap mismatch -> mask excludes it from work) | capability task_cap (h1 precedent); camera fields; run_mission PAIRS relay_provenance whenever confirm_required=2 |
| rover_w | optional worker | only needed if the buried-marker (shove) variant is used; OMITTED in MVA-1 | x1 push_debris machinery (kept for the variant) |

Why two rovers minimum: the verification law's `need: two` counts
TWO AGENTS' dwells (run_mission refuses half-pairs; entry 26 law)
— one eye CANNOT lawfully confirm, so cooperation is not scripted,
it is forced by the law. MVA-1 uses uav + rover_v (+ c2 off-scene):
the smallest team where the question is answerable.

## 3. Authority & communication model (ALREADY vs OWED)

ALREADY (verified this entry):
* Authority map: every decision class (mission_goal, assignment,
  route, local_distinction, confirm_acceptance, work_action)
  seated to c2/uav/agent per scenario yaml; the x1 family is
  byte-identical EXCEPT the authority block (pinned precedent,
  tests/test_x1.py); x1_centralized/delegated/adaptive.yaml ARE
  these arms (goals measured 180/290/290 s, digests pinned in
  PROGRESS at entry 22-23 era).
* Adaptive authority = scenario-declared TIME windows
  (`grants: [{window_s, grant}]`); "comms never grants" is the
  authority.py law — the AUTHORITY gate EXECUTES "grant with a
  comms/fault TRIGGER key -> NotImplementedError (the comms law
  forbids the hook itself)" (gates_e38 log line 230).
* ROE rungs 0/1/2 (EXTENSION/ASK/ACT); QUERY/ANSWER machinery
  exists (uav FORWARDS an ask with the multihop law, C2's ANSWER
  rides back; the uav never answers itself — uav.py §26-29);
  answer_timeout_s law: ONE retry then timed_out + ban + same-step
  re-pick (x1 knob, mirror-law pinned).
* Comms physics: links = alive + within R + LOS through the real
  AABB occluders; HELLO beacons gate lawful tasking (no fresh fix
  = no order — "time-travel" law); every message logged with true
  bytes, t_sent/t_delivered, hop path; store-and-forward relay via
  relay_to; faults are scenario-declared (uplink_cut, node_down),
  never silent; per-component belief divergence is recorded.
* Verification law: 40 s lock (continuous|cumulative), need
  one|two (agents, independent sensors), CONFIRM_LAW gate
  re-derives every confirmed: from GEOMETRY (dwell replay, edit-
  orphaning caught), c2/uav/auto acceptance; relay_provenance
  keeps the ORIGINAL reporter's name through a relay (auto-paired
  with need:two by the loader — a relayed confirm never
  double-counts).

OWED (each is an author sim-law decision, pinned refusals prove
they do NOT exist):
* **Comms-triggered delegation** (re-delegate WHEN the uplink
  drops, not WHEN the clock says): forbidden by the current grant
  law (gate line 230 above). A "fault-adaptive" arm either needs
  a NEW law (standing grant + link-state precondition) or stays
  window-adaptive (x1's honest form: the fault is SCHEDULED, so a
  window CAN bracket it — and that is itself the research
  point: schedule-known vs fault-reactive).
* **Rover<->rover mesh routing**: static `relay_to` wiring exists;
  CHOOSING a next hop is not (ROADMAP §5, named sim-law work).
* **VOTE decision class**: NotImplementedError, pinned.
* **Decoy/false-confirm design**: what makes an aerially
  confirmable marker WRONG at close range has no law yet — MVA-1
  runs WITHOUT decoys and names false-confirm as the MVA-2 axis.

## 4. Experimental comparison matrix (MVA-1)

One scenario family (NEW, unpinned; working name rl_coord_x2_*),
byte-identical EXCEPT the authority block and the fault block
(test-pinned like test_x1). Roles per §2; mission ~400 s.

| factor | levels | mechanism (ALL existing) |
|---|---|---|
| authority map | centralized / delegated / adaptive-window (x1 block verbatim) | authority.policy + grants |
| rover ROE rung | 2 ACT (base) / 1 ASK / 0 EXTENSION (ASK arm: one map only) | roe field + answer_timeout_s |
| fault schedule | none / uplink_cut [t1,t2) / uplink_cut + node_down(rover_v radio) | faults block |
| verification need | two (main grid) / one (control — law's burden lower bound) | confirm.need |

Main grid: 3 maps × 3 faults = 9 cells × 2 runs (digest-identity
re-verification) + ASK arm at (delegated, uplink_cut) × 2 +
need:one control at (delegated, uplink_cut) = ~24 rows, EVERY row
scored by the FIVE check.py gates (DETERMINISM / COMMS_AUDIT /
AUTHORITY / CONFIRM_LAW / ENERGY), ZERO authority failures
expected-and-pinned (refusals are scenario errors, not policy
choices). Certification BEFORE any measurement (test_rl_e1/e2
precedent): (C1) no-fault + delegated + need:two CLOSES (the law
pair is satisfiable); (C2) fault + centralized: the rover is never
TASKED during the window (0 lawful ORDER rows — never-heard is
enforced by COMMS_AUDIT); (C3) a rover that never moves NEVER
confirms (need:two is not vacuous); (C4) the ASK arm's QUERY
lands nowhere until the cut reopens (timed_out row law).

## 5. Required sensing & evidence abstractions (ALL already exist)

* Camera geometry law: focal/apw/res/min_px/marker_size; the
  loader's sensor-plane check against the REAL terrain map (the
  entry-36 shoveled-plane law) certifies the spawn's blindness/
  visibility honestly at scenario-load time.
* Occlusion: the world's 778-AABB cache is the radio AND sight
  occluder set (same geometry both laws — no per-agent physics).
* Fix freshness: max_fix_age_s; HELLO-only availability (tasking
  without a fresh fix is unlawful by construction).
* Dwell evidence: 40 s lock law with per-agent dwell bars
  re-derivable from geometry by CONFIRM_LAW; `need: two` =
  independence AS LAW (no hidden-signal trick needed).
* Provenance: enabled_by msg-ids on every decision row;
  relay_provenance on relays; basis ∈ {order, standing, own};
  world-edit orphaning check (an evidence-backed confirm cannot
  survive the removal of the edit it leans on).

## 6. Proposed metrics & baselines

METRICS (every one a ledger column, five gates already score the
row): verified success by mission clock; time_to_dwell_start
(rover departs when?); time_to_confirmed (second dwell completes);
time_to_accepted (authority!); comms sends + BYTES by kind
(HELLO vs ORDER/REPORT/QUERY/ANSWER/RELAY — the tx cost law bills
them in Wh too, per-agent draw tx_wh_per_msg); Wh per agent
(mandatory/optional split AT the accept row — the entry-35 audit
law applies from day one); timed_out/retry rows; hold rows; basis
distribution; authority-divergence rows (decided_by vs map_at —
the who_decides chart already exists in x1_charts.py); SHUTDOWN
rows (expect zero; declared battery floors never bite in MVA-1).

BASELINES: rule/inline decider under each map (the shipped law —
the SAME arm x1 used); random-legal arm (the standing null);
hand-set constants (always-wait / always-move — the fixed_a/b
pattern from entry 37); controls: no-fault upper bound, need:one
lower bound, centralized+no-fault (authority cost of the cut
ALONE). No learned arm in MVA-1 (stated in the label, per the
"NOT RL" law; a learned arm is MVA-2 through the entry-34 seam,
and ANY arm that moves the engine label must name its checkpoint
sha exactly like the ppo rows do).

## 7. Feasibility & novelty (honest, at proposal size)

FEASIBILITY: HIGH — the entire matrix rides existing knobs and
existing tools: x1_sweep/x1_scoreboard/x1_probe are the runner/
scorer patterns; check.py's five gates score every row;
run_mission auto-pairs the relay law with need:two. New work =
yaml family + one scoreboard adapter + certification tests.
Cost estimate: ~24 rows × well under a minute of rollout each;
CPU-only; GPU/Strata NEVER touched (the isaac pixel axis stays
Stage-B's separate evidence, per the standing law).

NOVELTY (defensible, pre-survey): the candidate contribution is
NOT a new learner and NOT cooperative-communication learning
(CommNet/TarMAC-style): it is AUTHORITY STRUCTURE + VERIFICATION
LAW as first-class experimental treatments on a digest-pinned,
ledger-audited instrument — where "independent verification" is a
hard 40-s two-agent law with provenance, not a reward shaping;
where every decision names its enabling messages; where the
authority map is the ONLY thing that differs between arms (byte-
identical diff pinned). Threats to carry: 3 fault maps is a small
treatment space (same "not a distribution" honesty as entries
30–37); deterministic env (independence = repeat structure, not
sampling); related-work pass OWED before any novelty sentence is
submitted (the delegation/ROE/MARL-comms literatures are not yet
surveyed in-repo); the comms-triggered-adaptive arm is a NEW LAW,
and whether it is even the right law is itself a research
question — measuring window-adaptive first is the honest order.

## 8. Paper-quality figures & visual demonstration plan

(All figures from committed rows only; every mark re-derivable —
the e35/e36/e37 figcheck pattern: rebuild the figure from its
inputs and MEASURE the render, expectations DERIVED from data,
auditor's own bugs reported. Palette through the dataviz
validator at design time, never after.)
1. CELL GRID heatmap: verified success + completion time per map×fault
   (NEVER = hatched AND labeled stubs — the standing law).
2. VERIFICATION TIMELINE (the signature figure): uav discovery
   REPORT, task/hold events, BOTH sensors' 40-s dwell bars, the
   confirmed: row, the acceptance row — one panel per map at the
   same fault, from decisions/comms ledgers (reuses the e36/
   e37 timeline machinery; world-edit stars if the shove variant
   runs).
3. COMMS COST by kind stacked per cell (bytes AND sends — the
   QUERY/ANSWER cost of the ASK arm made visible; entry-35/37
   precedent that channel costs are MEASURED, never asserted).
4. ENERGY per agent with the accept-row SPLIT (mandatory leg vs
   optional, the entry-35 audit law on day one).
5. BASIS + divergence panel: who decided, on what basis, against
   what the map said (who_decides precedent).
6. DEMO VIDEO: side-by-side replay, same fault, centralized vs
   delegated — positions + dwell bars + event marks from the
   ledgers; EVERY frame carries the REPLAY-of-ledgers label law
   (ppo_demo/x1 tooling); duration ~20 s (the e34 video measured
   20.03 s, decodes clean — pattern proven).
7. THE EYEBALL-PASS PROTOCOL (closing the standing debt): after
   figcheck goes green, the PNGs + the video are reviewed by HUMAN
   EYES (author, or a session that HAS an image encoder — none to
   date has had one, entry 38 included); the written verdict rides
   the entry's close log. Figure review is NOT complete until the
   eyeball line exists.

## 9. Explicit NOT-doing list (this entry and until the design is committed)

NO scenario implementation; NO new Isaac feature; NO new law
(least of all the comms-triggered grant — author decision first);
NO new learner; NO further rover-selection training (entries
30–37 are CLOSED as the paper foundation); NO GPU; Strata NEVER
touched; historical evidence NEVER moved.

## 10. Author decision points (NOT pre-committed)

1. Approve MVA-1 scope (the ~24-row matrix above) vs a smaller
   3×3 first cut.
2. Rule on OWED law (i): is fault-reactive delegation worth a
   NEW authority law, or is window-adaptive (schedule-known) the
   honest MVA-1 arm? (Recommendation: run MVA-1 with the x1
   block verbatim — zero new laws — and decide after the first
   grid, exactly how entry 36's null earned the entry-37
   treatment.)
3. Shove-variant (rover_w, buried marker) in or out (recommend:
   OUT for MVA-1; it merges the entry-36 axis into this one).
4. Seeds/repeats: digest identity gives determinism, not
   sampling; the random arm is the only variance source in
   MVA-1 — name the repeat count when the design is committed.
5. Venue target for the combined story (instrument + three
   learners + authority grid): the outline's 6-pager grows a
   §5e; ICRA/IROS framing stays the working target.
