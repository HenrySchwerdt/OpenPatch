"""Cart A narrow: the in-line drive with a long, narrow board. PACKAGE STUDY. TEST ONLY - water only, never on a person.

The board reaches back over the cell, so the body needs less width. Body and head are independent: BODY_FAR sets the body's width, the
head outline comes from cart_a_v2 (a smaller head later only changes the flare). Import before narrow_build.py."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cart_a_inline"))
import layout as ly  # noqa: E402
import package as pk  # noqa: E402

B = pk.box
pk.OUT = pk.MECH / "out" / ("cart_a_narrow_mjf" if pk.MJF else "cart_a_narrow")

BOARD_FAR = 32.5                                   # far board edge (38.6 before)
pk.BODY_FAR = BOARD_FAR + 1.85                     # far side of the body: same wall and clearance as before
pk.BODY_L = pk.BODY_FAR - pk.HEAD_Y0
pk.BODY_CUT_Y = 16.0                               # the outline is shortened in its flat middle only (head y 8 to 39)
pk.FLARE_X0 = 44.0                                 # longer, softer flare: the step to the head is larger now
pk.BOARD = pk.BOARD | {"y": (19.35, BOARD_FAR)}
pk.USB_X, pk.USB_Y = 11.5, BOARD_FAR + 0.5         # USB-C at the rear of the far side, above the cell
pk.SOUNDER_XY = (43.5, 27.0)

BOARD_BOXES = (((30.0, 62.8), (19.35, BOARD_FAR)), ly.BOARD_CORNER, ((4.8, 30.5), (23.1, BOARD_FAR - 1.4)), ((5.8, 30.5), (28.0, BOARD_FAR)),   # front, sensor corner, tail over the cell
               ((55.0, 60.0), (BOARD_FAR - 0.5, 36.0)), ((59.0, 63.96), (34.5, 39.96)))                 # link and tongue to the lock switch
USB_SLOT = ((pk.USB_X - 4.6, pk.USB_X + 4.6), (pk.USB_Y - 6.9, BOARD_FAR + 1))
MID_SCREW = (37.5, 28.3)                           # closing screw through the board
REAR_SCREW, REAR_SINK = (4.5, 15.0), 0.7           # between rod and motor; its head sits deeper because of the round rear edge
RADIO = ((47.6, 62.6), (20.6, 30.8))               # BMD-340 along x, underside, antenna end (4.4 mm) toward the head
ANTENNA_X = 58.2
J2 = ((18.2, 29.3), (24.1, 28.9), 6.4)             # motor and cell connectors on TOP at the rear: reachable with the lid off
J3 = ((30.2, 33.3), (24.4, 30.2), 4.6)
SHEET_Z = (6.2, 6.5)                               # insulating sheet between cell and board, on foam
ly.CELL_BAY = ((2.0, 35.0), (19.2, 31.2), (2.3, 5.7))
ly.CELL_AT = ((2.7, 34.7), (20.2, 29.2), (2.6, 5.6))
_inline_parts = pk.parts


def board():
    z = pk.BOARD["pcb_z"]
    s = B(*BOARD_BOXES[0], z)
    for x, y in BOARD_BOXES[1:]:
        s = s + B(x, y, z)
    return s - B(*USB_SLOT, z) - pk.cyl_z(*MID_SCREW, z[0] - 1, z[1] + 1, 5.0)


def parts(state: str = "full") -> dict:
    P = {k: v for k, v in _inline_parts(state).items() if k not in ("board", "radio", "j2_motor", "j3_cell", "ko_board_top", "ko_board_bottom")}
    z0, z1 = pk.BOARD["pcb_z"]
    P["board"] = (board(), "pcb", False)
    P["radio"] = (B(*RADIO, (z0 - 1.9, z0)), "black", False)
    P["j2_motor"] = (B(J2[0], J2[1], (z1, z1 + J2[2])), "black", False)
    P["j3_cell"] = (B(J3[0], J3[1], (z1, z1 + J3[2])), "black", False)
    hole = pk.cyl_z(*MID_SCREW, 0.0, 19.0, 5.0)
    P["ko_board_top"] = (B((36.0, 62.0), (20.3, BOARD_FAR - 1.1), (z1, z1 + 1.45)) - hole, "ko", False)
    P["ko_board_bottom"] = (B((36.0, 47.4), (20.4, BOARD_FAR - 1.1), (z0 - 1.2, z0)) - hole, "ko", False)
    P["cell_sheet"] = (B((5.0, 34.6), (24.3, 31.0), SHEET_Z), "insulator", False)
    return P


pk.parts = parts
pk.EXCLUDE = pk.EXCLUDE | {frozenset(p) for p in (("board", "radio"), ("board", "j2_motor"), ("board", "j3_cell"))}
