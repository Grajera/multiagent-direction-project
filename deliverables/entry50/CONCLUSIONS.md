# Entry 50 — CONCLUSIONS

Findings, each tied to measured rows (census law: n=1/map,
temperature 0, deterministic arms; nothing here is a significance
claim).

1. THE COST-AWARE PROMPT MEASURED ZERO AT THE DECISION, EXACTLY
   LIKE ITS PREDECESSOR. Stating the fleet's own reporting costs —
   traffic bytes, battery draw, store-and-forward drops, the
   replace law pulling a hand mid-walk — changed 0 of 12 decisions:
   D reported 12/12, held 0/12, digest(D) == digest(C) ==
   digest(auto) on all 4 maps, goal_t 290.0 everywhere. Entry 47B's
   hypothesis ("the prompt never showed the reporting cost") is
   REFUTED as an explanation of the always-report behavior: showing
   the cost is not sufficient to move this model off report-all.
   The one-number deterministic criterion (UNCHANGED B130, 6 holds
   across 4 maps) stays ahead on bytes (+226/+705/+226/+653
   non-HELLO for D, identical to C's deltas) and on the far-map
   drive legs (5.96 vs 0.00, 6.58 vs 5.54 Wh SIMULATED).

2. THE MODEL LEARNED THE VOCABULARY, NOT THE TRADE-OFF. Every D
   reason string cites battery/radio/duplication costs and
   confidence flattened to a uniform 0.95 (from C's 0.95–0.99) —
   the cost-aware text changed HOW the choice is decorated while
   leaving WHAT is chosen untouched. Per brief §4, the text is not
   evidence of reasoning; the ledger is, and the ledger says the
   extra information rode the wire and the server and never reached
   the choice. This is the entry-46 attribution law now shown to be
   prompt-INVARIANT: two different prompts, same pattern, same
   digest as the fixed pattern both times.

3. CONSEQUENCE INFORMATION HAS A PRICE, AND IT IS BOOKED: +2952
   prompt tokens for the whole census (5246 -> 8198, +56.3%; +737
   to +740 per mission; first consult 261 -> 508), completion
   732 -> 813, latency band widened (min 252.445 -> 305.274 ms, max
   430.255 -> 486.816 ms). Measured at the server, labelled
   separately from simulated energy. A future cost-aware seam must
   earn this price; here it bought zero ledger change.

4. THE GAP IS IN THE OBSERVATION, NOT IN THE PROMPT WORDING — and
   the run PROVED the stronger version of that law. The duplication
   cue the prompt leans on is unactionable in the shipped channels:
   the just-sighted site is already in beliefs with seen_s == t at
   12/12 consults, and D's own reasons assert "no prior belief"
   against the beliefs line in the same prompt (belief
   contamination — a recorded flaw of the authored prompt, kept,
   not re-tuned away). What the model would need is a LOCAL signal
   it can actually read: who has reported what (e.g. contact-report
   ACKs or a "news seen in beliefs via REPORT, not via my own
   eyes" channel), and an estimate of what THIS message would move
   (is my sight already known to command?). No such channel exists
   in x47/x50; the open question narrows from "tell the model about
   costs" to "give the model a usable local consequence signal" —
   an OBSERVATION-side question, and the deterministic B130 remains
   the only working chooser because it reads distance, a number the
   observation really carries.

5. POLICIES BUILD THEIR OWN MENUS (selection effect). The
   deterministic and llm arms do not face the same consultation
   sets (sf: B130 gains (245.0,rover_a,crash_n), loses
   (187.0,rover_a,crash_t); f: gains (195.0,rover_a,crash_s),
   loses (205.0,…)): an early hold deletes a walk, which relocates
   later sights. Matched-arm comparisons are sound only WITHIN one
   policy's event stream (C-vs-D: 12/12 identical menus) — the
   packages' per-event B130 column had to record "NO EVENT" rows.
   Cross-policy "matched" claims would be phantom.

6. APPARATUS FINDINGS WORTH INHERITING: (a) freezing both prompts
   at pinned sha256 IN THE POLICY GATE turns the brief's no-re-tune
   law into a machine check (authored == shipped == preserved-on-
   the-wire, 12/12); (b) the arm's own "recent decisions" memory is
   a real second-order channel between prompt variants (self-text
   divergence 4/12 consults) — it must be counted, not asserted
   away; it flipped zero actions HERE; (c) reusing the committed
   47B C runs as condition C (labelled, configs parsed-identical,
   digests re-scored offline) spent ONE hold job on the new arm
   only — queue hygiene without losing the comparison.

LIMITATIONS, loud: n=1 per map, one family, one 4B model at
temperature 0 — no claim that ANY prompt would move ANY model; the
result is about THIS seam on THIS stage. The 4 maps are NOT held
out for future prompt iterations (each seen once by D; no unused
same-family condition remains — any tuning would need new declared,
unused conditions). The D prompt's duplication cue is flawed (§4)
and uncorrected by design (one-shot law). Hardware inference energy
was never measured (server trail only). Nothing here says the
deterministic criterion is right either — entry-47's calibration
confound (130 m author-picked) is untouched and still the open
deterministic gap.
