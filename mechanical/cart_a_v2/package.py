#!/usr/bin/env python3
"""Cart pump A v2 package study (../CART-A-V2-BRIEF.md). TEST ONLY - water only, never on a person.

Builds the v2 body form (a slim body section that flares into the head's adapter outline), places every part of the brief
(section 1) as simple solids in pump coordinates, checks that each part fits the inner cavity (wall + clearance) at FULL and
EMPTY and that no two parts collide, and writes meshes for the renders plus a JSON report.

Pump coordinates (mm): x = length (0 rear, 64.26 head joint, 70.86 head face), y = width (0 = near / cartridge side),
z = height (0 = underside). Run: ../../.venv/bin/python package.py
"""
from __future__ import annotations

import json
import math
import os
import struct
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
from build123d import Face, Plane, Solid, Vector, Wire, export_stl

HERE = Path(__file__).resolve().parent
MECH = HERE.parent
sys.path.insert(0, str(MECH / "print" / "A_lock"))
import make_face as mf  # noqa: E402  (head outline = single source of truth)
import face16  # noqa: E402  (v2.5: the KOPF16 outline and hollow edges, owner 2026-11-30 "anhand dieses Kopfes ... das Gehaeuse")
face16.install()

# OP_MJF=1: the black nylon (MJF PA12) order set (owner 2026-11-28): no FDM print facets (pure rounds), MJF clearances, no z stretch;
# outputs in out/cart_a_v2_mjf so the FDM files stay as they are
MJF = os.environ.get("OP_MJF") == "1"
# v2.3 (owner 2026-11-28: "die Ecken in jeder Ecke ... alles smooth"): the FDM print parts get the same pure rounds as the nylon
# parts; the 45 deg print facets (v2.1, against bed-side sag) and their 4 mm fade into the head made every corner look edged.
# FDM cost: the lowest ~0.5 mm of each bed-side round overhangs (small sag possible on the FDM test parts, none on nylon).
PURE_ROUNDS = True
OUT = MECH / "out" / ("cart_a_v2_mjf" if MJF else "cart_a_v2")

# ---- form ---------------------------------------------------------------------------------------------------------
XS = 1.0                   # rear stop ring behind the barrel (owner 2026-11-27): everything from the cartridge forward moves +1.0
X_JOINT = 64.26 + XS       # head module back face (head 6.6 deep)
X_FACE = 70.86 + XS
GAP = 0.15                 # visible joint line body | head
HEAD_L, HEAD_W = mf.ADAPTER_L, mf.WIDTH   # replaced below by the v2.5 outline's extents (49.63 x 19.0)
BODY_FAR = 40.45           # v2.6: far (USB) side of the body, y (the side leans in 8 deg like the head: 0.2 to the board edge at z 10.3); the near side is the head's own near side (HEAD_Y0), height = head height
FAR_SHIFT = 2.3            # v2.6: far board edge, USB-C and far wall against v2.5 (slim board with parts in stock, cart/a_slim)
FLARE_X0 = 48.0 + XS       # body flares into the head from here (smoothstep, tangent at both ends); top flat before it
REAR_R = 5.0               # rear end rounded with this profile radius
WALL, CLR = 1.2, 0.2

