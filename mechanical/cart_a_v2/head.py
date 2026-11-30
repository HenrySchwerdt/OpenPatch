#!/usr/bin/env python3
"""Cart pump A v2.2 lock face zone (the former separate head). TEST ONLY - water only, never on a person.

Owner 2026-11-28: the separate head never looked or sat seamless (other print orientation, the halves came out 0.15 lower, a
first-layer notch at its back edge). From v2.2 the front 6.6 mm (x 65.26-71.86) are part of both shell halves: the outer skin runs
through to the face in exactly the Accu-Chek adapter outline, and the tested lock face (make_face.face(): bore, bayonet, windows,
hollow, band, latch groove, lock notch, lock pocket, seal recess) is cut into the halves. The seam runs through the bore axis.
v2.3 (owner 2026-11-28, TEST4 loose and slipping): the face is FACE4 again (outline, bore position 9.90 / 11.17, lock pocket 5.8),
the print that fitted best; the lock features inside the outline are identical to FACE4 (checked: zero volume difference).
v2.5 (owner 2026-11-30 on the KOPF16 test head: "Perfekt"): outline and hollow edges from face16.py (installed into make_face by
package.py); bore position, bayonet, windows, lock pocket, latch groove and strip unchanged.

This module gives the zone in pump coordinates:
- zone_placed(): the solid zone (adapter-outline prism minus every lock-face feature minus the lock ball / pin bore);
- cut_placed(): what the lock face removes from the solid zone (the features + the pin bore).
The shells fuse zone_placed() onto the body (its outline equals the body section at the joint) and split it at the seam.
The lock ball + pin bore lies just under the seam: it becomes a channel open to the seam in the bottom half, closed by the top half.
Run: ../../.venv/bin/python head.py (writes ../out/cart_a_v2/head.stl = the zone, for the renders and the package check)
"""
from __future__ import annotations

import json
import math

from build123d import (Align, BuildPart, BuildSketch, Cylinder, Locations, Mode, Plane, Polygon, Solid, Vector, Wire, Face,
                       export_stl, extrude)

import package as pk

mf = pk.mf
# lock ball + pin bore: module X, Y, bore d, opening d (KOPF9 values). The pin pushes the board's lock switch lever, so its axis follows
# the board (package.LOCK_PIN_Y / _Z); v2.3 (FACE4 bore position): module (26.29, -1.67), 0.29 further out in the hollow than KOPF9
# v2.5 (owner 2026-11-30: "die Oeffnung in dem Kopf ... war nicht rund"; and the travel check): the channel was a round bore plus a
# slot up to the seam (for printing the FDM halves without a roof), so the ball could wander toward the seam, and the d1.7 opening
# was a 0.3 thick ring BELOW the floor: the ball stood only 0.17 above the floor, the locked adapter (0.1 above the floor) pushed it
# 0.07, while the lock switch needs the 0.37 the board interface was laid out for (pin tip 64.85 free -> 64.48 locked, ON 64.68).
# Now: a plain round bore (it lies wholly in the bottom half, 0.62 under the seam) and a conical seat whose d1.7 rim IS the floor
# surface: the ball stands 0.47 proud, 0.37 travel. Bore d2.35 in MJF (its holes come out ~0.1 small; the 2.0 ball and d2 pin slide).
BALL_D = 2.0
PIN = (pk.LOCK_PIN_Y - pk.YC, pk.LOCK_PIN_Z - pk.ZC, 2.35 if pk.MJF else 2.15, 1.7)
SEAT_H = 0.3                 # cone from the bore (SEAT_H under the floor) to the d1.7 rim in the floor surface


