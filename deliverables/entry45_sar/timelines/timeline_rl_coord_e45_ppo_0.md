# decision timeline — `ppo_0` (rl_coord_e45 / ppo_0), ledgers of ONE committed run row

- declared packs (yaml): {'rover_a': 150.0, 'rover_b': 150.0}; confirmation law (loader-normalized): c2.confirm_required=2 uav lock 40s 'continuous' relay_provenance=True; faults [('uplink_cut', 0.0, 100.0)]

## comms law at the cut (ledger rows)
- t=0.1: link_up ('c2', 'rover_a')
- t=0.1: link_up ('c2', 'rover_b')
- t=0.1: link_up ('rover_a', 'rover_b')
- t=0.1: link_up ('rover_a', 'uav')
- t=0.1: link_up ('rover_b', 'uav')
- t=10.0: ORDER send (c2->uav) t_queued=None t_delivered=None
- t=100.0: link_up ('c2', 'uav')
- t=100.6: ORDER deliver (c2->uav) t_queued=100.0 t_delivered=100.516875
- t=195.2: link_down ('c2', 'uav')
- t=208.5: link_down ('rover_b', 'uav')
- uav->c2 HELLO beacons dropped at the beacon instant (never queued): 20

## tasking consults (seventh ledger: what the LAW saw)
- t=102.0: site crash_n cap push_debris -> **task:rover_a:crash_n:stale** (stale_ok 42.0s)
    cand rover_a: grade=outdated_ok fix_age=42.0s dist=288.44m cap_declared=True banned=False
    cand rover_b: grade=current fix_age=2.0s dist=247.98m cap_declared=True banned=False
- t=120.0: site crash_s cap survey -> **task:rover_a:crash_s:stale** (stale_ok 60.0s)
    cand rover_a: grade=outdated_ok fix_age=60.0s dist=24.9m cap_declared=True banned=False
    cand rover_b: grade=current fix_age=5.0s dist=245.67m cap_declared=False banned=False
- t=122.0: site crash_s cap survey -> **none_eligible:crash_s**
    cand rover_a: grade=current fix_age=2.0s dist=0.0m cap_declared=True banned=True
    cand rover_b: grade=current fix_age=2.0s dist=250.0m cap_declared=False banned=False

## decision + mission events (decisions/shutdowns/world_edits)
- t=10.0: c2 order:locate_and_confirm_crash
- t=102.0: uav [assignment] accept_order:locate_and_confirm_crash
- t=102.0: uav [assignment] task:rover_a:crash_n:stale
- t=103.0: rover_a accept_task:push_debris:crash_n
- t=103.0: rover_a comply:crash_n
- t=104.0: uav [assignment] task_accepted:rover_a:crash_n
- t=111.0: rover_a work_start:push_debris:crash_n secs=None work_ok=None
- t=120.0: uav [assignment] task:rover_a:crash_s:stale
- t=121.0: rover_a reject_task:busy:survey:crash_s
- t=122.0: uav [assignment] none_eligible:crash_s
- t=122.0: uav [assignment] task_rejected:rover_a:crash_s
- t=151.0: rover_a work_done:push_debris:crash_n secs=None work_ok=None
- t=152.0: uav [assignment] forward:REPORT:rover_a
- t=192.0: uav [assignment] forward:REPORT:rover_a
- t=200.0: c2 accept2:crash_n
- t=200.0: c2 goal_met
- t=151.0: world_edit rover_a push_debris at crash_n (boxes removed: [0])

## energy (exact sums of energy.jsonl rows)
- rover_a: spent 81.70 Wh total drive:0.27, idle:1.05, push_debris:80.00, tx:0.38; final left 68.30
- rover_b: spent 4.85 Wh total idle:1.25, tx:3.60; final left 145.15
- uav: spent 8.12 Wh total hover:1.81, idle:1.41, tx:4.90; final left 491.88
- pack levels at the last ledger row <= the first crash_n consult t=102 (what the battery channel could lawfully report; the blind family's observation contained NONE of these numbers):
    rover_a: 149.51 Wh
    rover_b: 148.38 Wh
    uav: 497.88 Wh

(outcome rows are in results.json of the grid run; this tool reprints no claim it cannot point at a ledger row for.)
