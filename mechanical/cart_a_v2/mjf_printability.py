#!/usr/bin/env python3
"""Cart pump A, nylon order: printability check against JLC3DP's MJF rules. TEST ONLY - water only, never on a person.

JLC3DP MJF (PA12) design rules (jlc3dp.com design guideline / MJF service page, read 2026-11-29): wall >= 0.8 mm (1.0 recommended),
hole d >= 1.5 mm (shallow), assembly clearance 0.2-0.4 mm, details >= 0.5-0.8 mm, enclosed hollows need escape holes >= 2.5 mm.
Wall thickness: on every B-rep face a few sample points (triangle centres of the face's own tessellation), a ray from the point into
the material along the inward normal, the nearest exit = local thickness (exact OCCT intersection, not the STL). Holes: every
concave cylindrical face (a hole or a slot end) with its diameter. Enclosed hollows: the number of shells of each solid.
Run: OP_MJF=1 ../../.venv/bin/python mjf_printability.py  -> ../out/cart_a_v2_mjf/print/printability_report.json
"""
from __future__ import annotations

import json
import os
import random
import time

if os.environ.get("OP_MJF") != "1":
    raise SystemExit("run with OP_MJF=1")

from build123d import Axis, GeomType, Vector, import_step

import shells as sh

WALL_MIN, WALL_REC, HOLE_MIN = 0.8, 1.0, 1.5
SAMPLES_PER_FACE = 6


def face_samples(face, n: int) -> list[tuple[Vector, Vector]]:
    verts, tris = face.tessellate(0.05, 0.3)
    pts = [(verts[a] + verts[b] + verts[c]) * (1 / 3) for a, b, c in tris]
    random.Random(1).shuffle(pts)
    out = []
    for p in pts[:n]:
        try:
            nrm = face.normal_at(p)
        except Exception:
            continue
        out.append((p, nrm))
    return out


def thickness(solid, p: Vector, n: Vector) -> float | None:
    """Distance from p through the material to the next boundary. The inward direction is found by an inside test (normal_at is
    not always oriented with the face), hits closer than 0.06 mm (the start face itself: sample points are tessellation centres, up to 0.05 off a curved face) are ignored."""
    n = n.normalized()
    if solid.is_inside(p - n * 0.02):
        d = -n
    elif solid.is_inside(p + n * 0.02):
        d = n
    else:
        return None                       # sliver / edge point: no material 0.02 deep on either side
    best = None
    for q in solid.find_intersection_points(Axis(p, d)):
        q = q[0] if isinstance(q, tuple) else q
        t = (q - p).dot(d)
        if t > 0.06 and (best is None or t < best):     # tessellation centres sit up to 0.05 off a curved face
            best = t
    return best


def check(name: str, solid) -> dict:
    t0 = time.time()
    faces = solid.faces()
    thin, rec, n_samples = [], [], 0
    for i, f in enumerate(faces):
        for p, n in face_samples(f, SAMPLES_PER_FACE):
            t = thickness(solid, p, n)
            n_samples += 1
            if t is None:
                continue
            rec_ = {"t": round(t, 3), "at": [round(p.X, 2), round(p.Y, 2), round(p.Z, 2)], "face": i, "type": str(f.geom_type)}
            if t < WALL_MIN:
                thin.append(rec_)
            elif t < WALL_REC:
                rec.append(rec_)
    holes = []
    for i, f in enumerate(faces):
        if f.geom_type != GeomType.CYLINDER:
            continue
        circles = [e for e in f.edges() if e.geom_type == GeomType.CIRCLE and e.is_closed]
        if not circles:
            continue                      # a fillet or a part of a round, not a hole
        r = circles[0].radius
        c = circles[0].arc_center
        if 2 * r < 3.0:
            holes.append({"d": round(2 * r, 3), "at": [round(c.X, 2), round(c.Y, 2), round(c.Z, 2)], "face": i,
                          "hole": not solid.is_inside(c)})
    small_holes = [h for h in holes if h["hole"] and h["d"] < HOLE_MIN]
    shells = len(solid.shells())

    def worst(lst):
        return sorted(lst, key=lambda r: r["t"])[:25]
    return {"faces": len(faces), "samples": n_samples, "thin_below_0.8": len(thin), "below_1.0": len(rec),
            "worst_thin": worst(thin), "worst_below_1.0": worst(rec),
            "holes_under_3mm": sorted({h["d"] for h in holes if h["hole"]}), "holes_below_1.5": small_holes,
            "shells": shells, "seconds": round(time.time() - t0, 1)}


def main() -> None:
    out = sh.OUT
    parts = {"bottom": import_step(str(out / "OpenTube_A_bottom.step")), "top": import_step(str(out / "OpenTube_A_top.step")),
             "pusher_tab": import_step(str(out / "OpenTube_A_pusher_tab.step"))}
    ex = sh.extra_parts()
    parts["yoke"], parts["button_plunger"] = ex["yoke"], ex["button_plunger"]
    rep = {}
    for k, s in parts.items():
        s = s.solids()[0] if hasattr(s, "solids") and len(s.solids()) == 1 else s
        rep[k] = check(k, s)
        print(k, {kk: rep[k][kk] for kk in ("faces", "samples", "thin_below_0.8", "below_1.0", "holes_under_3mm", "shells", "seconds")},
              flush=True)
    (out / "printability_report.json").write_text(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
