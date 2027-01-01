"""Cart A narrow: lock detector with a longer stroke (2026-12). TEST ONLY - water only, never on a person.

Before: 2 mm ball, 0.37 mm stroke, switch margins 0.17 mm (adapter off) / 0.20 mm (locked): less than part and print tolerance, so the switch
could read "locked" without an adapter. Now: 3 mm ball and 3 mm pin. The axis moved 0.35 down so that the bore stays under the seam; the pin
is wide enough to cover the switch lever at its old place, so the board does not change. Nothing else of the lock face is touched."""
from __future__ import annotations

import math

from build123d import Plane, Solid, Vector

import package as pk

BALL_D = PIN_D = 3.0
AXIS_Y, AXIS_Z = pk.LOCK_PIN_Y, pk.LOCK_PIN_Z - 0.35
BORE_D = 3.35 if pk.MJF else 3.2
PROUD = 0.80                                            # free ball over the hollow's floor
RIM_D = 2 * math.sqrt((BALL_D / 2) ** 2 - (BALL_D / 2 - PROUD) ** 2)
SEAT_H = 0.3
FLOOR_X = pk.X_FACE - pk.mf.RAISE_DEPTH
ADAPTER_GAP = 0.10                                      # locked adapter over the floor (adapter model)
STROKE = PROUD - ADAPTER_GAP
# Alps SPVS410100 on the board: lever tip positions along x
LEVER_FREE, LEVER_ON, LEVER_END = 65.72, 64.68, 64.18
TIP_LOCKED = 64.38
TIP_FREE = TIP_LOCKED + STROKE
PIN_L = FLOOR_X + ADAPTER_GAP - BALL_D - TIP_LOCKED
MIN_FREE, MIN_LOCKED, MIN_END = 0.40, 0.25, 0.15        # the 2026-11-28 review asks for the first two


def margins() -> dict[str, float]:
    return {"stroke": round(STROKE, 3), "free_before_on": round(TIP_FREE - LEVER_ON, 3), "locked_past_on": round(LEVER_ON - TIP_LOCKED, 3),
            "locked_before_end": round(TIP_LOCKED - LEVER_END, 3), "pin_length": round(PIN_L, 3), "rim_d": round(RIM_D, 3),
            "web_to_seam": round(pk.ZC - AXIS_Z - BORE_D / 2, 3)}


def check() -> list[str]:
    m = margins()
    out = [f"{k} {m[k]} < {lim}" for k, lim in (("free_before_on", MIN_FREE), ("locked_past_on", MIN_LOCKED), ("locked_before_end", MIN_END))
           if m[k] < lim - 1e-6]
    if RIM_D > BALL_D - 0.25:
        out.append("rim too wide: the ball can leave")
    if AXIS_Z + PIN_D / 2 > pk.BOARD["pcb_z"][0]:
        out.append("pin reaches the board")
    return out


def bore() -> Solid:
    """Bore from the joint to the seat, cone, rim in the floor surface. It swallows the old 2 mm bore completely."""
    x1 = FLOOR_X - SEAT_H
    cone = Solid.make_cone(BORE_D / 2, RIM_D / 2, SEAT_H, Plane(origin=(x1, AXIS_Y, AXIS_Z), z_dir=(1, 0, 0)))
    return pk.cyl_x(pk.X_JOINT - 0.01, x1 + 0.001, AXIS_Y, AXIS_Z, BORE_D) + cone + pk.cyl_x(FLOOR_X - 0.001, FLOOR_X + 0.5, AXIS_Y, AXIS_Z, RIM_D)


def parts() -> dict:
    x = FLOOR_X + ADAPTER_GAP - BALL_D / 2
    ball = Solid.make_sphere(BALL_D / 2, Plane(origin=Vector(x, AXIS_Y, AXIS_Z)), angle1=-90, angle2=90)
    return {"lock_ball": (ball, "steel", False),
            "lock_pin": (pk.cyl_x(TIP_LOCKED, TIP_LOCKED + PIN_L, AXIS_Y, AXIS_Z, PIN_D), "steel", False)}


def patch_head(hd) -> None:
    """Call after the zone and its cut come from the cache: both keep every other feature as it is."""
    zone, cut = hd.zone_placed, hd.cut_placed
    hd.zone_placed = lambda: zone() - bore()
    hd.cut_placed = lambda: cut() + (bore() & pk.box((pk.X_JOINT, FLOOR_X), (30.0, 45.0), (0.0, 19.0)))

