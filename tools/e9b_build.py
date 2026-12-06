#!/usr/bin/env python3
"""e9b_build.py — build the ECE 5510 final presentation (Asset 9B).

Twelve slides, the seven APPROVED figures used as-is (never re-rendered), one
embedded video (the 8W Rover A hover-follow recording, copied byte-identical),
speaker notes on every slide. Every number on a slide or in notes is copied
verbatim from a committed package; sources are listed in deck_sources.md and
checked by tools/e9b_certify.py.

Output: deliverables/presentation_assets/ECE5510_Presentation.pptx
Run:    .venv-pptx/bin/python -I tools/e9b_build.py   ->  E9B_BUILD_OK
"""
import hashlib
import os

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def A(*p):
    return os.path.join(ROOT, "deliverables", "presentation_assets", *p)


# identity palette — same hues as approved Assets 1-7
NAVY = RGBColor(0x00, 0x2F, 0x6C)     # Aggie Blue (USU Pantone 294C)
INK = RGBColor(0x14, 0x21, 0x2B)
GRAY = RGBColor(0x4A, 0x55, 0x60)
LGRAY = RGBColor(0x7A, 0x88, 0x96)
LINE = RGBColor(0xD3, 0xDA, 0xE1)
PALE = RGBColor(0xEE, 0xF2, 0xF6)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "Calibri"

FIGS = {
    "map": A("mission_map", "sar_mission_map.png"),
    "arch": A("architecture", "architecture.png"),
    "train": A("ppo_training", "ppo_training_slide.png"),
    "tl": A("ppo_timeline", "ppo_vs_rule_timeline.png"),
    "batt": A("battery_generalization", "ppo_battery_generalization.png"),
    "llm": A("llm_results", "llm_results.png"),
    "auth": A("authority", "authority_comparison.png"),
}
VIDEO = A("video", "rover_a_hover_follow_world_v1.mp4")
POSTER = A("video", "rover_a_hover_follow_world_v1_still.png")
OUT = A("ECE5510_Presentation.pptx")

from PIL import Image

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def slide():
    return prs.slides.add_slide(BLANK)


def rect(s, x, y, w, h, fill, line=None):
    sp = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y),
                            Inches(w), Inches(h))
    sp.fill.solid()
    sp.fill.fore_color.rgb = fill
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line
        sp.line.width = Pt(0.75)
    sp.shadow.inherit = False
    return sp


def card(s, x, y, w, h):
    sp = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y),
                            Inches(w), Inches(h))
    sp.fill.solid()
    sp.fill.fore_color.rgb = PALE
    sp.line.color.rgb = LINE
    sp.line.width = Pt(1.0)
    sp.shadow.inherit = False
    sp.text_frame.word_wrap = True
    return sp


def tbox(s, x, y, w, h, valign=None):
    bx = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = bx.text_frame
    tf.word_wrap = True
    if valign:
        tf.vertical_anchor = valign
    return tf


def para(tf, txt, size=16, color=INK, bold=False, first=False,
         align=PP_ALIGN.LEFT, after=6, ls=1.06, italic=False):
    p = tf.paragraphs[0] if first and not tf.paragraphs[0].runs else tf.add_paragraph()
    p.alignment = align
    p.space_after = Pt(after)
    p.line_spacing = ls
    r = p.add_run()
    r.text = txt
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.color.rgb = color
    r.font.bold = bold
    r.font.italic = italic
    return p


def bullets(tf, lines, size=15, color=INK, after=8):
    for i, ln in enumerate(lines):
        para(tf, "•  " + ln, size=size, color=color, first=(i == 0), after=after)


def head(s, title, eyebrow=None, n=None):
    if eyebrow:
        tf = tbox(s, 0.62, 0.20, 12.1, 0.34)
        para(tf, eyebrow.upper(), size=12, color=LGRAY, bold=True, first=True)
    tf = tbox(s, 0.62, 0.50, 12.1, 0.80)
    para(tf, title, size=29, color=NAVY, bold=True, first=True)
    rect(s, 0.62, 1.32, 2.20, 0.030, NAVY)
    # footer
    tf = tbox(s, 0.62, 7.05, 8.0, 0.3)
    para(tf, "ECE 5510 · Hierarchical Multi-Agent Autonomy for SAR · December 2026",
         size=9, color=LGRAY, first=True)
    if n is not None:
        tf = tbox(s, 12.35, 7.05, 0.62, 0.3)
        para(tf, str(n), size=10, color=LGRAY, first=True, align=PP_ALIGN.RIGHT)


