"""Cart A narrow: the in-line drive with a long, narrow board. PACKAGE STUDY. TEST ONLY - water only, never on a person.

The board reaches back over the cell, so the body needs less width. Body and head are independent: BODY_FAR sets the body's width, the
head outline comes from cart_a_v2 (a smaller head later only changes the flare). Import before narrow_build.py."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

from build123d import Compound, Face, Solid, Vector, Wire

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cart_a_inline"))
import layout as ly  # noqa: E402
import package as pk  # noqa: E402
import lock_ball as lb  # noqa: E402

B = pk.box
bg_path = pk.MECH.parent / "electronics" / "v010" / "cart" / "a_narrow" / "cartgeom_a.py"
_spec = importlib.util.spec_from_file_location("board_geometry", bg_path)
bg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bg)                       # outline, screw hole and fixed part positions: one source with the board
pk.OUT = pk.MECH / "out" / ("cart_a_narrow_mjf" if pk.MJF else "cart_a_narrow")

BOARD_FAR = bg.FAR                                 # far board edge, 32.5 (38.6 before)
pk.BODY_FAR = BOARD_FAR + 1.85                     # far side of the body: same wall and clearance as before
pk.BODY_L = pk.BODY_FAR - pk.HEAD_Y0
pk.BODY_CUT_Y = 16.0                               # the outline is shortened in its flat middle only (head y 8 to 39)
pk.FLARE_X0 = 44.0                                 # longer, softer flare: the step to the head is larger now
pk.BOARD = pk.BOARD | {"y": (19.35, BOARD_FAR)}
pk.USB_X, pk.USB_Y = bg.USB_X, bg.USB_MOUTH_Y         # USB-C at the rear of the far side, above the cell
pk.SOUNDER_XY = bg.SOUNDER_XY

MID_SCREW = bg.HOLE[:2]                            # closing screw through the board
REAR_SCREW, REAR_SINK = (4.5, 15.0), 0.7           # between rod and motor; its head sits deeper because of the round rear edge
PART_BOXES = json.loads((bg_path.parent / "part_boxes.json").read_text())     # every part of the placed board
DRAWN = ("U1", "J2", "J3", "U10", "SW1", "SW2", "LD1", "BZ1", "JU1")            # these are drawn one by one
RADIO = ((bg.U1_C[0] - 7.5, bg.U1_C[0] + 7.5), (bg.U1_C[1] - 5.1, bg.U1_C[1] + 5.1))
SHEET_Z = (6.2, 6.5)                               # insulating sheet between cell and board, on foam
ly.CELL_BAY = ((2.0, 35.0), (19.2, 31.2), (2.3, 5.7))
ly.CELL_AT = ((2.7, 34.7), (20.2, 29.2), (2.6, 5.6))
_inline_parts = pk.parts


def board() -> Solid:
    z0, z1 = pk.BOARD["pcb_z"]
    face = Face(Wire.make_polygon([Vector(x, y, z0) for x, y in bg.outline_pump(2)], close=True))
    return Solid.extrude(face, Vector(0, 0, z1 - z0)) - pk.cyl_z(*MID_SCREW, z0 - 1, z1 + 1, bg.HOLE[2])


def parts(state: str = "full") -> dict:
    P = {k: v for k, v in _inline_parts(state).items() if k not in ("board", "radio", "j2_motor", "j3_cell", "ko_board_top", "ko_board_bottom")}
    z0, z1 = pk.BOARD["pcb_z"]
    P["board"] = (board(), "pcb", False)
    tx, ty = bg.TMAG_XY                             # SOT-23-6 with its leads and pads along y (the in-line model left the leads out)
    P["tmag"] = (B((tx - 1.45, tx + 1.45), (ty - 0.8, ty + 0.8), (z1, z1 + 1.45)) + B((tx - 1.25, tx + 1.25), (ty - 1.8, ty + 1.8), (z1, z1 + 0.3)), "black", False)
    P["radio"] = (B(*RADIO, (z0 - 1.9, z0)), "black", False)
    for ref, key in (("J2", "j2_motor"), ("J3", "j3_cell")):
        q = PART_BOXES[ref]
        leads = 0.7 if ref == "J2" else 0.0          # J2: the solder leads stick out toward the far side and are low
        P[key] = (B(q["x"], (q["y"][0], q["y"][1] - leads), (z1, z1 + q["h"])) + B(q["x"], q["y"], (z1, z1 + 1.0)), "black", False)
    small = {"F": [], "B": []}
    for ref, q in PART_BOXES.items():
        if ref not in DRAWN and q["h"] > 0:                  # test pads have no height
            small[q["side"]].append(B(q["x"], q["y"], (z1, z1 + q["h"]) if q["side"] == "F" else (z0 - q["h"], z0)))
    P["parts_top"], P["parts_bottom"] = (Compound(small["F"]), "black", False), (Compound(small["B"]), "black", False)
    P["cell_sheet"] = (B((5.0, 34.6), (24.3, 31.0), SHEET_Z), "insulator", False)
    return P | lb.parts() | wire_room()


def wire_room() -> dict:
    """Room for the wires, drawn as boxes so that every collision check covers them. Motor: 4 wires as 1.6 x 1.6, cell: 2 wires as 2 x 1."""
    motor = [B((1.8, 6.0), (20.2, 21.7), (11.7, 13.3)), B((1.8, 3.4), (20.2, 24.9), (11.7, 13.3)),            # behind the guide post
             B((1.8, 17.7), (23.3, 24.9), (11.7, 13.3)), B((16.1, 17.7), (23.3, 24.9), (11.7, 17.9)),         # lane beside the motor, up to the plug
             B((16.1, 17.7), (23.3, 27.2), (16.9, 17.9)), B((16.1, 27.5), (25.2, 27.2), (16.9, 17.9))]         # flat over the plug
    cell = [B((1.9, 2.9), (22.9, 24.9), (5.7, 11.5)), B((1.9, 6.0), (23.2, 25.2), (10.5, 11.5)), B((6.0, 18.0), (23.2, 25.2), (10.5, 11.5)),
            B((16.1, 18.1), (23.2, 31.1), (10.5, 11.5)), B((16.1, 18.1), (29.1, 31.1), (10.5, 12.9)), B((16.1, 30.2), (29.1, 31.1), (11.9, 12.9)),
            B((29.2, 30.2), (25.5, 31.1), (11.9, 12.9))]
    return {"leads_motor": (_fuse(motor), "wire_motor", False), "leads_cell": (_fuse(cell), "wire_cell", False)}


pk.IN_PORT = pk.IN_PORT | {"leads_motor": 0.25}    # the roof is 0.35 thinner over the motor plug (narrow_build.PLUG_ROOF)


def _fuse(solids: list[Solid]) -> Solid:
    return solids[0].fuse(*solids[1:])


pk.parts = parts
pk.EXCLUDE = pk.EXCLUDE | {frozenset(p) for p in (("board", "radio"), ("board", "j2_motor"), ("board", "j3_cell"), ("board", "parts_top"), ("board", "parts_bottom"), ("board", "tmag"), ("lock_ball", "lock_pin"))}
