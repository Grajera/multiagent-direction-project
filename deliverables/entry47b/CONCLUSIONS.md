# Entry 47B — CONCLUSIONS

1. THE GAP IS CLOSED AND THE ANSWER IS NO: at the selective-report
   seam, the live independent LLM (Qwen3-4B-Instruct-2507-Q4, one
   server per agent, temperature 0, 12 live consults over 4 maps)
   made ZERO selective decisions — 12/12 reports, 0 holds — and
   reported at every distance up to 218.64 m, i.e. at every consult
   whose 130 m+ distance the deterministic B130 criterion held back.
   Independent agent decisions ARE recorded and attributable (per-
   agent endpoints, per-call ledgers, per-agent participation), they
   were just never different from the trivial policy.

2. ATTRIBUTION, MEASURED AT ITS STRONGEST FORM: a fixed
   always-report pattern reproduces the model's decisions cell-for-
   cell on 4/4 maps (T4), and the live missions' physics+wire ledgers
   are DIGEST-IDENTICAL to the deterministic auto-report arm 4/4
   (§3 table). Per entry-46's law this means: the reporting benefit
   on this family comes from the SEAM plus the agent's local
   information (its own eye, own gauge, own beliefs — the only
   channels the prompt shows), and the model's reasoning added a
   measured ZERO of behavioral difference. No hidden fallback was
   involved: 0 fallbacks, 0 content retries, selects==calls 12/12.

3. COSTS, PER LEDGER (all SIMULATED energy): the model's choice is
   the auto arm's cost, which the deterministic criterion avoided —
   non-HELLO bytes C-B130: +226 (sn), +226 (c), +705 (sf), +653 (f);
   dropped uplink rows +48 on sf (the t=1 report queued into the
   declared [c2,uav] outage) and +1 on f; rover_a SIMULATED drive
   +5.96 Wh on sf (the entire avoided crash_t walk) and +1.04 Wh on
   f. goal_t 290.0 is INVARIANT across all 16 arm-cells: what the
   reporting decision buys is KNOWLEDGE COVERAGE (the hangared site
   known->relay-delivered@100.220625->tasked@102.0 vs never known
   under silent), not clock time.

4. INDEPENDENCE WITHIN THE LAW, ALL FOUR WAYS RE-PROVEN: each model
   saw only its authorized agent-specific observation (per-agent
   llama-server endpoints pinned in the yaml; contact_report prompts
   carry only own sight/gauge/task/beliefs/radio — preserved and
   digest-proven); knowledge moved only after lawful delivery
   (enabled_by cites, mirrored from rollout's shipped audit, all 4
   runs clean); reports executed on the wire at the decision instant
   (1 report -> exactly 1 send, asserted per run); zero second
   reasoning layer armed anywhere (isolation law).

5. WHERE A SMALL LLM'S "JUDGMENT" COMES FROM, LEDGER-STYLE: the
   prompt spells out what HOLDING costs (nothing else changes; the
   hierarchy only learns if someone speaks) but not what REPORTING
   EARLY costs (the replace law will pull the dispatched hand off
   mid-walk, wasting the leg, on contested maps). The 4B's uniform
   0.95-0.99-confidence "immediate reporting ensures mission safety"
   fills exactly that gap with its prior. A model cannot select on a
   cost its observation never shows; the 130 m criterion is one
   number computed from a field the prompt DOES show (site_dist_m) —
   and even there entry 47 already documented the calibration
   confound. Any future attempt to beat B130 with a model must give
   the seam the cost structure, not more parameters (open question,
   author's call — NOT started here; entry 50 NOT begun).

6. APPARATUS HONESTY ON RECORD: one bounded connectivity check was
   needed (the outage ended); the entry-42/46 route ran UNCHANGED and
   fit for purpose; the committed REPRODUCE §3 --llmrun line was a
   documentation bug, self-caught and corrected in this package; the
   hold's sacct Elapsed quirk vs the hold-log wall timestamps is
   recorded un-reconciled with the entry-42 audit law invoked;
   :8001's instance ran but was never asked a question and is
   labelled NOT_EXERCISED, never counted; prompt preservation needed
   a proof-gated reconstruction tool because the shipped ledger kept
   responses only; n=1 per map, zero seeds, temperature 0 — a census;
   NO src/, scenario, checkpoint, or class-package file moved (git
   diff vs fdca3be: two new tools + this package only).
