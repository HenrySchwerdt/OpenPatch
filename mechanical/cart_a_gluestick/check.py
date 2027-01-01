#!/usr/bin/env python3
"""Cart A glue-stick drive: sizes, forces (ESTIMATES) and collisions over the whole stroke. Run: ../../.venv/bin/python check.py [--step OUT]"""
from __future__ import annotations

import json
import math
import sys
from itertools import combinations

import gluestick_layout as gl
import drive as dr
import hall_model as hm

TOUCH = {frozenset(p) for p in (("screw", "nut_drive"), ("screw", "nut_front"), ("screw", "nut_rear"), ("screw", "gear"), ("motor_rear", "motor"), ("sleeve", "nut_drive"),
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
    a = [hm.diametric_field_mT((0.0, 3.7, 1.0), math.radians(th)) for th in range(0, 180, 5)]
    m = [math.hypot(b[1], b[2]) for b in a]
    out["sensor_field_mT_beside_magnet"] = [round(min(m), 1), round(max(m), 1)]
    return out


def volume(a, b) -> float:
    A, Q = a.bounding_box(), b.bounding_box()
    if any(getattr(A.max, i) < getattr(Q.min, i) or getattr(Q.max, i) < getattr(A.min, i) for i in "XYZ"):
        return 0.0
    x = a & b
    return sum(s.volume for s in x.solids()) if x else 0.0


def export(out: str) -> None:
    """One STEP per state for the pictures: lower half of the skin, guides cut at the seam, all parts coloured."""
    from build123d import Color, Compound, export_step
    colour = {"brass": (0.85, 0.62, 0.15), "steel": (0.72, 0.75, 0.79), "plastic_dark": (0.85, 0.25, 0.2), "pcb": (0.1, 0.42, 0.27), "black": (0.17, 0.19, 0.22), "cell": (0.55, 0.6, 0.7),
              "shell": (0.86, 0.84, 0.79)}
    low = gl.B((-20, 80), (-20, 80), (-5, gl.ZC))
    shell = (gl.skin() - gl.skin(gl.WALL)) & low
    for state, dx in (("full", 0.0), ("empty", gl.STROKE)):
        P = {k: v for k, v in gl.parts(dx).items() if k not in ("water", "cell_sheet", "leads_cell")}
        P |= {k: (v[0] & low, v[1], v[2]) for k, v in gl.guides().items()} | {"skin": (shell, "shell", False)}
        kids = []
        for k, (s, mat, _) in P.items():
            s.label, s.color = k, Color(*colour.get(mat, (0.75, 0.85, 0.9)))
            kids.append(s)
        export_step(Compound(label=state, children=kids), f"{out}/glue_{state}.step")


def main() -> int:
    hits, steps = [], 6
    fixed_in = None
    inner = gl.skin(gl.WALL)
    allow = {"bearing": gl.skin(1.1), "leads_motor": inner + gl.B((15.9, 29.6), (23.1, 29.6), (17.0, 18.0))}   # seat corner; thinner roof over the plug, as in cart_a_narrow
    for i in range(steps):
        dx = gl.STROKE * i / (steps - 1)
        P = gl.parts(dx) | gl.guides()
        for a, b in combinations(P, 2):
            if frozenset((a, b)) in TOUCH or (i and not (P[a][2] or P[b][2])) or (a in OLD and b in OLD) or "water" in (a, b):
                continue
            v = volume(P[a][0], P[b][0])
            if v > LIMIT:
                hits.append([round(dx, 1), a, b, round(v, 3)])
        if fixed_in is None:
            fixed_in = [[k, round(sum(s.volume for s in r.solids()), 2)] for k in DRIVE if (r := P[k][0] - allow.get(k, inner)) and r.solids() and sum(s.volume for s in r.solids()) > LIMIT]
    P = gl.parts()
    size = {"length": round(gl.pk.X_FACE + gl.REAR_EXTRA, 2), "longer_by": gl.REAR_EXTRA, "nut_at_full": gl.NUT_X0, "screw": [round(gl.BEAR_X[0] + 0.2, 2), round(gl.TIP_X, 2)],
            "screw_length": round(gl.TIP_X - gl.BEAR_X[0] - 0.2, 1), "gear": [round(v, 2) for v in gl.GEAR_X], "bearing": [round(v, 2) for v in gl.BEAR_X]}
    gaps = {f"{a}-{b}": round(P[a][0].distance_to(P[b][0]), 2) for a, b in (("gear", "cell"), ("pinion", "cell"), ("sleeve", "motor"), ("gear", "gearhead"), ("sleeve", "nut_front"), ("pinion", "board"), ("leads_motor", "j2_motor"))}
    res = {"pass": not hits and not fixed_in, "size": size, "forces": forces(), "gaps": gaps, "collisions": hits, "outside_the_wall": fixed_in, "valid": all(v[0].is_valid for v in P.values())}
    print(json.dumps(res, indent=1))
    if "--step" in sys.argv:
        export(sys.argv[sys.argv.index("--step") + 1])
    return 0 if res["pass"] else 1


DRIVE = ("bearing", "gear", "screw", "nut_rear", "nut_front", "nut_drive", "sleeve", "motor", "gearhead", "motor_rear", "shaft", "pinion", "magnet", "leads_motor")
OLD = {"cartridge_glass", "cartridge_cap", "usb_c", "lock_switch", "lock_pin", "lock_ball", "sw1", "led", "sounder", "cell", "board", "radio", "j2_motor", "j3_cell",
       "parts_top", "parts_bottom", "cell_sheet", "leads_cell"}      # checked in cart_a_narrow

if __name__ == "__main__":
    sys.exit(main())
