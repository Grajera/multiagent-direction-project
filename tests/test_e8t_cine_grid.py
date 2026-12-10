"""tests/test_e8t_cine_grid.py — ENTRY 8T (fixed-cadence cinematic
recording). The 8S diagnosis, approved by the author: the 2026-12-06
105950 world_v1 recording asked for --cine-dt 0.5 over [39,219] and
filmed 45 cadence frames at 2.0..5.0 s spacing, because --cine-dt was
a MINIMUM gate while the clock advanced on the WALL clock (speed x
real dt, clamped at MAX_FRAME_DT=0.5): spacing = 10 x (0.2..1.7 s
wall per loop iteration), and the 0.5 s floor never bound. The fix:
in UNATTENDED --offscreen --record --cine ONLY, the recorder drives
the clock on an exact SIM grid anchored at the interval start, one
frame per step, endpoint included. Interactive playback, camera
placement, visibility, fallback, pose sampling (nearest-row, NO
interpolation), HUD and metadata laws are UNTOUCHED.

CPU-only: no Isaac, no GPU, no render, no window. The arithmetic
lives in isaac/cine_law (cine_grid_times / cine_grid_next /
cine_first_event_i); this file EXECUTES it, re-runs the loop's
STATE MACHINE in pure Python against it, and pins the session's
source so the law cannot silently degrade back to a floor. Mirrors
the repo law 13: EXECUTE our calls — every count below is computed,
never asserted from prose."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "isaac"))

import cine_law                                # noqa: E402
import visual_playback as vpmod                # noqa: E402

VP_SRC = (ROOT / "isaac" / "visual_playback.py").read_text()


def _raises(fn, *a):
    try:
        fn(*a)
        return False
    except ValueError:
        return True


# ------------------------------------------------- 1. the brief's numbers
def test_the_8s_brief_numbers_film_exactly_361_frames():
    """[39,219] @ dt 0.5 — the brief's requirement 4, EXECUTED."""
    g = cine_law.cine_grid_times(39.0, 219.0, 0.5)
    assert len(g) == 361
    assert g[0] == 39.0 and g[-1] == 219.0        # endpoints IN
    assert all(round(b - a, 9) == 0.5 for a, b in zip(g, g[1:]))
    assert g == sorted(set(g))                    # strictly ordered, no dupe
    # the session's ONE-STEP form equals the whole-grid form point
    # for point (the loop cannot drift from the promise):
    assert g == [cine_law.cine_grid_next(39.0, 0.5, n, 219.0)
                 for n in range(361)]


def test_grid_is_anchored_never_accumulated():
    """t = t_lo + n x dt computed from n, so NO floating-point drift
    can walk the spacing (the accumulation t += dt form CAN drift —
    the anchor form is what the session ships)."""
    g = cine_law.cine_grid_times(39.0, 219.0, 0.1)
    assert g[-1] == 219.0 and len(g) == 1801   # 1800 full steps + start
    acc, drift = 39.0, 0
    for n, t in enumerate(g):
        assert t == min(219.0, 39.0 + n * 0.1)    # anchored identity
        if n:
            acc += 0.1
            if acc != min(219.0, 39.0 + n * 0.1):
                drift += 1
    assert drift > 0        # (the accumulated form DOES diverge at
                            #  some step — proving the anchor choice
                            #  bites, not that either is wrong at 1e-16)


# ------------------------------------------------- 2. non-divisible + edges
def test_non_divisible_interval_caps_the_endpoint_in():
    g = cine_law.cine_grid_times(39.0, 219.2, 0.5)
    assert len(g) == 362                       # 361 full steps + cap
    assert g[-1] == 219.2                      # endpoint FILMED
    assert round(g[-1] - g[-2], 9) == 0.2      # short last step
    assert all(b > a for a, b in zip(g, g[1:]))  # never overshoot/back up
    g2 = cine_law.cine_grid_times(0.0, 1.0, 0.3)
    assert g2[0] == 0.0 and g2[-1] == 1.0 and len(g2) == 5


