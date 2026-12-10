"""the keyboard callback EXECUTED on CPU (2026-11-23, entry 18).

the author's FOURTH stream session: the window connected and played,
then EVERY keystroke raised

    UnboundLocalError: cannot access local variable 'carb' where it
    is not associated with a value   (visual_playback.py, on_key line 659)

the cause was a COMPILER scoping fact: the Q handler's fallback inside
on_key carried a bare `import carb.app`, which binds `carb` as a LOCAL
of on_key — Python then reads EVERY `carb` name in the function as
that local, and the function's FIRST line (the KEY_REPEAT check)
fires long before the Q branch could ever run. The text guards
(--self-check / --ui-check / --stream-check) were ALL GREEN while
every key died — the installed-API lesson rhymes a fourth time
(9: NAMES, 10: RETURNS + loop ownership, 13: EXECUTE our calls,
18: SCOPING is a compile-time fact only INVOKING sees).

so this test EXTRACTS the shipped on_key source (ast, from the real
file — never a copy), wraps it in a harness that owns v_i/rec_dir as
its own locals (faithful to the shipping closure, whose names come in
as parameters), and CALLS the callback with representative events:
KEY_REPEAT (the crash line) FIRST, KEY_RELEASE, CHAR, then a
KEY_PRESS for EVERY bound key — TAB, I, L, V, C, SPACE, Q per the
author, plus F, COMMA, PERIOD, brackets, MINUS, EQUAL, R, M and Q on
BOTH shutdown paths. M joins the battery with entry 20: pressing it
must toggle the research flag and bring the overlay back over a clean
cut (a card you cannot see is no card) — the CARD's fields are
observe's law, pinned elsewhere; the window owns flags + visibility
only. The isaac modules are faked in sys.modules ONLY:
no Kit kernel, no GPU, NO Isaac launch; it runs under plain python3
anywhere (the import machinery accepts preloaded sys.modules entries,
so `import carb.app as _carb_app` inside the callback resolves to the
fake — which is also how the test PROVES the `as`-form fix fires).
"""
import ast
import pathlib
import sys
import time as real_time
import types
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "isaac" / "visual_playback.py"


def _extract_on_key():
    """the SHIPPED on_key source segment, from the real file (ast)."""
    src = SRC.read_text()
    tree = ast.parse(src)
    found = [n for n in ast.walk(tree)
             if isinstance(n, ast.FunctionDef) and n.name == "on_key"]
    assert len(found) == 1, "expected exactly one on_key in the window"
    seg = ast.get_source_segment(src, found[0])
    assert seg and "KeyboardEventType.KEY_REPEAT" in seg
    return seg


def _fake_carb():
    carb = types.ModuleType("carb")
    inp = types.ModuleType("carb.input")

    class KET:
        KEY_PRESS, KEY_REPEAT, KEY_RELEASE, CHAR = 1, 2, 3, 4
    inp.KeyboardEventType = KET

    class KI:
        # order mirrors BOUND_KEYS (M included, entry 20); values are
        # arbitrary here — the REAL enum spelling is --ui-check's job
        (SPACE, C, F, TAB, V, COMMA, PERIOD, LEFT_BRACKET, RIGHT_BRACKET,
         MINUS, EQUAL, R, I, L, M, Q, ESCAPE) = range(16, 33)
    inp.KeyboardInput = KI

    app = types.ModuleType("carb.app")
    quit_flags = []
    app.set_should_quit = quit_flags.append
    carb.input, carb.app = inp, app
    return carb, inp, app, quit_flags


NAMES = ("carb", "Gf", "mission", "state", "views", "set_view",
         "follows", "ooh", "cx", "cy", "fit_z", "colors", "next_row",
         # ENTRY 8N: the optional interval --cine-interval lives in the
         # SESSION closure as ONE [play_lo, horizon] pair; on_key now
         # reads BOTH (COMMA/PERIOD/[/] clamp to them; SPACE-resume
         # checks the horizon). The harness law is "owns the free vars
         # exactly like the shipping code", so a NEW free var in
         # on_key must join this list or THIS test fails LOUD — which
         # is precisely how the 8N edit surfaced: it did.
         "play_lo", "horizon",
         "focus_agent", "inspect", "dump_log", "overlay", "args",
         "Path", "time")


