#!/usr/bin/env python3
"""Cart A glue-stick drive: housing halves and every check. TEST ONLY - water only, never on a person.
Run: ../../.venv/bin/python gluestick_build.py [quick]     (quick: no skin, lock face or mesh checks, about a minute once the skin is cached)
Lock face, skin, cartridge seats, board clamps and the checks come from cart_a_v2 / cart_a_narrow; only the rear and the drive's walls are new."""
from __future__ import annotations

import json
import shutil
import sys

from build123d import Face, Pos, Solid, Vector, Wire, export_step

import gluestick_layout as gl          # first: it sets up package.py
pk, ly, nl = gl.pk, gl.ly, gl.nl
nl.REAR_SCREW = (-1.2, 29.6)           # the bearing took the old place; now in the free corner behind the cell
import narrow_build as nb  # noqa: E402

sh, ib, bs = nb.sh, nb.ib, nb.bs
B, C, YC, ZC, YM = pk.box, pk.cyl_x, pk.YC, pk.ZC, ly.YM
UP, SEAM, Z0, Z1 = sh.UP, sh.SEAM, sh.pz0, sh.pz1
sh.REAR_X = -gl.REAR_EXTRA - 4.0
sh.OUT, sh.MOVING = pk.OUT / "print", ("sleeve",)
sh.TG = sh.TG | {"x": (1.0, None)}
ib.CACHE, ib.PREFIX = pk.OUT / "cache", "gluestick"

SEAT = (-gl.REAR_EXTRA, gl.BEAR_X[0] + 1.95)                                     # rear rib: holds the bearing's standing washer
GEARWALL = (gl.GEAR_X[1] + 0.2, 2.25)                                            # motor's front stop, and the wall between gears and cell
CRADLES = ((3.2, 5.2), (15.5, 17.1))
RING = (26.4, 28.56)                                                             # the glass rests on it
RAIL_X = (gl.CLAMP_X1 + 0.5, RING[0] + 0.3)
LEDGE, WALL_Y = nb.Y_LEDGE, nb.Y_WALL
CELL_X0 = 2.35
bs.LEAD_Y = (23.2, 26.8)


def prism_x(x: tuple[float, float], yz) -> Solid:
    return Solid.extrude(Face(Wire.make_polygon([Vector(x[0], y, z) for y, z in yz], close=True)), Vector(x[1] - x[0], 0, 0))


def lead_opening() -> Solid:
    (y0, y1), z, c = bs.LEAD_Y, bs.LEAD_Z0, bs.LEAD_CHAMFER
    return prism_x((sh.REAR_X, gl.BEAR_X[0] + 0.3), ((y0, z + c), (y0 + c, z), (y1 - c, z), (y1, z + c), (y1, 12.0), (y0, 12.0)))


def cell_tunnel() -> Solid:
    y0, z = ly.CELL_BAY[1][0] - 0.2, ib.CELL_TOP
    yz = ((y0, -2.0), (y0, z), (21.0, z), (LEDGE + 0.1, z + LEDGE + 0.1 - 21.0), (LEDGE + 0.1, -2.0))
    return prism_x((CELL_X0, 28.8), yz) & sh.loft(pk.WALL + 0.05, pk.X_JOINT)


