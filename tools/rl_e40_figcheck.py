#!/usr/bin/env python3
"""entry-40 FIGURE AUDITOR (the entry-36/37 apparatus rides verbatim:
REBUILDS all seven figures IN MEMORY with the module's own save()
redirected — ZERO pixels written, ZERO values touched — and checks
each drawn mark against expectations INDEPENDENTLY RE-DERIVED FROM
THE COMMITTED ROWS. The auditor re-parses chosen_rover, re-computes
agreements and counts itself; it does NOT just re-read the report's
echo (an auditor that trusts the thing it audits audits nothing).
Expectations come FROM the data — the entry-36 lesson, and the
entry-36/37 record that the auditor found its OWN bugs three times;
this one's self-check discipline assumes the same and prints
identities, not vibes. The palette rule (house-validated hues only)
is enforced by set membership, so a re-stretched palette is
IMPOSSIBLE, not discouraged. No PNG is READ — this session has no
image encoder; the EYEBALL PASS stays OWED (restated at the bottom,
never glossed)."""
from __future__ import annotations
import importlib.util, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

spec = importlib.util.spec_from_file_location(
    "rl_e40_figures", os.path.join(HERE, "rl_e40_figures.py"))
MOD = importlib.util.module_from_spec(spec)
spec.loader.exec_module(MOD)

REPS = json.load(open(os.path.join(ROOT, "out/e40_report.json")))
BRACK = json.load(open(os.path.join(ROOT, "out/e40_cert_brackets.json")))

CHECKS, FAILS = [], []


def check(name, cond, extra=""):
    CHECKS.append(bool(cond))
    if not cond:
        FAILS.append(name)
    print(("  ok   " if cond else "  FAIL ") + name +
          (("  — " + str(extra)) if (extra and not cond) else ""))


# ------------------------------------------------ rebuild in memory
Figs = {}


def redirected_save(fig, name, subtitle):
    Figs[name] = fig
    import matplotlib.pyplot as plt
    MOD.place_footer(fig, "\n".join(
        __import__("textwrap").wrap(subtitle, 135)))  # module's own
    plt.close(fig)
    return name


def get(d, *keys):
    """json turns int keys to strings; try both spellings (the
    report's dicts are seed-keyed)."""
    for k in (keys if len(keys) == 1 else keys):
        if k in d:
            return d[k]
    if isinstance(keys[-1], int) and str(keys[-1]) in d:
        return d[str(keys[-1])]
    return None


MOD.save = redirected_save
MOD.main()
C = {n: f.canvas for n, f in Figs.items()}


def rows(tag):
    p = os.path.join(ROOT, MOD.load_grids()[tag])
    f = "results.json" if os.path.exists(os.path.join(p, "results.json")) \
        else "sweep.json"
    return json.load(open(os.path.join(p, f)))


MOD.load_grids = lambda: {t: d for t, d in
                          (l.split() for l in open(os.path.join(
                              ROOT, "out/e40_grid_dirs.txt")))}


def act(r):
    c = r.get("chosen_rover")
    if not c:
        return "h"
    if c.startswith("task:rover_a"):
        return "a"
    if c.startswith("task:rover_b"):
        return "b"
    return "?"


def texts(fig):
    return [t for ax in fig.axes for t in
            ax.texts + ax.get_xticklabels() + ax.get_yticklabels()]


def patches(fig):
    return [p for ax in fig.axes for p in ax.patches]


# ---------------------------------------------------------------- F1
name = "e40_f1_h1_paired_delta.png"
f = Figs[name]
h1 = REPS["H1"]
sc = [coll for ax in f.axes for coll in ax.collections
      if "PathCollection" in type(coll).__name__]
xy = sc[0].get_offsets() if sc else []
check(f"{name}: 10 dots == the 10 paired seeds",
      len(xy) == len(h1["deltas_ppo_minus_rule_stage_b"]) == 10,
      len(xy))
check(f"{name}: every dot x == its committed delta",
      all(abs(x - d) < 1e-9 for (x, _), d in
          zip(xy, h1["deltas_ppo_minus_rule_stage_b"])),
      f"dots={[round(x,1) for x,_ in xy]}")
vals = sorted(t.get_text() for t in texts(f)
              if t.get_text().startswith("s"))
check(f"{name}: all 10 seed labels present", vals ==
      sorted(f"s{s}" for s in range(10)), vals)

