#!/usr/bin/env python3
"""Cart A in-line drive: housing halves, small parts, every check. TEST ONLY - water only, never on a person.
Run: ../../.venv/bin/python build.py parts      (loose parts and gaps only, seconds)
     ../../.venv/bin/python build.py            (halves, all checks, files; OP_MJF=1 for the nylon clearances)
The adapter mesh is the one package.py of cart_a_v2 made (same lock face), so run that once first.

Outer skin, lock face, closing screws, board clamps and all checks come from cart_a_v2/shells.py; only the inner walls round the drive
and the cell are new. The cell lies on the floor and is held down by the top half's bulkheads."""
from __future__ import annotations

import json
import shutil
import sys
from itertools import combinations

from build123d import Face, Solid, Vector, Wire, export_brep, export_step, export_stl, import_brep

import layout as ly          # first: it sets up package.py
import package as pk
import shells as sh

B, C = pk.box, pk.cyl_x
YC, ZC, YM = ly.YC, ly.ZC, ly.YM
BULK_R, BULK_F = (19.0, 22.0), (26.4, 28.56)     # bearing wall; key slot + chamber wall
FRONT_SEAT, SADDLE = (22.95, 23.9), (9.4, 11.0)  # motor front stop, motor rear saddle
Y_DRIVE, CELL_Y, CELL_TOP = 23.6, ly.CELL_BAY[1], ly.CELL_BAY[2][1] + 0.1
FAR_Y = CELL_Y[1] + 0.4
PINION_HOLE = 4.8
PREFIX = "inline"

sh.SCREWS = (sh.SCREWS[0], ly.FAR_SCREW, *sh.SCREWS[2:])
sh.MOVING, sh.FIXED = ("pusher",), ("button_plunger", "light_pipe")
sh.EXCLUDE = sh.EXCLUDE | {("bottom", "bearing"), ("top", "bearing")}      # sits on its seat


def cell_tunnel() -> Solid:
    """Free space for the cell under the motor walls, with a 45 deg roof on the motor side (prints without support)."""
    y0, y1 = CELL_Y[0] - 0.2, Y_DRIVE + 0.1
    pts = [(y0, -2.0), (y0, CELL_TOP), (y1, CELL_TOP + y1 - y0), (y1, -2.0)]
    return Solid.extrude(Face(Wire.make_polygon([Vector(1.0, y, z) for y, z in pts], close=True)), Vector(27.5, 0, 0)) \
        & sh.loft(pk.WALL + 0.05, pk.X_JOINT)                                                      # never into the skin


def common_features() -> tuple[list[Solid], list[Solid]]:
    drive, up = (-1.0, Y_DRIVE), sh.UP
    add = [B(BULK_R, drive, up), B(BULK_F, drive, up), B((BULK_R[1] - 0.5, FRONT_SEAT[1]), (17.6, Y_DRIVE), up), B(SADDLE, (15.6, Y_DRIVE), up),
           B((-1.0, 6.0), (YM - 0.8, YM + 0.8), up),                                                 # motor rear stop: a rib from the rear wall
           B((28.5, pk.X_JOINT), pk.PART_Y, up)]                                                    # chamber partition
    add += [B(x, (FAR_Y, 60.0), up) for x in (BULK_R, BULK_F)]                                       # far part of the bulkheads
    for x0 in sh.SADDLES_CART:
        add.append(B((x0, x0 + sh.T), (-1.0, pk.PART_Y[0] + 0.3), up))
    add.append(B((33.4, pk.BOARD["x"][1]), (pk.PART_Y[1] - 0.3, 19.3), (sh.pz0, sh.pz1 + 0.46)))      # board edge stop
    add += [pk.cyl_z(x, y, -1.0, 25.0, sh.COL_D) for x, y in sh.SCREWS]
    cut = [C(BULK_R[0] - 0.1, BULK_R[1] + 0.1, YC, ZC, 2.9), C(ly.BEARING_X[0], BULK_R[1] + 0.1, YC, ZC, ly.BEARING_OD + 0.2),
           B((ly.BEARING_X[0], BULK_R[1] + 0.1), (14.8, 16.4), (ZC - 3.0, ZC + 3.0)),                # no 0.6 sliver between bearing and motor
           B((BULK_F[0] - 0.1, ly.PUSHER_X[0]), (YC - 1.35, YC + 1.35), (ZC - 0.92, ZC + 0.92)),       # key slot: the rod's flats slide here
           C(ly.PUSHER_X[0] - 0.12, BULK_F[1] + 0.1, YC, ZC, 8.9),
           C(BULK_F[0] - 0.1, BULK_F[1] + 0.1, YM, ZC, PINION_HOLE),
           C(BULK_R[0] - 0.1, FRONT_SEAT[0], YM, ZC, 6.2), C(SADDLE[0] - 0.1, SADDLE[1] + 0.1, YM, ZC, 6.2),
           C(FRONT_SEAT[0] - 0.1, FRONT_SEAT[1] + 0.1, YM, ZC, 3.8), C(23.65, FRONT_SEAT[1] + 0.1, YM, ZC, PINION_HOLE)]
    cut += [C(x0 - 0.1, x0 + sh.T + 0.1, YC, ZC, 11.55) for x0 in sh.SADDLES_CART]
    x, y = ly.BOARD_CORNER
    cut.append(B((28.56, x[1] + 0.2), (y[0] - 0.2, pk.PART_Y[1] + 0.1), (sh.pz0 - 0.1, sh.pz1 + 1.3)))   # partition 0.8 thin beside the sensor corner
    for xr in (BULK_R, BULK_F, FRONT_SEAT, SADDLE):                                                  # motor leads: floor notch
        sh.LEADS.append(B((xr[0] - 0.1, xr[1] + 0.1), (18.9, CELL_Y[0]), (1.0, 4.4)))
    return add, cut