def common_features() -> tuple[list[Solid], list[Solid]]:
    sh.LEADS.clear()
    drive = (-1.0, LEDGE)
    add = [B(SEAT, (-1.0, 17.6), UP), B(GEARWALL, (17.9, LEDGE), UP), B(RING, drive, UP), B(RAIL_X, (YC - 2.35, YC + 2.35), UP), B((28.5, pk.X_JOINT), pk.PART_Y, UP),
           B((29.4, pk.BOARD["x"][1]), (pk.PART_Y[1] - 0.3, 19.3), (Z0, Z1 + 0.46))]
    add += [B(x, (15.0, LEDGE), UP) for x in CRADLES]
    add += [B((x0, x0 + sh.T), (-1.0, pk.PART_Y[0] + 0.3), UP) for x0 in sh.SADDLES_CART]
    add += [pk.cyl_z(x, y, -1.0, 25.0, sh.COL_D) for x, y in sh.SCREWS]
    bore = gl.SLEEVE_D + 0.5
    cut = [C(gl.BEAR_X[0], SEAT[1] + 0.1, YC, ZC, gl.BEAR_OD + 0.2) - C(gl.BEAR_X[0], SEAT[1], YC, ZC, gl.BUSH_D), C(gl.BEAR_X[0], SEAT[1] + 0.1, YC, ZC, gl.SCREW_D + 0.1),
           C(CRADLES[0][0] - 0.1, RING[1] - 1.3, YC, ZC, bore), C(RING[1] - 1.35, RING[1] + 0.1, YC, ZC, 8.9), gl.wings(CRADLES[0][0] - 0.1, RING[1] + 0.1, gl.WING_PLAY),
           C(GEARWALL[0] - 0.1, GEARWALL[1] + 0.1, YM, ZC, 3.8), C(GEARWALL[0] - 0.1, GEARWALL[0] + 0.25, YM, ZC, ib.PINION_HOLE)]
    cut += [C(x[0] - 0.1, x[1] + 0.1, YM, ZC, 6.2) for x in CRADLES]
    cut += [C(x0 - 0.1, x0 + sh.T + 0.1, YC, ZC, 11.55) for x0 in sh.SADDLES_CART]
    slot = B((-4.9, 4.7), (21.3, 27.1), (Z0, Z1)).fuse(B((2.0, 4.7), (WALL_Y - 0.3, 27.1), (Z0, Z1)), B((4.6, 28.75), (WALL_Y, 60.0), (Z0, Z1)))
    return add, cut + [slot & sh.loft(pk.WALL + 0.05, pk.X_JOINT)]


def gear_guard() -> list[Solid]:
    """Bottom half: walls that keep the supply leads, the cable tie and the cell away from pinion and gear; they also carry the board's tongue."""
    return [B((-gl.REAR_EXTRA, GEARWALL[1]), (21.5, 22.7), (-1.0, Z0)), B(GEARWALL, (22.0, 26.6), (-1.0, Z0)),
            B((gl.MOTOR_END + 0.1, gl.MOTOR_END + 1.5), (17.7, 20.3), (-1.0, SEAM))]                                    # the last one is the motor's rear stop


_narrow_bottom, _narrow_top = nb.bottom_features, nb.top_features


def bottom_features() -> list[Solid]:
    return [s for s in _narrow_bottom() if s is not SHIELD] + gear_guard() + [B((28.75, 35.5), (pk.PART_Y[1] - 0.3, 20.2), (-1.0, Z0))]


def top_features() -> tuple[list[Solid], list[Solid]]:
    f, cut = _narrow_top()
    x = lambda s: (round(s.bounding_box().min.X, 1), round(s.bounding_box().max.X, 1))  # noqa: E731
    f = [s for s in f if x(s) != (6.4, 19.5)]                                            # the narrow design's wire fence ...
    f.append(B((CRADLES[0][1] - 0.2, gl.MOTOR_END - 0.2), (22.1, 22.85), (10.7, 25.0)))  # ... is a little shorter here
    cut = [s for s in cut if x(s) != (9.2, 11.2)]
    cut += [B((c[0] - 0.1, c[1] + 0.1), (22.85, LEDGE + 0.2), (Z1, 25.0)) & sh.loft(pk.WALL + 0.05, pk.X_JOINT) for c in CRADLES]      # lane for the cell's wires
    return f, cut


_fixed = ib._v26_extra


def extra_parts() -> dict[str, Solid]:
    return {k: v for k, v in _fixed().items() if k in sh.FIXED} | {"sleeve": gl.sleeve()}