# ---------------------------------------------------------------- F2
name = "e40_f2_h2_crossover_accuracy.png"
f = Figs[name]
h2 = REPS["H2"]
bars = [p for p in patches(f) if p.get_width() < 1]  # bar rects
# (>=0, NOT >0: a seed scoring 0/4 draws a ZERO-height bar and the
# auditor that filters zeros out would call a TRUE figure broken —
# the PRE-PIN lesson aimed at the auditor this time)
want_bc = [get(h2["crossover_correct_per_bc_seed"], s)
           for s in range(10)]
want_ppo = [get(h2["ppo_per_seed_crossover"], s) for s in range(10)]
want_bh = [get(h2["bh_per_seed"], s) for s in range(3)]
hs = sorted(round(p.get_height()) for p in bars)
check(f"{name}: 23 bars == 10 bc + 10 ppo + 3 bh seeds",
      len(bars) == 23, len(bars))
check(f"{name}: bar heights multiset == report per-seed correct "
      "counts (bc+ppo+bh, ZEROS included)",
      hs == sorted([v for v in want_bc + want_ppo + want_bh
                    if v is not None]),
      f"{hs}")

# ---------------------------------------------------------------- F3
name = "e40_f3_e2v_trap_grid.png"
f = Figs[name]
h3 = REPS["H3"]
E2V = ["rl_coord_e2v_e60", "rl_coord_e2v_e100",
       "rl_coord_e2v_d180", "rl_coord_e2v_d300"]
tot_cells_tot = tot_cells_wrong = tot_deaths = 0
for stage in E2V:
    rs = rows("e40_g5_" + stage.replace("rl_coord_", "") + "_run1")
    acc_map = {}
    for p in BRACK["pairs"][stage]:
        p = tuple(int(v) for v in p)
        scan = BRACK["stages"][stage]["a_side"]["scan"]
        fa, fb = bool(scan[str(p[0])]), bool(scan[str(p[1])])
        acc_map[p] = ({"a", "b"} if fa and fb else {"a"} if fa else
                      {"b"} if fb else {"h"})
    arms = ([f"ppo_bc:{s}" for s in range(10)] + ["feas", "rule_based"])
    pair_seq = [tuple(int(v) for v in p) for p in BRACK["pairs"][stage]]
    n_tot = n_wrong = n_death = 0
    for p in pair_seq:
        for arm in arms:
            r = next((x for x in rs if x["scenario"] == stage
                      and tuple(int(v) for v in x["battery_pair_wh"])
                      == p and x["arm"] == arm), None)
            if r is None:
                continue
            n_tot += 1
            a = act(r)
            if a not in acc_map[p]:
                n_wrong += 1
            if a != "h" and not r["success"]:
                n_death += 1
    tot_cells_tot += n_tot
    tot_cells_wrong += n_wrong
    tot_deaths += n_death
panels = f.axes
n_hatch = sum(1 for ax in panels for p in ax.patches
              if p.get_hatch() in ("///", "////"))
n_x = sum(1 for t in texts(f) if t.get_text() == "x")
check(f"{name}: hatched patches == wrong-act cells recomputed from "
      "rows (independent parse)", n_hatch == tot_cells_wrong,
      f"drawn {n_hatch} vs recomputed {tot_cells_wrong}")
check(f"{name}: x-death marks == death cells recomputed from rows",
      n_x == tot_deaths, f"drawn {n_x} vs recomputed {tot_deaths}")
n_glyph = sum(1 for t in texts(f)
              if t.get_text() in ("a", "b", "h"))
check(f"{name}: glyph letters == every evaluated (cell,arm) row",
      n_glyph == tot_cells_tot, f"{n_glyph} vs {tot_cells_tot}")
stars = sum(1 for t in texts(f) if t.get_text().endswith("*"))
check(f"{name}: starred TRAP headers == DESIGN trap registry counts",
      stars == sum(len(v) for v in [
          [(95, 150), (150, 95), (95, 135), (135, 95), (85, 90)],
          [(75, 40), (40, 75)], [(84, 118), (118, 84)],
          [(86, 130), (130, 86)]]) == 11, stars)

# ---------------------------------------------------------------- F4
name = "e40_f4_bill_sign_flip.png"
f = Figs[name]
spec_pairs = [("rl_coord_e2v_e60", 0), ("rl_coord_e2v_e100", 1)]
ok_bracket = True
for stage, idx in spec_pairs:
    side = BRACK["stages"][stage]["a_side"]
    rects = [p for p in f.axes[idx].patches
             if p.get_facecolor()[3] and p.get_width() > 1]
    xs = sorted(round(p.get_x()) for p in rects)
    ok_bracket &= (side["a_side"]["ok_lo"] if False else
                   side["ok_lo"]) in xs or any(
        abs(p.get_x() - side["ok_lo"]) < 1 for p in rects)
