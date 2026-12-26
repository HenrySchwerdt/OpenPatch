#!/usr/bin/env python3
"""Cart A yoke drive: bending of the push rod and the lead screw under the tilting couple (thrust x 14.47 mm offset).

Bench test project, water only. Linear plane beam model, x = pump axis, bending in the x-y plane:
  rod  : clamped in the rigid yoke, its front end held sideways by the pusher in the glass;
  screw: held sideways at the rear wall pocket and at the gear, bending on the thread's core diameter;
  yoke : rigid, tilts by one angle; its thread passes the side force, and a moment once its angular play is used up.
Prints the worst stress over the stroke. Estimates only: thread notches, wear and fatigue are not in it.
usage: electronics/v010/board/kpy mechanical/cart_a_v2/drive_bending.py"""
from __future__ import annotations

import math
from typing import NamedTuple

import numpy as np

OFFSET = 25.64 - 11.17          # push rod axis to screw axis
X_REAR, X_GEAR = 0.85, 29.8     # screw supports
NUT_X0, STROKE = 3.05, 22.66    # thread middle at FULL, stroke
ROD_FREE = 28.06 - 4.7          # yoke front face to pusher
HALF_BAR = 1.5
NEED_N, STALL_M2_N = 18.1, 33.0  # needed thrust, motor pull-out thrust with M2 x 0.4 (cart_check.py)
MARGIN = 1.5                    # cart_check.py
MU = 0.15                       # thread friction, estimate
E_STEEL, E_BRASS = 193e3, 100e3
STEPS = 60


class Screw(NamedTuple):
    name: str
    pitch: float
    d_pitch: float
    d_core: float
    modulus: float
    strength: float             # yield, MPa


class Design(NamedTuple):
    name: str
    rod_d: float
    rod_yield: float
    screw: Screw


M2_BRASS = Screw("M2 brass", 0.40, 1.740, 1.509, E_BRASS, 250)
M2_A2 = Screw("M2 A2-70", 0.40, 1.740, 1.509, E_STEEL, 450)
M25_A2 = Screw("M2.5 A2-70", 0.45, 2.208, 1.948, E_STEEL, 450)
M3_A2 = Screw("M3 A2-70", 0.50, 2.675, 2.387, E_STEEL, 450)
DESIGNS = (Design("v2.5 as released", 2.0, 215, M2_BRASS), Design("d4 rod, M2 stainless", 4.0, 215, M2_A2),
           Design("d4 rod, M2.5 stainless", 4.0, 215, M25_A2), Design("d4 rod, M3 stainless", 4.0, 215, M3_A2))
PLAY_DEG = (0.0, 0.3, 1.0)      # angular play of the short thread (0 = stiff)


def second_moment(d: float) -> float:
    return math.pi * d**4 / 64


def bending_stress(moment: float, d: float) -> float:
    return 32 * abs(moment) / math.pi / d**3


def stresses(force: float, design: Design, x: float, play_deg: float) -> tuple[float, float]:
    """(push rod, screw) stress in MPa with the yoke thread at x."""
    s = design.screw
    a, b, span = x - X_REAR, X_GEAR - x, X_GEAR - X_REAR
    ei3 = 3 * s.modulus * second_moment(s.d_core)
    v_r = (a * b)**2 / (ei3 * span)
    t_r = a * b * (b - a) / (ei3 * span)
    t_m = (a**3 + b**3) / (ei3 * span**2)
    rod = ROD_FREE**3 / (3 * E_STEEL * second_moment(design.rod_d))
    arm, play = ROD_FREE + HALF_BAR, math.radians(play_deg)
    # play not used up: the thread carries no moment
    side, moment = force * OFFSET / arm, 0.0
    tilt = side * (rod + v_r) / arm
    if tilt - side * t_r > play:
        side, moment, _ = np.linalg.solve(np.array([[arm, 1, 0], [rod + v_r, t_r, -arm], [t_r, t_m, -1]]), np.array([force * OFFSET, 0, -play]))
    m_screw = max(abs(side * a * b / span + moment * a / span), abs(side * a * b / span - moment * b / span))
    axial = force / (math.pi * s.d_core**2 / 4)
    return bending_stress(side * ROD_FREE, design.rod_d), bending_stress(m_screw, s.d_core) + axial


def worst(force: float, design: Design) -> tuple[float, float]:
    r = [stresses(force, design, NUT_X0 + STROKE * k / STEPS, p) for k in range(STEPS + 1) for p in PLAY_DEG]
    return max(v[0] for v in r), max(v[1] for v in r)


def thrust_per_torque(s: Screw) -> float:
    return 2 / (s.d_pitch * math.tan(math.atan(s.pitch / math.pi / s.d_pitch) + math.atan(MU / math.cos(math.radians(30)))))


def main() -> None:
    for d in DESIGNS:
        stall = STALL_M2_N * thrust_per_torque(d.screw) / thrust_per_torque(M2_BRASS)
        print(f"{d.name}: thrust margin {stall / NEED_N:.2f} (project gate {MARGIN})")
        for label, force in (("needed", NEED_N), ("stall", stall)):
            rod, screw = worst(force, d)
            print(f"  {label:6s} {force:4.1f} N | rod d{d.rod_d:.0f} {rod:4.0f} MPa, x{d.rod_yield / rod:.2f} to yield"
                  f" | {d.screw.name} {screw:4.0f} MPa, x{d.screw.strength / screw:.2f} to yield")


if __name__ == "__main__":
    main()