def fitpic(s, path, bx, by, bw, bh, center=True):
    """place picture scaled to fit (bx,by,bw,bh) inches, preserving aspect."""
    iw, ih = Image.open(path).size
    ar = iw / ih
    w = bw
    h = w / ar
    if h > bh:
        h = bh
        w = h * ar
    x = bx + (bw - w) / 2 if center else bx
    y = by + (bh - h) / 2 if center else by
    s.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    return x, y, w, h


def caption(s, txt, x=0.62, y=6.52, w=12.1):
    tf = tbox(s, x, y, w, 0.34)
    para(tf, txt, size=11, color=GRAY, italic=True, first=True)


def notes(s, txt):
    s.notes_slide.notes_text_frame.text = txt


# ============================ SLIDE 1 — title ============================
s = slide()
rect(s, 0, 0, 13.333, 0.16, NAVY)
tf = tbox(s, 0.9, 1.90, 11.5, 0.4)
para(tf, "ECE 5510 · REINFORCEMENT LEARNING · FINAL PRESENTATION · DECEMBER 2026",
     size=13, color=LGRAY, bold=True, first=True)
tf = tbox(s, 0.9, 2.35, 11.6, 1.9)
para(tf, "Hierarchical Multi-Agent Autonomy for Search and Rescue",
     size=40, color=NAVY, bold=True, first=True, after=10)
para(tf, "What a trained PPO policy controls — and what it doesn't — "
         "under fixed authority and unreliable communications",
     size=19, color=INK)
rect(s, 0.9, 4.85, 2.2, 0.035, NAVY)
tf = tbox(s, 0.9, 5.05, 11.5, 1.2)
para(tf, "Michael Grajera · Utah State University", size=15, color=INK, first=True, after=10)
para(tf, "All results come from a deterministic, ledger-audited research simulator. "
         "No physical robots, no live control, no hardware validation.",
     size=12, color=GRAY)
notes(s, "Framing for the whole talk: this is a simulation research project, not a robotics "
         "field study. The RL core is one PPO policy that decides WHICH robot the UAV tasks to "
         "WHICH site. Every number I present lives in a committed ledger that the simulator "
         "itself re-scores, so I can be exact about where learning helped, where a one-number "
         "rule was better, and where an LLM did nothing measurable. Pacing: about a minute per "
         "slide; the clip on slide 8 runs 2.5 s.")

# ================= SLIDE 2 — mission + constraints =================
s = slide()
head(s, "The mission and its constraints", "experiment setting — flat-grid stage rl_coord_b", 2)
fitpic(s, FIGS["map"], 5.55, 1.55, 7.15, 4.85)
tf = tbox(s, 0.62, 1.70, 4.75, 4.7)
bullets(tf, [
    "Locate + confirm a crash site within a 300 s simulated clock",
    "Confirm = one camera held over the site for a continuous 40 s",
    "UAV: the only agent that may task; rovers: the hands, priced in Wh",
    "One debris push bills 80 Wh over 40 s (declared 7200 W assumption)",
    "Nearest hand ≠ right hand: Rover A is 265 m out and unarmed for the push",
], size=15)
caption(s, "Figure 1 — stage rl_coord_b (flat test grid): spawns, sites, declared capabilities.")
notes(s, "Methodology: positions, specializations and declared capabilities are read from the "
         "committed scenario and run dumps (scenario rl_coord, variant b) — the same stage the "
         "mission-map asset cites. The 40 s confirmation dwell and the 80 Wh / 40 s debris push "
         "(implying 7200 W) are declared simulator parameters, assumed rather than measured; the "
         "study probes them but does not validate them. Note the geometry: Rover B spawns exactly "
         "on crash_y while Rover A is 265 m away and declares push_debris without carrying a push "
         "lane — 'unarmed'. That mismatch drives the main experiment on slide 6. The c2 station "
         "and radio-range circles are declared but not drawn.")