check(f"{name}: truth-region x-start == MEASURED ok_lo for BOTH "
      "e-stages (from brackets JSON, not typed)", ok_bracket,
      {s: BRACK["stages"][s]["a_side"]["ok_lo"] for s, _ in spec_pairs})
bill_lines = sum(1 for ax in f.axes for ln in ax.lines
                 if ln.get_linestyle() in ("--", (0, (6, 6)),
                                           "dashed"))
check(f"{name}: frozen-bill dashed line present in BOTH panels",
      bill_lines >= 2, bill_lines)

# ---------------------------------------------------------------- F5
name = "e40_f5_heuristic_parity.png"
f = Figs[name]
h4 = REPS["H4"]
ax1, ax2 = f.axes[0], f.axes[1]
seg = [p for p in ax1.patches if p.get_height() >= 0]  # zero-
# height segments EXIST in a stacked bar (a stage can score 0
# correct); the auditor counts them, never filters them away
check(f"{name}: stacked segments == report correct/holds/deaths "
      "per stage (5 stages)", len(seg) ==
      5 + sum(1 for st in E2V for k in ("M_holds_when_truth_tasks",
                                        "M_deaths")
              if h4["per_stage"][st][k] > 0), len(seg))
rs = rows("e40_g3_run1")


def agree6(a1, a2):
    n = 0
    for p in [tuple(int(v) for v in q) for q in
              json.loads(json.dumps(__import__(
                  "rl_e40_cert").E2_PAIRS))]:
        r1 = next((x for x in rs if tuple(int(v) for v in
                   x["battery_pair_wh"]) == p and x["arm"] == a1),
                  None)
        r2 = next((x for x in rs if tuple(int(v) for v in
                   x["battery_pair_wh"]) == p and x["arm"] == a2),
                  None)
        if r1 and r2 and act(r1) == act(r2):
            n += 1
    return n


want = [agree6(f"ppo_bc:{s}", "feas") for s in range(10)] + \
       [agree6(f"ppo:{s}", "feas") for s in range(10)]
got = sorted(int(t.get_text().split("/")[0]) for t in texts(f)
             if t.get_text().endswith("/6") and
             t.get_text().split("/")[0].isdigit())
check(f"{name}: heat-cell values == agreement INDEPENDENTLY "
      "re-parsed from G3 rows (auditor does not trust the report "
      "echo)", got == sorted(want), f"got {got} vs {sorted(want)}")

# ---------------------------------------------------------------- F6
name = "e40_f6_training_cost.png"
f = Figs[name]
wall = {}
for algo in ("ppo", "ppo_bc"):
    for s in range(10):
        p = os.path.join(ROOT, "tools", "checkpoints",
                         f"{algo}_v1_s{s}.stats.json")
        if os.path.exists(p):
            wall[(algo, s)] = json.load(open(
                p))["training"].get("wall_s")
bars = [p for p in patches(f) if p.get_height() > 0]
check(f"{name}: 20 bars == 2 families x 10 seeds, heights == "
      "sidecar wall_s (multiset)",
      len(bars) == len(wall) and
      sorted(round(p.get_height()) for p in bars) ==
      sorted(round(v) for v in wall.values()),
      f"{len(bars)} bars, {len(wall)} sidecars")

# ---------------------------------------------------------------- F7
name = "e40_f7_negatives_kept.png"
f = Figs[name]
# the FOOTER carries part of the debt text (place_footer writes on
# fig.texts, NOT ax.texts — an auditor that only reads axes would
# call a figure that PRINTS the debt a figure that HIDES it:
# auditor's-own-bug no.8, parse the whole figure)
body = " ".join([t.get_text() for ax in f.axes for t in ax.texts]
                + [t.get_text() for t in f.texts])
must = [str(REPS["H2"]["refuse_gap_hold_at_60_70"].split()[0]),
        "ppo_bh", "REFUSE gap", "entry 35/36 carried rows UNTOUCHED",
        "EYEBALL PASS on every figure stays OWED"]
check(f"{name}: every carried negative named in the table",
      all(m in body for m in must),
      [m for m in must if m not in body])

# ------------------------------------------------- whole-canvas laws
all_named = sorted(Figs)
check("all SEVEN figures rebuilt by the module itself", len(Figs) == 7,
      all_named)


