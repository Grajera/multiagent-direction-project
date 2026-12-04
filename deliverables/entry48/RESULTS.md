# Entry 48 — RESULTS

Every number below is GENERATED (tools/e48_tables.py from the ledgers
via tools/e48_cert.py facts; the generated file is committed verbatim
as evidence/e48_results_tables.md and quoted here). 18 matched cells
x 2 runs. Run-2 is the DIGEST-IDENTITY apparatus proof (E48_CERT_OK),
NOT an independent sample. No significance statistics anywhere: the
variation axis is the SCENARIO (three comms conditions on ONE stage),
and the arms are deterministic (no seed variance to census).

Arms (all knob-level; the builder's flat-diff table in
evidence/e48_build.log proves every pair differs ONLY in declared
knobs): A centralized + ask-rung (roe 1, grace hold); A0 centralized
+ orders-only fallback (roe 0); B the shipped delegated map (uav
seats assignment+work_action); C = B's map with rover leeway rung 2
(pursue own beliefs); D bounded delegation — base centralized with
ONE declared window [0,105) granting assignment+work_action to the
uav; D2 = D + the entry-17 revoke-on-unseat law. Condition e:
uplink_cut [c2,uav] over the tasking chain; l: same mechanism moved
to [100,220) over the work/confirm chain; n: NO outage.

## T1 outcomes

| arm | e | l | n |
|---|---|---|---|
| A | 200.0 | 270.0 | 200.0 |
| A0 | 200.0 | 270.0 | 200.0 |
| B | 290.0 | 270.0 | 200.0 |
| C | UNMET | 280.0 | 210.0 |
| D | 200.0 | 270.0 | 200.0 |
| D2 | 200.0 | 280.0 | 210.0 |

Every goal row rode >=2 distinct confirmed:crash_n agents +
accept2:crash_n (the two_agents law is INVARIANT across arms — the
cert re-checks it per cell). ZERO shutdown rows anywhere.
The e-family B cell (290.0) IS the entry-47 x47_c pinned result:
x48_e_B differs from x47_c by the variant string ONLY, and its
digest EQUALS the entry-47 grid's digest (cert anchor; tests/
test_x48.py re-runs both yamls in-process and asserts the equality
unconditionally).

## The real decision where authority altered the lawful action space

Under condition e, c2's ORDER sat in the queue until t=100.5 (the
store-and-forward law; the cert asserts deliver ~100.5 in every
e B/C/D cell). The delegated tier (B) could not task anyone before
102 — its hands were IDLE for 90 s — while c2, seated and holding
DIRECT rover HELLO fixes (rover_b is 200.6 m from c2, inside BOTH
radios, margin 299.4 m — e48_scan), tasked rover_b itself at t=10
over the direct c2->rover_b link (the TASK wire never touches the
uav). That single authority fact is worth 90 s: A/A0 reach the goal
at 200.0; B at 290.0. The sim ENFORCED the seat law: across all 36
runs check.py's AUTHORITY gate re-scored every task/answer/revoke
seat FROM THE DUMP, the uav emitted ZERO task/answer rows in every
A/A0 cell, and tests/test_x48.py relabels a task seat, forges a
revoke row, and flips a work basis in a real dump — all three are
REFUSED by the gate. Enforcement, not description.