# ================= SLIDE 3 — authority =================
s = slide()
head(s, "Who is allowed to decide", "authority is simulator law, not convention", 3)
fitpic(s, FIGS["arch"], 6.35, 1.55, 6.35, 4.85)
tf = tbox(s, 0.62, 1.70, 5.55, 4.7)
bullets(tf, [
    "Authority is per decision class, set in the scenario, enforced by the sim",
    "C2: mission goal + confirm acceptance — never delegable",
    "UAV: tasking (assignment) + relay; holds the fleet's beliefs",
    "Rovers act on an order or a named grant: klass, sites, time window",
    "A grant can never exceed the issuer's own authority",
    "Unlawful acts are refused at runtime, then re-scored offline",
], size=15)
caption(s, "Figure 2 — hierarchy, authority classes, and where policy arms plug in.")
notes(s, "Methodology: the authority map (who owns each decision class) is declared per scenario "
         "and enforced at three points — runtime refusal rows, an offline re-scoring of every "
         "task/answer/confirm row from the dump, and tests that forge tampered ledgers and watch "
         "the checker refuse them. Delegation is a second capability the act point consults: named "
         "records with exactly six keys (id, agent, issuer, klass, sites, window), where only "
         "assignment and work_action are delegable — goal and confirm acceptance stay with C2 in "
         "every experiment. Nothing on this slide is a proposal; this is shipped law used by every "
         "entry in the project.")

# ============ SLIDE 4 — PPO formulation (what it controls) ============
s = slide()
head(s, "PPO: what the trained policy actually controls", "the RL core — one decision, exactly", 4)
tf = tbox(s, 0.62, 1.50, 12.1, 0.62)
para(tf, "At each UAV tasking consult: task one candidate hand→site pair, or wait. "
         "Navigation, motion, dwell, and confirmation are simulator laws — never the policy.",
     size=16, color=INK, bold=True, first=True)
cw = 3.86
for i, (t, body) in enumerate([
    ("OBSERVATION",
     "Only the UAV's lawful fields: candidates with grade, fix age, distances, "
     "capability, ban flags. Rover battery is hidden by construction in the blind "
     "family — a hidden key provably changes zero vector entries."),
    ("LEGAL ACTIONS",
     "wait | task candidate i (at most 2 candidates). The legal mask is enforced at "
     "sampling (action_masks) AND at execution (choose() raises on illegal)."),
    ("REWARD (one law, all arms)",
     "−0.02 per second · −0.02 per Wh · −0.05 per non-beacon send · "
     "±10 terminal. Constants are pinned equal across Q-learning, SARSA and PPO, "
     "so comparisons never re-price the task."),
]):
    c = card(s, 0.62 + i * (cw + 0.26), 2.40, cw, 3.15)
    tf = c.text_frame
    para(tf, t, size=15, color=NAVY, bold=True, first=True, after=8)
    para(tf, body, size=13, color=INK, after=0, ls=1.12)
tf = tbox(s, 0.62, 5.85, 12.1, 0.4)
para(tf, "Episodes hold only 2.5–3.7 such decisions — which is why the delayed-credit "
         "(γ/λ) ablation was digest-identical: a null, reported as such.",
     size=13, color=GRAY, first=True, italic=True)
notes(s, "Methodology: the PPO wrapper is anti-wrapper-proven — replaying a scripted action "
         "sequence through the env yields a six-ledger digest byte-identical to the synchronous "
         "run, and step rewards sum to the ledger return to 1e-6. The observation is the lawful "
         "field set the scenario grants the UAV; the battery being absent is a constructed law "
         "(checked by a hidden-key invariance gate), and it explains the failures on slide 7 by "
         "design. γ = 1.0, λ = 0.95: the γ/0.99 and λ/1.00 ablations came out "
         "digest-identical on every stage — episodes are so short that horizon was not the "
         "binding issue. All-wait fails at the clock and scores strictly worse (−16.1 vs +8.1, "
         "pinned), so 'do nothing' is not a learned escape hatch.")

