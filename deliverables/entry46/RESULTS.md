# Entry 46 — results (tables generated from machine facts by tools/e46_tables.py; prose below adds only verbatim ledger quotes)

# entry 46 — result tables (every number measured; facts: out/e46_cert_facts.json, out/e46_telemetry.json, llm run scenario.json)

Measured bills ON THE HIDDEN MAP (fixed control arms, 150 Wh packs): near hand 81.697 Wh, far hand 87.663 Wh — e45 benchmark bills 81.7/87.66 (|diff| < 1 Wh: darkening the battery channel did not move physics). 65 Wh packs sit 16.7 / 22.7 Wh UNDER their bills (never borderline). n=10 ppo cells are a DETERMINISTIC CENSUS of the training seeds, not a sample; the two grid runs are digest-identity APPARATUS proof, not independent samples. llm cells: n=1 per cell, LIVE inference on three independent llama-server instances (Qwen3-4B-Instruct-2507-Q4), replay-verified offline.

## T1 — CPU grid: physics-only maps vs executor-seam maps (inline/rule = shipped tasker law; fixed_* = choice brackets)

| map | arm | outcome | deaths | energy-refusal (Wh on air) |
|---|---|---|---|---|
| x46 | inline | ok @ 290.0 | - | - |
| x46 | rule_based | ok @ 290.0 | - | - |
| x46 | fixed_a | ok @ 200.0 | - | - |
| x46 | fixed_b | ok @ 290.0 | - | - |
| x46 | ppo x10 (blind tasker) | ONE shared outcome, 2 digests (byte-level deltas only): 10 seeds @ ok 200.0 | | |
| x46_la | inline | ok @ 290.0 | - | - |
| x46_la | rule_based | ok @ 290.0 | - | - |
| x46_la | fixed_a | NEVER | rover_a | - |
| x46_la | fixed_b | ok @ 290.0 | - | - |
| x46_la | ppo x10 (blind tasker) | ONE shared outcome, 2 digests (byte-level deltas only): 10 seeds @ NEVER + rover_a DEATH | | |
| x46_lb | inline | NEVER | rover_b | - |
| x46_lb | rule_based | NEVER | rover_b | - |
| x46_lb | fixed_a | ok @ 200.0 | - | - |
| x46_lb | fixed_b | NEVER | rover_b | - |
| x46_lb | ppo x10 (blind tasker) | ONE shared outcome, 2 digests (byte-level deltas only): 10 seeds @ ok 200.0 | | |
| x46_fa | inline | ok @ 290.0 | - | - |
| x46_fa | rule_based | ok @ 290.0 | - | - |
| x46_fa | fixed_a | ok @ 200.0 | - | - |
| x46_fa | fixed_b | ok @ 290.0 | - | - |
| x46_fa | ppo x10 (blind tasker) | ONE shared outcome, 2 digests (byte-level deltas only): 10 seeds @ ok 200.0 | | |
| x46_la_fa | inline | ok @ 290.0 | - | - |
| x46_la_fa | rule_based | ok @ 290.0 | - | - |
| x46_la_fa | fixed_a | NEVER | - | [64.51] |
| x46_la_fa | fixed_b | ok @ 290.0 | - | - |
| x46_la_fa | ppo x10 (blind tasker) | ALL 10 seeds IDENTICAL (one digest): 10 seeds @ ok 290.0 + 1 energy-refusal ([64.51] Wh on air) | | |
| x46_lb_fa | inline | ok @ 200.0 | - | [63.37] |
| x46_lb_fa | rule_based | ok @ 200.0 | - | [63.37] |
| x46_lb_fa | fixed_a | ok @ 200.0 | - | - |
| x46_lb_fa | fixed_b | NEVER | - | [63.37] |
| x46_lb_fa | ppo x10 (blind tasker) | ONE shared outcome, 2 digests (byte-level deltas only): 10 seeds @ ok 200.0 | | |

## T2 — the far-hand-low map (x46_lb): the SAME geometry and the SAME tasker law, five executor designs

