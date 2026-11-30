#!/usr/bin/env python3
"""Cart pump A lock face test head KOPF11 (one piece, printed like KOPF7). TEST ONLY - water only, never on a person.

Owner 2026-11-30 with KOPF7 in hand (the print that fitted best): it fitted, but its far (tube) end was a rounded rectangle, which
the original adapter is not, and the bottom edge on the right "does not run like that" (look at the adapter photos). The far end of
the outline was squared off on 2026-11-26 (fd227b4: two equal R5 corners, the owner then read the bump in the photo as
perspective). The adapter photos (2026-11-26 13:35 and 2026-11-27 11:04, underside, cup up) show an asymmetric far end: a big
round on one side, and on the other the edge set back with a step where the tube leaves. That is exactly the photo trace in
`print/A_lock/adapter_outline.json` (pump coordinates, mirrored: the adapter lies face to face on the pump) before fd227b4.

KOPF11 = the v2.4 lock face (`head.face_part()`: every lock feature identical to KOPF7 / FACE4, the lock-ball channel) with the
far end of the outline (module X > FAR_X) taken from that trace again: stretched across to the measured 19.0 (the trace was 0.16
narrower there), smoothed (owner: no trace dents). Near end and long edges unchanged (the KOPF7 fit). Printed face up, 6.6 deep,
like KOPF7 (Z_ADJUST -0.15, 0.16 layers, no supports). The nylon halves keep the current outline until the owner has tried
KOPF11 on the real adapter (memory rule: a print-verified fit changes only through a test print next to it).

KOPF12 (owner on KOPF11 2026-11-30, real adapter on it: "fast perfekt"; the rounding at the bottom is 2-3 mm too short, a gap
there, and a dent bottom left that the original does not have): the step where the trace set the edge back was perspective after
all (the owner said so on 2026-11-26) and the long sweep cut the -Y (underside) far corner up to 2.2 mm inside the KOPF7 R5 corner.
KOPF12 keeps the trace for the +Y far round and the far edge, without the step, and the -Y far corner is the v2.4 / KOPF7 R5 corner.

Run: ../../.venv/bin/python head_test.py [KOPF11|KOPF12|KOPF13|KOPF14|KOPF15]  -> ../out/cart_a_v2/print/<name>.stl, ../print/cart_A/<name>.gcode,
head_test_report.json
"""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

import numpy as np
from build123d import Pos, export_stl

import head as hd

mf = hd.mf
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out" / "cart_a_v2" / "print"
STEP_Y = -3.4              # KOPF12: trace above this (+Y round, far edge), the v2.4 R5 corner below it (no step)
FAR_X = 28.4               # splice: the trace's far end starts curving here on both long edges
CHAIKIN = 2                # smoothing passes (removes the trace dents, keeps the step where the tube leaves)
BASE_OUTLINE = mf.outline  # the current (v2.4) outline: FACE4 superellipse fit, far end two R5 corners


def chaikin(pts: list[tuple[float, float]], n: int) -> list[tuple[float, float]]:
    """Corner cutting on an open polyline, end points kept."""
    p = np.array(pts)
    for _ in range(n):
        q = [p[0]]
        for a, b in zip(p[:-1], p[1:]):
            q += [0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b]
        q.append(p[-1])
        p = np.array(q)
    return [tuple(map(float, x)) for x in p]


def far_trace() -> list[tuple[float, float]]:
    """The traced far end, from the +Y edge round to the -Y edge (outline order), stretched to the outline's 19.0 width."""
    tr = json.loads((Path(mf.__file__).parent / "adapter_outline.json").read_text())
    n = len(tr)
    keep = [x > FAR_X for x, _ in tr]
    start = next(i for i in range(n) if keep[i] and not keep[i - 1])
    run = []
    i = start
    while keep[i % n]:
        run.append(tuple(tr[i % n]))
        i += 1
    if run[0][1] < run[-1][1]:
        run = run[::-1]                                   # +Y first
    base = BASE_OUTLINE()
    y_hi, y_lo = max(y for _, y in base), min(y for _, y in base)
    a = (y_hi - y_lo) / (run[0][1] - run[-1][1])
    b = y_hi - a * run[0][1]
    run = [(x, a * y + b) for x, y in run]
    run = [(FAR_X, y_hi)] + run + [(FAR_X, y_lo)]
    return chaikin(run, CHAIKIN)