SHIELD = B((0, 0.1), (0, 0.1), (0, 0.1))
nb.wire_guide, bs.shield, bs.lead_opening, nb.cell_tunnel = (lambda: []), (lambda: SHIELD), lead_opening, cell_tunnel
sh.common_features, sh.bottom_features, sh.top_features, sh.extra_parts = common_features, bottom_features, top_features, extra_parts
sh.EXCLUDE = sh.EXCLUDE - {("bottom", "bearing"), ("top", "bearing")}


def volume(x) -> float:
    return sum(s.volume for s in x.solids()) if x else 0.0


def way_of_the_sleeve(halves: dict[str, Solid]) -> list:
    """The sleeve against both halves at seven places between FULL and EMPTY."""
    s, out = gl.sleeve(), []
    for i in range(7):
        dx = gl.STROKE * i / 6
        out += [[round(dx, 1), k, round(v, 3)] for k, h in halves.items() if (v := volume(h & (Pos(dx, 0, 0) * s))) > 0.01]
    return out


def gaps(halves: dict[str, Solid]) -> dict:
    P = gl.parts()
    pairs = {"gear": ("bottom", "top", "cell", "gearhead"), "pinion": ("bottom", "top", "board", "cell"), "sleeve": ("bottom", "top", "motor"), "cell": ("bottom", "top"),
             "nut_front": ("bottom",), "nut_rear": ("bottom",), "motor": ("bottom", "top"), "magnet": ("bottom", "board")}
    return {f"{a}-{b}": round(P[a][0].distance_to(halves[b] if b in halves else P[b][0]), 2) for a, bb in pairs.items() for b in bb}


def quick_check(halves: dict[str, Solid]) -> list:
    out = []
    for state in ("full", "empty"):
        for k, v in pk.parts(state).items():
            out += [[state, n, k, round(q, 3)] for n, h in halves.items() if k not in ("cartridge_glass",) and h.bounding_box().overlaps(v[0].bounding_box()) and (q := volume(h & v[0])) > 0.02]
    return out


def main() -> None:
    sh.OUT.mkdir(parents=True, exist_ok=True)
    shutil.copy(pk.MECH / "out" / "cart_a_v2" / "adapter.stl", pk.OUT / "adapter.stl")
    ib.use_cache()
    plain, sh.screw_cuts = sh.screw_cuts, nb.screw_cuts
    made = sh.build()
    sh.screw_cuts = plain
    halves = {k: made[k] for k in ("bottom", "top")}
    for k, s in made.items():
        export_step(s, str(sh.OUT / f"gluestick_{k}.step"))
    quick = sys.argv[1:] == ["quick"]
    chk = {"quick": quick_check(halves)} if quick else sh.check(made)
    chk |= {"sleeve_way": way_of_the_sleeve(halves)} | {"parts_" + k: v for k, v in ib.part_collisions().items()}
    chk["outside"] = [r for st in ("full", "empty") for k, v in pk.parts(st).items() if (r := pk.fit_check(k, v[0]))["outside_points"]]
    info = {k: {"volume_cm3": round(s.volume / 1000, 2), "valid": s.is_valid, "solids": len(s.solids())} for k, s in made.items()}
    mesh = {}
    for k, s in ({} if quick else made).items():
        mesh[k] = sh.export_closed(s, sh.OUT / f"placed_{k}.stl")
        mesh[k]["solidcraft"] = sh.solidcraft_import(sh.OUT / f"gluestick_{k}.step")
    bb = [halves[k].bounding_box() for k in halves]
    size = [round(max(getattr(b.max, a) for b in bb) - min(getattr(b.min, a) for b in bb), 2) for a in "XYZ"]
    ok = not any(chk.values()) and all(i["solids"] == 1 and i["valid"] for i in info.values()) and all(m["open_edges"] == 0 and not m["solidcraft"] for m in mesh.values())
    rep = {"size_mm": size, "stroke_mm": gl.STROKE, "parts": info, "gaps_mm": gaps(halves), "check": chk, "mesh": mesh, "pass": ok}
    if not quick:
        (pk.OUT / "report.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