# ---- package (v1 A drive, screw lane moved +2.0 in y for the chamber partition) -------------------------------------
# cartridge axis = the bore of the lock face (make_face.ADAPTER_CUP_UV). v2.3 (owner 2026-11-28: back to FACE4): FACE4 puts the bore
# 9.90 above the underside and 11.17 from the near side (v2.2: 8.74 / 11.46). The inner layout was drawn for z 8.74: every inner
# height moves with the bore (DZ), so the board, cell, motor and drive keep their places relative to each other and to the lock face.
YC, ZC = mf.ADAPTER_CUP_UV[1], mf.ADAPTER_CUP_UV[0]
# v2.5 head section (pump y, z) = the KOPF16 outline, bore at (YC, ZC) as before: the cup end now reaches y -0.69 (0.7 longer), the
# far end y 48.94; the body's inner layout is unchanged (it hangs on the bore).
HEAD_POLY = np.array([(YC + x, ZC + y) for x, y in mf.outline()])
HEAD_Y0, HEAD_Y1 = float(HEAD_POLY[:, 0].min()), float(HEAD_POLY[:, 0].max())
HEAD_L, HEAD_W = HEAD_Y1 - HEAD_Y0, float(HEAD_POLY[:, 1].max() - HEAD_POLY[:, 1].min())
# v2.6 (owner 2026-12-26: "groesser als der Kopf und nicht die Form des Kopfes weiterfuehrt"): the body section IS the head outline, with
# its flat middle shortened by HEAD_Y1 - BODY_FAR. Same corners, same near side, so the head's form runs through to the rear and the body
# is nowhere larger than the head.
BODY_CUT_Y = 20.0          # the outline is flat (top 19.0, bottom 0.0) from y 20 to 29: the shortened part
BODY_L, BODY_W = BODY_FAR - HEAD_Y0, HEAD_W
HEAD_CENTRE = (HEAD_POLY.min(0) + HEAD_POLY.max(0)) / 2
DZ = ZC - 8.74
SEAM_Z = ZC                # parting line = cartridge axis height
YS, YM = 25.635, 33.435    # screw lane, motor lane (a = 7.8)
# yoke (owner 2026-11-30, nylon printability): the M2 nut (DIN 934, 1.6 high) is captured between two 0.8 walls in a 1.7 slot, so the
# yoke is 3.3 long (was 2.0 with the nut open toward the delivery side). It sits 0.2 in front of the rear wall at FULL and stops
# 0.2 behind the rear bulkhead (x 27.56) at EMPTY: stroke 22.66 (was 23.66) = 1.52 ml deliverable (was 1.59).
YOKE_X0, YOKE_L = 1.6, 3.0        # v2.6: brass bar 10 x 3 with its own M2.5 thread (CART-A-DRIVE-REVIEW.md section 2)
SCREW_D, ROD_D, SCREW_BORE = 2.5, 4.0, 2.9
YOKE_H = 10.0              # bar height (z): it carries the thrust x 14.5 mm tilting couple (stem off the screw axis)
STROKE = 22.66             # as v2.5
PART_Y = (17.25, 18.85)    # chamber partition (cartridge chamber | drive + electronics)
BOARD = {"x": (32.6, 61.8 + XS), "y": (19.35, 36.3 + FAR_SHIFT), "pcb_z": (8.34 + DZ, 9.14 + DZ), "top": 1.45, "bottom": 1.2}   # pcb centre on the seam (USB-C)
TONGUE = {"x": (58.0 + XS, 62.96 + XS), "y": (34.5, 39.96)}
# cell above the board; owner measured his cell 2026-11-28: 32 x 9 x 1.5 (listed 30 x 10 x 3.0), 32 long incl. the protection board
# under the yellow tape at the lead end, so the pocket runs 2 mm into the back of the lock face zone (CELL_RECESS, top half only);
# 3.2 high for either thickness (a 1.5 cell gets 2 mm foam under it)
CELL = {"x": (33.86, 65.86), "y": (24.3, 34.9), "z": (11.1 + DZ, 14.3 + DZ)}
CELL_RECESS = ((X_JOINT - 0.5, X_JOINT + 2.0), (24.9, 34.9), (10.9 + DZ, 14.6 + DZ))   # v2.4: from y 24.9 (was 24.5; 0.2 off the
                                                                                     # cell): it cut a 0.09 sliver off the zone screw's nut boss
CELL_PART = {"x": (33.86, 65.86), "y": (25.1, 34.1), "z": (11.1 + DZ, 14.1 + DZ)}  # the real cell (32 x 9 x up to 3.0) centred in the pocket
PINION_X1 = 32.66          # front face of the 4 mm pinion (motor boss face 28.66 + 4.0)
BOARD_NOTCH = {"x": (32.6, 33.0), "y": (31.0, 36.31 + FAR_SHIFT)}   # board absent here: clears the pinion end
TMAG_X = (33.67, 35.27)    # TMAG5273 body on the routed board (U10 at 34.47 / 33.38), beside the magnet in the pinion front bore
USB_Y = 36.8 + FAR_SHIFT      # front face of the USB-C receptacle = inner face of the far wall
USB_X, USB_Z = 42.0, SEAM_Z   # mid-mount, centred ON the seam; x 42.0 on the routed board (40.0 left no room for the TMAG5273)
# lock ball + pin: the board's lock switch lever runs on y 37.46 (cart_a6.kicad_pcb), the pin axis 1.27 under the pcb underside
LOCK_PIN_Y, LOCK_PIN_Z = 37.46, BOARD["pcb_z"][0] - 1.27
J2_XY, SOUNDER_XY = (41.5, 23.0), (39.0, 28.05)     # underside of the slim board (cart/a_slim/place_table.json)
BUTTON_XY, LED_XY = (46.5, 22.05), (39.0, 22.05)   # beside the cell, clear of the board clamp strip; 3.6 mm wall between the holes
HEAD_SCREWS: list[tuple[float, float]] = []      # v2.2: no separate head any more (lock face zone is part of the halves); was KOPF10 [10,-4.5] / [10,4.5];
                                                # KOPF9's lower screw (z 3.24) ran 0.01 past the joint ring (owner print 2026-11-27)


def smooth(t: float) -> float:
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def extents(x: float) -> tuple[float, float]:
    """(y of the far side, height) of the outer skin at x"""
    s = smooth((x - FLARE_X0) / (X_JOINT - FLARE_X0))
    return BODY_FAR + (HEAD_Y1 - BODY_FAR) * s, HEAD_W


def dome_stations(e: float = 0.0, n: int = 6) -> list[tuple[float, float]]:
    """Rear end profile (x, inset) of the skin offset by e: quarter circle from the rear face down to 45 deg, then a straight
    45 deg facet to the full section (owner 2026-11-27 print: the rounded rear edge sagged where it meets the bed)."""
    r = REAR_R - e
    if MJF or PURE_ROUNDS:                                   # the full quarter circle (no print facet)
        st = [(REAR_R - r * math.cos(th), REAR_R - r * math.sin(th)) for th in np.linspace(0.0, math.pi / 2, 2 * n + 1)]
        return st[:-1] + [(REAR_R, e)]
    st = [(REAR_R - r * math.cos(th), REAR_R - r * math.sin(th)) for th in np.linspace(0.0, math.pi / 4, n + 1)]
    x45, d45 = st[-1]
    return st + [(x45 + (d45 - e), e)]