def bottom_features() -> list[Solid]:
    x1, seam = pk.BOARD["x"][1], sh.SEAM
    f = [B((33.4, x1 + 0.2), (pk.PART_Y[1] - 0.3, 20.2), (-1.0, sh.pz0))]                               # board ledge along the partition
    f += [B(xr[0], xr[1], (-1.0, sh.pz0)) for xr in sh.FAR_LEDGES]
    f.append(B((x1 + 0.1, x1 + 1.2), (pk.PART_Y[1] - 0.3, 22.0), (-1.0, seam)))                      # board front stop
    f += [B((35.4, 36.6), yr, (-1.0, 4.6)) for yr in ((26.2, 27.6), (30.6, CELL_Y[1]))]              # cell front stops, wires between them
    return f


def top_features() -> tuple[list[Solid], list[Solid]]:
    f, cut = [], []
    py, z1, cz, fe = pk.PART_Y[1] - 0.3, sh.pz1, sh.CLAMP_Z, sh.FE
    f += [B((33.4, 62.0), (py, 20.1), (z1, cz)), sh.wedge_x((33.4, 62.0), py, 20.1, cz)]
    f.append(B((pk.BOARD["x"][1] + 0.1, pk.BOARD["x"][1] + 1.2), (py, 22.0), (sh.SEAM, z1 + 0.46)))
    for xr in sh.FAR_CLAMPS:
        f += [B(xr, (fe - 1.0, 60.0), (z1, cz)), sh.wedge_x(xr, fe + 0.6, fe - 1.0, cz), B(xr, (fe + 0.6, 60.0), (cz, cz + 1.6))]
    for xr in (BULK_R, BULK_F):                                                                      # walls that reach down onto the cell's foam
        f += [B(xr, (Y_DRIVE - 0.5, FAR_Y + 0.5), (sh.SEAM, 25.0)), B(xr, (Y_DRIVE + 0.3, FAR_Y - 0.2), (CELL_TOP, sh.SEAM + 0.5))]
    bx, by = pk.BUTTON_XY
    f.append(pk.cyl_z(bx, by, 14.5 + sh.DZ, 25.0, 7.0))
    cut += [pk.cyl_z(bx, by, 12.0 + sh.DZ, 30.0, 3.4), pk.cyl_z(bx, by, pk.HEAD_W - sh.BUTTON_DIMPLE, 30.0, 5.6)]
    lx, ly_ = pk.LED_XY
    f.append(pk.cyl_z(lx, ly_, 13.0 + sh.DZ, 25.0, 4.2))
    cut.append(pk.cyl_z(lx, ly_, 12.0 + sh.DZ, 30.0, 2.2))
    return f, cut


_v26_extra, _v26_screws = sh.extra_parts, sh.screw_cuts


def extra_parts() -> dict[str, Solid]:
    p = {k: v for k, v in _v26_extra().items() if k in sh.FIXED}
    disc = C(*ly.PUSHER_X, YC, ZC, 8.5) - C(ly.PUSHER_X[0] - 0.1, ly.C0 - 0.3, YC, ZC, 2.45)              # 0.6 floor, the rod is glued in
    return p | {"pusher": disc}


def screw_cuts() -> tuple[list[Solid], list[Solid]]:
    """The cell tunnel is cut from the bottom half only (the top half's walls reach down there)."""
    bot, top = _v26_screws()
    return bot + [cell_tunnel()], top


def part_collisions() -> dict[str, list]:
    out = {}
    for state in ("full", "empty"):
        P = {k: v[0] for k, v in pk.parts(state).items()}
        hits = []
        for a, b in combinations(P, 2):
            if frozenset((a, b)) in pk.EXCLUDE or (a.startswith("ko_") and b.startswith("ko_")):
                continue
            if not P[a].bounding_box().overlaps(P[b].bounding_box()):
                continue
            inter = P[a] & P[b]
            if inter is not None and inter.volume > 0.01:
                hits.append([a, b, round(inter.volume, 3)])
        out[state] = hits
    return out


