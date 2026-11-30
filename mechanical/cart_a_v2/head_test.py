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

Run: ../../.venv/bin/python head_test.py [KOPF11|KOPF12]  -> ../out/cart_a_v2/print/<name>.stl, ../print/cart_A/<name>.gcode,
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
    pts = np.vstack([base[base[:, 0] <= FAR_X], far])
    v = pts[ConvexHull(pts).vertices]                                   # counter-clockwise
    b = np.array(BASE_OUTLINE())
    area = 0.5 * np.sum(b[:, 0] * np.roll(b[:, 1], -1) - np.roll(b[:, 0], -1) * b[:, 1])
    if area < 0:
        v = v[::-1]
    return [(float(x), float(y)) for x, y in v]


OUTLINES = {"KOPF13": outline_kopf13}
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
    try:
        new = hd.face_part()
        inner_new = hd.prism_inset(1.0)
        new_outline = mf.outline()
    finally:
        mf.outline = BASE_OUTLINE
    region = inner_cur & inner_new                                     # lock features: compared 1 mm inside both outlines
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
