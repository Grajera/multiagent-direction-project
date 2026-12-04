# Entry 46 — findings, failures, assumptions, limitations

## Findings (each tied to measured cells in RESULTS.md)

1. **A specialist's local information, voiced through its own
   authority, converts certain mission deaths into survivals — and
   usually completions — without the coordinator ever gaining a
   sensor.** The far-hand-low map under the shipped tasker law:
   physics-only NEVER + SHUTDOWN; with the seam, refusal (ban ->
   re-task near hand) ok @200 s. Blind-ppo's la death census (10/10
   seeds) becomes a 10/10 completion census. The coordinator learned
   nothing about Wh until a refusal (and, in the deterministic arm,
   its gauge) arrived by radio.
2. **Refusal is per-job arithmetic, not a disposition**: on la_fa
   the near hand refuses the 81.70 Wh push and ACCEPTS the ~6.3 Wh
   survey (same body, different bill).
3. **The mission-outcome gain belongs to the seam + shipped
   retry/ban law, not to model reasoning** — the deterministic
   ablation reproduces it exactly; the llm coordinator's reasoning
   reproduced the inline law's picks (byte-identical digest), and
   the llm hand's refusal matched the deterministic refusal's
   OUTCOME while failing its VOCABULARY.
4. **Independent decision authority was genuinely exercised by
   three small models** (7 live missions, 21 calls, 0 fallbacks;
   per-agent endpoints; tasker/answer/report roles; participation
   proven by select-notes x calls, replay-verified offline).
5. **Hidden channel verified from the AIR, not the config**: no
   HELLO carries a battery in any of 91 missions; battery numbers
   on air appear only inside energy-reject ANSWERs (deterministic
   arm: 63.37/64.51 Wh; llm arms: NEVER — see failures).

## Failures and negatives (reported because the brief demands them)

* **Vocabulary failure at the model**: the llm rejection that saved
  the lb mission put "energy" in `reason`, not the contract's `why`
  -> wire why=judgment -> the arm-B automatic disclosure NEVER
  armed: the battery number was computed and never sent. A message
  never sent, not a message lost. Contract compliance, not
  intelligence, was the binding constraint at n=1.
* **Selective reporting never went selective**: 4 contact-report
  consults, all REPORT, 0 withholds; 0 status-disclosure consults
  (caused by the bullet above); the withhold/status paths exist at
  unit gates (mask, check.py pairing, tamper catches) but were
  never exercised live on these maps.
* **The ask/clarification protocol never fired live** in 91
  missions (no model chose ask; no retry/grace trigger occurred);
  its law and its unit-measured cost (95 vs 90 s) ship, its
  mission-level value remains UNMEASURED.
* **A rigid tasker turns the saved hand into a failed mission**
  (la_fa/fixed_a NEVER, 99 holds) — coordination gain is bounded by
  the REQUESTER's flexibility; and the physics says that tasking
  was unwinnable either way (no single-message blame).
* **The llm arms were never offered the push on la** (the shipped
  law asks the far hand first) — the "bad model decision walks into
  death" cell is unexercised for llm there; the sim's physics-first
  law and the death law keep it honest if it ever occurs (cert
  gate: accepted-unaffordable MUST die; feas-accepted-on-seam is
  apparatus bug).

## Assumptions (declared, inherited, unchanged)

80 Wh over 40 s = ASSUMED 7200 W debris-clearing (hypothetical
parameter); 40 s confirmation dwell declared not measured; pack
levels are E2_DRAWS certified levels; model is
Qwen3-4B-Instruct-2507-Q4 on llama.cpp (entry-42 build/env, reused);
energy is SIMULATED (no measured hardware power anywhere); bytes
are PAYLOAD-only (no protocol-overhead model exists).

## Limitations / documented boundaries

* **n=1 per llm cell** (live): architecture + pipeline PROVEN,
  statistics NOT claimed; llm answers replay-verified offline
  (determinism re-executed with recorded rows, no network); the
  two grid runs and the run-3 re-run are digest-identity apparatus
  proof, not independent samples. ppo cells = deterministic census
  of the 10 training seeds.
* **No C2-guidance seam at the coordinator**: the uav proceeds
  under delegated authority only (brief item "seek C2 guidance or
  proceed" — the seek leg is NOT wired; documented boundary per
  brief §8's smaller-verified-experiment clause). The uav's comms
  law (confirm reports, relays, HELLO) remains automatic — by the
  mandatory-floor law, that was a design decision, not an omission
  to paper over.
* Single stage family (e45 geometry with the channel darkened):
  findings are about THIS map; the two-sided generalization statement
  lives in the e45 package + this contrast.
* Camera-rover role (investigate / request-guidance) partially
  wired: report-vs-hold at rovers is live (llmC); investigate-style
  target choice remains non-llm (target_policy seam untouched this
  entry); request-guidance = the ask protocol (unit-gated, never
  live). The uav keeps its shipped camera/hover laws unchanged.
* Inference energy/power: unmeasured by telemetry (host-side),
  declared as such; the HPC hold's runtime nvidia-smi lines are the
  only GPU evidence (device + per-server VRAM), same law as the
  entry-42 audit.

## What would settle the open questions next

Why-vocabulary pressure (enum-in-prompt + one-shot) before claiming
anything about arm B/C disclosure value; a map where the llm hand IS
offered the unaffordable job first (la with a fixed/llm tasker) to
measure model decision-failure against the feas ablation; ask-exercising
maps (tasker re-sends unstarted accepts); and a C2-seek seam if the
phD question is to cover upward delegation.