def _bore(px: float, py: float, d: float, z0: float, z1: float) -> Solid:
    with BuildPart() as c:
        with Locations((px, py, z0)):
            Cylinder(d / 2, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return c.part


def _seat(px: float, py: float, d_bore: float, d_rim: float, z_rim: float, h: float) -> Solid:
    """Cone from d_bore at z_rim - h up to d_rim at z_rim, plus d_rim up to 1 above (into the hollow)."""
    from build123d import Cone
    with BuildPart() as c:
        with Locations((px, py, z_rim - h)):
            Cone(d_bore / 2, d_rim / 2, h, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations((px, py, z_rim - 0.001)):
            Cylinder(d_rim / 2, 1.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return c.part


def ball_free_top() -> float:
    """Height of the free ball's top over the hollow floor (it rests on the d1.7 rim in the floor surface)."""
    return BALL_D / 2 - math.sqrt((BALL_D / 2) ** 2 - (PIN[3] / 2) ** 2)


def face_part() -> Solid:
    """make_face.face() (exact adapter outline, MODULE_DEPTH deep) minus the lock ball / pin bore, in module coordinates."""
    mf.FACE_Z = mf.MODULE_DEPTH
    part = mf.face()
    px, py, bore, opening = PIN
    floor = mf.FACE_Z - mf.RAISE_DEPTH
    part = part - _bore(px, py, bore, -1.0, floor - SEAT_H + 0.001)            # ball + pin bore from the zone's back face
    part = part - _seat(px, py, bore, opening, floor, SEAT_H)                    # conical seat, rim in the floor: ball 0.47 proud
    return part


def prism() -> Solid:
    with BuildPart() as p:
        with BuildSketch():
            Polygon(*mf.outline(), align=None)
        extrude(amount=mf.MODULE_DEPTH)
    return p.part


def prism_inset(d: float) -> Solid:
    """The zone's outline inset by d, extruded over the zone depth (+0.2 in front of the face), module coordinates."""
    from build123d import offset
    with BuildPart() as p:
        with BuildSketch():
            Polygon(*mf.outline(), align=None)
            offset(amount=-d, mode=Mode.REPLACE)
        extrude(amount=mf.MODULE_DEPTH + 0.2)
    return p.part


def place(part: Solid) -> Solid:
    """Module -> pump coordinates (keeps the bayonet chirality): module X -> +y, Y -> +z, Z -> +x; back face at the joint."""
    pl = Plane(origin=(pk.X_FACE - mf.MODULE_DEPTH, pk.YC, pk.ZC), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    return part.moved(pl.location)


def zone_placed() -> Solid:
    return place(face_part())


def cut_placed() -> Solid:
    """Everything the lock face removes from the solid zone (features + pin bore), pump coordinates."""
    return place(prism() - face_part())


def adapter_placed() -> tuple[Solid, Solid]:
    """Original adapter dummy (locked) + needle on the face, pump coordinates, from make_face.adapter_dummy() (slow: minutes). Cached as
    STEP under a fingerprint of make_face.py and the face placement, so a dummy of an older face is never used (v2.2 used a stale v1
    one)."""
    import hashlib
    from pathlib import Path
    from build123d import export_step, import_step
    cache = pk.MECH / "out" / "cart_a_v2" / "adapter_cache"
    cache.mkdir(parents=True, exist_ok=True)
    import face16
    key = hashlib.sha256(Path(mf.__file__).read_bytes() + Path(face16.__file__).read_bytes()
                         + repr((pk.X_FACE, pk.YC, pk.ZC, mf.MODULE_DEPTH)).encode()).hexdigest()[:16]   # v2.5: the face lives in face16 too
    fa, fn, meta = cache / "adapter_placed.step", cache / "needle_placed.step", cache / "key.json"
    if meta.exists() and json.loads(meta.read_text()).get("key") == key and fa.exists() and fn.exists():
        return import_step(str(fa)), import_step(str(fn))
    mf.FACE_Z = mf.MODULE_DEPTH
    ad, nd = mf.adapter_dummy()
    a, n = place(ad), place(nd)
    export_step(a, str(fa))
    export_step(n, str(fn))
    meta.write_text(json.dumps({"key": key}))
    return a, n


def main() -> None:
    z = zone_placed()
    export_stl(z, str(pk.OUT / "head.stl"), tolerance=0.01, angular_tolerance=0.1)
    bb = z.bounding_box()
    rep = {"zone_volume_cm3": round(z.volume / 1000, 3), "valid": z.is_valid, "solids": len(z.solids()),
           "bbox": [[round(bb.min.X, 2), round(bb.min.Y, 2), round(bb.min.Z, 2)], [round(bb.max.X, 2), round(bb.max.Y, 2), round(bb.max.Z, 2)]],
           "pin": {"module": PIN[:2], "bore_d": PIN[2], "opening_d": PIN[3], "ball_free_top_mm": round(ball_free_top(), 3),
                   "shape": "round bore in the bottom half, conical seat with the d1.7 rim in the hollow floor"}}
    (pk.OUT / "head_report.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