def dome_inset(x: float) -> float:
    if MJF or PURE_ROUNDS:
        return 0.0 if x >= REAR_R else REAR_R - math.sqrt(max(REAR_R ** 2 - (REAR_R - x) ** 2, 0.0))
    st = dome_stations()
    if x >= st[-1][0]:
        return 0.0
    x45, d45 = st[-2]
    if x >= x45:
        return d45 - (x - x45)
    return REAR_R - math.sqrt(max(REAR_R ** 2 - (REAR_R - x) ** 2, 0.0))


def exact_inset(pts: list[tuple[float, float]], d: float, n: int = 240) -> list[tuple[float, float]]:
    """Exact 2D offset (inward by d) of a closed polygon, sampled at n points (same method as make_face's head groove)."""
    from build123d import BuildSketch, Mode, Polygon, offset
    with BuildSketch() as sk:
        Polygon(*pts, align=None)
        offset(amount=-d, mode=Mode.REPLACE)
    w = sk.sketch.faces()[0].outer_wire()
    return [(q.X, q.Y) for q in (w.position_at(i / n) for i in range(n))]


# owner 2026-11-27 (v2 print): the halves looked different left and right. The body is now mirror-symmetric (same corners near
# and far) and only blends into the adapter's own outline over the flare (x 49 -> joint), so the head (adapter outline) still sits
# flush. v2.1-v2.2: every corner met its top / bottom face with a 45 deg print facet; v2.3: pure rounds (PURE_ROUNDS).
SYM_SHAPE = {"near_left": (5.0, 6.0, 2.0), "near_right": (2.8, 3.8, 2.0), "far_left": (5.0, 6.0, 2.0), "far_right": (2.8, 3.8, 2.0),
             "near_slant": 0.0}   # corner (z extent, y extent, superellipse exponent), as make_face.ADAPTER_SHAPE
FACET_SLOPE = 1.0          # |dz/dy| below which a corner is replaced by a straight 45 deg line to its face


def shape_at(w: float) -> dict:
    """Corner set between the symmetric body (w = 0) and the adapter outline (w = 1)."""
    a, b = SYM_SHAPE, mf.ADAPTER_SHAPE
    lerp = lambda p, q: tuple(p[i] + (q[i] - p[i]) * w for i in range(len(p)))  # noqa: E731
    return {"near_left": lerp(a["near_left"], b["near_left"]), "near_right": lerp(a["near_right"], b["near_right"]),
            "far_left": lerp(a["far_left"], b["far_left"]), "far_right": lerp(a["far_right"], b["far_right"]),
            "near_slant": a["near_slant"] + (b["near_slant"] - a["near_slant"]) * w}


def _facet(q: list[tuple[float, float]], face_first: bool) -> list[tuple[float, float]]:
    """q: corner polyline in (u = z, v = y). Replace the part flatter than 45 deg next to the horizontal face (u = const) by a
    straight 45 deg line from the tangent point to the face; same point count."""
    pts = list(q if face_first else q[::-1])                 # pts[0] on the face, pts[-1] on the side wall
    u_face = pts[0][0]
    j = None
    for i in range(len(pts) - 1, 0, -1):                     # walk from the side wall toward the face
        du, dv = pts[i - 1][0] - pts[i][0], pts[i - 1][1] - pts[i][1]
        if abs(du) < FACET_SLOPE * abs(dv):
            j = i
            break
    if j is None or j == 0:
        return q
    u45, v45 = pts[j]
    h = abs(u_face - u45)
    sv = 1.0 if (pts[0][1] - pts[j][1]) > 0 else -1.0
    line = [(u45 + (u_face - u45) * s, v45 + sv * h * s) for s in [1 - i / j for i in range(j + 1)]]   # index 0 = face end
    out = line[:j] + pts[j:]
    return out if face_first else out[::-1]


def section_yz(L: float, W: float, d: float = 0.0, k: int = 16, m: int = 6, w: float = 1.0, facet: float = 1.0) -> list[tuple[float, float]]:
    """Section at width L (y) and height W (z), inset by d. w = 1: the head's adapter outline (make_face.ADAPTER_SHAPE),
    w = 0: the symmetric body; facet: 45 deg facets where the corners meet the top and bottom faces. Fixed point count."""
    sh = shape_at(w)
    nlu, nlv, nln = sh["near_left"]
    nru, nrv, nrn = sh["near_right"]
    flu, flv, fln = sh["far_left"]
    fru, frv, frn = sh["far_right"]
    sl_l, sl_r = max(sh["near_slant"], 0.0), max(-sh["near_slant"], 0.0)

    def rr(r: float) -> float:
        return max(r - d, 0.3)

    quads = [mf._quad(d + rr(nlu), sl_l + d + rr(nlv), rr(nlu), rr(nlv), 180, 270, nln, k),   # bottom face -> near side
             mf._quad(W - d - rr(nru), sl_r + d + rr(nrv), rr(nru), rr(nrv), 270, 360, nrn, k),  # near side -> top face
             mf._quad(W - d - rr(fru), L - d - rr(frv), rr(fru), rr(frv), 0, 90, frn, k),      # top face -> far side
             mf._quad(d + rr(flu), L - d - rr(flv), rr(flu), rr(flv), 90, 180, fln, k)]        # far side -> bottom face
    if facet > 0:                                            # 0..1: blend between the plain and the faceted corners (same point count)
        fq = [_facet(quads[0], True), _facet(quads[1], False), _facet(quads[2], True), _facet(quads[3], False)]
        quads = [[(a[0] + (b[0] - a[0]) * facet, a[1] + (b[1] - a[1]) * facet) for a, b in zip(q, f)] for q, f in zip(quads, fq)]
    uv = []
    for i, q in enumerate(quads):
        uv += q
        a, b = q[-1], quads[(i + 1) % 4][0]
        uv += [(a[0] + (b[0] - a[0]) * j / (m + 1), a[1] + (b[1] - a[1]) * j / (m + 1)) for j in range(1, m + 1)]
    return [(v, u) for u, v in uv]          # (y, z)