# ================= SLIDE 5 — training =================
s = slide()
head(s, "Training: it learned — and the diagnostics say how far", "10 seeds · MaskablePPO · CPU-only", 5)
fitpic(s, FIGS["train"], 0.62, 1.55, 8.15, 4.85)
tf = tbox(s, 9.00, 1.75, 3.70, 4.7)
bullets(tf, [
    "6,144-decision budget per seed (~22–28 min, CPU)",
    "Episode return improved on 10/10 seeds (≈6.6–7.6 → ≈8.7)",
    "approx-KL ≤ 0.008 · clip fraction ≤ 3.4% · entropy 1.0 → 0.3 nats",
    "No critic claim: explained variance ends negative on all 10 seeds",
    "Untrained control also succeeds — learning bought TIME, not feasibility",
], size=14)
caption(s, "Figure 3 — raw SB3 logger snapshots, all 10 seeds; no smoothing or added points.")
notes(s, "Methodology: Stable-Baselines3 2.9.2 MaskablePPO, MLP [64,64], n_steps 256, batch 64, "
         "4 epochs, clip 0.2, lr 3e-4, VecNormalize on (stats exported as plain JSON and re-applied "
         "arithmetically at eval, so trained policies replay byte-identically through the shipped "
         "loader). The figure is drawn from the committed diagnostics CSVs — sha-verified inside "
         "the class package — and where a metric column is empty on the first logged snapshot the "
         "technical backup version says so. Sign note: the slide's entropy is −train/entropy_loss, "
         "SB3's logged negation. The negative explained variance is kept LOUD: with near-deterministic "
         "training returns the usual critic diagnostics stop meaning what they usually mean. The "
         "ppo_init control (same architecture, zero episodes) is also 5/5 successful but +320 s over "
         "the grid — on these stages success was never the gift; speed was.")

# ============ SLIDE 6 — flat-grid PPO vs rule experiment ============
s = slide()
head(s, "Flat-grid experiment: PPO vs rule-based tasking", "the central RL result — stage rl_coord_b and held-out stages", 6)
tf = tbox(s, 9.60, 1.62, 3.15, 1.3)
para(tf, "60 vs 80 s", size=33, color=NAVY, bold=True, first=True, align=PP_ALIGN.CENTER, after=2)
para(tf, "PPO vs rule, stage b", size=12, color=GRAY, align=PP_ALIGN.CENTER)
tf = tbox(s, 9.60, 3.05, 3.15, 3.3)
bullets(tf, [
    "−20 s at every stage, held-outs included; −20.0 s at 10/10 seeds",
    "Ledgers identical until t = 12 s — the assignment is the only divergence",
    "Speed is not free: 82.4 vs 36.4 Wh, ~100× slower per decision",
], size=14)
fitpic(s, FIGS["tl"], 0.62, 1.55, 8.75, 4.85)
caption(s, "Figure 4 — stage-b ledgers, decision by decision: rule_based vs ppo_0 (ppo_v1_s0 checkpoint).",
        x=0.62, y=6.60, w=8.9)
notes(s, "Methodology: entries 34–40 — 20 arms × 5 stages (a/b/c trained, h1/h2 held-out) "
         "× 2 identical runs, five check gates green on every row; eval replicates are "
         "byte-identical re-verifications, not extra samples. The stage-b anatomy: the rule tasker "
         "sends the nearest hand (265 m away, unarmed for the debris task) → reject + re-task; "
         "PPO tasks the armed hand already on the site → 60 s vs 80 s. Causal honesty: the reject "
         "round-trip is NOT the source of the 20 s — the gap is the walk-into-view plus the 40 s "
         "dwell. The 10-seed number is a census of training seeds with a pre-declared exact sign "
         "test (p = 0.00195), not sampling inference. Counter-controls kept: a hand-set parallel law "
         "falls into a 270 s trap at stage b, a random-legal arm wins individual stages, Q-learning "
         "is bimodal (0/5, 1/5, 5/5) with a measured divergence mechanism, and on the stress stage "
         "g5 four of ten PPO seeds pay the 270 s habit — the claim is consistency-within-family, "
         "never invincibility.")

