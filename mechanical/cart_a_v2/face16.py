#!/usr/bin/env python3
"""Cart pump A v2.5 lock face = test head KOPF16 (owner 2026-11-30 with the real adapter: "Perfekt, anhand dieses Kopfes und der
Form musst du das Gehaeuse bauen"). TEST ONLY - water only, never on a person.

Single source for the face outline and the hollow edges; package.py installs it into make_face (mf.outline, mf.face) at import,
so the lock face zone (head.py), the shell sections (package.section_at) and every gate use the same geometry. The lock features
inside the outline (bore, bayonet, windows, lock pocket, latch groove, strip, ball channel) are v2.4 / KOPF7 unchanged.

What KOPF16 is (the steps are in head_test.py and docs/STATUS.md):
- outline: the flattened-shell photo trace for the tube (far) half (KOPF14), mirrored onto the near half about the transverse axis
  (owner: both corners of each long edge alike, the tube slot aside), 0.7 longer at the cup end: 49.63 x 19.0, bore 11.86 from the
  near end; sampled at OUTLINE_N rays so the shell sections and the face use the identical polygon;
- inner hollow edges (near wall, hook): a concave quarter round over the full 2.4 hollow depth from v2.4's face-level edge to v2.4's
  floor wall (owner: "innen muss nach innen gecurved sein"); never more material than v2.4;
- underside wall edge ("Aussenwand"): v2.4's convex quarter round, moved into the gap the owner found: its face-level start runs
  2.7 / 3.6 / 4.85 from the edge (side / tube-end corner / across the tube end; the adapter's raised part starts at 3 / 4 / 5.1),
  at least a 0.6 round below it, the wall 0.5 in at the tube end.
"""
from __future__ import annotations

import functools
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "print" / "A_lock"))
import make_face as mf  # noqa: E402

V24_OUTLINE = mf.outline            # FACE4 / KOPF7 superellipse outline (v2.4)
V24_FACE = mf.face
V24_SLICES = mf.hollow_slices

SHELL_X = 24.0                      # KOPF14: the shell trace replaces the v2.4 outline beyond this X
NEAR_EXT = 0.7                      # KOPF15: cup end 0.7 longer (owner: the adapter stood ~1 mm over there)
OUTLINE_N = 192                     # rays of the sampled outline (spacing ~0.7 mm, chord error < 0.03 mm at the tightest corner)
RAY_L, RAY_W = 48.0, 19.0           # ray directions spread like an ellipse of this size: about even spacing along the outline
UNDERSIDE_X0 = 23.2                 # the underside wall edge is reshaped from the lock pocket's near wall on
F16_POINTS = [(22.0, -7.2), (28.5, -7.18), (30.0, -7.0), (31.5, -6.55), (33.0, -6.05), (34.5, -5.65), (36.0, -5.36), (37.77, -5.05),
              (39.5, -4.7), (41.0, -4.4), (43.5, -3.9), (47.0, -3.2)]   # face-level start of the underside wall's round
R16_MIN, EXIT16_MOVE = 0.6, 0.5


def dense(poly: list[tuple[float, float]], step: float = 0.05) -> np.ndarray:
    out = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        a, b = np.array(a), np.array(b)
        k = max(1, int(np.linalg.norm(b - a) / step))
        out += [a + (b - a) * t for t in np.linspace(0, 1, k, endpoint=False)]
    return np.array(out)


def ray_dirs(n: int = OUTLINE_N) -> np.ndarray:
    phi = 2 * np.pi * np.arange(n) / n
    d = np.c_[RAY_L * np.cos(phi), RAY_W * np.sin(phi)]
    return d / np.linalg.norm(d, axis=1)[:, None]


def ray_sample(poly: np.ndarray, centre: np.ndarray, n: int = OUTLINE_N) -> np.ndarray:
    """Points where rays from centre (directions ray_dirs) leave the closed convex polygon poly; counter-clockwise."""
    a = np.asarray(poly, float)
    b = np.roll(a, -1, axis=0)
    e = b - a
    out = []
    for u in ray_dirs(n):
        r = a - centre
        den = u[0] * (-e[:, 1]) + u[1] * e[:, 0]
        ok = np.abs(den) > 1e-12
        den = np.where(ok, den, 1.0)
        t = (r[:, 0] * (-e[:, 1]) + r[:, 1] * e[:, 0]) / den
        s = (u[0] * r[:, 1] - u[1] * r[:, 0]) / den
        hit = ok & (s >= -1e-9) & (s <= 1 + 1e-9) & (t > 0)
        out.append(centre + u * t[hit].max())
    return np.array(out)