def _harness(tmp_path, carb, **over):
    """the real callback, compiled by CPython, closure supplied by a
    wrapper that owns the nonlocals exactly like the shipping code."""
    seg = _extract_on_key()
    hs = (f"def _harness({', '.join(NAMES)}):\n"
          "    v_i = 0\n"
          "    rec_dir = None\n"
          "    " + seg +
          "\n    return lambda: (v_i, rec_dir), on_key\n")
    ns = {}
    exec(compile(hs, str(SRC), "exec"), ns)
    calls = []
    stubs = dict(
        carb=carb,
        Gf=types.SimpleNamespace(Vec3f=lambda *a: a),
        mission=types.SimpleNamespace(
            t0=0.0, t_end=400.0,
            agents=lambda: ["uav", "c2", "rover_a", "rover_b"]),
        state={"t": 100.0, "playing": True, "speed": 40.0, "rec": False,
               "ended_printed": False, "rec_n": 0, "last_rec": 0.0,
               "last_overlay": 0.0, "hud_sig": None, "quit_by_key": False,
               "stream_wait": False, "follow_i": 0, "edits_printed": 0,
               "focus_i": 0, "clean_view": False, "rec_caps": [],
               # entry 20 state (on_key only touches "research"; the
               # rest rides along so this stub mirrors the live dict):
               "research": False, "key_ev": [], "ev_i": 0, "ev_shots": 0},
        views=["overhead", "rover_a_eye"],
        set_view=lambda: calls.append("set_view"),
        follows=[None, "rover_a"],
        ooh=[types.SimpleNamespace(Set=lambda v: None) for _ in range(2)],
        cx=0.0, cy=0.0, fit_z=100.0,
        colors={"rover_a": ((0.0, 0.0, 0.0), "green")},
        next_row=lambda t, fwd=True: t + (1.0 if fwd else -1.0),
        # 8N default: NO interval — the mission's own edges, the
        # unchanged law (the knob being absent must change NOTHING):
        play_lo=0.0, horizon=400.0,
        focus_agent=lambda: "rover_b",
        inspect=lambda: print("[inspect stub]"),
        dump_log=lambda: print("[dump_log stub]"),
        overlay=types.SimpleNamespace(
            set_visible=lambda v: calls.append(("vis", v))),
        args=types.SimpleNamespace(out_dir=str(tmp_path)),
        Path=pathlib.Path, time=real_time)
    stubs.update(over)
    getter, on_key = ns["_harness"](**{n: stubs[n] for n in NAMES})
    return on_key, getter, stubs, calls


def _ev(kind, key=None):
    return types.SimpleNamespace(type=kind, input=key, deviceType=None)


def test_on_key_invoked_every_bound_key_no_exception(tmp_path):
    """THE regression. With a bare `import carb.app` back in the Q
    fallback, the FIRST on_key call below (a KEY_REPEAT event — the
    very line 659 the author watched die) raises UnboundLocalError."""
    carb, inp, app, quit_flags = _fake_carb()
    on_key, getter, st, calls = _harness(tmp_path, carb)
    KET, KI = inp.KeyboardEventType, inp.KeyboardInput
    S = st["state"]
    with mock.patch.dict(sys.modules, {"carb": carb, "carb.input": inp,
                                       "carb.app": app}):
        on_key(_ev(KET.KEY_REPEAT, KI.SPACE))      # the crash line, FIRST
        on_key(_ev(KET.KEY_RELEASE, KI.SPACE))     # releases never act
        on_key(_ev(KET.CHAR))                      # neither do CHAR rows
        press = lambda k: on_key(_ev(KET.KEY_PRESS, k))
        press(KI.SPACE);  assert S["playing"] is False   # pause
        press(KI.SPACE);  assert S["playing"] is True    # resume
        press(KI.TAB);    assert S["focus_i"] == 1       # the author's TAB
        press(KI.I)                                     # knowledge panel
        press(KI.L)                                     # merged feed
        press(KI.V);      assert S["clean_view"] is True
        press(KI.V);      assert S["clean_view"] is False
        # entry 20: M swaps the overlay's TEXT (mission HUD <-> research
        # card). The window owns FLAGS + VISIBILITY only — the card's
        # FIELDS are observe's law, pinned in test_observe/test_isaac.
        # M TOGGLES, so the order of presses is what is under test:
        press(KI.M);      assert S["research"] is True   # card ON:
        assert calls[-1] == ("vis", True)                # it stays visible
        press(KI.V);      assert S["clean_view"] is True # V hides ALL:
        assert calls[-1] == ("vis", False)               # via set_visible
        press(KI.M);      assert S["research"] is False  # M OFF in a
        assert calls[-1] == ("vis", False)               # clean view is
        assert S["clean_view"] is True                   # quiet: no show
        press(KI.M);      assert S["research"] is True   # M ON again:
        assert S["clean_view"] is False                  # overlay comes
        assert calls[-1] == ("vis", True)                # BACK — a card
        press(KI.M);      assert S["research"] is False  # you can't see
                                                         # is no card;
                                                         # HUD back
        press(KI.C);      assert "set_view" in calls     # view cycle
        press(KI.F);      press(KI.F)                    # follow ON then OFF
        assert S["follow_i"] == 0
        press(KI.COMMA);  press(KI.PERIOD)               # step back/next
        press(KI.LEFT_BRACKET);  press(KI.RIGHT_BRACKET)  # seek -10/+10
        press(KI.MINUS);  press(KI.EQUAL)                # speed halve/double
        press(KI.R);      assert S["rec"] is True        # recording ON
    # Q then ESCAPE (ONE branch binds both quit keys) with omni.kit.app
    # NOT importable: the FIXED fallback branch (import carb.app as
    # _carb_app) is the path for both:
    with mock.patch.dict(sys.modules, {"carb": carb, "carb.input": inp,
                                       "carb.app": app}):
        on_key(_ev(KET.KEY_PRESS, KI.Q))
        on_key(_ev(KET.KEY_PRESS, KI.ESCAPE))
    assert S["quit_by_key"] is True and quit_flags == [True, True]
    v_i, rec_dir = getter()
    assert v_i == 0 and rec_dir is not None     # nonlocals mutated live
    assert pathlib.Path(rec_dir).exists()       # R really made the dir


