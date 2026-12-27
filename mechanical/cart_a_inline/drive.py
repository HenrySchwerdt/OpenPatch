#!/usr/bin/env python3
"""Cart A in-line drive: thrust with every friction point, thread wear and the angle sensor's field. ESTIMATES, bench test project,
water only, never on a person. Run: ../../.venv/bin/python drive.py

The older thrust figure (cart_check.py, 27 N for the yoke drive) leaves out the washer under the gear and the side force of the
offset push rod. Both designs are computed here the same way."""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import hall_model as hm  # noqa: E402

GEARHEAD_NMM = 1.6 * 9.80665e-3 * 10 * 26.45 * 0.64      # NFP-608 pull-out torque, as cart_check.py
SCREW_NMM = GEARHEAD_NMM * 40 / 12 * 0.95
PITCH, D_PITCH = 0.45, 2.208                             # M2.5
NEED_N, RUN_N, GATE = 18.1, 8.0, 1.5                     # 8 N stopper + 150 kPa blockage; stopper alone (both ESTIMATES)
R_WASHER = 2 / 3 * (2.5**3 - 1.25**3) / (2.5**2 - 1.25**2)
SIDE_YOKE = 14.47 / 24.86                                # side force per N of thrust, drive_bending.py
STROKE, R_KEY = 22.66, 0.9


class Case(NamedTuple):
    name: str
    mu_thread: float
    mu_face: float      # sliding washer, or the ball bearing's equivalent at the same radius
    mu_side: float      # pusher in the glass / rod in its key
    yoke: bool


CASES = (Case("yoke, dry, steel washer", 0.20, 0.20, 0.25, True), Case("yoke, greased, PTFE washer", 0.12, 0.08, 0.10, True),
         Case("yoke, greased, ball bearing", 0.12, 0.005, 0.10, True), Case("IN-LINE, dry thread, ball bearing", 0.20, 0.005, 0.25, False),
         Case("IN-LINE, greased, ball bearing", 0.12, 0.005, 0.15, False))


def thread_nmm_per_n(mu: float) -> float:
    lead = math.atan(PITCH / math.pi / D_PITCH)
    return D_PITCH / 2 * math.tan(lead + math.atan(mu / math.cos(math.radians(30))))


def thrust(c: Case) -> float:
    thread = thread_nmm_per_n(c.mu_thread)
    if c.yoke:
        k, extra = 1 + SIDE_YOKE * c.mu_side, SIDE_YOKE * c.mu_thread * D_PITCH / 2
    else:                                                # the key takes the whole thread torque and drags on the rod
        k, extra = 1 / (1 - c.mu_side * thread / R_KEY), 0.0
    return SCREW_NMM / (k * (thread + c.mu_face * R_WASHER) + extra)


def main() -> None:
    for c in CASES:
        f = thrust(c)
        print(f"{c.name:36s} {f:5.1f} N | blockage x{f / NEED_N:.2f} {'ok' if f / NEED_N >= GATE else 'BELOW GATE'} | normal x{f / RUN_N:.1f}")
    slide = STROKE / PITCH * math.pi * D_PITCH / 1000
    area = 2.0 / PITCH * math.pi * D_PITCH * 0.24 * 0.6  # 2 mm thread, 60 % left beside the two flats
    for k in (1e-6, 1e-5, 1e-4):
        print(f"wear k {k:.0e} mm3/Nm: 0.05 mm thread wear after about {0.05 / (k * NEED_N * slide / area):.0f} cartridges")
    for name, dx, dy in (("yoke design", 34.47 - 32.16, 0.0), ("in-line", 29.75 - 27.2, 1.55), ("in-line", 29.75 - 27.2, 2.0)):
        amp = []
        for th in range(0, 180, 5):
            b = hm.diametric_field_mT((dx, dy, 0.3), math.radians(th))
            amp.append(math.hypot(b[1], b[2]))
        print(f"sensor {name}, side offset {dy}: field in the y-z plane {min(amp):.1f} to {max(amp):.1f} mT over a turn")


if __name__ == "__main__":
    main()
