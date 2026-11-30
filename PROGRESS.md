# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-11-30, closing entry 39: THE CLASS SUBMISSION IS
PACKAGED AND THE LAST KNOWN DOCUMENT DEFECT IS FIXED. ZERO
training, ZERO scenarios, ZERO laws moved (the entry-38 phase
constraint holds: no new training/sim work until the next-phase
design is committed).

THE DEFECT ENTRY 39 FOUND — INSIDE THE SUBMITTED REPORT'S TABLE:
class_rl_report.md §5's three qlearn rows had rendered MALFORMED
since entry-34 authoring (a "NEVER×…" shorthand cell + TWO
label-less continuation rows). Verified against the committed
evaluation summary, the real shape is BIMODAL: seed 0 = 1/5 (only
stage b, 260 s); seed 1 = 0/5; seed 2 = 5/5 at 60/60/120/60/60,
stage-sum 360 — EXACTLY ppo's. The malformed shape OVERSTATED PPO
vs qlearn; the honest claim is cross-seed CONSISTENCY (3/3 at 360,
digest-stable), never the PEAK. Fixed VERBATIM with a §5 erratum,
a new qlearn bullet, §8 updated to the full spread — recorded in
appendices §13 and DESIGN §12.9.17, never silent.

THE 3–5 pp CALL, EXECUTED (open since the entry-38 audit): body
§1–§9 IS the submission — MEASURED 5 pages @ 11pt/1.0in letter
(weasyprint, the entry-38 renderer; count confirmed by poppler
pdfinfo independently; bound ASSERTED in the tool). Appendices
§10–§12 moved VERBATIM (numbering preserved) to deliverables/
class_rl_report_appendices.md — it also carries the moved
entry-35/36/37 reproduce menus (§9A), the entry-39 record (§13)
and entry 38's carried debts (§14). Body §5 gained a compact
entries-35–37 stress-test paragraph (g2's rule-NEVER-vs-PPO-200
transfer, the g5 polarity failure, ppo_bh's coin flip vs ppo_bc
4/4-and-tied-with-feas) so the 5-pp body carries the headline
research answers; §9's command block is now fenced (unfenced, the
"$"/"#" lines SQUASH and the "#" lines become HEADINGS in any real
renderer).

THE PACKAGE (submission/, ~2 MB): class_rl_report.pdf (the graded
report) + class_rl_report.md (source) + figures/ (the six class
PNGs) + ppo_b_hold_divert.mp4 + checkpoints/ppo_v1_s{0,1,2}
(.zip+.stats.json — the §5 headline models) + REPRODUCE.md (pins +
every command) + CHECKLIST.md (what to submit, what needs eyes,
what is cited-not-copied) + CHECKSUMS.sha256. Every copied byte
cmp-verified against its committed repo file; the 12 MB checkpoint
tree, 18 research figures and out/ evidence stay REPO-PATH cites —
nothing large duplicated.

CHECKS THIS ENTRY: E39_RENDER_OK (5 pages, two counters) at
close; the PDF text layer READ BACK — corrected rows + erratum
RENDER; PPO_TRAIN_CHECK_OK (20) re-run standalone
(out/e39_ppo_selfcheck.log); e1/e2 stage-CERTIFICATION tests
green; tag-residue scan clean over everything written (the §12.5
quoted tags intended); the render tool caught its OWN first bug
(a raw-byte page regex counts 0 pages in weasyprint-70 object
streams — fixed to pdfinfo). Full gate batteries ride entry 38's
committed logs — no src/isaac/tools-under-gate moved (one NEW
tool added: the renderer); GPU never touched; Strata untouched.

NEXT (the author's decision points — NOT pre-committed):
1. THE EYEBALL PASS + author verdict line (submission/CHECKLIST.md
   §4 + deliverables/submission_audit.md §5 procedure): the PDF
   render, the six package figures, the demo mp4 — nothing in the
   package needs a retrain, only eyes.
2. NEXT-PHASE GO/NO-GO (deliverables/next_phase_proposal.md; the
   entry-32 law: DESIGN committed BEFORE any run).
3. CARRIED DEBTS (declared, entry 38): seeds>n=3 + intervals for
   the (a)-verdict and feas parity; g5 POLARITY; the REFUSE-case
   gap (teach "nobody can pay" without pricing?); the Stage-B GPU
   debt; the 24 research figures' review IF appendices are ever
   submitted.