def morph_w(x: float) -> float:
    """Blend weight of the adapter outline along the body: 0 behind the flare, 1 at the head joint (same curve as extents)."""
    return smooth((x - FLARE_X0) / (X_JOINT - FLARE_X0))


FACET_FADE = 4.0           # v2.2 (owner: seamless with the Accu-Chek adapter): the print facets fade out over the last 4 mm before the
                           # lock face zone, so from the joint to the face the outline is exactly the adapter outline


def facet_at(x: float) -> float:
    return 1.0 - smooth((x - (X_JOINT - FACET_FADE)) / FACET_FADE)


_HEAD_INSETS: dict[float, np.ndarray] = {}


def head_section(d: float = 0.0) -> np.ndarray:
    """The v2.5 head outline (pump y, z) inset by d, sampled at the same rays as the outline itself (d = 0: the outline's own
    points, so the shells meet the lock face zone exactly)."""
    key = round(d, 4)
    if key not in _HEAD_INSETS:
        if key <= 0:
            _HEAD_INSETS[key] = HEAD_POLY.copy()
        else:
            ins = np.array(exact_inset([tuple(map(float, q)) for q in HEAD_POLY], d, 600))
            _HEAD_INSETS[key] = face16.ray_sample(ins, HEAD_CENTRE)
    return _HEAD_INSETS[key]


def body_section(d: float = 0.0) -> np.ndarray:
    """v2.6 body section: the head outline inset by d with BODY_CUT_Y .. + (HEAD_Y1 - BODY_FAR) taken out of its flat middle, point i
    <-> point i of the head (points inside the cut are squeezed onto the flat, so top and bottom stay straight lines)."""
    h = head_section(d)
    cut, y = HEAD_Y1 - BODY_FAR, h[:, 0]
    span = (BODY_CUT_Y - 8.0, BODY_CUT_Y + 8.0 + cut)               # the squeeze is spread over this flat stretch
    f = (span[1] - span[0] - cut) / (span[1] - span[0])
    ny = np.where(y <= span[0], y, np.where(y >= span[1], y - cut, span[0] + (y - span[0]) * f))
    return np.c_[ny, h[:, 1]]


def section_at(x: float, d: float = 0.0) -> list[tuple[float, float]]:
    """v2.5: the symmetric body behind the flare, the KOPF16 outline at the joint, point by point blended between (same rays)."""
    s = morph_w(x)
    if s <= 0.0:
        pts = body_section(d)
    elif s >= 1.0:
        pts = head_section(d)
    else:
        pts = (1.0 - s) * body_section(d) + s * head_section(d)
    return [(float(a), float(b)) for a, b in pts]


def inner_poly(x: float, extra: float = 0.0) -> np.ndarray:
    L, W = extents(x)
    return np.array(section_at(x, dome_inset(x) + WALL + extra))


def inside(poly: np.ndarray, y: float, z: float) -> bool:
    yy, zz = poly[:, 0], poly[:, 1]
    y2, z2 = np.roll(yy, -1), np.roll(zz, -1)
    cross = ((zz > z) != (z2 > z)) & (y < (y2 - yy) * (z - zz) / np.where(z2 - zz == 0, 1e-12, z2 - zz) + yy)
    return bool(np.count_nonzero(cross) % 2)


