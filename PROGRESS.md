# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-12-07, closing entry 47 (SELECTIVE COMMUNICATION MADE
DECISIONAL, DESIGN §12.15; deliverables/entry47/ committed on
research-improvements). NOTE THE DATE: 2026-12-07 is the day the
class-submission package (deliverables/final_20261207/, entry 44)
was named for. That package is COMPLETE and was NOT touched by
entry 47 (nor were the entry-45/46 packages); if it has not been
handed in, that hand-in is an author action, not a repo task.

WHAT IS VERIFIED COMPLETE (all CPU, all gate-proven):
- the x47 stage family (20 yamls): crash_t under a loader-verified
  hangar makes the OPTIONAL contact REPORT the only lawful path
  from "a hand knows" to "the fleet acts"; 4 maps x 4 arms x 2 runs
  = 32 grid cells (E47_GRID_OK; run-2 = digest-identity apparatus
  proof, labelled);
- arms A (no knob), auto (always report), B130 (report iff
  sight<=130 m), silent (negative control) — the report_policy
  seam went GENUINELY SELECTIVE (19 report / 17 hold decision rows;
  entry 46's "0 withholds" defect closed); the auto arm is
  wire-IDENTICAL to the shipped default (the seam costs zero);
- the deterministic ANSWER (CONCLUSIONS.md): a one-number local
  criterion, matched to the planted geometry (calibration confound
  stated), is never worse than unconditional reporting and is
  strictly better on both far maps (~760 fewer bytes, rover_a 0.0
  vs 5.5-6.6 Wh drive, survey closure 10-12 s earlier); on solo
  maps reporting buys the ONLY crash_t coverage (believed->tasked
  ->walking-resolved->walking-dwell CONFIRMED at 198.0/227.0); on
  contested maps the coordinator's replace law PRE-EMPTS the
  mid-walk task — the stack, not the communicator, prices the
  report; goal physics invariant at 290.0 s in 16/16 cells;
- observability: trace.md per cell (with an ASSERTION that a held
  report has zero wire), relay timeline into c2 (100.22 / 160.3 /
  200.3 — never latched: one lawful ground eye per hangar site),
  T1/T2 cost tables GENERATED and re-audited from raw ledgers
  (E47_AUDIT_OK).

THE ONE OPEN GAP (loud, not papered over): arm C (selective LLM)
has ZERO live evaluations — usu-hpc was "Network unreachable"
(TCP 22/4242) from 2026-12-03 into 2026-12-04 for >45 min of probes;
per the author's close-out the watcher was stopped; NO HPC job was
ever submitted (queue untouched), NO model substitution was made or
is permitted in that comparison. RESUME = one command once the
route is back:
    ssh -o BatchMode=yes usu-hpc 'squeue -u mgrajera'   # empty first
    E47_HOLD_MIN=75 bash tools/e47_hpc_llm.sh           # entry-42/46
    # route UNCHANGED, self-cleaning trap; then:
    python3 -I tools/e47_tables.py --llmrun out/e47run_x47_*_llmC
    # emits T3 (measured calls/tokens/latency) + T4 (fixed-pattern
    # ablation: is the pattern doing the work? — entry-46 expects yes)
Everything for it is BUILT: x47_*_llmC configs, tools/e47_run.py
(participation + isolation + replay-swap), the hold-route script,
the ablation wiring.

HUMAN VISUAL INSPECTION: nothing owed — no visual artifact ships in
entry 47.

WHAT DID NOT MOVE: every simulator law, all pinned digests/ledgers/
checkpoints, final_20261207/ + submission/ fallback, entry-45/46
packages; no new robots / MAPPO / QMIX / C2 protocols / RL training
/ Isaac infra; NO GPU used anywhere; Strata NEVER touched. Next
candidate when the author reviews (NOT started): the entry-47
follow-ups it exposes — a visibility-aware hover-chase seam
(crash_n<crash_s<crash_t name-order law), and the C arm on the
matched grid — but entry 48 is the author's call, and the class
hand-in comes first.