def far_kopf12() -> list[tuple[float, float]]:
    """+Y round and far edge from the trace (no step), then the v2.4 -Y far corner (R5), +Y first."""
    tr = far_trace()
    upper = [q for q in tr if q[1] >= STEP_Y]
    base = BASE_OUTLINE()
    corner = sorted([q for q in base if q[0] > FAR_X and q[1] < STEP_Y - 1.0], key=lambda q: -q[1])   # far edge -> -Y edge
    y_lo = min(y for _, y in base)
    run = upper + corner + [(FAR_X, y_lo)]
    return chaikin(run, 1)


FAR = {"KOPF11": far_trace, "KOPF12": far_kopf12}


def outline_kopf13() -> list[tuple[float, float]]:
    """KOPF13 (owner on KOPF12 2026-11-30: no dent anywhere, every corner rounded outward with its own radius; the underside far
    corner is not a rounded-rectangle corner, its angle is different): convex hull of the v2.4 / KOPF7 outline up to FAR_X and the
    rectified photo contour beyond it (`print/A_lock/adapter_outline_photo.json`; the tube notch is bridged). The photo is a
    close-up: raised parts at the far end may still be up to ~1 mm too big (owner: think the 3D away) -> a flatbed scan decides."""
    from scipy.spatial import ConvexHull
    base = dense(BASE_OUTLINE(), 0.05)
    ph = np.array(json.loads((Path(mf.__file__).parent / "adapter_outline_photo.json").read_text())["points"])
    y_lo, y_hi, x_hi = base[:, 1].min(), base[:, 1].max(), base[:, 0].max()
    far = ph[ph[:, 0] > FAR_X]
    far = np.c_[np.minimum(far[:, 0], x_hi), np.clip(far[:, 1], y_lo, y_hi)]
    x_far = float(far[:, 0].max())
    c = UNDERSIDE_CORNER                                                # underside far corner: one superellipse arc
    far = far[far[:, 1] > y_lo + c["b"]]                                # photo kept above it (far edge, +Y round)
    t = np.radians(np.linspace(0, 90, 61))
    cx, cy = x_far - c["a"], y_lo + c["b"]
    arc = np.c_[cx + c["a"] * np.cos(t) ** (2 / c["n"]), cy - c["b"] * np.sin(t) ** (2 / c["n"])]
    pts = np.vstack([base[base[:, 0] <= FAR_X], far, arc])
    v = pts[ConvexHull(pts).vertices]                                   # counter-clockwise
    v = bridge_curves(v)                                                # owner: the bridge over the tube notch continues the curve
    b = np.array(BASE_OUTLINE())
    area = 0.5 * np.sum(b[:, 0] * np.roll(b[:, 1], -1) - np.roll(b[:, 0], -1) * b[:, 1])
    if area < 0:
        v = v[::-1]
    return [(float(x), float(y)) for x, y in v]


