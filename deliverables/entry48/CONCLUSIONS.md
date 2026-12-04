# Entry 48 — CONCLUSIONS

1. Authority under comms failure is decided by LINK TOPOLOGY, not
   by who is smarter. When the [c2,uav] uplink is the thing that
   breaks, a centralized tier with DIRECT fix links to the hands
   (arm A/A0: c2<->rover_b 200.6 m, margin 299.4 m — scan) keeps
   tasking at t=10 and wins the deep-outage cell by 90 s (200.0 vs
   290.0). A delegated tier starves exactly as long as the queue
   does. This reverses the usual intuition from entry-45/46 (where
   the coordinator's local view won): the advantage of a tier
   follows whose sensors it can reach, and the map decides who may
   act on them. Both directions are on the ledger: the uav emitted
   ZERO task rows under the centralized map; c2 emitted ZERO task
   rows under the delegated map; the simulator, not the policy,
   made those zeros (check.py gate + tamper tests).

2. Broader authority is not automatically better — three measured
   costs, in different currencies. Protocol: the ask rung (A vs A0)
   changed NOTHING about the physics (identical goal times
   200/270/200) and cost ~5.6 KB and up to 22 request/answer rows
   per mission, including a denial loop (21 answer_no:crash_n — the
   law says a site c2 has tasked stays c2's). Physical: bounded
   delegation with a mid-deployment seat flip (D) left a hand
   driving 250 m (4.6 Wh) toward an order it could no longer obey,
   and its refusal at the joule PREVENTED a duplicate ~80.5 Wh
   shove — enforcement saved the energy the wasted walk spent.
   Mission-level: rover leeway without delegation (C, map byte-
   identical to B) converted a 290.0 success into UNMET: the
   pursuing hand walked into the radio shadow of the very site only
   it could see (278 dropped rows), went stale, was never re-tasked,
   and the coordinator's replace law pulled the other hand off the
   objective. The same rung-2 that made C-e fail costs C n/l +10 s.

3. When delegation expires, HOW the hand learns matters, and it is
   situational: refuse-at-joule (D, DESIGN §12.7a) costs a dead leg
   under e but nothing under l/n, because the re-seated tier
   re-tasked the same hand 4 s before its joule there; revoke-on-
   unseat (D2, entry-17 law) releases the hand instantly (0.09 Wh
   vs 4.60 Wh, exactly one revoke row at the declared 105.0) — but
   under l/n that pause is 5 s and costs +6 s of shovel time
   (+10 s goal: 210/280 vs 200/270), a NEGATIVE the trace tool
   asserts. The right primacy mechanism depends on whether the
   re-seated commander re-uses the idle hand — not a knob ranking,
   a topology fact.

4. Late-window outages are paid in RELAY GEOMETRY: all six l cells
   shovel and confirm; the latch (confirm_accept is c2's in every
   arm — the one class nobody moved) waits for the flying relay to
   re-enter c2's 450 m horizon: 6-8 queued uav->c2 reports held
   120..244 s release at 263.3..273.4 (measured 448.4 m at release;
   809.9 m at the window's 220 s end), goal_met one c2 cycle later.
   A comms FAULT with an end time does not restore a comms PATH;
   the same geometry queues post-goal traffic even with NO fault
   declared (n cells). "Comms outage" and "comms reach" are
   separate failure axes in this stack; authority experiments that
   conflate them will mis-attribute.

5. What was NOT representable, and was not faked: rover-tier
   assignment/work_action ownership is REFUSED by authority.py's
   ALLOWED_OWNERS (the s3 stub was never built). Arm C is therefore
   the agent-side leeway ladder on an UNCHANGED map — which turns
   out to be the sharper experiment (pure counterfactual against B),
   but a true rover-delegation map remains an OPEN capability gap,
   documented in BRIEFING, not closed by this entry. Likewise the
   entry-47 live-LLM arm stays unrun (no HPC attempted per the
   brief); no inference cost row exists anywhere because none was
   measured.

6. Margin law honored (loud, not hidden): the e-family's whole
   relay story rides the uav park sitting 15.4 m inside c2's 450 m
   horizon; c2's direct link to rover_a rides 54 m and a walking
   rover_a LEAVES it (834 m at crash_s) — which is exactly why
   c2's fixes from walkers age (fix_age 50). The n/l no-refusal
   outcome for arm D rides an exact 20.0/20.0 as-heard pick tie
   broken by fix freshness (5 s vs 50 s) — one tempo change and the
   refusal appears there too. These are single-stage results: the
   claims are conditioned on this stage's geometry, and the scan
   prints every margin so the conditioning is visible.