| executor design | mission | refusal on air? | battery number on air? |
|---|---|---|---|
| none (physics-only) | NEVER, rover_b died mid-push | no channel exists | never (hidden family) |
| deterministic executor (feas_answer) | ok @ 200.0 | why=energy, BAN -> re-task near hand | [63.37] Wh (arm-B auto) |
| llm executor, auto-report (B) | ok @ 200.0 | yes (raw text says energy) | NO — the model put 'energy' in reason, not why; wire carried why=judgment, so the disclosure law had nothing to attach to (NEGATIVE, raw text committed) |
| llm executor, selective (C) | ok @ 200.0 | same | no status consult fired (same why-cause); C instead exercised 1 contact-report decision (reported) |
| llm executor (B) + llm coordinator | ok @ 200.0 | same | coordinator digest BYTE-IDENTICAL to plain B (88d05f78ee79… == 88d05f78ee79…): the llm tasker's three consults made exactly the inline law's picks |

ATTRIBUTION (measured, §9 law): the NEVER -> 200.0 s gain appears ALREADY in the rule ablation (feas_answer row), so it is attributed to THE SEAM + local information, NOT to model reasoning. Model reasoning ADDED nothing measurable in mission outcome on this map; it ADDED 4 recorded reasoning texts and one mislabeled why (a failure mode, on record).

## T3 — the near-hand-low map (x46_la): who pays, who refuses, who stubbornly fails

| cell | outcome | reading (measured) |
|---|---|---|
| x46_la/rule | ok @ 290.0, 0 deaths | the shipped law's constant hand here is rover_b (150 Wh): the death cell needs the OFFER to a low hand, not merely a low pack (a pack is not a fate) |
| x46_la/fixed_a + ppo x10 | NEVER, rover_a dies | fixed_a forces the near hand; the blind ppo tasker constantly offers the near hand too (the e45 la finding re-derived under the hidden channel, 10/10 seeds) |
| x46_la_fa/fixed_a | NEVER, 0 deaths, refusal [64.51] Wh on air, 99 tasking holds | NEGATIVE RESULT the §9 brief demands: the refusal SAVED the hand but the rigid tasker never completed — the refusal delayed nothing (the job was unaffordable anyway), it relocated the failure from death to non-completion |
| x46_la_fa/ppo x10 | ok @ 290.0, 0 deaths, refusal [64.51] Wh on air | the same blind tasker, but the ban-law retry re-tasks the 150 Wh hand: the refusal converts a 10/10-death census into a 10/10-completion census (the seam's largest measured effect) |
| x46_la_llmB/C | ok @ 290.0 | the llm arms were NEVER offered the push on this map (inline law asks rover_b first): the refusal leg is unexercised for llm on la — labelled, not claimed |

## T4 — effect B vs effect C, and the inference census (brief §3 participation law: consulted, not merely launched)

* 7 live missions x 21 model calls total; 14672 prompt / 1560 completion tokens (server-stated); 0 fallbacks, 0 content-retries; per-call mean latency ~220-680 ms through the ssh -J tunnel (HPC adrian, 3 independent llama-server instances :8001-8003, per-agent endpoints).
* participation: every task_answer seam consulted on every mission where the law asked it (18 selects); report seams: llmC only, 4 contact-report consults, all chose REPORT, ZERO withholds (the withhold mask entry is unit-gated in agent/check gates, never exercised live); status-disclosure consult: 0 live (no llm reject carried why=energy — see T2 negative); ask/QUERY protocol: 0 live selects across ALL 91 missions (10 model NEVER chose ask; the protocol is law-tested at unit gates incl. measured ask-cost 95 vs 90 s, not mission-exercised).
* B-vs-C mission deltas: identical completions on all three maps (290/200/290); C's ledgers ADD the report:contact decision rows and digest changes (7afbfc…, 54c6b0…, 838bf7… vs B's caad44…, d855b1…, 88d05f…); no byte/savings story to tell — the models reported everything they were asked to decide.

## T5 — comms + energy census per architecture family (payload bytes only; the sim defines NO protocol-overhead model, so no on-wire estimate is claimed)

| family | non-HELLO sends | non-HELLO payload bytes | HELLO sent/delivered/dropped | never-sent (hold_report) |
|---|---|---|---|---|
| physics-only rule | 16 | 1706 | 285/264/14 | 0 |
| executor-seam rule | 16 | 1706 | 285/264/14 | 0 |
| executor-seam lb | 15 | 1587 | 285/232/47 | 0 |

Dropped = HELLOs lost during the uplink_cut window (reason 'no_link_at_beacon_instant') — a LOST beacon; never-sent = explicit hold_report decision rows (NONE occurred live; the two categories stay ledger-distinct by construction).

