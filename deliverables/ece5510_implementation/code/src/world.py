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

# PACKAGE NOTE (ece5510_implementation, the ECE 5510 implementation
# submission): the two real-map assets live OUTSIDE the repo on the
# author's machine, so the paths above cannot resolve on a clean one.
# This package ships BYTE-IDENTICAL copies (same basenames) under
# ../data/ — sha256 recorded in evidence/logs/map_assets_sha256.log —
# and _asset() redirects to them ONLY when the requested path does not
# exist. Identical bytes => identical arrays => identical digests: on
# the author machine nothing changes, and a clean machine reproduces
# the same scenario.json digests. PPO's rl_coord stages run on
# World.empty() and need no map at all; this matters only for the
# s1/s2/x1 real-map scenario family the test battery also covers.
import os as _os

def _asset(p: str) -> str:
    if _os.path.exists(p):
        return p
    local = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)),
                          _os.pardir, "data", _os.path.basename(p))
    return local if _os.path.exists(local) else p

CELL, X0, YMAX, N = 5.0, -500.0, 500.0, 201      # D9 convention, verbatim
APW_MM = 20.955                                  # 35mm-equivalent aperture width

_EPS = 1e-9


class World:
    """flat x-y world with a heightfield and 778 solid boxes. no zones —
    the user killed that system; navigation here is continuous."""

    def __init__(self, terrain_npy: str = TERRAIN_NPY, geom_npz: str = GEOM_NPZ):
        terrain_npy, geom_npz = _asset(terrain_npy), _asset(geom_npz)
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

    def remove_boxes(self, idxs):
        """world MUTATION for the work law (s2): delete AABBs by index —
        the debris a push_debris lane-clearing shove moves out of the way.
        the mutation is never allowed to live only in memory: every
        removal is ledgered by rollout (world_edits.jsonl) and check.py
        REPLAYS it, so a trace that claims a shove happened must show it.
        indices are numpy-load-order stable, so the ledger rows (int idxs)
        are themselves deterministic."""
        keep = np.ones(len(self.lo), bool)
        keep[np.asarray(idxs, dtype=int)] = False
        self.lo = self.lo[keep]
        self.hi = self.hi[keep]
        self.name = [n for i, n in enumerate(self.name) if keep[i]]

    def aerial_blind(self, marker, cam: dict, z: float | None = None,
                     grid_m: float = 15.0) -> tuple[bool, tuple | None]:
        """the s2 law-maker: is there ANY aerial angle from which this
        marker resolves? sweep vantage points on a grid_m grid under the
        resolve algebra, and answer blind only if EVERY vantage that the
        pinhole law can resolve (world.cam_sees short-circuits at
        px < min_px, exactly like a real camera) has its LOS blocked.

        vantage altitude law:
          z=None   vantage at ground(v)+80 — a STRICT law: a superset of
                   every possible hover altitude over every point, so
                   passing it means NO hover anywhere could ever confirm.
          z=float  one exact plane — the plane a specific UAV spawn
                   actually hovers at (move_mode hover keeps z fixed).

        returns (blind, vantage) — the closest (highest-px) vantage that
        DID resolve, so a failure message can name the angle that broke
        the blindness. pure read-only geometry; zero RNG; no mutation."""
        mx, my, mz = (float(v) for v in marker)
        size = cam.get("marker_size_m", 1.2)
        min_px = cam.get("min_px", 2.0)
        # resolve range at exactly min_px (the pinhole law inverted)
        R = cam["focal_mm"] * size / (min_px * cam.get("apw_mm", APW_MM)) * \
            cam["res_x"]
        vantages = []
        gx = int(np.floor(R / grid_m))
        for i in range(-gx, gx + 1):
            vx = mx + i * grid_m
            for j in range(-gx, gx + 1):
                vy = my + j * grid_m
                if not self.in_grid(vx, vy):
                    continue
                vz = (self.ground_at(vx, vy) + 80.0) if z is None else z
                if vz <= mz + 1.0:
                    continue                # a vantage at/below the marker
                d = ((vx - mx) ** 2 + (vy - my) ** 2 + (vz - mz) ** 2) ** 0.5
                if d > R:                   # cannot resolve: the law says
                    continue                # NO without even testing LOS
                vantages.append((d, vx, vy, vz))
        resolved = []
        for _d, vx, vy, vz in sorted(vantages):     # closest (best px) first
            ok, _px, dist = self.cam_sees(cam, (vx, vy, vz), (mx, my, mz),
                                          size, min_px)
            if not ok:                      # short-circuited or LOS blocked
                continue
            resolved.append((vx, vy, vz, dist))
            break                           # ONE clear resolving angle is
        return (not resolved, resolved[0] if resolved else None)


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

    # the work law's world mutation (s2): removing the occluder that
    # blocked a ray must CLEAR that same ray, and the caches must stay
    # consistent (lo/hi/name all shrink together).
    w2 = World()
    say(w2.los_blocked(a, b), f"fresh load: {w2.name[tall].split('/')[-1]} still blocks")
    w2.remove_boxes([tall])
    say(not w2.los_blocked(a, b), "remove_boxes([tall]) -> the ray now CLEARS")
    say(len(w2.lo) == len(w2.hi) == len(w2.name) == 777,
        "lo/hi/name shrink together (no orphaned cache rows)")
    say(sorted(w2.name) == sorted(n for i, n in enumerate(World().name)
                                  if i != tall),
        "the removed index is exactly the one claimed gone")

    # aerial_blind sanity on a KNOWN-open spot: the corner camera test
    # above proved crash-free sky there, so a marker on the ground under
    # that corner must NOT be reported blind.
    say(w.boxes_near(x0c, y0c, 50.0).size == 0,
        "corner still box-free for the aerial_blind sanity probe")
    blind, v = w.aerial_blind((x0c, y0c, w.ground_at(x0c, y0c) + 0.6),
                              cam, grid_m=20.0)
    say(not blind and v is not None,
        f"aerial_blind says NOT blind for an open marker (clear vantage "
        f"{tuple(round(c, 1) for c in v) if v else None})")

    print("WORLD_CHECK_OK" if ok else "WORLD_CHECK_FAILED")
    return ok


if __name__ == "__main__":
    sys.exit(0 if _check() else 1)