def test_dt_wider_than_window_and_zero_width():
    assert cine_law.cine_grid_times(40.0, 41.0, 5.0) == [40.0, 41.0]
    assert cine_law.cine_grid_times(40.0, 45.0, 5.0) == [40.0, 45.0]
    assert cine_law.cine_grid_times(50.0, 50.0, 0.5) == [50.0]


# ------------------------------------------------- 3. invalid inputs
def test_invalid_dt_refuses_loudly():
    for dt in (0.0, -0.5, float("nan"), None):
        assert _raises(cine_law.cine_grid_times, 0.0, 10.0, dt), dt


def test_invalid_interval_refuses_loudly():
    # the law's own bounds:
    assert _raises(cine_law.cine_grid_times, 219.0, 39.0, 0.5)
    # the SHIPPED parser (entry 8N law, re-pinned here for 8T):
    assert vpmod.parse_cine_interval("39:219") == (39.0, 219.0)
    assert vpmod.parse_cine_interval(None) is None
    for bad in ("39", "39:219:5", "a:b", "219:39", "39:39", "-1:5"):
        assert _raises(vpmod.parse_cine_interval, bad), bad


# ------------------------------------------------- 4. event boundary law
def test_event_index_starts_inside_the_interval():
    """The 8S phantom batch: t starts at 39.0, ev_i started at 0, so
    26 pre-window events fired as ONE shared still 'at' 39.0. The law
    now: first index with t >= play_lo; an event exactly AT the start
    is IN (it rides the first frame honestly)."""
    kev = [{"t": t} for t in [0.1, 2.0, 14.0, 20.0, 24.0, 37.0]]
    kev += [{"t": 39.0}, {"t": 44.0}, {"t": 219.0}]
    i = cine_law.cine_first_event_i(kev, 39.0)
    assert i == 6                                   # 6 events skipped
    assert kev[i]["t"] == 39.0                      # AT the start: IN
    assert cine_law.cine_first_event_i(kev, 0.0) == 0
    assert cine_law.cine_first_event_i([], 39.0) == 0
    # the 8S recording's actual pre-window shape (26 events < 39.0):
    kev26 = [{"t": 0.1 + k} for k in range(26)]
    assert cine_law.cine_first_event_i(kev26, 39.0) == 26
    # events.jsonl STILL writes the FULL index (the sidecar law did
    # not move — the merge law keys the index rows on every event):
    assert 'f.write(json.dumps({**e, "kind": "key_event",' in VP_SRC


# ------------------------------------------------- 5. the loop state machine
def test_the_session_loop_state_machine_produces_exactly_the_grid():
    """PURE-Python re-run of the shipped loop's clock/gate structure
    (advance guarded by 'last_rec_t >= t', one capture per grid
    point, horizon stop): the captured sequence MUST equal
    cine_grid_times — the law is one law, executed both ways. The
    source pins below bind this mirror to the real code."""
    play_lo, horizon, dt = 39.0, 219.0, 0.5
    st = {"t": play_lo, "last_rec_t": -1e9, "grid_n": 0, "playing": True,
          "rec_n": 0}
    while st["playing"]:
        if st["t"] < horizon and st["last_rec_t"] >= st["t"]:
            st["grid_n"] += 1
            st["t"] = cine_law.cine_grid_next(play_lo, dt,
                                              st["grid_n"], horizon)
        due = st["last_rec_t"] < st["t"]
        if due:
            st["last_rec_t"] = st["t"]
            st["rec_n"] += 1
        if st["t"] >= horizon:
            st["playing"] = False
    assert st["rec_n"] == 361
    # one skipped capture (annotator no-frame) must NOT wedge and NOT
    # double-shoot: rec_step skipped but the GATE still set
    # last_rec_t in the shipped order.
    st["last_rec_t"] = -1e9
    st["t"] = play_lo
    st["grid_n"] = 0
    st["playing"] = True
    shots = []
    while st["playing"]:
        if st["t"] < horizon and st["last_rec_t"] >= st["t"]:
            st["grid_n"] += 1
            st["t"] = cine_law.cine_grid_next(play_lo, dt,
                                              st["grid_n"], horizon)
        if st["last_rec_t"] < st["t"]:
            st["last_rec_t"] = st["t"]
            if st["grid_n"] != 7:        # pretend grid step 7 skipped
                shots.append(st["t"])
        if st["t"] >= horizon:
            st["playing"] = False
    assert len(shots) == 360 and all(s > a for a, s in zip(shots, shots[1:]))
    assert 42.5 not in shots                    # (skipped) grid_n 7
    assert 42.0 in shots and 43.0 in shots      # neighbors intact
    assert 39.0 in shots and 219.0 in shots