# ---- body mesh ------------------------------------------------------------------------------------------------------
def body_rings(e: float = 0.0, x_end: float = X_JOINT - GAP, n_dome: int = 12) -> list[np.ndarray]:
    """Rings of the outer surface offset inward by e (e = 0: outer skin)."""
    stations = []
    stations += dome_stations(e, n_dome // 2)
    stations += [(x, e) for x in np.linspace(REAR_R, FLARE_X0, 8)[1:]]
    stations += [(x, e) for x in np.arange(FLARE_X0 + 0.8, x_end, 0.8)]
    stations.append((x_end, e))
    rings = []
    for x, d in stations:
        rings.append(np.array([(x, y, z) for y, z in section_at(x, d)]))
    return rings


def rings_to_tris(rings: list[np.ndarray]) -> np.ndarray:
    tris = []
    n = len(rings[0])
    for a, b in zip(rings[:-1], rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            tris += [(a[i], b[i], b[j]), (a[i], b[j], a[j])]
    yz = rings[0][:, 1:]
    ccw = (np.roll(yz[:, 0], -1) * yz[:, 1] - yz[:, 0] * np.roll(yz[:, 1], -1)).sum() < 0   # ring sense seen from +x
    for ring, outward_minus_x in ((rings[0], True), (rings[-1], False)):
        c = ring.mean(axis=0)
        for i in range(n):
            t = (c, ring[i], ring[(i + 1) % n])             # normal +x when the ring is CCW
            tris.append(t[::-1] if outward_minus_x == ccw else t)
    t = np.array(tris)
    vol = np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6
    return t if vol > 0 else t[:, ::-1]


def mesh_volume(t: np.ndarray) -> float:
    return float(abs(np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6))


def write_stl(path: Path, t: np.ndarray) -> None:
    with open(path, "wb") as f:
        f.write(b"cart_a_v2".ljust(80, b" "))
        f.write(struct.pack("<I", len(t)))
        for a, b, c in t:
            nrm = np.cross(b - a, c - a)
            nrm = nrm / (np.linalg.norm(nrm) or 1.0)
            f.write(struct.pack("<12fH", *nrm, *a, *b, *c, 0))


# ---- parts ----------------------------------------------------------------------------------------------------------
def cyl_x(x0: float, x1: float, y: float, z: float, d: float) -> Solid:
    return Solid.make_cylinder(d / 2, x1 - x0, Plane(origin=(x0, y, z), x_dir=(0, 1, 0), z_dir=(1, 0, 0)))


def cone_x(x0: float, x1: float, y: float, z: float, d0: float, d1: float) -> Solid:
    return Solid.make_cone(d0 / 2, d1 / 2, x1 - x0, Plane(origin=(x0, y, z), x_dir=(0, 1, 0), z_dir=(1, 0, 0)))


def cyl_z(x: float, y: float, z0: float, z1: float, d: float) -> Solid:
    return Solid.make_cylinder(d / 2, z1 - z0, Plane(origin=(x, y, z0)))


def box(x: tuple, y: tuple, z: tuple) -> Solid:
    return Solid.make_box(x[1] - x[0], y[1] - y[0], z[1] - z[0], Plane(origin=(x[0], y[0], z[0])))


def cell_tray():
    """0.3 mm polyimide or FR4 sheet folded to a U under the cell: it keeps the pouch off the steel USB shell, the board parts and the
    pinion side. Held between the foam on the board and the cell; it ends before the recess in the lock face zone."""
    t, z0 = 0.3, CELL_PART["z"][0] - 0.05
    x, y = (CELL_PART["x"][0] + 0.05, X_JOINT - 0.76), (CELL_PART["y"][0] - 0.05, CELL_PART["y"][1] + 0.05)
    base = box(x, (y[0] - t, y[1] + t), (z0 - t, z0))
    return base + box(x, (y[0] - t, y[0]), (z0 - t, z0 + 2.0)) + box(x, (y[1], y[1] + t), (z0 - t, z0 + 2.0))


def parts(state: str = "full") -> dict[str, tuple[Solid, str, bool]]:
    """name -> (solid, material, moves_with_the_stopper). state 'empty' shifts the moving parts by the stroke."""
    dx = STROKE if state == "empty" else 0.0
    pz0, pz1 = BOARD["pcb_z"]
    P: dict[str, tuple[Solid, str, bool]] = {}
    c0 = 27.56 + XS                                   # barrel rear end face, sits on the rear stop ring
    glass = cyl_x(c0, c0 + 32, YC, ZC, 10.95) - cyl_x(c0 - 0.16, c0 + 32.14, YC, ZC, 9.25)
    glass = glass + (cone_x(c0 + 32, c0 + 36, YC, ZC, 10.95, 5.6) - cone_x(c0 + 32, c0 + 35.44, YC, ZC, 9.25, 3.2))
    P["cartridge_glass"] = (glass + cyl_x(c0 + 36, c0 + 38.1, YC, ZC, 5.6), "glass", False)
    P["cartridge_cap"] = (cyl_x(c0 + 38.1, c0 + 43.0, YC, ZC, 7.5), "alu", False)
    if not dx:
        P["water"] = (cyl_x(c0 + 8.3, c0 + 31.84, YC, ZC, 9.2), "water", True)   # EMPTY: no water left
    P["stopper"] = (cyl_x(c0 + 0.3 + dx, c0 + 8.3 + dx, YC, ZC, 9.25), "rubber", True)
    P["pusher"] = (cyl_x(c0 - 0.5 + dx, c0 + 0.3 + dx, YC, ZC, 8.4), "plastic_dark", True)   # passes the d8.9 stop ring
    yx1 = YOKE_X0 + YOKE_L
    P["stem"] = (cyl_x(yx1 + dx, c0 - 0.5 + dx, YC, ZC, ROD_D), "steel", True)               # visible part (fixed in yoke + pusher)
    yoke = box((YOKE_X0 + dx, yx1 + dx), (6.95, 28.85), (ZC - YOKE_H / 2, ZC + YOKE_H / 2))   # envelope of shells.yoke()
    P["yoke"] = (yoke, "plastic_dark", True)
    P["screw"] = (cyl_x(0.85, 32.0, YS, ZC, SCREW_D), "steel", False)         # front end inside rib_f (v1: 32.46); v2.4: rear end 0.85 (31.15 long)
    P["gear"] = (cyl_x(28.76, 30.76, YS, ZC, 12.6), "brass", False)
    P["washer_r"] = (cyl_x(28.56, 28.76, YS, ZC, 5.0), "steel", False)
    P["washer_f"] = (cyl_x(30.76, 30.96, YS, ZC, 5.0), "steel", False)
    P["motor"] = (cyl_x(11.76, 19.76, YM, ZC, 6.0), "motor", False)
    P["gearhead"] = (cyl_x(19.76, 27.86, YM, ZC, 6.0), "motor_head", False)
    P["motor_rear"] = (cyl_x(11.06, 11.76, YM, ZC, 3.0), "plastic_dark", False)
    P["shaft"] = (cyl_x(27.86, 28.66, YM, ZC, 3.5), "steel", False)              # gearhead front boss d3.5 x 0.8 (NFP drawing)
    # market m0.3 z12 pinions are 4 mm long (AliExpress / GHW): pinion on the d2 D-shaft against the boss, x 28.66-32.66;
    # the d2 x 1 angle magnet sits in its free front bore (x 31.66-32.66)
    P["pinion"] = (cyl_x(28.66, PINION_X1, YM, ZC, 4.2) - cyl_x(PINION_X1 - 1.0, PINION_X1 + 0.1, YM, ZC, 2.0), "brass", False)
    P["magnet"] = (cyl_x(PINION_X1 - 1.0, PINION_X1, YM, ZC, 2.0), "magnet", False)
    ol = json.loads((HERE / "board_outline_a.json").read_text())["outline_xy"]                 # routed board (notches, tongue, wing)
    P["board"] = (Solid.extrude(Face(Wire.make_polygon([Vector(x, y, pz0) for x, y in ol], close=True)), Vector(0, 0, pz1 - pz0)), "pcb", False)
    notch = box((BOARD["x"][0] - 0.1, BOARD_NOTCH["x"][1]), BOARD_NOTCH["y"], (pz0 - 3.0, pz1 + 3.0))
    P["ko_board_top"] = (box((BOARD["x"][0], BOARD["x"][1]), (BOARD["y"][0], BOARD["y"][1] - 0.2), (pz1, pz1 + BOARD["top"])) - notch, "ko", False)
    P["ko_board_bottom"] = (box((BOARD["x"][0], 60.5), BOARD["y"], (pz0 - BOARD["bottom"], pz0)) - notch, "ko", False)
    r_, h_ = 1.63, 4.47 - 1.63                                   # receptacle shell = stadium; its front stands in the wall opening
    ring = [Vector(USB_X + sg * h_ + r_ * math.cos(a), USB_Y - 7.35, USB_Z + r_ * math.sin(a))
            for sg, a0 in ((1, -math.pi / 2), (-1, math.pi / 2)) for a in np.linspace(a0, a0 + math.pi, 13)]
    P["usb_c"] = (Solid.extrude(Face(Wire.make_polygon(ring, close=True)), Vector(0, 7.35, 0)), "steel", False)
    # routed board (cart_a6.kicad_pcb): Alps SPVS410100 lock switch on the tongue underside, lever toward +x on y 37.46 (free 65.72,
    # ON 64.68, end 64.18); the pin preloads it: tip 64.85 with the ball free, 64.48 locked (board README, bench-tune)
    P["lock_switch"] = (box((60.64, 63.94), (35.58, 39.08), (pz0 - 1.0, pz0)), "black", False)
    P["lock_pin"] = (cyl_x(64.48, 66.56 + XS, LOCK_PIN_Y, LOCK_PIN_Z, 2.0), "steel", False)
    P["radio"] = (box((48.3, 58.5), (BOARD["y"][1] - 15.0, BOARD["y"][1]), (pz0 - 1.9, pz0)), "black", False)     # BMD-340, underside, antenna end at the far edge
    jx, jy = J2_XY
    P["j2_motor"] = (box((jx - 5.55, jx + 5.55), (jy - 2.6, jy + 2.6), (pz0 - 6.5, pz0)), "black", False)   # vertical PicoBlade + plug (height estimate)
    P["j3_cell"] = (box((59.46, 62.54), (25.6, 31.4), (pz0 - 4.6, pz0)), "black", False)               # AVX 9175 IDC + cap (height estimate)
    P["tmag"] = (box(TMAG_X, (YM - 1.0, YM + 1.0), (pz1, pz1 + 0.75)), "black", False)
    P["sw1"] = (box((BUTTON_XY[0] - 1.75, BUTTON_XY[0] + 1.75), (BUTTON_XY[1] - 1.75, BUTTON_XY[1] + 1.75), (pz1, pz1 + 1.5)), "black", False)
    P["led"] = (box((LED_XY[0] - 0.8, LED_XY[0] + 0.8), (LED_XY[1] - 0.8, LED_XY[1] + 0.8), (pz1, pz1 + 0.6)), "led", False)
    P["sounder"] = (box((SOUNDER_XY[0] - 2.0, SOUNDER_XY[0] + 2.0), (SOUNDER_XY[1] - 2.0, SOUNDER_XY[1] + 2.0), (pz0 - 2.5, pz0)), "black", False)   # FUET-4020
    P["cell"] = (box(CELL_PART["x"], CELL_PART["y"], CELL_PART["z"]), "cell", False)
    P["cell_tray"] = (cell_tray(), "insulator", False)      # v2.6 safety: required part, rigid insulation between the pouch cell and the board / USB shell
    P["cell_leads"] = (box((CELL["x"][1], CELL["x"][1] + 1.2), (26.0, 31.0), (CELL["z"][0], CELL["z"][0] + 1.5)), "black", False)   # wires leave the front end
    return P


def top_z(x: float, y: float) -> float:
    """Outer top surface height at (x, y) (flat part of the roof)."""
    return extents(x)[1]


def housing_features() -> dict[str, tuple[Solid, str]]:
    """Internal walls that matter for the package (not the whole shell): chamber partition + rear seal ring, head screw bosses,
    button plunger and LED light pipe (they cross the cavity)."""
    H: dict[str, tuple[Solid, str]] = {}
    # rear stop ring = chamber rear wall: the barrel's rear end face (OD 10.95 / ID 9.25) rests on it; only d8.9 stays open for the
    # pusher (d8.4) and the stem. A 0.5 TPU washer on it takes up the cartridge length tolerance and seals (detail CAD).
    sec = [(min(y, PART_Y[1]), z) for y, z in inner_poly(28.06)]   # the cavity section, cut at the partition
    face = Face(Wire.make_polygon([Vector(27.56, y, z) for y, z in sec], close=True))
    H["rear_stop"] = (Solid.extrude(face, Vector(XS, 0, 0)) - cyl_x(27.4, 28.7, YC, ZC, 8.9), "shell")
    H["partition"] = (box((27.56, X_JOINT - GAP), PART_Y, (WALL, 15.4)), "shell")
    bx, by = BUTTON_XY
    H["button_plunger"] = (cyl_z(bx, by, BOARD["pcb_z"][1] + 1.6, top_z(bx, by) - 0.05, 3.0), "accent")
    lx, ly = LED_XY
    H["light_pipe"] = (cyl_z(lx, ly, BOARD["pcb_z"][1] + 0.7, top_z(lx, ly) - 0.05, 2.0), "clear")
    return H


EXCLUDE = {frozenset(p) for p in [("cartridge_glass", "stopper"), ("cartridge_glass", "water"), ("stopper", "water"), ("stopper", "pusher"), ("cell", "cell_leads"), ("cell", "cell_tray"),
                                   ("pusher", "stem"), ("stem", "yoke"), ("yoke", "screw"), ("screw", "gear"), ("screw", "washer_r"),
                                   ("screw", "washer_f"), ("gear", "washer_r"), ("gear", "washer_f"), ("gear", "pinion"), ("motor", "gearhead"),
                                   ("motor", "motor_rear"), ("gearhead", "shaft"), ("shaft", "pinion"), ("pinion", "magnet"),
                                   ("cartridge_glass", "cartridge_cap"), ("cartridge_glass", "pusher"), ("cartridge_glass", "rear_stop"),
                                   ("board", "ko_board_top"), ("board", "ko_board_bottom"), ("board", "usb_c"), ("board", "lock_switch"),
                                   ("board", "tmag"), ("board", "sw1"), ("board", "radio"), ("board", "j2_motor"), ("board", "j3_cell"), ("ko_board_bottom", "radio"), ("ko_board_bottom", "j2_motor"), ("ko_board_bottom", "j3_cell"), ("j2_motor", "j2_plug"), ("ko_board_bottom", "j2_plug"), ("board", "led"), ("board", "sounder"), ("ko_board_top", "usb_c"),
                                   ("ko_board_bottom", "usb_c"), ("ko_board_top", "lock_switch"), ("ko_board_top", "tmag"), ("ko_board_top", "sw1"),
                                   ("ko_board_top", "led"), ("ko_board_bottom", "sounder"), ("lock_switch", "lock_pin"), ("ko_board_bottom", "lock_switch"), ("sw1", "button_plunger"),
                                   ("led", "light_pipe"), ("ko_board_top", "button_plunger"), ("ko_board_top", "light_pipe"),
                                   ("washer_f", "pinion"), ("washer_r", "pinion"), ("magnet", "pinion"), ("shaft", "pinion")]}


INTO_WALL = {"screw": 0.85}     # rear end in a pocket of the rear wall (v1 screw_in_wall; v2.4 pocket from x 0.8)
IN_PORT = {"usb_c": 0.6}        # its front reaches this far into the wall, inside the USB opening (0.25 play round it, checked in shells.py)


REAR_IN = WALL                # inner side of the rear wall (cart_a_gluestick moves it back)


def fit_check(name: str, solid: Solid) -> dict:
    pts = []
    for e in solid.edges():                                # extremes of primitives lie on their edges
        try:
            pts += [e.position_at(t) for t in np.linspace(0, 1, 25)]
        except Exception:                                  # degenerate edge (cone apex, seam)
            continue
    worst, bad = None, 0
    for v in pts:
        x, y, z = v.X, v.Y, v.Z
        if x >= X_JOINT - GAP:
            continue                       # inside the head (checked by make_face / v1 cart_check)
        if x < REAR_IN and x < INTO_WALL.get(name, REAR_IN) - 1e-6:
            bad += 1
            continue
        if x < REAR_IN:
            continue
        if not inside(inner_poly(x, -IN_PORT[name] if name in IN_PORT else CLR), y, z):
            bad += 1
            worst = (round(x, 2), round(y, 2), round(z, 2))
    return {"part": name, "outside_points": bad, "example": worst}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    report: dict = {"form": {"body_section_mm": [BODY_L, BODY_W], "head_section_mm": [HEAD_L, HEAD_W], "flare_from_x": FLARE_X0,
                             "rear_radius": REAR_R, "seam_z": SEAM_Z}}
    outer = rings_to_tris(body_rings())
    write_stl(OUT / "body_outer.stl", outer)
    write_stl(OUT / "body_inset_seam.stl", rings_to_tris(body_rings(e=0.35)))
    body_vol = mesh_volume(outer)

    import head as hd                                                                   # v2.2: the lock face zone of the shells
    head = hd.zone_placed() - box(*CELL_RECESS)                                         # (x 65.26-71.86), as a real solid, with the
                                                                                        # cell recess the top half has
    adapter, needle = hd.adapter_placed()                                               # from the current face (cached, fingerprinted)
    for nm, shp in (("head", head), ("adapter", adapter), ("needle", needle)):
        export_stl(shp, str(OUT / f"{nm}.stl"), tolerance=0.01, angular_tolerance=0.1)
    hb, ab = head.bounding_box(), adapter.bounding_box()

    results = {"fit": [], "collisions": {}}
    H = housing_features() | {"head": (head, "shell")}                                  # the head is checked against every part
    for state in ("full", "empty"):
        P = parts(state)
        allp = {k: v[0] for k, v in P.items()} | {k: v[0] for k, v in H.items()}
        if state == "full":
            for nm, (sol, mat, _mv) in P.items():
                export_stl(sol, str(OUT / f"part__{nm}__{mat}.stl"), tolerance=0.01, angular_tolerance=0.1)
            for nm, (sol, mat) in H.items():
                export_stl(sol, str(OUT / f"feat__{nm}__{mat}.stl"), tolerance=0.01, angular_tolerance=0.1)
        for nm, (sol, _mat, mv) in P.items():
            if state == "full" or mv:
                r = fit_check(nm, sol)
                if r["outside_points"]:
                    results["fit"].append(r | {"state": state})
        hits = []
        for a, b in combinations(allp, 2):
            if frozenset((a, b)) in EXCLUDE or (a.startswith("ko_") and b.startswith("ko_")) or (a in H and b in H):
                continue
            if state == "empty" and not (P.get(a, (0, 0, False))[2] or P.get(b, (0, 0, False))[2]):
                continue
            sa, sb = allp[a], allp[b]
            if not sa.bounding_box().overlaps(sb.bounding_box()):
                continue
            inter = sa & sb
            v = inter.volume if inter is not None else 0.0
            if v > 0.01:
                hits.append([a, b, round(v, 3)])
        results["collisions"][state] = hits

    L_total = ab.max.X - 0.0
    report["size"] = {
        "body_with_head_mm": [round(X_FACE, 2), round(HEAD_L, 2), round(HEAD_W, 2)],
        "with_adapter_mm": [round(L_total, 2), round(max(HEAD_L, ab.max.Y - ab.min.Y), 2), round(HEAD_W, 2)],
        "body_volume_ml": round(body_vol / 1000, 2),
        "head_volume_ml": round(head.volume / 1000, 2),
        "adapter_box_ml": round((ab.max.X - ab.min.X) * (ab.max.Y - ab.min.Y) * (ab.max.Z - ab.min.Z) / 1000, 2),
        "insight_box_ml": 83.0, "insight_mm": [84, 52, 19],
        "head_bbox": [[round(hb.min.X, 2), round(hb.min.Y, 2), round(hb.min.Z, 2)], [round(hb.max.X, 2), round(hb.max.Y, 2), round(hb.max.Z, 2)]],
    }
    yz = HEAD_POLY
    area = 0.5 * abs(np.dot(yz[:, 0], np.roll(yz[:, 1], -1)) - np.dot(yz[:, 1], np.roll(yz[:, 0], -1)))
    head_env, adapter_env = area * (X_FACE - X_JOINT) / 1000, area * 9.5 / 1000
    report["size"]["head_envelope_ml"] = round(head_env, 2)
    report["size"]["adapter_envelope_ml"] = round(adapter_env, 2)
    report["size"]["total_envelope_ml"] = round(body_vol / 1000 + head_env + adapter_env, 1)
    report["size"]["vs_insight_box"] = f"{(body_vol / 1000 + head_env + adapter_env) / 83.0 - 1:+.0%}"
    report["check"] = results
    report["pass"] = not results["fit"] and not any(results["collisions"].values())
    (OUT / "package_report.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