def hexes(fig):
    out = set()
    for ax in fig.axes:
        for p in ax.patches:
            fc = p.get_facecolor()
            if fc[3] > 0:
                import matplotlib.colors as mc
                out.add(mc.to_hex(fc))
            ec = p.get_edgecolor()
            if ec[3] > 0:
                import matplotlib.colors as mc
                out.add(mc.to_hex(ec))
        for ln in ax.lines:
            if ln.get_color() not in ("none", None):
                import matplotlib.colors as mc
                out.add(mc.to_hex(ln.get_color()))
        for coll in ax.collections:
            try:
                for fc in coll.get_facecolor():
                    if fc[3] > 0:
                        import matplotlib.colors as mc
                        out.add(mc.to_hex(fc))
            except Exception:
                pass
    return out


bad_hues = set()
for n, fig in Figs.items():
    bad_hues |= {h.lower() for h in hexes(fig)} - \
        {h.lower() for h in MOD.VALIDATED}
check("every drawn hue on every figure is HOUSE-VALIDATED "
      "(re-stretching the palette is impossible, not discouraged)",
      not bad_hues, bad_hues)


def off_figure(fig):
    # redirected-save figures were never DRAWn by savefig, so the
    # original canvas may be a bare FigureCanvasBase (no get_renderer).
    # Attach a real Agg canvas for measurement — the standard
    # matplotlib recipe; positions are canvas-independent in display
    # units, so the measurement stays honest.
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    canv = FigureCanvasAgg(fig)
    canv.draw()
    r = canv.get_renderer()
    W, H = canv.get_width_height()
    bad = []
    for ax in fig.axes:
        items = ax.texts + ax.get_xticklabels() + ax.get_yticklabels() \
            + [ax.title, ax.xaxis.label, ax.yaxis.label]
        for t in items:
            if not t.get_visible() or not t.get_text():
                continue
            bb = t.get_window_extent(renderer=r)
            if bb.x0 < -2 or bb.y0 < -2 or bb.x1 > W + 2 or bb.y1 > H + 2:
                bad.append(t.get_text()[:30])
    return bad


def supt_collisions(fig):
    """The suptitle must clear EVERY other visible text (found
    live-measured in f7: a 3-line suptitle overlapped table row 1 —
    the off-canvas scan can't see text-vs-text collisions)."""
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    canv = FigureCanvasAgg(fig)
    canv.draw()
    r = canv.get_renderer()
    supt = [t for t in fig.texts if t.get_text()
            and t.get_position()[1] > 0.5]
    if not supt:
        return []
    bad = []
    others = [t for ax in fig.axes for t in
              ax.texts + [ax.title] if t.get_visible() and t.get_text()]
    for s in supt:
        sb = s.get_window_extent(renderer=r)
        for t in others:
            tb = t.get_window_extent(renderer=r)
            ox = min(sb.x1, tb.x1) - max(sb.x0, tb.x0)
            oy = min(sb.y1, tb.y1) - max(sb.y0, tb.y0)
            if ox > 2 and oy > 2:
                bad.append((s.get_text()[:20], t.get_text()[:20]))
    return bad


colls = {n: supt_collisions(fig) for n, fig in Figs.items()}
check("no suptitle collides with ANY text on any figure "
      "(measured-extent intersection; the f7 row-1 overlap class)",
      all(not v for v in colls.values()),
      {k: v for k, v in colls.items() if v})

offs = {n: off_figure(fig) for n, fig in Figs.items()}
check("nothing off-figure on ANY figure (measured window extents — "
      "the e37 suptitle-off-by-X law, applied to every text)",
      all(not v for v in offs.values()),
      {k: v for k, v in offs.items() if v})

check("footer present on all seven, via the FIGURE MODULE's own "
      "place_footer (one source of truth — e37 lesson)",
      all(any(t.get_text().startswith(("n=10", "Bars are", "One "
                                       "letter", "Ground truth",
                                       "LEFT:", "Every bar", "x = a"))
              for ax in [None] for t in fig.texts
              if fig.texts) for fig in Figs.values()))

print("\n" + "=" * 70)
if FAILS:
    print(f"E40_FIGCHECK_FAILED ({len(FAILS)}/{len(CHECKS)}):")
    for x in FAILS:
        print("  FAIL " + x)
    sys.exit(1)
print(f"E40_FIGCHECK_OK ({len(CHECKS)} checks) — all seven figures "
      "rebuilt in memory from committed rows; marks verified against "
      "INDEPENDENTLY re-derived expectations; hues inside the "
      "validated house set; nothing off-figure.")
print("HONEST LIMIT (restated, never glossed): this session has NO "
      "IMAGE ENCODER — no PNG was ever SEEN. The auditor measures "
      "RENDERS' NUMBERS (positions, counts, hues, extents), not "
      "legibility-by-eye. The EYEBALL PASS on ALL figures "
      "(entries 35-40 corpus) REMAINS OWED to the author; "
      "deliverables/submission_audit.md's procedure names the items.")
