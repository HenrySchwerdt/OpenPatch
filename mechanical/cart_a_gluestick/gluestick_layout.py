"""Cart A glue-stick drive: PACKAGE STUDY. TEST ONLY - water only, never on a person.

The gear turns an M2 screw that stays in place. A bought M2 nut sits in a printed hollow sleeve. Two wings keep the sleeve from turning, so it
moves forward and pushes the stopper. Nobody cuts a thread or files a flat. Cartridge, lock face, cell and board keep the x of cart_a_narrow;
the drive needs more room at the rear, so the body now starts at x = -REAR_EXTRA."""
from __future__ import annotations

import sys
from pathlib import Path

from build123d import Axis, Location, Plane, RegularPolygon, Solid, extrude

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cart_a_narrow"))
import narrow_layout as nl  # noqa: E402

ly, pk = nl.ly, nl.pk
B, C, YC, ZC, YM = pk.box, pk.cyl_x, pk.YC, pk.ZC, ly.YM
STROKE, WALL = pk.STROKE, pk.WALL
NUT_AF, NUT_H = 4.0, 1.6                                    # DIN 934 M2
NOSE_X1, NOSE_L, NOSE_D, NOSE_WALL = ly.C0 + 0.3, 1.4, 8.5, 1.0        # same place and size as the present pusher
SCREW_D, SCREW_BORE = 2.0, 2.6
TIP_X = NOSE_X1 - NOSE_WALL - 0.26                          # the screw's tip stays inside the sleeve at FULL
NUT_X0 = round(TIP_X - 0.34 - NUT_H - STROKE, 2)            # the nut still holds the whole thread at EMPTY
CLAMP_X1 = NUT_X0 - 0.3                                     # front clamp nut, 0.3 behind the sleeve
GEAR_X = (CLAMP_X1 - NUT_H - 2.0, CLAMP_X1 - NUT_H)         # z40 m0.3 x 2, bore 1.98 as bought, clamped between two nuts
BEAR_L, BEAR_OD, BEAR_ID = 4.0, 10.0, 5.0                   # F5-10M thrust ball bearing: the rear clamp nut turns inside its bore
BEAR_X = (GEAR_X[0] - BEAR_L, GEAR_X[0])
REAR_EXTRA = round(WALL - BEAR_X[0], 2)                     # the body gets this much longer
BUSH_D = 4.4                                                # printed boss of the rear wall in the bearing's bore, guides the screw's tail
SLEEVE_D = 7.6
WING_L, WING_R, WING_W, WING_PLAY = 2.5, 5.6, 2.0, 0.15
MIRROR = GEAR_X[1] + 0.25 + 23.85                           # the motor is turned round: its pinion points to the rear


def hex_x(x0: float, x1: float, af: float = NUT_AF) -> Solid:
    face = Plane(origin=(x0, YC, ZC), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * RegularPolygon(af / 2, 6, major_radius=False)
    return extrude(face, x1 - x0).solid()


def nut(x0: float) -> Solid:
    return hex_x(x0, x0 + NUT_H) - C(x0 - 1, x0 + NUT_H + 1, YC, ZC, SCREW_D)


def wings(x0: float, x1: float, play: float = 0.0) -> Solid:
    return B((x0, x1), (YC - WING_W / 2 - play, YC + WING_W / 2 + play), (ZC - WING_R - play, ZC + WING_R + play))


def sleeve(dx: float = 0.0) -> Solid:
    x0 = NUT_X0 + dx
    body = C(x0, NOSE_X1 + dx, YC, ZC, SLEEVE_D) + C(NOSE_X1 - NOSE_L + dx, NOSE_X1 + dx, YC, ZC, NOSE_D) + wings(x0, x0 + WING_L)
    return body - C(x0 - 1, NOSE_X1 - NOSE_WALL + dx, YC, ZC, SCREW_BORE) - hex_x(x0 - 1, x0 + NUT_H)


def turned(s: Solid) -> Solid:
    """Half a turn about a vertical axis on the motor's own line."""
    return s.rotate(Axis((MIRROR / 2, YM, 0), (0, 0, 1)), 180)


def parts(dx: float = 0.0) -> dict:
    old = pk.parts("full")
    P = {k: v for k, v in old.items() if k not in ("rod", "pusher", "gear", "bearing", "leads_motor", "tmag") and not k.startswith("ko_")}
    for k in ("motor", "gearhead", "motor_rear", "shaft", "pinion", "magnet"):
        P[k] = (turned(old[k][0]), old[k][1], False)
    P["stopper"] = (old["stopper"][0].moved(Location((dx, 0, 0))), old["stopper"][1], True)
    P["screw"] = (C(BEAR_X[0] + 0.2, TIP_X, YC, ZC, SCREW_D), "steel", False)
    P["nut_drive"] = (nut(NUT_X0 + dx), "brass", True)
    P["nut_front"], P["nut_rear"] = (nut(GEAR_X[1]), "brass", False), (nut(GEAR_X[0] - NUT_H), "brass", False)
    P["gear"] = (C(*GEAR_X, YC, ZC, 12.6) - C(GEAR_X[0] - 1, GEAR_X[1] + 1, YC, ZC, SCREW_D), "brass", False)
    P["bearing"] = (C(*BEAR_X, YC, ZC, BEAR_OD) - C(BEAR_X[0] - 1, BEAR_X[1] + 1, YC, ZC, BEAR_ID), "steel", False)
    P["sleeve"] = (sleeve(dx), "plastic_dark", True)
    mx = P["motor_rear"][0].bounding_box().max.X + 0.2      # the motor's wires now leave right beside their plug
    P["leads_motor"] = (B((mx, mx + 1.6), (18.2, 23.9), (11.9, 13.5)).fuse(B((mx, mx + 1.6), (22.3, 23.9), (11.9, 17.6)), B((mx, 27.5), (23.1, 27.2), (16.9, 17.9))), "wire_motor", False)
    return P


def guides() -> dict:
    """What the printed housing has to offer the drive (first shapes, not a housing yet)."""
    x0, x1 = CLAMP_X1 + 0.5, NOSE_X1 - NOSE_L - 0.2       # they end behind the sleeve's wider nose
    rails = B((x0, x1), (YC - 2.35, YC + 2.35), (1.0, 18.0)) - C(x0 - 1, x1 + 1, YC, ZC, SLEEVE_D + 0.5) - wings(x0 - 1, x1 + 1, WING_PLAY)
    bush = C(BEAR_X[0] - 0.1, GEAR_X[0] - NUT_H - 0.3, YC, ZC, BUSH_D) - C(BEAR_X[0], GEAR_X[0], YC, ZC, SCREW_D + 0.1)
    return {"rails": (rails, "shell", False), "bush": (bush, "shell", False)}


def skin(e: float = 0.0) -> Solid:
    """Outer form, inset by e: the present one, with its straight rear part REAR_EXTRA longer."""
    from build123d import Face, Vector
    import shells as sh
    whole, xc = sh.loft(e, pk.X_JOINT), pk.REAR_R + 1.0
    rear = (whole & B((-1, xc), (-20, 80), (-20, 40))).moved(Location((-REAR_EXTRA, 0, 0)))
    mid = Solid.extrude(Face(sh._wire(xc, e)), Vector(-REAR_EXTRA, 0, 0))
    return (whole & B((xc, 80), (-20, 80), (-20, 40))).fuse(mid, rear)
