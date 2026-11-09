#!/usr/bin/env python3
"""world.py — terrain, obstacles, radio/camera LOS, kinematics, camera law.

PURE NUMPY, read-only reuse of the class project's world_v1 exports (same
conventions the baseline's routes.py established, D9):
  * terrain_heights.npy: 201x201 float32, 5 m cell, x0=-500, y_max=500,
    row0 = north; bilinear here for a smooth ride.
  * world_v1_geom.npz: 778 AABBs (obs_lo/obs_hi/obs_name) — in the baseline
    they made roads drivable; HERE they are also what BLOCKS RADIO.

the two laws this module owns:
  * los(a, b): straight-line ray vs the AABB pile (3D slab test) and vs the
    terrain (sampled) — a building or a hill cuts a radio link.
  * pixels(focal, size, dist): the baseline's pinhole law, unchanged:
    px = focal_mm * size_m / dist_m * res_x / apw_mm; a camera resolves
    when px >= min_px AND los is clear. contact is still the permission
    to know.

run `python3 -I src/world.py check` for WORLD_CHECK_OK / _FAILED.
"""
from __future__ import annotations

import sys
import numpy as np

TERRAIN_NPY = ("/home/michael/projects/Class/FinalProject/environment_snapshot/"
               "world_v1_2026-11-02/assets/world_v1/environment/terrain_heights.npy")
GEOM_NPZ = "/home/michael/projects/Class/FinalProject/data/world_v1_geom.npz"

CELL, X0, YMAX, N = 5.0, -500.0, 500.0, 201      # D9 convention, verbatim
APW_MM = 20.955                                  # 35mm-equivalent aperture width

_EPS = 1e-9


