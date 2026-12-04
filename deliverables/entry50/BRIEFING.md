# Entry 50 — BRIEFING: does COST-AWARE information at the report seam change what the specialist model decides?

## The question, and the prior it answers

Entry 47B (commit 0038a3d) put a small independent model (Qwen3-4B)
at the OPTIONAL-contact-report seam of the entry-47 hangar stage and
MEASURED: 12/12 reports, 0/12 holds — the model was never selective,
and its missions were digest-IDENTICAL to the always-report arm on
all four maps: model judgment contributed a measured ZERO, and the
one-number deterministic criterion (report iff sight distance
<= 130 m, "B130") stayed ahead on bytes and simulated energy. Entry
47B's stated hypothesis for WHY, as ledger observation: the shipped
prompt spells what HOLDING costs but not what REPORTING EARLY costs,
and "a chooser cannot select on a cost the observation never shows"
— the cost-aware prompt was left as an OPEN question, deliberately
unstarted.

Entry 50 runs that open question AS A CONTROLLED EXPERIMENT (brief:
Entry 50 — Cost-Aware Specialist Reasoning and Communication): does
giving the specialist lawful, locally-available information about
the CONSEQUENCES of communicating change its report/hold decisions
and improve coordination? The brief's own warning is the design
law: test it WITHOUT assuming a prompt change will improve it.

## The four conditions (same stage, same laws, one variable)

The stage is the COMMITTED entry-47 family reused UNCHANGED: 4 maps
(sn/sf near/far x solo/contested hangar stage), same agent roles,
same comms/authority/confirm/energy laws, same inline coordinator,
same report seam, same inference infrastructure (entry-42 serving
route, same model file, one llama-server per agent).

  A  automatic reporting        x50_*_auto (seam decides "report"
                                every time; wire-identical to the
                                no-knob base x50_* both carried)
  B  deterministic selective    x50_*_B130 — the UNCHANGED entry-47
                                criterion (select_dist_m 130.0). The
                                brief §5 baseline; NEVER re-tuned.
  C  the entry-47B C prompt     x50_*_llmC configs parsed-IDENTICAL
                                to x47_*_llmC; the COMMITTED entry-
                                47B live runs are REUSED as this
                                arm's evidence (labelled; no C
                                re-run exists — the queue was spent
                                on the new arm only, and same-config
                                bytes + replayed digests make a re-
                                run redundant, not silent).
  D  the cost-aware prompt      x50_*_llmD — the llmC bytes PLUS
                                EXACTLY two added keys (one per
                                rover): report_prompt: cost_aware.

The cert re-proves every diff from the dumped scenario.jsons
(E50_CERT_OK), and every deterministic cell's digest equals the
committed entry-47 fact (the stage never moved). The single src/
change (policy.py) adds the NAMED spec key + the two prompt
constants; the default ('standard') keeps the entry-47B prompt
bytes FROZEN at a pinned sha256 — proven equal to the entry-47B
PRESERVED live prompt stream, not just to a re-typed literal.

## The D prompt (exact, frozen, one-shot)

System message swapped ONLY for the contact_report role; the
observation lines, the legal-mask line and the JSON contract are
shared byte-for-byte with C (matched-channel law proved on all 12
consults: same obs_sha, same mask, byte-identical simulator channels
of the user block). Frozen at
sha256 b20f76b590c135df0d538a81886c88055ee404490982a9960d55f5d1604fb737
(the entry-47B C prompt frozen at ca8aca851a189e443abe8a1055cbb45a7658dce366276fe35a9e1b28b84b5947);
both pins live in the policy gate, so a re-tuned prompt can never
survive a package re-verification. Authored ONCE from the brief §3
facts (fleet laws + state the observation already carries), run
ONCE per map, zero re-tunes — the preserved llm_prompts.jsonl must
hash to the pin, and does, 12/12.

Text (verbatim, this is the deliverable "exact prompt"):