def test_the_interval_horizon_clamps_every_seek_key(tmp_path):
    """ENTRY 8N requirement 7: --cine-interval T0:T1 windows
    PLAYBACK, never the data, and the window's keys must respect it —
    every seek clamps into [play_lo, horizon] and SPACE does NOT
    resume a session sitting AT the horizon (no walking into dead
    footage). The harness supplies the two free vars exactly like
    _session does; requirement 8's other half — NOTHING auto-cuts at
    60 — is the default just above (play_lo/horizon = the mission's
    own edges when the knob is absent)."""
    carb, inp, app, _q = _fake_carb()
    on_key, _g, st, _c = _harness(tmp_path, carb,
                                  play_lo=50.0, horizon=200.0)
    KI, KET = inp.KeyboardInput, inp.KeyboardEventType
    S = st["state"]
    assert S["t"] == 100.0                      # inside the window
    with mock.patch.dict(sys.modules, {"carb": carb, "carb.input": inp,
                                       "carb.app": app}):
        for _ in range(30):                     # seek back HARD
            on_key(_ev(KET.KEY_PRESS, KI.LEFT_BRACKET))
        assert S["t"] == 50.0, S["t"]           # clamped at play_lo
        for _ in range(300):                    # seek forward HARD
            on_key(_ev(KET.KEY_PRESS, KI.RIGHT_BRACKET))
        assert S["t"] == 200.0, S["t"]          # clamped at horizon
        on_key(_ev(KET.KEY_PRESS, KI.COMMA))    # step-back ROW seek
        assert S["t"] == 199.0                  # next_row respected,
                                                # never past the edge
        on_key(_ev(KET.KEY_PRESS, KI.SPACE))    # pause INSIDE:
        assert S["playing"] is False
        on_key(_ev(KET.KEY_PRESS, KI.SPACE))    # resume at 199 < 200:
        assert S["playing"] is True             # the normal law KEPT
        on_key(_ev(KET.KEY_PRESS, KI.RIGHT_BRACKET))   # back to the edge
        assert S["t"] == 200.0
        on_key(_ev(KET.KEY_PRESS, KI.SPACE))    # pause AT the edge:
        assert S["playing"] is False
        on_key(_ev(KET.KEY_PRESS, KI.SPACE))    # resume AT the edge:
        assert S["playing"] is False            # NOTHING to resume


def test_on_key_q_prefers_post_quit_and_never_throws(tmp_path):
    """the Q HAPPY path with omni.kit.app present: post_quit runs, the
    carb fallback is NOT reached, no exception — one shutdown law per
    key, the ONE close() in main() still owns teardown."""
    carb, inp, app, quit_flags = _fake_carb()
    quits = []
    omni = types.ModuleType("omni")
    kit = types.ModuleType("omni.kit")
    kapp = types.ModuleType("omni.kit.app")
    kapp.get_app = lambda: types.SimpleNamespace(
        post_quit=lambda: quits.append(True))
    omni.kit, kit.app = kit, kapp
    on_key, getter, st, calls = _harness(tmp_path, carb)
    KI, KET = inp.KeyboardInput, inp.KeyboardEventType
    with mock.patch.dict(sys.modules, {"carb": carb, "carb.input": inp,
                                       "carb.app": app, "omni": omni,
                                       "omni.kit": kit,
                                       "omni.kit.app": kapp}):
        on_key(_ev(KET.KEY_PRESS, KI.Q))
    assert quits == [True] and quit_flags == []
    assert st["state"]["quit_by_key"] is True


def test_the_compiler_holds_the_keyboard_free_of_a_local_carb():
    """the MECHANISM pin, not the symptom: compile the real file and
    ASK THE COMPILER — on_key must not bind `carb` in co_varnames
    (that IS the UnboundLocalError class), and `carb` must come in as
    a free variable from the enclosing scope, the law the fix keeps."""
    co = compile(SRC.read_text(), str(SRC), "exec")

    def walk(c):
        yield c
        for k in c.co_consts:
            if hasattr(k, "co_consts"):
                yield from walk(k)

    keys = [c for c in walk(co) if c.co_name == "on_key"]
    assert len(keys) == 1
    onk = keys[0]
    assert "carb" not in onk.co_varnames, (
        "on_key binds `carb` locally — every outer `carb.input` use in "
        "it (the KEY_REPEAT/KEY_PRESS checks, KeyboardInput) becomes an "
        "UnboundLocalError on the FIRST keystroke; use `import x.y as z` "
        "inside the keyboard law")
    assert "carb" in onk.co_freevars
    # ESCAPE stays bound too (the second quit key): the binding of
    # omni.kit.app with `as`-free form is allowed ONLY where no outer
    # name is shadowed — omni is not used elsewhere in on_key:
    assert "omni" not in onk.co_freevars and "omni" in onk.co_varnames