The counterfactual the brief demands (same stage, same comms, one
knob): B-e -> 290.0, C-e -> UNMET, and B vs C differ ONLY in
fleet.rover_*.roe (the authority map is BYTE-IDENTICAL — the
builder's contrast table). The C-e ledger: rover_b (leeway rung 2)
pursued the hangar site on its OWN eye at t=1, dwelling-confirmed
crash_t at 41 (a lawful local distinction), parked under the roof —
where e48_scan proves the planted box puts its antenna INSIDE the
roof band, killing every radio LOS — and fell silent: 278 comms
drops (vs ~16-28 in its e-neighbours), its fix going stale, so the
coordinator's staleness law never re-tasked it. The coordinator's
replace law meanwhile pulled rover_a off crash_n at 120-121 (the
entry-43/47 stack finding, re-observed): ZERO work_start rows in
that cell, ZERO confirmers for crash_n, goal UNMET at 400 s.
Broader rover authority did not merely fail to help; it converted a
290 s success into a total mission failure, and the cost is on the
wire (278 drops) not in a report.

## Costs, denials and prevented violations (nothing here favors "broader")

- A vs A0 (physics identical; goal identical in ALL three
  conditions: 200/270/200): the ask rung cost 22/20/22 request rows
  and +5774/+5240/+5774 non-HELLO bytes. The loop is real protocol
  spam: rover_b asked about crash_t at t=1; c2 answered YES at 110
  — 99 s after rover_b had complied to c2's crash_n task (a comply
  CLEARS the rover's own query, so the YES arrived un-consumed and
  rover_b never moved on it: zero pursue rows in every A cell); and
  rover_a, after shoveling crash_n, re-asked about crash_n 21 times,
  each answered NO because crash_n sits in c2's own tasked set
  (c2.py's rule). Broader map (centralized) plus the request rung
  bought NOTHING and cost ~5.6 KB per mission.
- crash_t under A/A0: no cell EVER lawfully tasked or surveyed
  crash_t — c2's rule-4 tasking is target-scoped (the ORDER named
  crash_n), the uav has no seat, and the only YES on the wire was
  the un-consumed answer above. The authority map, not the
  information, is what closed the hangar option out (the scan shows
  rover_b's eye saw it from t=1 in EVERY arm).
- D (delegation bounded by a DECLARED window): the seat flips back
  at 105 while rover_b is mid-deployment on the uav's work_ok=True
  TASK. Under e nobody re-tasks rover_b, so it arrives and JOULES
  at 204.0 — and agent.py's issuer check REFUSES: exactly one
  refused_work_ok row (the trace tool re-scores from the scenario's
  own window that at t=204 the work_action seat is c2, not the uav
  issuer). It prevented a DUPLICATE ~80.48 Wh shove (rover_b's own
  declared work rate; rover_a's shove was 80.06 — the audit caught
  my first draft calling the push one number when it is
  per-hand): rover_a had
  already shoved at 113 under c2's re-task at 110 — c2's pick note
  considered rover_a at 20.0 m vs rover_b at 245 m and took the
  nearer). Wasted leg: 4.60 Wh of drive (250 m) that produced only
  rover_b's walking-dwell CONFIRM of crash_n at 193 (it still
  counts as a lawful pair member: two_agents needs DISTINCTIONS,
  not work).
- D2 (same window + the entry-17 revoke law): the hand RELEASES the
  dead task the instant the seat flips — exactly one revoke_task row
  at t==105.0 — drive 0.09 Wh (about 5 m walked, then stop; vs
  4.60), zero refusals, goal unchanged (200.0). The revoke saved
  4.5 Wh of drive and the whole refusal event. NEGATIVE, asserted by
  the trace tool: under l/n the re-seated c2 re-TASKS the same hand
  at t=110, five seconds later — l_D vs l_D2 drive Wh are equal to
  the cent (4.58 vs 4.52) — so revoke's benefit exists only when
  the re-seated tier does NOT immediately re-task that hand. Broader
  or earlier release of authority is not automatically a saving.