def bbox_centre(poly) -> np.ndarray:
    p = np.asarray(poly, float)
    return (p.min(0) + p.max(0)) / 2


@functools.lru_cache(maxsize=1)
def _outline_kopf14() -> tuple:
    """KOPF14: far end from the flat-shell photos (`print/A_lock/adapter_outline_shell.json`), v2.4 up to SHELL_X, convex hull, two
    closed Chaikin passes."""
    from scipy.spatial import ConvexHull
    base = dense(V24_OUTLINE(), 0.05)
    sh_ = np.array(json.loads((Path(mf.__file__).parent / "adapter_outline_shell.json").read_text())["points"])
    y_lo, y_hi, x_hi = base[:, 1].min(), base[:, 1].max(), base[:, 0].max()
    far = np.c_[np.minimum(sh_[:, 0], x_hi), np.clip(sh_[:, 1], y_lo, y_hi)]
    pts = np.vstack([base[base[:, 0] <= SHELL_X], far[far[:, 0] > SHELL_X]])
    v = pts[ConvexHull(pts).vertices]
    for _ in range(2):
        w = np.roll(v, -1, axis=0)
        v = np.vstack([np.c_[0.75 * v + 0.25 * w], np.c_[0.25 * v + 0.75 * w]]).reshape(2, -1, 2).transpose(1, 0, 2).reshape(-1, 2)
    b = np.array(V24_OUTLINE())
    if 0.5 * np.sum(b[:, 0] * np.roll(b[:, 1], -1) - np.roll(b[:, 0], -1) * b[:, 1]) < 0:
        v = v[::-1]
    return tuple((float(x), float(y)) for x, y in v)


def outline_kopf14() -> list[tuple[float, float]]:
    return list(_outline_kopf14())


def mirror_far_half(poly: list[tuple[float, float]], x_mid: float) -> list[tuple[float, float]]:
    """The chain of poly with x >= x_mid (both crossings interpolated) plus its mirror image about x = x_mid, same winding."""
    p = np.array(poly)
    n = len(p)
    inside = p[:, 0] >= x_mid
    start = next(i for i in range(n) if inside[i] and not inside[i - 1])
    chain, i = [], start
    while inside[i]:
        chain.append(p[i])
        i = (i + 1) % n

    def cross(a, b):
        t = (x_mid - a[0]) / (b[0] - a[0])
        return np.array([x_mid, a[1] + t * (b[1] - a[1])])
    c0, c1 = cross(p[start - 1], p[start]), cross(p[i - 1], p[i])
    half = np.vstack([c0, chain, c1])
    mirrored = np.c_[2 * x_mid - half[::-1, 0], half[::-1, 1]]
    return [(float(x), float(y)) for x, y in np.vstack([half, mirrored[1:-1]])]


def outline_kopf15_raw() -> list[tuple[float, float]]:
    """KOPF15/16 outline before sampling (what the KOPF15 and KOPF16 test prints used)."""
    k = outline_kopf14()
    xs = [x for x, _ in k]
    return mirror_far_half(k, (max(xs) + min(xs) - NEAR_EXT) / 2)


@functools.lru_cache(maxsize=1)
def _outline16() -> tuple:
    raw = np.array(outline_kopf15_raw())
    pts = ray_sample(raw, bbox_centre(raw))
    return tuple((float(x), float(y)) for x, y in pts)


def outline16() -> list[tuple[float, float]]:
    """The v2.5 face outline (module X, Y), counter-clockwise, OUTLINE_N points on the KOPF16 outline."""
    return list(_outline16())


