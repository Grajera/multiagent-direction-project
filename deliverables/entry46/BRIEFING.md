# Entry 46 — Independent specialist intelligence and selective communication

## The question

Entry 45 closed with a hard fact: when the coordinator CAN see the
battery channel, blind RL and rule arms pick well; when it cannot, a
blind tasker walks a 65 Wh hand into an 81.70 Wh job and kills it —
10/10 seeds — while the hand that knows its own body stays silent
because the sim never gave it a voice. Entry 46 installs that voice:
can a specialist's OWN local information, exercised through its OWN
decision authority (accept / reject / ask / report / withhold),
change what the coordinator knows and does — and how much of any
gain belongs to the INFORMATION reaching the decision versus the
REASONING done on it?

## The stage (x46 family)

The e45 held-out SAR stage (downed-aircraft search; two competing
sites; a mid-mission belief arrival; uplink cut c2↔uav with store-
and-forward; 42 s stale vs 2 s fresh fixes) with ONE structural
change: **the coordinator's battery channel is dark** (hello_battery
FALSE — no HELLO carries a level). Packs live only in the owning
hand's gauge (Ctx.battery_left — no name argument: an agent
structurally cannot read another's pack). Three twins:
base (both hands 150 Wh), la (near hand 65), lb (far hand 65).
Bills (fixed control arms re-measured ON this hidden map): near
81.697 Wh, far 87.663 Wh — within 0.003 Wh of e45's benchmark
values: darkening the channel moved no physics. 65 Wh packs sit
16.7 / 22.7 Wh under their bills — never borderline.

The family is generated from the e45 bytes by tools/e46_build.py;
tools/e46_cert.py re-proves the flat VALUE diff of every map every
run (the e45 phantom-config law). The _fa trio and the *_llmB/_llmC
chain add ONE knob set each — the whole B-vs-C contrast is the
11-key report_policy diff in the YAML, nothing else.

## The architectures (brief §4 mapping)

* **A — centralized coordinator, deterministic specialists,
  automatic reporting**: inline/rule tasker + `feas_answer` executor
  seam on the rovers (the hand rejects by priced bill, and the
  energy-reject ANSWER carries its gauge AUTOMATICALLY — knob
  absence is the record). Plus the frozen blind PPO family (10
  training seeds, read-only checkpoints, nothing retrained) and the
  fixed_a/fixed_b choice brackets.
* **B — independent specialist LLM reasoning, automatic
  reporting**: same seam, arm = llm (Qwen3-4B-Instruct-2507-Q4, one
  llama-server instance per agent: :8002 rover_a, :8003 rover_b),
  NO report_policy → the energy-reject disclosure stays automatic.
* **C — independent specialist LLM reasoning, selective
  reporting**: B + report_policy (the hand CHOOSES contact-report
  send/hold and battery-disclosure state/withhold; every not-send
  rows a hold_report decision).
* The llm coordinator arm (x46_lb_llmBt): uav task_policy
  {name: llm} @ :8001 — the ONLY arm that may see `rejected_whys`
  (the §12.9.3 field-exact observation law: the key rides llm-kind
  taskers only; the PPO vector is bit-identical with it present,
  gate-proven).

Mission conditions, sensing, capabilities, authority, confirm law
(two_agents), fault windows and draws are IDENTICAL across all
families — the twin gate proves it per run. Mandatory safety/
authority comms (TASK/ANSWER handshake, CONFIRM reports, HELLO
beacons, relays) are never inside any LLM mask.

## LLM serving (entry-42 route, reused unchanged)

Slurm hold job 1853 on adrian (RTX 5090): three independent
llama-server instances (Qwen3-4B-Instruct-2507-Q4), healthy lines +
runtime nvidia-smi evidence committed (evidence/
e46_hpc_hold_1853_evidence.txt); sim ran LOCALLY through the proven
ssh -J tunnel (login cannot reach compute ports — the audit law).
Job released by scancel (queue verified empty; 12.5 GiB GPU handed
back). Inference energy is host-side and NEVER enters any sim
battery; no per-call power telemetry exists, so no measured
hardware Wh is claimed anywhere.

## Declared hypotheticals (inherited, unchanged)

The 80 Wh debris-clearing cost over 40 s is an ASSUMED 7200 W
parameter — a hypothesis, not a measurement. The 40 s confirmation
dwell is declared, not measured. The 65/150 Wh pack levels ride the
E2_DRAWS certified levels. The sim's energy model was NOT touched
(0 src energy-law edits; the seam only PRICES its own bill).

## What this entry proves / does not

PROVES (per RESULT tables): the physics-only death cells re-derive
exactly under the hidden channel; the executor seam converts every
such cell (rule arm on lb, blind-ppo census on la, fixed arms) into
survival — usually into completion; a model arm can execute the
same refusal through genuinely independent inference (21 live calls,
0 fallbacks, replay-verified offline); and the ENTRY'S OWN
negative results: the llm's rejection reached the wire labeled
"judgment" so the Wh was NEVER on air in any llm mission; ask/QUERY
was never chosen live; withhold was never chosen live; a rigid
tasker turns the saved hand into a never-completing mission.

DOES NOT claim: any statistical superiority (n=1 live per llm cell;
ppo cells are a deterministic census); any gain caused by model
REASONING (the mission-outcome gain is already present in the
deterministic ablation — §9 attribution below); uav/C2 guidance
seeking (no seam wired — the coordinator proceeds under delegated
authority; documented boundary).
