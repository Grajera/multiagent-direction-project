# Entry 47 — CONCLUSIONS (deterministic evidence; C-arm gap declared)

Every claim below is ledger-derived (see RESULTS.md + the inline
audit in evidence/audit.log). Nothing is claimed about model
reasoning — no live LLM call was made in this entry (HPC outage;
see RESULTS.md "Live LLM arm" and REPRODUCE.md §3 for the exact
resume).

## 1. The communication-choice interface is real, cheap, and was
genuinely exercised (the entry-46 defect is closed)

Across 12 knobbed cells the report seam emitted 19 report rows and
17 hold rows — selective in BOTH directions on the same channel and
the same observations. The knob itself costs NOTHING on the wire:
the auto arm (explicit always-report) is wire-IDENTICAL to the
shipped no-knob default in every map (byte-multiset equality,
audited), and goal physics is 290.0 s in ALL 16 cells — the
mandatory authority/safety chain (ORDER, confirm, two_agents) is
untouched by construction AND by measurement.

## 2. One locally-held number restructured fleet behavior — and beat
automatic reporting on every map where a choice existed

The selective arm B130 (report iff own-eye sight <= 130 m; the
criterion lives in the config and in every decision row) compared
against automatic reporting A:

- x47_f (far contested): identical geometry, identical goal time,
  but B130 holds: the hangar belief NEVER forms, NO task is
  dispatched, rover_a drives 0.00 vs 5.54-6.63 Wh, ~760 fewer
  non-HELLO bytes, and the survey site first-confirms 10.0 s
  EARLIER (235.0 vs 245.0). Withholding beat automatic reporting on
  every measured axis except coverage of the hidden site.
- x47_sf (far solo): same, 1057->918-byte class delta, and the
  price flips: reporting buys the only crash_t coverage the map
  offers (believed, tasked, walked, walking-dwell-CONFIRMED at
  227.0) at +5.96 Wh. B130 chose to hold there — the criterion
  pays the coverage loss on solo maps, declared.
- x47_c / x47_sn (near): B130 reports (111.8 m <= 130) and behaves
  IDENTICALLY to A — on these maps the selective policy buys
  nothing. Reported as a result.
Net on this family: B130 is never worse than A and is strictly
better on the far maps. HONEST CONFOUND: the 130 m threshold was
calibrated by me against the two planted distances (111.8 / 200.2,
58 m of margin). What this measures is that ONE explicit local
criterion, when matched to the situation, reproduces the
situationally-better choice at zero behavioral cost — NOT that an
uncalibrated chooser would find it. That un-calibrated question was
the LLM arm's job (C), and it is the open gap.

## 3. Withheld reports changed knowledge and actions (verified)

On hold cells: zero comms rows mention crash_t (the trace tool
ASSERTS this per cell); the coordinator's belief never forms; no
task is dispatched; c2 is never told; the only trace of the hidden
site is the rover's own decision row + select-note. That is the
brief's requirement met observably, not rhetorically.

## 4. But the stack mediates whether communication pays (the honest
negative for the entry's thesis)

On CONTESTED maps every reporting policy — automatic, rule, and any
arm that spoke early — walks a hand toward crash_t and then has
that task REPLACED by the coordinator's crash_s consult at t~121
(the shipped replace + sorted-name law): a wasted 45 m leg, a +10..
12 s later survey closure, and crash_t believed-but-never-confirmed
on every cell of both contested maps. A communication advantage can
be nullified downstream by the coordinator's re-planning law — the
communication layer chose correctly (a TASK rode the wire at 102);
the coordination layer made it premature. "Report early helps" and
"report early misdirects" are both true of the SAME message,
depending on the coordinator's clock — the answer to the entry's
key question is therefore CONDITIONAL, and the condition is not the
communicator's intelligence.

## 5. What this says about the research program (entry-38's question)

The observable seam (a local agent's lawful choice to speak or stay
silent, fully auditable, at zero protocol cost) exists in a
hierarchical SAR stack and measurably changes what the fleet knows
and does. Whether INTELLIGENT chooser (LLM, or any learned policy)
beats a planted threshold cannot be answered by this package — the
deterministic ablation machinery is built and wired, and entry-46's
prior finding ("the seam, not model reasoning") predicts a pattern
answer. Until the C arm runs, the defensible claim is exactly this:
autonomous communication CHOICES (even one-number rules) measurably
outperform unconditional reporting on unreliability-shaped stages,
and the same choices' value is capped by the coordinator's
timing laws above the communicator's head.

## 6. Costs of the whole experiment (brief §5 accounting, per map,
report-vs-hold): +1.0-6.0 Wh simulated drive, +760-1057 non-HELLO
bytes, +6-11 messages attempted; NO measured hardware energy (no
GPU was used this entry — none could be: the outage preceded every
job); 0 inference calls. Delivery failures: 9-69 dropped beacons
per cell, identical between A and auto; hold cells drop a few fewer
(fleet activity changes beacon timing — an indirect effect,
labelled, not an arm "win").