def bridge_curves(v: np.ndarray, min_len: float = 1.0) -> np.ndarray:
    """Every long straight hull edge at the far end (where the hull bridged a notch of the photo contour, e.g. the tube notch)
    becomes a cubic Bezier that is tangent to the neighbouring edges on both sides: the curvature carries on, still convex
    (the control points lie on the two tangent lines, inside the corner they form)."""
    n = len(v)
    out = []
    for i in range(n):
        p0, p3 = v[i], v[(i + 1) % n]
        out.append(p0)
        chord = np.linalg.norm(p3 - p0)
        if chord < min_len or min(p0[0], p3[0]) < FAR_X + 3.0 or min(abs(p0[1]), abs(p3[1])) > 8.5:
            continue
        d0 = p0 - v[i - 1]; d0 /= np.linalg.norm(d0)                    # incoming direction at p0
        d3 = v[(i + 2) % n] - p3; d3 /= np.linalg.norm(d3)              # outgoing direction at p3
        p1, p2 = p0 + d0 * chord / 3, p3 - d3 * chord / 3
        for t in np.linspace(0, 1, 25)[1:-1]:
            out.append((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3)
    return np.array(out)


# underside (-Y) far corner of KOPF13: the photo's long flat round there is KOPF11's shape, which left a 2-3 mm gap on the real
# adapter (perspective of the raised parts), and KOPF12's R5 has the wrong angle (owner). One arc, taller than wide: it meets the
# far edge 6.8 above the underside (where the photo's far edge stops being straight) and passes the photo's slanted part
# (X 36.6 at Y -7.8), but runs out on the underside only 5.0 from the end (KOPF12: 5.7 / R5, KOPF11: 9.4).
UNDERSIDE_CORNER = {"a": 5.0, "b": 6.8, "n": 2.2}
def outline_kopf14() -> list[tuple[float, float]]:
    """KOPF14 (owner 2026-11-30 took an adapter apart: insert and underside bosses out, the shell lies flat, photographed next to a
    ruler; the slot is where the tube leaves): the far end from those two photos (`print/A_lock/adapter_outline_shell.json`, no
    raised parts left to distort it), convex hull with the v2.4 / KOPF7 outline up to X 24 (the slot is bridged). Shows the far
    edge straight down to about 3 above the underside, a round corner and the underside edge rising slightly over its last 4 mm
    (data: the free-lying shell photo + the slot-end-free photo; the first build used a photo where that corner lay at the ruler)."""
    from scipy.spatial import ConvexHull
    base = dense(BASE_OUTLINE(), 0.05)
    sh_ = np.array(json.loads((Path(mf.__file__).parent / "adapter_outline_shell.json").read_text())["points"])
    y_lo, y_hi, x_hi = base[:, 1].min(), base[:, 1].max(), base[:, 0].max()
    far = np.c_[np.minimum(sh_[:, 0], x_hi), np.clip(sh_[:, 1], y_lo, y_hi)]
    pts = np.vstack([base[base[:, 0] <= SHELL_X], far[far[:, 0] > SHELL_X]])
    v = pts[ConvexHull(pts).vertices]
    for _ in range(2):                                                  # closed corner cutting: rounds the hull's small kinks,
        w = np.roll(v, -1, axis=0)                                      # stays convex
        v = np.vstack([np.c_[0.75 * v + 0.25 * w], np.c_[0.25 * v + 0.75 * w]]).reshape(2, -1, 2).transpose(1, 0, 2).reshape(-1, 2)
    b = np.array(BASE_OUTLINE())
    if 0.5 * np.sum(b[:, 0] * np.roll(b[:, 1], -1) - np.roll(b[:, 0], -1) * b[:, 1]) < 0:
        v = v[::-1]
    return [(float(x), float(y)) for x, y in v]


SHELL_X = 24.0

# KOPF15 (owner on KOPF14 2026-11-30, real adapter on it): (1) at the cup end the adapter stands about 1 mm over -> the near end
# 0.7 longer (cup centre 11.9 from the end: owner's ruler 11-11.5, photo 11.9; FACE4 had 11.17); (2) the hollow edge on the
# underside side: see kopf15_edge(); (3) the owner, on the flat shell photo: the outline is mirror-symmetric about its transverse
# axis ("beide Ecken links gleich und beide Ecken rechts gleich", except where the tube leaves): the two corners of the underside (-Y)
# edge are the same, the two of the strip side (+Y) edge are the same; the underside corners are the tighter ones (more area on
# that side). The far half (traced from the shell, the end that fits) is mirrored onto the near half; the shell photo contour and its
# own mirror image agree within 0.1-0.2 mm (median; 90 % within 0.5-0.7), the slot aside.
NEAR_EXT = 0.7


def mirror_far_half(poly: list[tuple[float, float]], x_mid: float) -> list[tuple[float, float]]:
    """The chain of `poly` with x >= x_mid (both crossings of x = x_mid interpolated) plus its mirror image about x = x_mid, in
    the same winding as `poly`."""
    p = np.array(poly)
    n = len(p)
    inside = p[:, 0] >= x_mid
    start = next(i for i in range(n) if inside[i] and not inside[i - 1])          # first far point after a crossing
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


def outline_kopf15() -> list[tuple[float, float]]:
    k = outline_kopf14()
    xs = [x for x, _ in k]
    x_mid = (max(xs) + min(xs) - NEAR_EXT) / 2
    return mirror_far_half(k, x_mid)


# KOPF15 hollow edge on the underside (-Y) side, in the owner's numbers (adapter, 2026-11-30): its raised part is rounded over its
# full height, starting 3 mm from the edge along the underside and about 4 mm at the tube-end corner; seen from the tube end it
# starts 5.1 from the underside edge at the face and reaches 7.7 at the hollow floor (owner's photo, scaled by the part's 19.0
# width). KOPF14's edge into the hollow was a convex R2 quarter circle, the same way round as the adapter's, so the two could not
# nest (gap, and very likely why it did not lock fully). Owner after three tries (concave ellipse, S, two quarter circles): "die
# ganze Rundung bis oben wie bei KOPF14", carved the other way. So one concave quarter circle from the face edge F (vertical
# there) to the hollow floor (level there), the full 2.4 hollow depth, nothing in between: F 2.7 from the edge along the side
# (adapter 3.0 - 0.3), 3.6 round the corner, 4.65 at the far face (0.45 clear); radius 2.4 (floor end 7.1 at the far face,
# 0.6 clear of the adapter's 7.7). It starts at the lock pocket's far wall (X 27.4: the pocket cuts the edge before it, so the change
# of shape sits in the pocket wall); up to the pocket and on every other hollow edge the face is KOPF14's.
# Face edge F as one smooth curve (module X, Y) through: 2.7 from the underside edge along the side, 3.6 from the edges round
# the tube-end corner, crossing the far face 4.65 from the underside edge (0.45 inside the adapter's 5.1); beyond the far face it
# only has to run on. The cove: a quarter circle R = COVE_R from F (vertical at the face) to the floor (level there), centre on the
# face plane COVE_R in from F; at the far face the floor end is 7.1 from the underside edge (adapter 7.7).
F_POINTS = [(27.0, -7.2), (28.5, -7.18), (30.0, -7.0), (31.5, -6.55), (33.0, -6.05), (34.5, -5.7), (36.0, -5.47), (37.77, -5.25),
            (39.5, -4.95), (41.0, -4.7)]   # tightest bend R 5.6; 2.7 at the side, 3.6 at the corner, 4.65 / floor 7.1 at the far face
COVE_R = 2.4                  # = the hollow depth: the circle meets the floor level
COVE_X0 = 27.4                # starts at the lock pocket's far wall (the pocket cuts the edge before it)


def kopf15_edge() -> dict:
    """Face edge F (dense, from X COVE_X0 on), unit normal m toward the boss, floor end F + m R."""
    f = np.array(mf.smooth(F_POINTS, 12))
    f = f[f[:, 0] >= COVE_X0 - 0.1]
    d = np.gradient(f, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    m = np.c_[-d[:, 1], d[:, 0]]                                         # left of the run toward +X: toward the boss (+Y)
    return {"F": f, "m": m, "floor": f + m * COVE_R}


def kopf15_edge_at(e: dict, depth: float) -> np.ndarray:
    """Material edge at this depth below the face: on the concave quarter circle from F to the floor end."""
    D = mf.RAISE_DEPTH
    t = COVE_R * (1.0 - np.sqrt(max(0.0, 1.0 - (depth / D) ** 2)))
    return e["F"] + e["m"] * t


def kopf15_band():
    """The volume KOPF15 reshapes (underside hollow edge from the lock pocket on): excluded from the lock-feature identity check."""
    from build123d import BuildPart, BuildSketch, Plane, Polygon, extrude
    e = kopf15_edge()
    lo, hi = e["F"] - e["m"] * 4.5, e["F"] + e["m"] * (COVE_R + 0.2)    # the boss-side offset stays under F's bend radius
    with BuildPart() as bp:
        with BuildSketch(Plane.XY.offset(mf.FACE_Z - mf.RAISE_DEPTH - 0.05)):
            Polygon(*[tuple(map(float, q)) for q in np.vstack([lo, hi[::-1]])], align=None)
        extrude(amount=mf.RAISE_DEPTH + 1.0)
    return bp.part


def kopf15_face_setup() -> None:
    """Patch make_face for KOPF15: on the underside curve from the lock pocket on, KOPF14's convex round becomes one concave
    quarter circle (every other hollow edge, the boss outline and the sweep stay KOPF14's)."""
    import math as _m
    from build123d import Align, Box, BuildPart, BuildSketch, Locations, Plane, Polygon, extrude
    e = kopf15_edge()
    orig_face = mf.face
    D = mf.RAISE_DEPTH

    def prism_band(lo: np.ndarray, hi: np.ndarray, z0: float, z1: float):
        with BuildPart() as bp:
            with BuildSketch(Plane.XY.offset(z0)):
                Polygon(*[tuple(map(float, q)) for q in np.vstack([lo, hi[::-1]])], align=None)
            extrude(amount=z1 - z0)
        return bp.part

    def face_kopf15():
        fz = mf.FACE_Z
        part = orig_face()                                               # KOPF14
        m = e["m"]
        steps = 24
        dj = [D * _m.sin(_m.pi / 2 * j / steps) for j in range(steps + 1)]   # finer toward the floor
        fill = None
        for j in range(steps):                                           # each slice at its top depth: cut more, add less
            d0, d1 = dj[j], dj[j + 1]
            edge = kopf15_edge_at(e, d0)
            part = part - prism_band(edge, edge + m * 2.0, fz - d1, fz - d0 + (1.0 if j == 0 else 0.0))   # hollow side (KOPF14 wall <= 1.7 in)
            sl = prism_band(edge - m * 4.5, edge, fz - d1 - (0.05 if j == steps - 1 else 0.0), fz - d0)  # material side
            fill = sl if fill is None else fill + sl
        with BuildPart() as pk_:                                         # the lock pocket stays open
            with Locations((sum(mf.LOCK_POCKET_X) / 2, sum(mf.LOCK_POCKET_Y) / 2, fz - mf.LOCK_POCKET_DEPTH)):
                Box(mf.LOCK_POCKET_X[1] - mf.LOCK_POCKET_X[0], mf.LOCK_POCKET_Y[1] - mf.LOCK_POCKET_Y[0], mf.LOCK_POCKET_DEPTH + 1,
                    align=(Align.CENTER, Align.CENTER, Align.MIN))
        return part + ((fill & hd.prism()) - pk_.part)                  # only inside the outline, lock pocket open
    mf.face = face_kopf15


OUTLINES = {"KOPF13": outline_kopf13, "KOPF14": outline_kopf14, "KOPF15": outline_kopf15}
VARIANT = "KOPF12"


def outline_far_trace() -> list[tuple[float, float]]:
    base = BASE_OUTLINE()
    n = len(base)
    keep = [x <= FAR_X for x, _ in base]
    first_far = next(i for i in range(n) if not keep[i] and keep[i - 1])
    last_far = next(i for i in range(n) if not keep[i] and keep[(i + 1) % n])
    far = FAR[VARIANT]()
    if base[first_far][1] < base[last_far][1]:            # the base runs -Y -> +Y over the far end: match it
        far = far[::-1]
    out, i = [], (last_far + 1) % n
    while i != first_far:
        out.append(base[i])
        i = (i + 1) % n
    return out + far[1:-1]


def dense(poly: list[tuple[float, float]], step: float = 0.05) -> np.ndarray:
    out = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        a, b = np.array(a), np.array(b)
        k = max(1, int(np.linalg.norm(b - a) / step))
        out += [a + (b - a) * t for t in np.linspace(0, 1, k, endpoint=False)]
    return np.array(out)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    mf.FACE_Z = mf.MODULE_DEPTH
    cur = hd.face_part()
    inner_cur = hd.prism_inset(1.0)
    mf.outline = OUTLINES.get(VARIANT, outline_far_trace)
    if VARIANT == "KOPF15":
        kopf15_face_setup()
    try:
        new = hd.face_part()
        inner_new = hd.prism_inset(1.0)
        new_outline = mf.outline()
        changed = kopf15_band() if VARIANT == "KOPF15" else None
    finally:
        mf.outline = BASE_OUTLINE
    region = inner_cur & inner_new                                     # lock features: compared 1 mm inside both outlines
    if changed is not None:
        region = region - changed                                      # KOPF15: everything but the reshaped underside hollow edge
    a, b = new & region, cur & region
    d1, d2 = a - b, b - a
    v1 = sum(s.volume for s in d1.solids()) if d1 is not None else 0.0
    v2 = sum(s.volume for s in d2.solids()) if d2 is not None else 0.0
    oc, on = dense(BASE_OUTLINE()), dense(new_outline)
    dev = np.sqrt(((on[:, None] - oc[None]) ** 2).sum(-1)).min(1)
    bb = new.bounding_box()
    part = Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * new   # centred like KOPF7, face up
    stl = OUT / f"{VARIANT}.stl"
    gcode = HERE.parent / "print" / "cart_A" / f"{VARIANT}.gcode"
    export_stl(part, str(stl), tolerance=0.01, angular_tolerance=0.1)
    pb = part.bounding_box()
    rep = {"solids": len(part.solids()), "valid": part.is_valid, "bbox_mm": [round(pb.max.X - pb.min.X, 2), round(pb.max.Y - pb.min.Y, 2),
                                                                            round(pb.max.Z - pb.min.Z, 2)],
           "lock_features_vs_v24_mm3": {"new_minus_v24": round(v1, 4), "v24_minus_new": round(v2, 4)},
           "outline_moved_max_mm": round(float(dev.max()), 3), "outline_moved_where": [round(float(x), 2) for x in on[dev.argmax()]],
           "far_x": FAR_X, "chaikin": CHAIKIN, "outline_new": [[round(x, 3), round(y, 3)] for x, y in new_outline]}
    env = dict(os.environ, Z_ADJUST="-0.15", EXTRA_JSON=json.dumps({"layer_height": 0.16, "adaptive_layer_height_enabled": False,
                                                                     "support_enable": False}))
    subprocess.run(["bash", str(HERE.parent / "print" / "slice_sv01pro.sh"), str(stl), str(gcode)], check=True, env=env)
    rep["variant"] = VARIANT
    rep["gcode"] = str(gcode.relative_to(HERE.parent.parent))
    rep["pass"] = rep["solids"] == 1 and rep["valid"] and v1 < 0.01 and v2 < 0.01
    (OUT / "head_test_report.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps({k: v for k, v in rep.items() if k != "outline_new"}, indent=1))


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        VARIANT = sys.argv[1]
    main()