# ===== SLIDE 7 — transfer: battery (entry 45) + world_v1 (entry 8L) =====
s = slide()
head(s, "Transfer: unseen maps — battery lesson and real terrain", "two separate transfer findings, kept separate", 7)
fitpic(s, FIGS["batt"], 0.62, 1.50, 5.85, 3.60)
tf = tbox(s, 0.62, 5.15, 5.85, 1.4)
bullets(tf, [
    "Blind PPO: 30/30 picks battery-invariant → 0/10 when Rover A's pack is 65 Wh",
    "Battery-conditioned PPO flips to the feasible hand: 10/10 (census, entry 45)",
], size=13)
rows = [
    ("", "Flat grid, rl_coord_b\n(entries 34–40)", "world_v1, rl_coord_b_w1\n(entry 8L)"),
    ("Mission time", "PPO 60 vs rule 80 s", "PPO 60 vs rule 60 s — tie"),
    ("Rover travel", "PPO tasks the armed hand\nalready on site", "PPO rovers 0.00 m;\nrule 264.8 + 408.5 m"),
    ("Simulated energy", "82.4 vs 36.4 Wh\n(PPO pays more)", "17.81 vs 105.65 Wh\n(PPO pays less)"),
    ("Basis", "census: 10 training seeds,\n2 held-out stages", "1 run per arm — single\nmatched condition"),
]
tbl_shape = s.shapes.add_table(5, 3, Inches(6.80), Inches(1.62), Inches(5.90), Inches(4.30))
tbl = tbl_shape.table
tbl.columns[0].width = Inches(1.55)
tbl.columns[1].width = Inches(2.15)
tbl.columns[2].width = Inches(2.20)
for ri, row in enumerate(rows):
    for ci, txt in enumerate(row):
        cell = tbl.cell(ri, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY if ri == 0 else (WHITE if ri % 2 else PALE)
        tfc = cell.text_frame
        tfc.word_wrap = True
        for j, ln in enumerate(txt.split("\n")):
            para(tfc, ln, size=11.5 if ri else 12,
                 color=WHITE if ri == 0 else (NAVY if ci == 0 else INK),
                 bold=(ri == 0 or ci == 0), first=(j == 0), after=1)
tf = tbox(s, 6.80, 6.10, 5.90, 0.45)
para(tf, "Same mission and distances; world_v1 changes only terrain + occlusion.",
     size=13, color=GRAY, first=True, italic=True)
caption(s, "Figure 5 — battery generalization census, 10 seeds per map (entry 45, e45 twins).",
        x=0.62, y=6.58, w=5.85)
notes(s, "Left (entry 45): the e45 SAR family and two one-knob twins (Rover A or Rover B pack "
         "65 Wh). Blind frozen checkpoints pick Rover A in 30/30 cells — battery-invariant by "
         "construction — and on the la twin all ten seeds end in a battery-depletion shutdown "
         "(ledgered at 64.14/80 Wh). Battery-conditioned checkpoints, trained on the battery "
         "crossover family elsewhere, flip to the feasible hand 10/10 on these unseen maps; the "
         "twins reuse the pack levels that family trained on, so this is transfer of the battery "
         "LESSON to a new map, not to unseen battery values, and the parent-map pick splits 4/6. "
         "Right (entry 8L): stage rl_coord_b_w1 keeps mission, fleet, authority, confirm law and "
         "checkpoint byte-comparable and moves the footprint onto the shipped world_v1 terrain "
         "heightfield + 778-box occluder cache, rigidly translated so every planned distance is "
         "bit-identical; only terrain and occlusion change (a scan proved every needed LOS leg "
         "clear at the chosen offset). Result: both arms close at 60.0 s via the UAV's own "
         "confirmation at t = 52.0 — the rule arm's rovers still walk 673 m total (264.8 + 408.5) "
         "while the PPO arm's rovers never move (0.00 m); simulated energy 17.81 vs 105.65 Wh. "
         "This is ONE matched condition — never quotable as 'the stage-b result', and no "
         "statistical claim is made from it.")

# ============ SLIDE 8 — 3D footage (hover-follow video) ============
s = slide()
head(s, "3D simulation footage: recorded rover movement", "isaac-rendered playback — world_v1 map stage", 8)
try:
    s.shapes.add_movie(VIDEO, Inches(2.80), Inches(1.55), Inches(7.73), Inches(4.35),
                       poster_frame_image=POSTER, mime_type="video/mp4")
except Exception:  # pptx without movie support -> keep deck presentable with a still
    s.shapes.add_picture(POSTER, Inches(2.80), Inches(1.55), Inches(7.73), Inches(4.35))
c = card(s, 2.80, 6.02, 7.73, 0.78)
tf = c.text_frame
tf.word_wrap = True
para(tf, "world_v1 map stage · RULE-BASED arm — Rover A walking · recorded hover-follow, "
         "sim t 39.3–45.3 s", size=13, color=NAVY, bold=True, first=True, after=3,
     align=PP_ALIGN.CENTER)
para(tf, "Not PPO navigation; not live control. In the PPO arm the rovers never move (0.00 m) — "
         "there is no rover movement to show for it.", size=11.5, color=GRAY,
     align=PP_ALIGN.CENTER, after=0)
notes(s, "What this clip is: the shipped hover-follow camera law (follow_law) filmed Rover A "
         "during the rule_based arm's recorded walk on the world_v1 transfer stage (scenario "
         "rl_coord_b_w1). The recording is a single continuous track — 25/25 ticks passed all "
         "six shipped camera checks, and a failing tick refuses the recording; interval exactly "
         "[39.3, 45.3] s of simulated time, 2.5 s of video at 10 fps. The burned HUD on every "
         "frame is the replay law's own text: 'PLAYBACK — isaac-rendered replay of RECORDED "
         "decisions (NOT live control) | engine: Rule-Based Baseline', plus 'HOVER-FOLLOW — "
         "rover_a' and the per-frame sim time — the label is inside the pixels, not on the slide. "
         "Decisions were made headless before any frame was rendered (LEVEL-2 playback); closed-loop "
         "Isaac control is not built. If the embedded video will not play, the same frame is saved "
         "as rover_a_hover_follow_world_v1_still.png and the video as "
         "rover_a_hover_follow_world_v1.mp4 (byte-identical copy of the recording's own video.mp4).")

# ============ SLIDE 9 — LLM findings ============
s = slide()
head(s, "LLM coordination: what the live model actually did", "live inference · measured against deterministic baselines", 9)
fitpic(s, FIGS["llm"], 5.95, 1.55, 6.75, 4.85)
tf = tbox(s, 0.62, 1.68, 5.15, 4.85)
bullets(tf, [
    "Live inference ran: one Qwen3-4B server per agent on HPC GPU, temp 0",
    "Entry 46 first live run: 21 calls, 0 fallbacks — the infrastructure works",
    "Report seam (entry 47B): 12/12 REPORT, 0 holds — missions digest-identical to the "
    "always-report arm on all 4 maps → model judgment: measured zero",
    "The deterministic 130 m rule was the selective one: 5/12 holds, fewer bytes, "
    "one avoided 5.96 Wh walk",
    "Cost-aware prompt (entry 50): 0/12 decisions changed, +56% prompt tokens",
], size=13.5)
caption(s, "Figure 6 — entries 42, 47B, 50: arm-by-arm decision counts from raw ledgers.",
        x=5.95, y=6.58, w=6.75)
notes(s, "Architecture: three decision seams — the UAV's tasking seam, a camera rover's report "
         "seam, a work rover's task-answer seam. llama.cpp llama-server (Qwen3-4B-Instruct-2507, "
         "Q4_K_M), one server process per agent on an HPC RTX 5090, temperature 0. C2 has no LLM "
         "arm. Findings, at their measured size: entry 46 (7 live missions, 21 calls, 0 fallbacks) "
         "showed a rover's refusal at the answer seam converting a mission death into a completion "
         "— but a deterministic ablation reproduces the outcome exactly, so the win belongs to "
         "the seam plus shipped retry/ban law, not to model reasoning. Entry 47B: the live model "
         "reported at every one of 12 consults, zero holds, and its missions are digest-identical "
         "(byte-level) to a dumb always-report arm on all four maps. Entry 50 rewrote the prompt to "
         "be cost-aware: zero of 12 decisions changed, +56% prompt tokens, latency up, confidence "
         "flattened to a uniform 0.95. The deterministic 130 m threshold rule held 5/12 and was "
         "strictly cheaper — but that threshold was author-calibrated to the planted site pair, "
         "a confound stated in the package. Decision-opportunity sets differ between arms (a held "
         "report deletes a later sighting), so the counts are each arm's own census, not paired "
         "identical decisions — the figure says so on it. No significance statistics exist "
         "anywhere in this family: one run per map, temperature 0.")

# ====== SLIDE 10 — hybrid (prelim) vs deterministic authority ======
s = slide()
head(s, "Authority under unreliable communications", "two different experiments — different evidence levels", 10)
c = card(s, 0.62, 1.55, 6.05, 1.42)
tf = c.text_frame
para(tf, "PRELIMINARY — hybrid PPO + LLM (entry 42, ONE run)", size=13, color=NAVY,
     bold=True, first=True, after=4)
para(tf, "PPO proposes the tasking; the LLM may override above confidence 0.85. "
         "One recorded override (fresher fix) → 250 vs 290 s. A pipeline + arbitration "
         "proof, not a result.", size=12, color=INK, after=0)
tf = tbox(s, 0.62, 3.15, 6.05, 3.3)
para(tf, "DETERMINISTIC AUTHORITY GRID (entries 48–49) — rule-based policies, NOT RL:",
     size=13, color=NAVY, bold=True, first=True, after=8)
bullets(tf, [
    "Declared C2–UAV cut: centralized 200 s beats delegated 290 s — surviving "
    "links decide, not autonomy",
    "Bounded named grants: 150 s — fastest in the grid; paid 306 dropped messages "
    "(bytes stayed flat) and the 80 Wh shove moved hands",
    "Unbounded rover leeway (entry 48): mission UNMET",
    "Refuse-at-joule vs revoke-on-unseat: which is cheaper is topology-situated",
], size=13.5)
fitpic(s, FIGS["auth"], 6.90, 1.75, 5.80, 4.40)
caption(s, "Figure 7 — deep-outage condition e: goal_met 200 / 290 / 150 s; dropped messages "
           "16 / 26 / 306.", x=6.90, y=6.35, w=5.80)
notes(s, "Separation matters here. The hybrid box is entry 42: a single run per arm on one "
         "scenario — rule and PPO arms closed at 290 s (their physics byte-identical; PPO "
         "consulted twice and picked what the rule picks), the LLM and hybrid arms at 250 s, with "
         "exactly one recorded override at t = 92 s (stated confidence 0.85, reason: fix freshness). "
         "Server-stated latency: p50 140/295/445 ms for 1/2/3 concurrent servers. That is plumbing "
         "evidence, not performance evidence. The figure and bars are entries 48–49: fully "
         "deterministic authority configurations — zero learned and zero LLM decisions anywhere "
         "in those cells; calling them RL would be false. One single-variable chain: A centralized "
         "→ B delegated tier map → C = B byte-identical plus three named grant records; only "
         "the records move. C's clock: Rover A self-tasks at t = 1 s on the grant, shovels, keeps "
         "the eyes, and confirms at 89 s; C2 latches at 150 s. The 306 drops come from the granted "
         "watch parking an antenna inside the hangar radio shadow — geometry, not extra traffic "
         "(non-HELLO bytes stayed flat at 2,210 vs 2,241). Entry 48's counterpart: with UNBOUNDED "
         "leeway the same stage ends UNMET. One run per cell, zero seeds.")

# ============ SLIDE 11 — lessons / limits / questions ============
s = slide()
head(s, "Lessons, limitations, and open questions", "what the evidence supports — and what it does not", 11)
cw = 3.86
for i, (t, lines) in enumerate([
    ("LESSONS", [
        "Structure carries the wins: information laws, decision seams, authority maps",
        "Learning bought time + consistency — not energy, not peak speed",
        "A resource is read only when the objective must read it (visibility alone: zero change)",
    ]),
    ("LIMITS", [
        "Hand-built stages are a benchmark, not a distribution",
        "n = 1 per cell except the 10-seed PPO censuses; deterministic runs; no sampling inference",
        "Declared physics; simulated energy; footage is playback, not control",
    ]),
    ("OPEN QUESTIONS", [
        "What does learning buy over a readable one-line rule?",
        "Can a communicator choose on a usable local consequence signal?",
        "Can training learn to refuse the infeasible task? (0/10 at the both-unaffordable cell)",
    ]),
]):
    c = card(s, 0.62 + i * (cw + 0.26), 1.60, cw, 4.55)
    tf = c.text_frame
    para(tf, t, size=15, color=NAVY, bold=True, first=True, after=10)
    bullets(tf, lines, size=13, after=10)
tf = tbox(s, 0.62, 6.35, 12.1, 0.4)
para(tf, "Negative results are kept beside the wins: memorized energy thresholds, transferred "
         "wrong habits, an always-report model prior, and a hand-set rule that ties PPO's picks.",
     size=12.5, color=GRAY, first=True, italic=True)
notes(s, "This is the slide to defend in a committee. The pattern across seventeen stage families, "
         "three learner families and seven live LLM missions: measurable wins came from the "
         "instrument and the laws — lawful information, authority structure, decision seams — "
         "and the learned components added time and cross-seed consistency where the rule is not "
         "writable in one line. The failures are equally specific and equally on the record: a "
         "battery threshold memorized at the training bill breaks when the bill moves (0/10 "
         "trap-clean at e100); the g5 polarity inversion transfers a wrong habit (4/10 seeds pay "
         "270 s); battery visibility without decision-dependence changed nothing (18/18 "
         "digest-identical); nobody learned to hold when nobody can pay. Limits stated as in the "
         "packages: determinism gives re-verification, not sampling; the 130 m rule was "
         "author-calibrated; energy is a draw-law model; the 80 Wh / 7200 W push and 40 s dwell "
         "are declared assumptions that were probed, not validated.")

# =================== SLIDE 12 — conclusions + next ===================
s = slide()
head(s, "Conclusions — back to the research question", None, 12)
b = rect(s, 0.62, 1.50, 12.10, 1.02, NAVY)
tf = b.text_frame
tf.word_wrap = True
tf.margin_left = Inches(0.18)
tf.margin_right = Inches(0.18)
para(tf, "How do autonomous teams coordinate, delegate tasks, and exercise bounded authority "
         "when communication with higher-level command is unreliable?", size=17, color=WHITE,
     bold=True, first=True, align=PP_ALIGN.CENTER)
tf = tbox(s, 0.62, 2.85, 6.75, 3.5)
bullets(tf, [
    "Link topology — not autonomy level — decides what delegation is worth under a cut",
    "Bounded, named grants beat both shipped extremes in the tested deep-outage conditions "
    "(150 s vs 200/290)",
    "Within lawful bounds, PPO improves assignment timing: −20 s at every flat-grid stage "
    "(10/10 seed census)",
    "LLM agents run reliably but added measured zero over fixed reporting patterns",
    "The instrument — digest-pinned, ledger-audited, tamper-tested — is the load-bearing "
    "artifact",
], size=14)
c = card(s, 7.65, 2.85, 5.05, 3.55)
tf = c.text_frame
para(tf, "NEXT PHD STEPS — PROPOSED, NOT YET RUN", size=13, color=NAVY, bold=True,
     first=True, after=10)
bullets(tf, [
    "MVA-1: vary WHERE authority sits on a two-sensor verification law (~24 CPU rows, "
    "existing mechanisms)",
    "Fault-reactive delegation — a law that does not exist yet (comms cannot trigger "
    "grants today)",
    "Train the refuse case; fix polarity transfer; rover mesh next-hop choice",
    "For publication: 10+-seed intervals protocol + related-work pass (ICRA/IROS framing)",
], size=12.5, after=9)
caption(s, "Status law: implemented and tested = everything on slides 2–11; proposed = this "
           "card only.", x=7.65, y=6.50, w=5.05)
notes(s, "The through-line: every measured result is about structure — who may decide, what a "
         "decider can lawfully see, and what a verification requires. PPO made the team faster "
         "where the decision space genuinely outran a hand-written rule, and did nothing measurable "
         "where it did not. The next grid stops varying the learner and varies the authority map "
         "itself on a task no single sensor can lawfully complete — the two-agent 40 s "
         "verification law forces cooperation rather than scripting it. Everything in the proposal "
         "card is declared as not-yet-run; the entry-32 discipline applies: design committed first, "
         "then runs. The open engineering-law questions (fault-reactive delegation, mesh routing, "
         "decoy/false-confirm semantics) are themselves research questions, not implementation "
         "details.")

# ---------------------------------------------------------------------
prs.core_properties.title = "Hierarchical Multi-Agent Autonomy for Search and Rescue"
prs.core_properties.author = "Michael Grajera"
prs.core_properties.subject = "ECE 5510 RL final presentation (Asset 9B)"
prs.core_properties.comments = ("Built by tools/e9b_build.py; figures embedded byte-as-approved; "
                                "verified by tools/e9b_certify.py.")

prs.save(OUT)
print("wrote", OUT)
with open(OUT, "rb") as f:
    print("sha256", hashlib.sha256(f.read()).hexdigest())
assert len(prs.slides._sldIdLst) == 12, "slide count"
print("E9B_BUILD_OK slides=12")