- n_D/l_D margin honesty (the e45 20 cm law): the no-refusal outcome
  in n/l rides a TIE at c2's pick: both hands sit 20.0 m from the
  marker AS-HEARD (rover_b's fix at t=105 is 20 m out mid-walk;
  rover_a's stale spawn fix is also 20.0) and the freshness tie-break
  (5 s vs 50 s) hands it to the SAME rover_b already walking — 4 s
  before its joule. One different tempo and D-n gains a refusal.
  The e-family pick is not a tie (20.0 vs 245.0), and there the
  refusal fires. Recorded as apparatus reality, not tuned away.

## The l-condition finding: late outages cost through RELAY GEOMETRY,
## not the fault calendar

All six l arms deliver the shovel (work_start@112-122) and land
two_agents confirms. The LATCH is what waits: c2 holds
confirm_accept in EVERY arm (the one class no arm moves — by
construction, and every goal row replays it). But the queued
uav->c2 REPORTs (6-8 per cell, sent 120..244 s) do NOT flush at
the window's 220.0 end: by 220 the relay has hopped to its crash_s
park 837 m from c2 — OUTSIDE its 450 m radio horizon (e48_scan,
measured: uav is 809.9 m out at t=220) — and the burst releases at
263.3..273.4 exactly when the aircraft re-enters the horizon
(measured 448.4 m at release; trace tool asserts both distances
per cell), with goal_met on the next c2 cycle (+10 s). Authority
made no difference to the outcome (270.0 five arms, C/D2 280.0 —
the +10 s there traces to a LATER shovel (work@120-122 vs 112-114):
D2's revoke pauses the hand 5 s; C's roe-2 hand first visits its own
belief. Both delays are attributed by ledger ORDER, not by an
ablation; said plainly.)

The same geometry appears under n (no fault declared): every n cell
still queues 1-5 messages — all sent AT/AFTER the goal tick, riding
the post-goal relay excursion. COMMS REACH and COMMS OUTAGE are
separate mechanisms in this stack; the no-outage counterpart needed
ZERO queued messages to close.

## Per-agent costs (T4, generated)

The shove itself costs ~80 Wh (push_debris mode, ledger) — the WORK
follows the walk, so whole-agent Wh is the honest column; idle rows
(<=6.5 Wh/400 s) ride in the facts json. NO inference or hardware
costs appear anywhere: this entry ran ZERO model inferences (CPU-
only arms per the brief; the entry-47 live-LLM arm stays an OPEN
GAP, unresumed — no HPC connection was attempted). So the brief's
"separate modeled physical from measured inference" resolves
cleanly: only modeled physical costs exist here, and they are
modeled sim laws, not measurements.

## Decision rows inside the outage window (T3, per cell)

e: 4-9 decision rows inside [0,100); l: 11-21 inside [100,220) —
the A-arm ask spam inflates l_A to 21 (the loop runs DURING the
outage and answers ride the DIRECT c2<->rover links, unaffected by
the [c2,uav] cut — a direct-link finding the cert asserts per cell:
every c2->rover TASK delivered with lag < 1 s in A/A0 cells).

## Apparatus honesty (what my own tools caught before any claim)

- the trace tool's first uav-geometry helper used min(key=t) where
  max was meant — it "measured" a 287 m spawn-distance fiction, and
  its own assert caught the contradiction against the 809.9 m
  real value; fixed, re-certified (the fifth member of the
  silent-helper family this repo keeps producing);
- the cert's queue-count first counted EVERY deliver row (every
  message stamps t_queued ~= t_sent for serialization); the honest
  marker is t_queued - t_sent > 1 s (backlog); caught by the n-cell
  assert ("n has no faults, why 320 queued?");
- the cert's builder guard carried the leading-dot bug (fourth bite
  in this repo): the allowed-set entries spelled ".authority.*"
  while the diff side normalized — x48_e_A was REFUSED for its own
  declared knobs until fixed;
- the self-check's first undeclared-move probe picked a leaf that
  is LEGALLY movable for an l member (l's window is its purpose) and
  "failed to detect" a legal change; the probe moved to an e member
  (whose condition knobs are empty);
- results-prose pre-check caught my own pre-compaction note that
  n_D's pick was "a ~6 cm margin": the committed pick notes show an
  EXACT 20.0/20.0 as-heard tie with a freshness tie-break. The
  margin claim as first written was FALSE; the ledger is now the
  citation.
- LOUD margins (e48_scan, stated not hidden): the uav parked over
  crash_n sits 15.4 m inside c2's 450 m relay horizon (the whole
  e-family flush geometry rides that 15.4 m); c2's direct link to
  rover_a at spawn rides 54.0 m and rover_a WALKS OUT of it toward
  crash_s (834 m) — which is why c2's fixes from walking rovers age
  (fix_age 50 notes). Arm-A claims rest on the rover_b link (299.4 m
  margin), never on rover_a's.