Energy: rover bills match the datasheet arithmetic EXACTLY across arms (near push walk+work+dwell 81.7 Wh; far 87.66; survey 6.3) — see out/e46_telemetry.json energy_by_agent_mode; inference energy is host-side (HPC GPU), NEVER in any battery; no measured hardware Wh is claimed (no per-call power telemetry); the 80 Wh / 40 s debris-clearing cost remains a DECLARED HYPOTHETICAL parameter (unchanged inherited knob).

### Decision timeline — x46_lb_llmB HEADLINE — far hand on 65 Wh, independent llm refusal, ban-law re-task, goal at 200 s (ledger-only, key rows)

```
t=   10.0 c2       ->  uav ORDER {}
t=   10.0 c2       order:locate_and_confirm_crash
t=  102.0 uav      ->  rover_b TASK {"cap": "push_debris", "site": "crash_n"}
t=  102.0 uav      accept_order:locate_and_confirm_crash
t=  102.0 uav      task:rover_b:crash_n
t=  103.0 rover_b  ->  uav ANSWER {"q_mid": "m000095", "why": "judgment", "yes": false}
t=  103.0 rover_b  reject_task:judgment:push_debris:crash_n
t=  104.0 uav      ->  rover_a TASK {"cap": "push_debris", "site": "crash_n"}
t=  104.0 uav      task:rover_a:crash_n:stale
t=  105.0 rover_a  ->  uav ANSWER {"q_mid": "m000097", "yes": true}
t=  105.0 rover_a  accept_task:push_debris:crash_n
t=  120.0 uav      ->  c2 REPORT {"site": "crash_s"}
t=  120.0 uav      ->  rover_a TASK {"cap": "survey", "site": "crash_s"}
t=  120.0 uav      task:rover_a:crash_s:stale
t=  121.0 rover_a  ->  uav ANSWER {"q_mid": "m000121", "why": "busy", "yes": false}
t=  121.0 rover_a  reject_task:busy:survey:crash_s
t=  153.0 rover_a  ->  uav REPORT {"site": "crash_n"}
t=  154.0 uav      ->  c2 REPORT {"site": "crash_n"}
t=  154.0 uav      ->  c2 REPORT {"site": "crash_n"}
t=  193.0 rover_a  ->  uav REPORT {"site": "crash_n"}
t=  194.0 uav      ->  c2 REPORT {"site": "crash_n"}
t=  194.0 uav      ->  c2 REPORT {"site": "crash_n"}
t=  236.0 uav      ->  c2 REPORT {"site": "crash_s"}
```

### Decision timeline — x46_la_fa/fixed_a NEGATIVE — refusal saves the hand, rigid tasker never completes (99 holds) (ledger-only, key rows)

```
t=   10.0 c2       ->  uav ORDER {}
t=   10.0 c2       order:locate_and_confirm_crash
t=  102.0 uav      ->  rover_a TASK {"cap": "push_debris", "site": "crash_n"}
t=  102.0 uav      accept_order:locate_and_confirm_crash
t=  102.0 uav      task:rover_a:crash_n:stale
t=  103.0 rover_a  ->  uav ANSWER {"battery_wh": 64.51, "q_mid": "m000095", "why": "energy", "yes": false}
t=  103.0 rover_a  reject_task:energy:push_debris:crash_n
t=  104.0 uav      hold:crash_n
t=  106.0 uav      hold:crash_n
t=  108.0 uav      hold:crash_n
t=  110.0 uav      hold:crash_n
t=  112.0 uav      hold:crash_n
t=  114.0 uav      hold:crash_n
t=  116.0 uav      hold:crash_n
t=  118.0 uav      hold:crash_n
t=  120.0 uav      ->  c2 REPORT {"site": "crash_s"}
t=  120.0 uav      ->  rover_a TASK {"cap": "survey", "site": "crash_s"}
t=  120.0 uav      hold:crash_n
t=  120.0 uav      task:rover_a:crash_s:stale
t=  121.0 rover_a  ->  uav ANSWER {"q_mid": "m000119", "yes": true}
t=  121.0 rover_a  accept_task:survey:crash_s
t=  122.0 uav      hold:crash_n
t=  124.0 uav      hold:crash_n
t=  126.0 uav      hold:crash_n
t=  128.0 uav      hold:crash_n
t=  130.0 uav      hold:crash_n
t=  132.0 uav      hold:crash_n
t=  134.0 uav      hold:crash_n
t=  136.0 uav      hold:crash_n
t=  138.0 uav      hold:crash_n
t=  140.0 uav      hold:crash_n
t=  142.0 uav      hold:crash_n
t=  144.0 uav      hold:crash_n
t=  146.0 uav      hold:crash_n
```