def cove_slices() -> list[tuple[float, float, float]]:
    """(top depth, bottom depth, grow) of the hollow: concave quarter round, grow HOLLOW_ROUND at the face, 0 at the floor; finer
    toward the floor, each slice at its top depth (a little more open than the curve)."""
    D, R, n = mf.RAISE_DEPTH, mf.HOLLOW_ROUND, 24
    dj = [D * math.sin(math.pi / 2 * j / n) for j in range(n + 1)]
    return [(dj[j], dj[j + 1], R * math.sqrt(max(0.0, 1.0 - (dj[j] / D) ** 2))) for j in range(n)]


def _ray_hits(p0: np.ndarray, d: np.ndarray, poly: np.ndarray) -> float:
    """Signed distance along d from p0 to the polyline (nearest hit; nan if none)."""
    best = np.nan
    for a, b in zip(poly[:-1], poly[1:]):
        e = b - a
        den = d[0] * (-e[1]) + d[1] * e[0]
        if abs(den) < 1e-12:
            continue
        r = a - p0
        t = (r[0] * (-e[1]) + r[1] * e[0]) / den
        u = (d[0] * r[1] - d[1] * r[0]) / den
        if 0.0 <= u <= 1.0 and (np.isnan(best) or abs(t) < abs(best)):
            best = t
    return best


def underside_edge() -> dict:
    """Underside wall along the boss curve: v2.4 wall w, normal n (toward the outline), per point the face-edge offset f, the wall
    offset g (both along n from w) and the round's radius r = f - g."""
    c = np.array(mf.smooth(mf.FAR_LEFT_CURVE_XY))
    d = np.gradient(c, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    n = np.c_[d[:, 1], -d[:, 0]]
    w = c + n * mf.CLEAR
    k = w[:, 0] >= UNDERSIDE_X0
    w, n = w[k], n[k]
    fl = np.array(mf.smooth(F16_POINTS, 12))
    f = np.array([_ray_hits(wi, ni, fl) for wi, ni in zip(w, n)])
    x = w[:, 0]
    t = np.clip((x - 34.5) / 2.5, 0.0, 1.0)
    exit_g = -EXIT16_MOVE * t * t * (3 - 2 * t)
    g = np.minimum(np.minimum(0.0, f - R16_MIN), exit_g)
    return {"W": w, "n": n, "f": f, "g": g, "r": f - g, "F": w + n * f[:, None], "wall": w + n * g[:, None]}


def underside_tau(e: dict, depth: float) -> np.ndarray:
    """Material edge at this depth (along n from the v2.4 wall): convex quarter circle r from F (level with the face) down to the
    wall (vertical there), then the wall."""
    r, g = e["r"], e["g"]
    rv = np.minimum(r, mf.RAISE_DEPTH)
    q = np.clip((rv - depth) / np.maximum(rv, 1e-6), 0.0, 1.0)
    return np.where(depth < rv, g + r - r * np.sqrt(1.0 - q * q), g)


def _prism_band(lo: np.ndarray, hi: np.ndarray, z0: float, z1: float):
    from build123d import BuildPart, BuildSketch, Plane, Polygon, extrude
    with BuildPart() as bp:
        with BuildSketch(Plane.XY.offset(z0)):
            Polygon(*[tuple(map(float, q)) for q in np.vstack([lo, hi[::-1]])], align=None)
        extrude(amount=z1 - z0)
    return bp.part


def _outline_prism():
    from build123d import BuildPart, BuildSketch, Polygon, extrude
    with BuildPart() as p:
        with BuildSketch():
            Polygon(*mf.outline(), align=None)
        extrude(amount=mf.FACE_Z + 1.0)
    return p.part


def face16():
    """make_face.face() with the v2.5 hollow edges (mf.outline must be outline16)."""
    from build123d import Align, Box, BuildPart, Locations
    e = underside_edge()
    D = mf.RAISE_DEPTH
    fz = mf.FACE_Z
    mf.hollow_slices = lambda: [(0.0, D, 0.0)]
    try:
        sharp = V24_FACE()                                               # sharp hollow edge everywhere
        mf.hollow_slices = cove_slices
        part = V24_FACE()                                                # concave inner edges
    finally:
        mf.hollow_slices = V24_SLICES
    W, n = e["W"], e["n"]
    gmin = float(e["g"].min())
    part = part + (sharp & _prism_band(W + n * (gmin - 0.7), W + n * 3.0, fz - D - 0.01, fz + 0.01))   # underside stretch sharp
    dj = [0.0]
    for j in range(1, 49):                                               # finer at the face (the round), no slice under 0.04
        dz = D * (1 - math.cos(math.pi / 2 * j / 48))                    # (micro slices left 0.06 slivers at the round's start)
        if dz - dj[-1] >= 0.04 or j == 48:
            dj.append(dz)
    steps = len(dj) - 1
    fill = None
    for j in range(steps):                                               # each slice at its middle (a slice-top value notched
        d0, d1 = dj[j], dj[j + 1]                                        # the wall below the round's end: 0.06 slivers)
        t = underside_tau(e, (d0 + d1) / 2)
        part = part - _prism_band(W + n * (gmin - 0.7), W + n * np.maximum(t, 0.0)[:, None], fz - d1, fz - d0 + (1.0 if j == 0 else 0.0))
        idx = np.flatnonzero(t < -0.01)
        for run in (np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1) if idx.size else []):
            if run.size < 2:
                continue
            r_ = slice(run[0], run[-1] + 1)                              # only points whose wall moved in: a neighbour with t >= 0
            sl = _prism_band(W[r_] + n[r_] * t[r_][:, None], W[r_] + n[r_] * 0.05,   # put a 0.05 tooth into the round's void
                             fz - d1 - (0.05 if j == steps - 1 else 0.0), fz - d0)
            fill = sl if fill is None else fill + sl
    if fill is not None:
        with BuildPart() as pk_:                                         # the lock pocket stays open
            with Locations((sum(mf.LOCK_POCKET_X) / 2, sum(mf.LOCK_POCKET_Y) / 2, fz - mf.LOCK_POCKET_DEPTH)):
                Box(mf.LOCK_POCKET_X[1] - mf.LOCK_POCKET_X[0], mf.LOCK_POCKET_Y[1] - mf.LOCK_POCKET_Y[0], mf.LOCK_POCKET_DEPTH + 1,
                    align=(Align.CENTER, Align.CENTER, Align.MIN))
        part = part + ((fill & _outline_prism()) - pk_.part)
    return part - _latch_wedge()


