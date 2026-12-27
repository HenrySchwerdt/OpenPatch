"""Cart A in-line drive: positions and parts. TEST ONLY - water only, never on a person.

Same outer form, lock face, cartridge place and stroke as cart_a_v2 (v2.6). The M2.5 rod runs on the cartridge axis and does not turn:
two filed flats slide in a slot of the housing. The gear is its nut (tapped M2.5) and pushes back on one ball bearing.
Importing this module changes the settings of cart_a_v2/package.py inside this process only; import it before shells.py.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cart_a_v2"))
import package as pk  # noqa: E402

pk.OUT = pk.MECH / "out" / ("cart_a_inline_mjf" if pk.MJF else "cart_a_inline")
B, C = pk.box, pk.cyl_x
YC, ZC = pk.YC, pk.ZC
C0 = 27.56 + pk.XS                          # rear end of the glass barrel

ROD_D, ROD_X0, ROD_FLATS = 2.5, 1.4, 1.7    # rod; its rear end at FULL; across the two flats
GEAR_X = (24.1, 26.1)                       # z40 m0.3, tapped M2.5: the rod still fills the whole thread at EMPTY (rear end 24.06)
BEARING_X, BEARING_OD, BEARING_ID = (20.6, 24.1), 8.0, 3.0      # F3-8M thrust ball bearing 3 x 8 x 3.5
YM = YC + 7.8                               # motor lane right beside the rod
MOTOR_DX = 23.7 - 28.66                     # motor and pinion against v2.6
PINION_GAP = 0.15                           # pinion on the shaft this far off the gearhead boss (feeler gauge), clear of the front stop
PUSHER_X = (C0 - 1.1, C0 + 0.3)
TMAG_XY = (29.75, 19.97)                    # new place of the angle sensor, on the board corner below
BOARD_CORNER = ((28.75, 33.2), (18.25, 23.2))                   # added to the v2.6 board outline
CELL_BAY = ((2.0, 35.2), (20.4, 32.2), (2.3, 5.7))              # on the floor, under the motor; room for 33 x 11.7 x 2.5 as well
CELL_AT = ((2.6, 34.6), (21.8, 30.8), (2.4, 5.4))               # owner's cell, 32 x 9, drawn 3.0 thick
FAR_SCREW = (8.0, 34.6)

pk.YM = YM
pk.CELL_RECESS = ((60.0, 60.1), (-30.0, -29.9), (0.0, 0.1))     # none needed: the cell is behind the board
_v26_parts = pk.parts


def rod(dx: float = 0.0):
    x0, x1 = ROD_X0 + dx, C0 - 0.3 + dx                         # ends in a blind hole of the pusher
    return C(x0, x1, YC, ZC, ROD_D) & B((x0 - 1, x1 + 1), (YC - 5, YC + 5), (ZC - ROD_FLATS / 2, ZC + ROD_FLATS / 2))


def parts(state: str = "full") -> dict:
    old = _v26_parts(state)
    dx = pk.STROKE if state == "empty" else 0.0
    drop = {"stem", "yoke", "screw", "washer_r", "washer_f", "cell", "cell_tray", "cell_leads", "pusher", "gear", "tmag", "shaft", "motor", "gearhead",
            "motor_rear", "pinion", "magnet"}
    P = {k: v for k, v in old.items() if k not in drop}
    for k in ("motor", "gearhead", "motor_rear", "shaft", "pinion", "magnet"):          # drawn at pk.YM already
        P[k] = (pk.Solid.moved(old[k][0], pk_loc(MOTOR_DX + (PINION_GAP if k in ("pinion", "magnet") else 0.0))), old[k][1], False)
    P["rod"] = (rod(dx), "steel", True)
    P["pusher"] = (C(PUSHER_X[0] + dx, PUSHER_X[1] + dx, YC, ZC, 8.5), "plastic_dark", True)
    P["gear"] = (C(*GEAR_X, YC, ZC, 12.6) - C(GEAR_X[0] - 1, GEAR_X[1] + 1, YC, ZC, ROD_D), "brass", False)
    P["bearing"] = (C(*BEARING_X, YC, ZC, BEARING_OD) - C(BEARING_X[0] - 1, BEARING_X[1] + 1, YC, ZC, BEARING_ID), "steel", False)
    z0, z1 = pk.BOARD["pcb_z"]
    P["board"] = (P["board"][0] + B(*BOARD_CORNER, (z0, z1)), "pcb", False)
    P["tmag"] = (B((TMAG_XY[0] - 0.8, TMAG_XY[0] + 0.8), (TMAG_XY[1] - 1.45, TMAG_XY[1] + 1.45), (z1, z1 + 0.75)), "black", False)
    P["cell"] = (B(*CELL_AT), "cell", False)
    return P


def pk_loc(dx: float):
    from build123d import Location
    return Location((dx, 0, 0))


pk.parts = parts
pk.INTO_WALL = {}
pk.EXCLUDE = pk.EXCLUDE | {frozenset(p) for p in (("rod", "gear"), ("rod", "pusher"), ("bearing", "gear"), ("motor_rear", "motor"))}