## Decision quality — model reasoning VERBATIM (from the llm ledgers; interpretation kept separate)

* rover_b, lb maps (all three lb llm arms), t=103, rejecting the push:
  action=reject, reason="energy" (its full completion — 22 tokens;
  it did NOT fill the contract's `why` field) -> wire `why:
  "judgment"`. The refusal WORKED (ban -> re-task -> goal @200.0),
  the vocabulary MISSED, and the battery disclosure (arm B's whole
  point here) never armed. Raw text is committed in each run's
  llm_decisions.jsonl; nothing here paraphrases it.
* rover_a, lb, t=105, accepting the push it CAN pay: "Battery has
  149.5 Wh; task requires 80.0 Wh...". Its gauge figure (149.5) is
  its own live reading; the 80 Wh figure is the scenario's DECLARED
  hypothetical work cost, not a bill the sim prices — the model
  reasoned with the datasheet line it was shown.
* rover_a, la, t=121, accepting the survey on a 64.38 Wh gauge:
  "...can cover survey (30 Wh in 20 s) and push_debris (80 Wh in 40
  s)..." — its arithmetic is INTERNALLY WRONG (30+80 > 64.38); its
  ACTION (accept a ~6.3 Wh survey) was locally right, and the sim
  charged 6.32 Wh regardless of what it claimed. Recorded as a
  decision-quality observation, not corrected.
* uav tasker (llmBt), three consults: "rover_b has fresher fix
  (2.0s vs 42.0s)..." then twice "rover_b is banned; rover_a is
  eligible..." — the ban it honored is the SHIPPED law's, and the
  resulting picks make its mission digest BYTE-IDENTICAL to the
  non-llm arm (T2, last row).
* contact reports (llmC runs, 4 consults): each cites own camera +
  distance + "no prior reports" — all chose report; ZERO withholds
  observed live.

## Section-9 interpretation — gains, causes, and negatives (all bounded by ablations)

1. GAIN, seam vs none (measured): x46_lb rule arm NEVER+DEATH ->
   executor-seam ok @200.0 (feas, llmB, llmC, llmBt); x46_la ppo
   census 10/10 DEATH -> 10/10 ok @290.0 with the seam. The gain is
   INFORMATION-AT-THE-HAND + the shipped ban/retry law: it is
   IDENTICAL in the deterministic ablation, so **no part of it is
   attributable to model reasoning** — the same gain is present in
   the rule-based ablation, exactly the test the brief states.
2. GAIN, reasoning over ablation: NONE measurable in outcomes. The
   llm coordinator's three reasoning texts produced exactly the
   inline law's picks (digest identity). Reasoning ADDED recorded
   text + one VOCABULARY FAILURE (bullet 1 above) — a failure mode
   the deterministic arm cannot have.
3. NEVER-SENT vs LOST: 0 hold_report rows live (nothing withheld);
   the dropped-beacon counts are uplink-cut-window HELLOs (reason
   'no_link_at_beacon_instant'). The one genuinely never-reached
   fact in this entry is the BATTERY NUMBER: computed by rover_b's
   context, never serialized (why-vocabulary miss) — a message
   never sent, not a message lost, and the ledgers say which.
4. REFUSALS THAT COST: la_fa/fixed_a NEVER (99 holds) vs la/fixed_a
   death — the rigid tasker made the refusal non-completing; the
   honesty the brief demands: the underlying physics (81.70 > 65)
   made THAT tasking unwinnable either way — the refusal changed
   the failure mode, not win-ability (no single message blamed for
   a state that was already impossible).
5. CLARIFICATIONS: zero ask rows live; the ask COST (95 vs 90 s) is
   unit-measured only; no clarification produced information on
   these maps (the coordinator has no gauge to answer with — by
   construction, the hidden channel).
6. PROTOCOL vs CONTENT: every byte figure here is serialized
   PAYLOAD size; the sim defines no framing/overhead model, so no
   on-wire estimate appears anywhere (brief section-5 honored by
   not inventing one).