class World:
    """flat x-y world with a heightfield and 778 solid boxes. no zones —
    the user killed that system; navigation here is continuous."""

    def __init__(self, terrain_npy: str = TERRAIN_NPY, geom_npz: str = GEOM_NPZ):
        self.terr = np.load(terrain_npy)
        z = np.load(geom_npz, allow_pickle=True)
        self.lo = np.asarray(z["obs_lo"], float)
        self.hi = np.asarray(z["obs_hi"], float)
        self.name = [str(s) for s in z["obs_name"]]

    @classmethod
    def empty(cls):
        """flat empty world for unit tests that don't need the real map."""
        w = object.__new__(cls)
        w.terr = np.zeros((N, N), np.float32)
        w.lo = np.zeros((0, 3)); w.hi = np.zeros((0, 3)); w.name = []
        return w

    # ------------------------------------------------------------- terrain

    def in_grid(self, x: float, y: float) -> bool:
        return X0 <= x <= X0 + (N - 1) * CELL and YMAX - (N - 1) * CELL <= y <= YMAX

    def ground_at(self, x: float, y: float) -> float:
        """bilinear ground height; 1e9 outside the grid (unreachable), the
        same convention routes.py uses."""
        r, c = (YMAX - y) / CELL, (x - X0) / CELL
        r0, c0 = int(np.floor(r)), int(np.floor(c))
        if not (0 <= r0 < N - 1 and 0 <= c0 < N - 1):
            return 1e9
        fr, fc = r - r0, c - c0
        t = self.terr
        a = t[r0, c0] * (1 - fr) + t[r0 + 1, c0] * fr
        b = t[r0, c0 + 1] * (1 - fr) + t[r0 + 1, c0 + 1] * fr
        return float(a * (1 - fc) + b * fc)

    def _ground_at_many(self, xs: np.ndarray, ys: np.ndarray) -> np.ndarray:
        """vectorized bilinear for LOS terrain sampling (outside -> -1e9 so
        it never blocks a ray that leaves the map edges sideways)."""
        r = (YMAX - ys) / CELL
        c = (xs - X0) / CELL
        r0 = np.floor(r).astype(int)
        c0 = np.floor(c).astype(int)
        ok = (r0 >= 0) & (r0 < N - 1) & (c0 >= 0) & (c0 < N - 1)
        r0c, c0c = np.clip(r0, 0, N - 2), np.clip(c0, 0, N - 2)
        fr, fc = r - r0c, c - c0c
        t = self.terr
        a = t[r0c, c0c] * (1 - fr) + t[r0c + 1, c0c] * fr
        b = t[r0c, c0c + 1] * (1 - fr) + t[r0c + 1, c0c + 1] * fr
        g = a * (1 - fc) + b * fc
        return np.where(ok, g, -1e9)

    # ---------------------------------------------------------------- LOS

    def los_blocked(self, a, b, *, boxes: bool = True, terrain: bool = True,
                    sample_m: float = 2.0) -> bool:
        """straight ray a->b blocked by any AABB or by the ground itself.
        grazing hits (slab overlap under eps) don't count."""
        a = np.asarray(a, float)
        b = np.asarray(b, float)
        d = b - a
        if boxes and len(self.lo):
            # 3D slab test, per-axis entry/exit; d==0 axes handled
            # explicitly (inside the slab -> no constraint on that axis,
            # outside -> can never hit this box).
            with np.errstate(divide="ignore", invalid="ignore"):
                inv = np.where(d != 0.0, 1.0 / d, np.inf)
                t1 = (self.lo - a) * inv
                t2 = (self.hi - a) * inv
            entry = np.minimum(t1, t2)
            exit_ = np.maximum(t1, t2)
            flat = (d == 0.0)[None, :]
            inside = (a >= self.lo) & (a <= self.hi)
            entry = np.where(flat, np.where(inside, -np.inf, np.inf), entry)
            exit_ = np.where(flat, np.where(inside, np.inf, -np.inf), exit_)
            tmin = entry.max(axis=1)
            tmax = exit_.min(axis=1)
            if (np.minimum(tmax, 1.0) - np.maximum(tmin, 0.0) > _EPS).any():
                return True
        if terrain:
            dist = float(np.linalg.norm(d))
            n = max(2, int(np.ceil(dist / sample_m)) + 1)
            t = np.linspace(0.0, 1.0, n)[1:-1]          # endpoints exempt
            if len(t) == 0:
                return False
            px = a[0] + t * d[0]
            py = a[1] + t * d[1]
            pz = a[2] + t * d[2]
            if (self._ground_at_many(px, py) > pz + _EPS).any():
                return True
        return False

    def los(self, a, b, **kw) -> bool:
        return not self.los_blocked(a, b, **kw)

    # ---------------------------------------------------------- camera law

    @staticmethod
    def pixels(focal_mm: float, size_m: float, dist_m: float,
               res_x: int, apw_mm: float = APW_MM) -> float:
        """the baseline's pinhole law, verbatim (policy.py px_size)."""
        return focal_mm * size_m / max(dist_m, 1.0) * (res_x / apw_mm)

    def cam_sees(self, cam: dict, obs: tuple, tgt: tuple, size_m: float,
                 min_px: float) -> tuple[bool, float, float]:
        """(resolves, pixels, dist) — dist is 3D center-to-center. cam needs
        focal_mm + res_x (apw_mm optional). the FOV cone is the agent
        layer's business; this is the resolve + LOS half of the law."""
        o = np.asarray(obs, float)
        g = np.asarray(tgt, float)
        dist = float(np.linalg.norm(g - o))
        px = self.pixels(cam["focal_mm"], size_m, dist, cam["res_x"],
                         cam.get("apw_mm", APW_MM))
        if px < min_px:
            return False, px, dist
        return (not self.los_blocked(o, g)), px, dist

    # ---------------------------------------------------------- kinematics

    def step_toward(self, pos, tgt, speed: float, dt: float):
        """point-mass move toward tgt; no path planning here (that's the
        agent layer's job) — just advance and stay inside the grid bounds."""
        p = np.asarray(pos, float)
        g = np.asarray(tgt, float)
        d = g - p
        dist = float(np.linalg.norm(d))
        if dist <= speed * dt or dist == 0.0:
            q = g
        else:
            q = p + d * (speed * dt / dist)
        q[0] = min(max(q[0], X0 + 1.0), X0 + (N - 1) * CELL - 1.0)
        q[1] = min(max(q[1], YMAX - (N - 1) * CELL + 1.0), YMAX - 1.0)
        return q

    # ---------------------------------------------------- wreckage helpers

    def boxes_near(self, x: float, y: float, r_m: float):
        """indices of AABBs whose x-y footprint is within r_m of (x,y) —
        the wreck footprint a rover pushes through (DESIGN §7)."""
        if not len(self.lo):
            return np.arange(0)
        cx = (self.lo[:, 0] + self.hi[:, 0]) / 2.0
        cy = (self.lo[:, 1] + self.hi[:, 1]) / 2.0
        return np.nonzero((np.abs(cx - x) <= r_m) & (np.abs(cy - y) <= r_m))[0]