def _latch_wedge():
    """The latch groove's 0.7 roof (v2.4) met the hook's convex round; the concave inner round cuts it to a knife edge (0.08 at the
    MJF check) and leaves thin fins between the groove and the round. Inside the hollow's face-level edge the groove band (its X
    and Y span) is opened down to the groove floor: the roof ends square with its full 0.7 there, the groove opens into the hollow
    (as far as the hollow let it on the KOPF15 / KOPF16 prints too)."""
    from build123d import Align, Box, BuildPart, BuildSketch, Locations, Mode, Plane, Polygon, extrude, offset
    fz = mf.FACE_Z
    wall_y = mf.WIDTH / 2 - mf.BAND_W - mf.CLEAR
    y0, y1 = wall_y - mf.LATCH_DEPTH - 0.2 + 0.2, wall_y + 0.4       # the groove's Y span (make_face.face: centre wall_y - 0.6, 2.0 wide)
    with BuildPart() as w:
        with BuildSketch(Plane.XY.offset(fz - mf.LATCH_Z[1])):       # down to the groove floor: the fins between the groove
            Polygon(*mf.uv(mf.BOSS_UV), align=None)                       # and the concave round go too (0.1-0.26 at the check)
            offset(amount=mf.CLEAR + mf.HOLLOW_ROUND, mode=Mode.REPLACE)
        extrude(amount=mf.LATCH_Z[1] + 1.0)
        with Locations(((mf.LATCH_X[0] + mf.LATCH_X[1]) / 2, (y0 + y1) / 2, fz - mf.LATCH_Z[1])):
            Box(mf.LATCH_X[1] - mf.LATCH_X[0], y1 - y0, mf.LATCH_Z[1] + 1.0, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.INTERSECT)
    return w.part


def install() -> None:
    """make_face uses the v2.5 outline and face from here on (idempotent)."""
    mf.outline = outline16
    mf.face = face16


def uninstall() -> None:
    """Back to the v2.4 (KOPF7) outline and face, for the comparison builds in head_test.py."""
    mf.outline = V24_OUTLINE
    mf.face = V24_FACE