PART_GAPS = (("gear", "cell"), ("gear", "gearhead"), ("gear", "cartridge_glass"), ("gear", "pusher"), ("pinion", "cell"), ("pinion", "tmag"),
             ("pinion", "board"), ("pinion", "rod"), ("bearing", "gearhead"), ("cell", "motor"), ("cell", "j2_motor"), ("cell", "board"))
CACHE = pk.OUT / "cache"      # skin lofts and lock face: the slow solids that never change here; delete it after a change of cart_a_v2


def cached(name: str, make):
    """Solid from the cache file, else built and stored."""
    path = CACHE / f"{name}.brep"
    if path.exists():
        return import_brep(str(path))
    CACHE.mkdir(parents=True, exist_ok=True)
    solid = make()
    export_brep(solid, str(path))
    return solid


def use_cache() -> None:
    import head as hd
    loft, inset = sh.loft, hd.prism_inset
    sh.loft = lambda e, x_end: cached(f"loft_{e:.3f}_{x_end:.2f}", lambda: loft(e, x_end))
    hd.prism_inset = lambda d: cached(f"prism_{d:.3f}", lambda: inset(d))
    for nm in ("zone_placed", "cut_placed"):
        make = getattr(hd, nm)
        setattr(hd, nm, lambda nm=nm, make=make: cached(nm, make))


sh.common_features, sh.bottom_features, sh.top_features = common_features, bottom_features, top_features
sh.extra_parts = extra_parts


def main() -> None:
    if sys.argv[1:] == ["parts"]:
        P = pk.parts("full")
        print(json.dumps({"collisions": part_collisions(), "outside": [r for s in ("full", "empty") for k, v in pk.parts(s).items()
                          if (r := pk.fit_check(k, v[0]))["outside_points"]],
                          "gaps": {f"{a}-{b}": round(P[a][0].distance_to(P[b][0]), 2) for a, b in PART_GAPS}}, indent=1))
        return
    sh.OUT.mkdir(parents=True, exist_ok=True)
    shutil.copy(pk.MECH / "out" / ("cart_a_v2_mjf" if pk.MJF else "cart_a_v2") / "adapter.stl", pk.OUT / "adapter.stl")
    use_cache()
    plain = sh.screw_cuts
    sh.screw_cuts = screw_cuts                              # (module global: cart_a_narrow replaces it)
    parts = sh.build()
    sh.screw_cuts = plain                                   # the checks use the plain screw holes
    chk = sh.check(parts) | {"parts_" + k: v for k, v in part_collisions().items()}
    # a turning gear, pinion or bearing needs air on every side
    mesh, info = {}, {}
    for k, s in parts.items():
        mesh[k] = sh.export_closed(s, sh.OUT / f"placed_{k}.stl")
        info[k] = {"volume_cm3": round(s.volume / 1000, 2), "valid": s.is_valid, "solids": len(s.solids())}
        step = sh.OUT / f"{PREFIX}_{k}.step"
        export_step(s, str(step))
        if k in ("bottom", "top"):
            mesh[k]["solidcraft"] = sh.solidcraft_import(step)
    gaps = {}
    P = pk.parts("full") | {"rod_empty": pk.parts("empty")["rod"]}
    for a, others in {"gear": ("bottom", "top", "cell", "motor", "gearhead", "cartridge_glass", "board"), "pinion": ("bottom", "top", "board", "cell", "tmag"),
                      "bearing": ("gearhead",), "cell": ("bottom", "top", "motor", "j2_motor"), "rod": ("bottom", "top"), "rod_empty": ("bottom", "top")}.items():
        for b in others:
            gaps[f"{a}-{b}"] = round(P[a][0].distance_to(parts[b] if b in parts else P[b][0]), 2)
    for k, (s, mat, _m) in pk.parts("full").items():
        export_stl(s, str(pk.OUT / f"part__{k}__{mat}.stl"), tolerance=0.02, angular_tolerance=0.2)
    boxes = [parts[k].bounding_box() for k in ("bottom", "top")]
    size = [round(max(getattr(b.max, a) for b in boxes) - min(getattr(b.min, a) for b in boxes), 2) for a in "XYZ"]
    ok = (not any(chk.values()) and all(i["solids"] == 1 and i["valid"] for i in info.values())
          and all(m["open_edges"] == 0 and not m.get("solidcraft") for m in mesh.values()))
    rep = {"size_mm": size, "stroke_mm": pk.STROKE, "parts": info, "gaps_mm": gaps, "check": chk, "mesh": mesh, "pass": ok}
    (pk.OUT / "report.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
