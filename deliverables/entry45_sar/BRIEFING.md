# Entry 45 mission briefing — the held-out SAR stage `rl_coord_e45`

**Research question (as set by the brief):** can a previously trained,
frozen PPO coordinator make effective task-allocation decisions when
the mission presents unfamiliar combinations of information
uncertainty, communication disruption, and resource constraints?

This stage is **synthetic**: a planted empty world with markers and a
slab, framed as a downed-aircraft search — it is not an accident
reconstruction, and the simulator has no validated robot hardware
behind it. Every physical number is a declared assumption, below.

## The scenario family (config only — zero `src/` changes)

`scenarios/rl_coord_e45.yaml` (+ `rl_coord_e45_la.yaml`,
`rl_coord_e45_lb.yaml`). Each is a **one-knob family**: the twins are
built from the parent's BYTES with exactly two value edits (`variant:`
and one `battery_wh`), and `tools/rl_e45_cert.py` re-proves that flat
value diff at cert time (the `lb` phantom-uav incident — a hand-typed
twin whose uav block silently lost every parameter, loader-defaulted,
rc=0 — is why this is a gate, not a comment).

| file | rover_a (near, 20 m) | rover_b (far, 250 m) |
|---|---|---|
| `rl_coord_e45` | 150 Wh | 150 Wh |
| `rl_coord_e45_la` | **65 Wh** | 150 Wh |
| `rl_coord_e45_lb` | 150 Wh | **65 Wh** |

(65/150 are certified `E2_DRAWS` members, §12.9.15 — the levels were
chosen from the committed list BEFORE any policy arm ever evaluated
the stage; the two hand bills were then bracketed on-geometry with
the `fixed_a`/`fixed_b` control arms: **near 81.70 Wh, far 87.66 Wh**,
`out/e45_scan1`.)

## The decision the policies actually make

Exactly the one the trained action space contains: at the uav's
tasking seam (`uav._policy_select`), **which hand works the primary
crash site — or whether to wait**. The policy does NOT control drone
navigation, rover reasoning, or mission planning: the uav's
locate/chase law, the rovers' walking/working laws, the confirmation
machine and c2's acceptance rules are all shipped simulator behavior,
identical under every arm. PPO's observation is the fixed feature
vector (mission/global features + up to 2 candidate-site features);
`ppo` carries no battery number at all; `ppo_bc` additionally sees the
beacon-reported pack level (§12.9.13).

## The four elements the brief asked for, and the law each rides

1. **Competing / updated location evidence.** The primary marker is
   under a slab — unresolvable from any vantage until physically
   cleared (e1/e2 always-blocked law). A SECOND marker `crash_s`
   exists but is out of every eye's range at t=0 (691.4 m uav spawn,
   403.6/418.7 m nearest rover approach); its belief ARRIVES
   mid-mission, the moment the uav's committed chase law parks it
   over the primary (426.2 m < 439.8 m resolve radius; measured
   t=120). The coordinator then faces a real secondary-site consult
   with one hand already committed — busy-reject or free-hand, both
   branches ledgered.
2. **Different rover travel costs.** 20 m vs 250 m: 0.27 Wh vs 3.34
   Wh of drive, 8 s vs 100 s — and, as measured, **90 s of completion
   time** (200 s vs 290 s) ride on the choice.
3. **Battery / work feasibility.** `hello_battery` beacons carry the
   pack (the lawful channel; the blind family's observation contains
   none of it). A hand whose pack cannot pay the shove dies MID-PUSH
   (measured: 64.14/80 and 58.45/80 Wh billed, SHUTDOWN, slab stays,
   site stays dispatched, objective NEVER).
4. **Communication loss / stale reports.** `uplink_cut` c2↔uav for
   0..100 s: c2's single ORDER queues and flushes the moment the link
   reopens (deliver t=100.517 measured), first consult t=102 — where
   rover_a's fix is 42 s old (outdated tier, dispatched only under the
   60 s stale-task knob) and rover_b's is 2 s fresh. **Freshness and
   feasibility point at different hands by construction.**

## Hypotheticals and new assumptions (declared)

- **80 Wh over 40 s for debris clearing** = an ASSUMED 7200 W of
  mechanical work (the class law, inherited verbatim; entry-43's
  probe measured the sim bills exactly 80.00 Wh at that setting).
- **40 s confirmation dwell** is DECLARED, not measured field data;
  entry-44's dwell-sensitivity probe showed the policy conclusions on
  the e2 family are dwell-invariant.
- **New assumption added by this stage:** `confirm.need: two_agents`
  (entry 26's shipped verification law as a scenario knob — the
  loader pairs c2.confirm_required=2 with uav relay_provenance). This
  was REQUIRED because c2 rule 3 ends the mission on ANY confirmed
  marker and a single rover walking past the secondary marker would
  latch the mission before the primary decision has consequences (the
  first smoke measured exactly that: goal at t=210 while the only
  push was still walking). It changes INFORMATION acceptance
  semantics (2 distinct confirmers of the site), never the physical
  laws.
- The stage changes **both** physical conditions (pack capacities
  relative to the measured bills; a real mid-push death) and
  information availability (which fixes are fresh enough to task on,
  and when the second site is knowable at all) — the twins hold the
  information elements fixed and flip only the physical one, which is
  what makes the attribution clean.
- No global authority, confirmation counting law, energy model, or
  comms routing was changed; all are shipped behavior.

## Rule constant recorded before scoring

The shipped law tasks rover_b (current fix, nearer fix) at t=102 on
every twin, with ~39–40 m of margin (260.0/298.8 m 3-D at spawn; the
notes ledger prints 247.98/288.44 m at the consult) — never a
rounding tie. What each arm pays for that constant is measured per
seed in `out/e45_g1_run1/runs/...`.
