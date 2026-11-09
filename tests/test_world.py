"""world.py battery: LOS slab law (incl. the axis-aligned-ray regression),
terrain occlusion, the pinhole camera law, kinematics helpers."""
import numpy as np
import pytest

from world import World, X0, YMAX, N, CELL, APW_MM


@pytest.fixture(scope="module")
def w():
    return World()


def tallest(w):
    i = int(np.argmax(w.hi[:, 2] - w.lo[:, 2]))
    return i


def test_778_and_grid(w):
    assert w.terr.shape == (N, N)
    assert len(w.lo) == 778
    assert w.in_grid(0.0, 0.0) and not w.in_grid(10_000.0, 0.0)
    assert w.ground_at(10_000.0, 0.0) == 1e9


def test_ground_exact_at_grid_nodes(w):
    rng = np.random.default_rng(7)
    for _ in range(20):
        # stay inside the bilinear window: the last row/col node is the
        # "outside grid -> 1e9" edge, tested separately above
        r, c = int(rng.integers(0, N - 1)), int(rng.integers(0, N - 1))
        x, y = X0 + c * CELL, YMAX - r * CELL
        assert w.ground_at(x, y) == pytest.approx(float(w.terr[r, c]), abs=1e-5)


def test_slab_axis_aligned_ray_regression(w):
    """the slab bug: a ray PARALLEL to a box face (d component == 0) used
    to count as blocked everywhere along that axis. rays above the roof
    must be clear; rays through the box still blocked; both symmetric."""
    i = tallest(w)
    mid = (w.lo[i] + w.hi[i]) / 2.0
    span = (w.hi[i][0] - w.lo[i][0]) / 2.0 + 40.0
    a = (mid[0] - span, mid[1], mid[2])
    b = (mid[0] + span, mid[1], mid[2])
    assert w.los_blocked(a, b) and w.los_blocked(b, a)
    up = float(w.hi[i][2]) + 10.0
    assert w.los((a[0], a[1], up), (b[0], b[1], up))
    assert w.los((b[0], b[1], up), (a[0], a[1], up))


def test_slab_diagonal_through_box(w):
    i = tallest(w)
    mid = (w.lo[i] + w.hi[i]) / 2.0
    d = 60.0
    a = (mid[0] - d, mid[1] - d, mid[2])
    b = (mid[0] + d, mid[1] + d, mid[2])
    # guaranteed to pass through THIS box's z-span and x-y center
    hit = any((w.lo[j][0] <= mid[0] <= w.hi[j][0] and
               w.lo[j][1] <= mid[1] <= w.hi[j][1] and
               w.lo[j][2] < mid[2] < w.hi[j][2]) for j in range(len(w.lo)))
    assert hit and w.los_blocked(a, b)


def test_los_symmetric_on_fixed_sample(w):
    rng = np.random.default_rng(11)          # test randomness, sim has none
    for _ in range(150):
        a = rng.uniform(-480, 480, 3); a[2] = rng.uniform(1, 250)
        b = rng.uniform(-480, 480, 3); b[2] = rng.uniform(1, 250)
        assert w.los_blocked(tuple(a), tuple(b)) == w.los_blocked(tuple(b), tuple(a))


def test_terrain_itself_blocks_low_ray(w):
    """boxes OFF, a ray at z=3 that passes over the map's high ground is
    cut by the hill alone — radio doesn't go through mountains."""
    r, c = np.unravel_index(int(np.argmax(w.terr)), w.terr.shape)
    x, y = X0 + c * CELL, YMAX - r * CELL
    assert float(w.terr[r, c]) > 20.0
    a, b = (x - 60, y, 3.0), (x + 60, y, 3.0)
    assert w.los_blocked(a, b, boxes=False)
    assert w.los(a, b, boxes=False, terrain=False)   # no boxes, no terrain -> clear


def test_pixels_law_and_monotone():
    f, s, rx = 8.0, 1.2, 1920
    px = World.pixels(f, s, 200.0, rx)
    assert px == pytest.approx(f * s / 200.0 * rx / APW_MM)
    assert World.pixels(f, s, 100.0, rx) > World.pixels(f, s, 200.0, rx)
    # a bigger sensor at the same focal = more pixels, linear in res_x
    assert World.pixels(f, s, 200.0, 2 * rx) == pytest.approx(2 * px)


def test_cam_resolve_boundary(w):
    e = World.empty()
    cam = {"focal_mm": 8.0, "res_x": 1920}
    d2 = 8.0 * 1.2 * 1920 / (2.0 * APW_MM)
    inside, px_in, _ = e.cam_sees(cam, (0, 0, 400), (d2 - 1, 0, 400), 1.2, 2.0)
    outside, px_out, _ = e.cam_sees(cam, (0, 0, 400), (d2 + 40, 0, 400), 1.2, 2.0)
    assert inside and px_in >= 2.0
    assert not outside and px_out < 2.0


def test_cam_blocked_by_building(w):
    """a rover at the foot of the tall tower cannot camera-solve its own
    foot marker through the tower — contact needs an angle, not proximity."""
    i = tallest(w)
    cx, cy = (w.lo[i][0] + w.hi[i][0]) / 2, (w.lo[i][1] + w.hi[i][1]) / 2
    half = (w.hi[i][0] - w.lo[i][0]) / 2
    rover = (cx, cy - half - 6, float(w.lo[i][2]) + 2)
    tgt = (cx, cy + half + 6, float(w.lo[i][2]) + 2)
    if w.in_grid(*rover[:2]) and w.in_grid(*tgt[:2]):
        sees, _, _ = w.cam_sees({"focal_mm": 8.0, "res_x": 1920}, rover, tgt, 1.2, 2.0)
        assert not sees


def test_step_toward(w):
    q = w.step_toward((0, 0, 0), (100, 0, 0), 10.0, 1.0)
    assert q[0] == pytest.approx(10.0)
    q = w.step_toward((0, 0, 0), (5, 0, 0), 10.0, 1.0)
    assert q[0] == pytest.approx(5.0)                       # no overshoot
    q = w.step_toward((0, 0, 0), (-5000, 0, 0), 10.0, 1.0)  # clamped in-bounds
    assert q[0] >= X0 + 0.9


def test_boxes_near(w):
    i = tallest(w)
    cx, cy = (w.lo[i][0] + w.hi[i][0]) / 2, (w.lo[i][1] + w.hi[i][1]) / 2
    assert i in set(w.boxes_near(cx, cy, 25.0).tolist())
    assert len(w.boxes_near(10_000.0, 10_000.0, 10.0)) == 0