# ------------------------------------------------------------------ gate

def _check() -> bool:
    ok = True

    def say(cond, what):
        nonlocal ok
        ok = ok and bool(cond)
        print(f"  {'ok ' if cond else 'FAIL'} {what}")

    w = World()
    say(w.terr.shape == (N, N), f"terrain grid {w.terr.shape} == {N}x{N}")
    say(len(w.lo) == 778, f"{len(w.lo)} obstacle AABBs loaded (want 778)")

    # ground sampler hits a grid node exactly
    say(abs(w.ground_at(X0, YMAX) - float(w.terr[0, 0])) < 1e-6,
        "ground_at at a grid node == that cell value")
    say(w.ground_at(10_000.0, 0.0) == 1e9, "outside grid -> 1e9 (unreachable)")

    # a ray through a tall box is blocked; the same ray above the roof is clear
    tall = int(np.argmax(w.hi[:, 2] - w.lo[:, 2]))
    mid = (w.lo[tall] + w.hi[tall]) / 2.0
    span = (w.hi[tall][0] - w.lo[tall][0]) / 2.0 + 40.0
    a = (mid[0] - span, mid[1], mid[2])
    b = (mid[0] + span, mid[1], mid[2])
    say(w.los_blocked(a, b), f"ray through {w.name[tall].split('/')[-1]} is blocked")
    up = float(w.hi[tall][2]) + 10.0
    say(w.los((mid[0] - span, mid[1], up), (mid[0] + span, mid[1], up)),
        "same ray 10 m above the roof is clear")
    say(w.los_blocked(a, b) == w.los_blocked(b, a), "LOS is symmetric")

    # camera law: monotone in distance, threshold crossing matches algebra
    cam = {"focal_mm": 8.0, "res_x": 1920}
    px_near = World.pixels(8.0, 1.2, 100.0, 1920)
    px_far = World.pixels(8.0, 1.2, 400.0, 1920)
    say(px_near > px_far, "pixels monotone decreasing with distance")
    d2 = 8.0 * 1.2 * 1920 / (2.0 * APW_MM)          # resolve dist at exactly 2 px
    x0c, y0c = X0 + 10.0, YMAX - 10.0               # map corner: no boxes there
    say(not w.boxes_near(x0c, y0c, 50.0).size, "map corner chosen is box-free")
    sees, _, _ = w.cam_sees(cam, (x0c, y0c, 400), (x0c + d2 - 1, y0c, 400), 1.2, 2.0)
    say(sees, f"resolve range algebra ~{d2:.0f} m checks out")
    sees_far, px_far2, dist_far = w.cam_sees(
        cam, (x0c, y0c, 400), (x0c + d2 + 20, y0c, 400), 1.2, 2.0)
    say(not sees_far and px_far2 < 2.0,
        f"20 m past that range -> only {px_far2:.2f}px, does NOT resolve")

    e = World.empty()
    say(e.los((0, 0, 1), (400, 400, 1)), "empty world: long low ray is clear")

    print("WORLD_CHECK_OK" if ok else "WORLD_CHECK_FAILED")
    return ok


if __name__ == "__main__":
    sys.exit(0 if _check() else 1)