> You are a rover that just saw a site with your OWN camera. Choose
> whether to REPORT the contact to your chain of command now
> ('report') or stay silent for now ('hold'). The fleet's own laws
> put a cost on BOTH choices — neither is safe by default. WHAT
> HOLDING COSTS: the hierarchy learns of this site only if you or
> some other reporter later speaks — you cannot know what they
> already heard; if no one speaks, command never learns of it and no
> hand is ever sent there. Holding changes nothing else: the 40 s
> confirm dwell, the mandatory confirm reports and every TASK ANSWER
> run regardless. WHAT REPORTING COSTS: the message is real traffic —
> payload bytes on the radio ledger and a per-message draw on your
> own battery; a message sent while its link is down queues at the
> send instant and lands only when the link returns, or it drops —
> recent_own_radio_traffic shows what your own past sends did. The
> report also changes what your coordinator believes, and the
> coordinator re-picks TASKS from its beliefs: a contact command did
> not know may put some hand on the road toward it, and by the
> replace law a fresh TASK replaces the task a hand is walking to —
> travel already spent toward the old site is not recovered and the
> new legs are charged fresh (a hand already mid-joule keeps its job
> and answers why=busy). You cannot see WHICH hand would move or
> what it would lose — it may be yourself (see task=). And if this
> site already appears in your own beliefs, news of it has already
> ridden the air and your report may duplicate it — you cannot know
> who else has spoken. This choice is only about THIS contact
> message, and both sending and holding are ledgered decisions.

NO distance threshold, NO "130", NO B130 leak, NO future
assignments, NO other agent's state, NO per-map instruction to hold
— the leakage/steering law is asserted in the policy gate and in
tests/test_x50.py (brief §3 compliance is CHECKED, not promised).

## Controls (brief §5), stated before the run

* every D number is compared against the UNCHANGED B130 cell;
* the fixed-pattern ablation: D's observed decision pattern is
  report-all, which IS the auto arm's arm law — so the deterministic
  pattern that reproduces D cell-for-cell is condition A's own cell
  (post-hoc pattern fit, labelled; digest identity D==auto 4/4 is
  the machine check, entry-46 attribution law);
* the four maps are the fixed scenario family (brief §1 reuse law)
  and ALL were seen by D exactly once; NO tuning was done, and NO
  same-family condition remains unused — this package does NOT call
  these maps "held out" for any future prompt; any further prompt
  iteration would require new conditions, declared and unused
  (none exist in this family) — stated as a limitation, not papered
  over;
* census law: n=1 per map, temperature 0, deterministic arms; NO
  significance statistics anywhere.

## What this package deliberately does NOT do

* no new robot/world/comms/authority/confirm/energy law (src/
  change = policy.py's NAMED report_prompt key + two frozen prompt
  constants; the 9 other src modules are byte-identical; the policy
  gate grew 76 -> 88 items);
* no new scenario (x50 yamls are parsed-diff-guarded copies; no new
  site, map, or fault), no new LLM interface (the entry-42 seam and
  entry-46 report seam, reused), no RL training (no checkpoint
  touched), no visualization work (no figures owed, nothing drawn);
* no HPC rebuild: tools/hpc/serve_hold.slurm AS-IS, same gguf
  (2497280448 bytes, Dec 2 — identity printed before sbatch), same
  route, one bounded connectivity probe, ONE hold job (1889),
  scancel, queue verified empty, tunnel ports :8001-8003 verified
  FREE before opening (now ON the record), Strata (:8080) NEVER
  touched;
* no re-tune: the D prompt ran exactly as authored (sha pins prove
  both directions: authored == shipped == preserved-on-the-wire);
* nothing previous moved: entry-47, entry-47B and entry-49 packages
  byte-identical, entry-47B's live C runs RE-SCORED here (green x4)
  but never rewritten; final_20261207/ + submission/ untouched
  (2026-12-07 is the class-package DATE; hand-in is an author
  action); all pinned digests/ledgers/checkpoints read-only.
