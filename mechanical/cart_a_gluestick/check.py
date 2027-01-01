#!/usr/bin/env python3
"""Cart A glue-stick drive: sizes, forces (ESTIMATES) and collisions of the parts over the whole stroke; the housing is checked by
gluestick_build.py. Run: ../../.venv/bin/python check.py"""
from __future__ import annotations

import json
import math
import sys
from itertools import combinations

import gluestick_layout as gl
import drive as dr
import hall_model as hm

TOUCH = gl.pk.EXCLUDE | {frozenset(p) for p in (("screw", "nut_drive"), ("screw", "nut_front"), ("screw", "nut_rear"), ("screw", "gear"), ("motor_rear", "motor"), ("sleeve", "nut_drive"),
                                ("sleeve", "stopper"), ("pinion", "gear"), ("shaft", "gearhead"), ("magnet", "pinion"))}
LIMIT = 0.02                                               # mm3


def forces() -> dict:
    pitch, d2, out = 0.4, 1.740, {}                        # M2
    for name, mu in (("dry", 0.20), ("greased", 0.12)):
        t = d2 / 2 * math.tan(math.atan(pitch / math.pi / d2) + math.atan(mu / math.cos(math.radians(30))))
        r_wing = (gl.SLEEVE_D / 2 + gl.WING_R) / 2
        drag = 2 * mu * t / (2 * r_wing)                   # the two wings take the thread's torque as a pair
        f = dr.SCREW_NMM / (t / (1 - drag) + 0.005 * 3.75)
        out[name] = {"thrust_N": round(f, 1), "against_blocked_outlet": round(f / dr.NEED_N, 2), "gate": dr.GATE}
    out["old_drive_greased_N"] = round(dr.thrust(dr.CASES[-1]), 1)
    out["turns"], out["ul_per_turn"] = round(gl.STROKE / pitch, 1), round(1461 / gl.STROKE * pitch, 1)
    a = [hm.diametric_field_mT((0.0, gl.bg.TMAG_XY[1] - gl.ly.YM, 1.0), math.radians(th)) for th in range(0, 180, 5)]
    m = [math.hypot(b[1], b[2]) for b in a]
    out["sensor_field_mT_beside_magnet"] = [round(min(m), 1), round(max(m), 1)]
    return out


def volume(a, b) -> float:
    A, Q = a.bounding_box(), b.bounding_box()
    if any(getattr(A.max, i) < getattr(Q.min, i) or getattr(Q.max, i) < getattr(A.min, i) for i in "XYZ"):
        return 0.0
    x = a & b
    return sum(s.volume for s in x.solids()) if x else 0.0


def main() -> int:
    hits, steps = [], 6
    for i in range(steps):
        dx = gl.STROKE * i / (steps - 1)
        P = gl.parts(dx)
        for a, b in combinations(P, 2):
            if frozenset((a, b)) in TOUCH or (i and not (P[a][2] or P[b][2])) or (a in OLD and b in OLD) or "water" in (a, b):
                continue
            v = volume(P[a][0], P[b][0])
            if v > LIMIT:
                hits.append([round(dx, 1), a, b, round(v, 3)])
    P = gl.parts()
    size = {"length": round(gl.pk.X_FACE + gl.REAR_EXTRA, 2), "longer_by": gl.REAR_EXTRA, "nut_at_full": gl.NUT_X0, "screw": [round(gl.BEAR_X[0] + 0.2, 2), round(gl.TIP_X, 2)],
            "screw_length": round(gl.TIP_X - gl.BEAR_X[0] - 0.2, 1), "gear": [round(v, 2) for v in gl.GEAR_X], "bearing": [round(v, 2) for v in gl.BEAR_X]}
    gaps = {f"{a}-{b}": round(P[a][0].distance_to(P[b][0]), 2) for a, b in (("gear", "cell"), ("pinion", "cell"), ("sleeve", "motor"), ("gear", "gearhead"), ("sleeve", "nut_front"), ("pinion", "board"), ("leads_motor", "j2_motor"))}
    res = {"pass": not hits, "size": size, "forces": forces(), "gaps": gaps, "collisions": hits, "valid": all(v[0].is_valid for v in P.values())}
    print(json.dumps(res, indent=1))
    return 0 if res["pass"] else 1


OLD = {"cartridge_glass", "cartridge_cap", "usb_c", "lock_switch", "lock_pin", "lock_ball", "sw1", "led", "sounder", "cell", "board", "radio", "j2_motor", "j3_cell",
       "parts_top", "parts_bottom", "cell_sheet", "leads_cell"}      # checked in cart_a_narrow

if __name__ == "__main__":
    sys.exit(main())
