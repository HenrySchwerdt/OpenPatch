#!/usr/bin/env python3
"""Cart A narrow: housing halves and every check. PACKAGE STUDY, TEST ONLY - water only, never on a person.
Run: ../../.venv/bin/python narrow_build.py [parts]     (see cart_a_inline/build.py; the first full run is slow, then the skin is cached)"""
from __future__ import annotations

from build123d import Face, Solid, Vector, Wire

import narrow_layout as nl      # first: it sets up package.py and layout.py
import layout as ly
import package as pk
import shells as sh
import build as ib

B, C = pk.box, pk.cyl_x
Y_LEDGE, Y_WALL = 24.0, 22.9       # drive walls: ledge under the board's tail, wall beside its edge
FE, z0, z1, cz = sh.FE, sh.pz0, sh.pz1, sh.CLAMP_Z
FAR_LEDGES = ((17.6, 19.6), (33.0, 34.8), (41.0, 43.0))
ib.PREFIX = "narrow"

sh.SCREWS = (sh.SCREWS[0], nl.REAR_SCREW, *sh.SCREWS[2:], nl.MID_SCREW)
sh.TAPPED, sh.NUT_ROT = (False, True, True, False, False, True), (0.0,) * 6
_old_screw_cuts = sh.screw_cuts


def cell_tunnel() -> Solid:
    """Room for the cell under the motor walls: 2 mm flat, then a 45 deg roof up to the board ledge."""
    y0, z = ly.CELL_BAY[1][0] - 0.2, ib.CELL_TOP
    pts = [(y0, -2.0), (y0, z), (21.0, z), (Y_LEDGE + 0.1, z + Y_LEDGE + 0.1 - 21.0), (Y_LEDGE + 0.1, -2.0)]
    return Solid.extrude(Face(Wire.make_polygon([Vector(1.0, y, q) for y, q in pts], close=True)), Vector(27.8, 0, 0)) & sh.loft(pk.WALL + 0.05, pk.X_JOINT)


def common_features() -> tuple[list[Solid], list[Solid]]:
    y0, ib.Y_DRIVE = ib.Y_DRIVE, Y_LEDGE
    add, cut = ib.common_features()
    ib.Y_DRIVE = y0
    sh.LEADS.clear()                                         # motor leads go up to the connector on top of the board
    # the far parts of the two bulkheads (add[6], add[7]) stood where the board's tail is now
    add = [s for s in add if not (s.bounding_box().min.Y > 30.0 and s.bounding_box().max.X < 29.0 and s.bounding_box().max.Y > 59.0)]
    # slot for the board's tail, inside the skin only; the top half's walls clamp the board
    cut.append(B((1.0, 28.6), (Y_WALL, 60.0), (z0, z1)) & sh.loft(pk.WALL + 0.05, pk.X_JOINT))
    return add, cut


def bottom_features() -> list[Solid]:
    x1 = pk.BOARD["x"][1]
    f = [B((35.4, x1 + 0.2), (18.55, 20.2), (-1.0, z0)), B((x1 + 0.1, x1 + 1.2), (18.55, 22.0), (-1.0, sh.SEAM))]
    f += [B(x, (FE - 1.0, 60.0), (-1.0, z0)) for x in FAR_LEDGES] + [B((59.0, 60.3), (37.0, 60.0), (-1.0, z0))]
    f.append(B((34.8, 36.4), (20.6, 23.6), (-1.0, 4.6)))     # cell front stop, with the middle screw's column
    return f


def top_features() -> tuple[list[Solid], list[Solid]]:
    x1 = pk.BOARD["x"][1]
    f = [B((33.4, 62.0), (18.55, 20.1), (z1, cz)), sh.wedge_x((33.4, 62.0), 18.55, 20.1, cz),
         B((x1 + 0.1, x1 + 1.2), (18.55, 22.0), (sh.SEAM, z1 + 0.46))]
    for xr in ((17.6, 19.6), (33.6, 35.0), (48.2, 53.9)):
        f += [B(xr, (FE - 1.0, 60.0), (z1, cz)), sh.wedge_x(xr, FE + 0.6, FE - 1.0, cz), B(xr, (FE + 0.6, 60.0), (cz, cz + 1.6))]
    (bx, by), (lx, ly_) = pk.BUTTON_XY, pk.LED_XY
    f += [pk.cyl_z(bx, by, 14.5 + sh.DZ, 25.0, 7.0), pk.cyl_z(lx, ly_, 13.0 + sh.DZ, 25.0, 4.2)]
    cut = [pk.cyl_z(bx, by, 12.0 + sh.DZ, 30.0, 3.4), pk.cyl_z(bx, by, pk.HEAD_W - sh.BUTTON_DIMPLE, 30.0, 5.6), pk.cyl_z(lx, ly_, 12.0 + sh.DZ, 30.0, 2.2)]
    return f, cut


def screw_cuts() -> tuple[list[Solid], list[Solid]]:
    bot, top = _old_screw_cuts()
    x, y = nl.REAR_SCREW
    r1, r2 = sh.CSK_D / 2, sh.HOLE_D / 2
    sink = [pk.cyl_z(x, y, -1.0, nl.REAR_SINK, sh.CSK_D), Solid.make_cone(r1, r2, r1 - r2, pk.Plane(origin=(x, y, nl.REAR_SINK)))]
    return bot + sink + [cell_tunnel()], top


sh.common_features, sh.bottom_features, sh.top_features, ib.screw_cuts = common_features, bottom_features, top_features, screw_cuts

if __name__ == "__main__":
    ib.main()