# ------------------------------------------------- 6. source pins (law cannot silently degrade)
def test_unattended_grid_mode_and_gates_are_in_the_source():
    # ASSET 8W UPDATE (self-caught 2026-12-06 by the system-python
    # halves — my 8W wiring moved these spellings and I had only
    # updated visual_playback's OWN --self-check copy of the pins,
    # not this file; corrected to the new exact shape, law UNCHANGED:
    # the follow mode REUSES this one grid law through grid_dt):
    assert ("cine_grid = bool((args.cine or follow) and "
            "args.offscreen\n                     and args.record)") \
        in VP_SRC
    # grid gate: a NEW grid point is the cadence; the interactive
    # floor expression survives (now on grid_dt — follow_dt for the
    # follow mode, cine_dt otherwise — a SECOND cadence var is what
    # this pin refuses):
    assert 'state["last_rec_t"] < state["t"] if cine_grid' in VP_SRC
    assert "grid_dt = args.follow_dt if follow else args.cine_dt" \
        in VP_SRC
    assert ('state["t"] - state["last_rec_t"] >= grid_dt' in VP_SRC)
    # advance guarded by the CURRENT point being filmed (one grid
    # step == one frame; no wedge, no double-shot):
    assert 'and state["last_rec_t"] >= state["t"]' in VP_SRC
    assert "= cine_law.cine_grid_next(" in VP_SRC
    # the grid is driven by a step COUNTER (anchored), not t += dt:
    assert '"grid_n": 0' in VP_SRC
    assert "state[\"grid_n\"] += 1" in VP_SRC
    # the interactive wall-clock advance survived (requirement 5):
    assert ('state["t"] + state["speed"] * dt' in VP_SRC
            and "dt = MAX_FRAME_DT" in VP_SRC)


def test_event_seed_and_count_check_are_in_the_source():
    assert "cine_law.cine_first_event_i(_kev, play_lo)" in VP_SRC
    assert '"ev_i": _evi0' in VP_SRC
    # session-end honesty: the pass COUNTS itself against the grid:
    assert "cine_grid and _grid_exp is not None" in VP_SRC
    assert 'f"cadence frames, expected {_grid_exp}' in VP_SRC
    # meta states the law per mode (metadata law ADDITIVE only):
    assert '"cadence_s_sim_nominal": args.cine_dt' in VP_SRC  # kept
    assert '"cadence_law"' in VP_SRC
    # non-positive/non-finite cadence REFUSED before the mission
    # opens (ASSET 8W: the probe reads follow_dt in follow mode,
    # cine_dt otherwise — one probe, both cadences):
    assert ('cine_law.cine_grid_times(\n                0.0, 1.0, '
            'args.follow_dt if args.follow_agent\n                '
            'else args.cine_dt)') in VP_SRC


def test_pose_sampling_law_untouched():
    """Requirement 8: nearest-row pose sampling, no interpolation —
    the laws the grid must NOT touch stay in place verbatim."""
    # (the meta sentence is one STRING literal split across source
    # lines — match a CONTIGUOUS slice of it, not the joined prose)
    assert "positions.jsonl rows (pose_at nearest-" in VP_SRC
    assert "no interpolation" in VP_SRC
    assert "import cine_law" in VP_SRC
