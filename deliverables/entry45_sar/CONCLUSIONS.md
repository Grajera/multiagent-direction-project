# Entry 45 — honest conclusions

**Did frozen PPO generalize to an unfamiliar SAR mission?** Yes for
everything it was ever shown how to see, and no in a way that is
worth more than a success would have been:

1. **Decision-level generalization, measured exactly.** On a map,
   comms fault, belief-arrival timing, staleness pattern, and
   secondary-site consult that NO trained stage ever combined (and
   for `ppo_bc`: never any of), the frozen checkpoints pick the same
   hand for the same reason across all ten seeds and all three twins.
   Where the environment does not punish the choice, that transferred
   rule BEATS the shipped law: 200 s vs 290 s, and on `lb` the law
   arm itself is the one that dies (NEVER) while PPO closes 10/10.
2. **The failure is structural, not statistical.** The one axis the
   twins flipped — pack capacity vs an 81.70/87.66 Wh bill — is the
   axis the blind family's observation cannot carry. 0/10 on `la` is
   not noise at n=10; it is the deterministic census of ten seeds all
   doing the same invariance. Every death is a ledger row
   (64.14/80 Wh billed, SHUTDOWN, slab intact), not an interpretation.
3. **A trained channel buys the repair on unseen maps.** `ppo_bc` —
   trained only on e2's single-site, all-fresh, 250/250, fault-free
   stage — flips its pick correctly for the 65 Wh hand on BOTH twins
   at 10/10, without being tuned here once. The lesson that
   transfers is "the beacon level gates the task", not the map.
4. **The baseline comparison is two-sided and pinned.** The shipped
   fresh-first law is the mirror image: right on two twins, fatal on
   `lb`; the hand-held feasibility heuristic alone is right on all
   three — until you read that its committed 85.0 gate UNDER-calls
   this geometry's far bill by 2.66 Wh (a 86 Wh pack would fool it
   and die; the measured `lb` level ~64 Wh sits 20.9 Wh under the
   gate). No arm is a clean hero; the arms differ in WHICH
   unobservable they trust.
5. **What this does NOT claim:** no statistical-significance language
   (ten deterministic seeds, stated as a census); no physical-robot
   claim (the 80 Wh/7200 W shove and 40 s dwell are declared
   hypotheticals, re-declared here; the stage's "rugged terrain" is
   a framing, the geometry is a planted slab); no closed-loop or
   Isaac claim (the clips are LEVEL-2 ledger playback, the 3-D path
   is documented-but-unrun author-side); no "PPO understands SAR"
   claim — it learned "task the hand nearest the site", which is
   90% of the speed and, under an unfamiliar pack, 100% of the
   failure.
6. **For the class question "does the simulated energy rule drive the
   conclusions?"** — on this family, the ENERGY levels decide
   success/death; the SIM's energy ACCOUNTING was measured exact
   (entry 43: 80.00 Wh billed at the declared setting), and the
   dwell law's insensitivity was measured in entry 44. The entry-45
   conclusions are conclusions about POLICY CHOICES under stated
   assumptions, which is exactly what the brief asked for.

One-line answer to the research question: **a frozen PPO coordinator
generalized its tasking decision with 10/10 fidelity across all
three unfamiliar twins — and completed the mission 10/10 where its
rule was compatible with an axis it could not see, 0/10 where it was
not; the battery-conditioned variant generalized the right axis and
repaired both twins, while the shipped law failed on the mirror
twin. What PPO learned about coordinating specialized rescue agents
transfers exactly as far as its observation reaches.**
