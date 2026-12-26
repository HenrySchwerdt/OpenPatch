#!/usr/bin/env python3
"""Cart pump A v2: mechanical interface of the main board for the electronics flow. TEST ONLY - water only, never on a person.

Writes ../out/cart_a_v2/board_A_interface.json from package.py / shells.py (the single sources). All numbers in pump coordinates (mm):
x = length (rear 0 -> head 65.26), y = width (0 near / cartridge side -> far wall 40.45 at the board, USB-C side), z = height.
The electronics side converts to its board frame. Run: ../../.venv/bin/python board_interface.py
"""
from __future__ import annotations

import json

import numpy as np

import package as pk
import shells as sh


def far_inner(x: float) -> float:
    """Inner face of the far wall at seam height (flat wall part)."""
    return pk.extents(x)[0] - pk.WALL


def main() -> None:
    bx, by = pk.BOARD["x"], pk.BOARD["y"]
    pz0, pz1 = pk.BOARD["pcb_z"]
    tx, ty = pk.TONGUE["x"], pk.TONGUE["y"]
    # antenna wing: the board may grow toward the far wall where the body flares (x 52 .. tongue), 0.4 mm short of the inner wall
    wing = [[round(x, 2), round(far_inner(x) - 0.4, 2)] for x in np.arange(52.0, tx[0] + 0.01, 0.5)]
    iface = {
        "_note": "cart pump A v2 main board (mechanical/CART-A-V2-BRIEF.md). Pump coordinates, mm. TEST ONLY, water only.",
        "thickness_mm": round(pz1 - pz0, 2),
        "pcb_z": [pz0, pz1],
        "seam_z": pk.SEAM_Z,
        "outline": {
            "main_rect": {"x": list(bx), "y": list(by)},
            "notch": {"x": list(pk.BOARD_NOTCH["x"]), "y": [pk.BOARD_NOTCH["y"][0], by[1]],
                      "purpose": "board absent: clears the 4 mm pinion end (x 32.66) on the motor axis"},
            "tongue": {"x": list(tx), "y": list(ty), "purpose": "carries the lock detector switch on its UNDERSIDE"},
            "antenna_wing_max": {"far_edge_y_by_x": wing, "purpose": "optional: the board may extend between the far edge and this edge "
                                 "for an antenna end (>= 3 mm from the cell, away from water and motor)"},
            "corner_r_max": 0.5,
        },
        "part_free_strips_both_faces": {
            "near": {"y": [by[0], 20.35], "x": [bx[0], bx[1]], "why": "bottom ledge (partition side) + top clamp 19.35-20.1"},
            "far": {"y": [by[1] - 1.0, by[1]], "bottom_ledge_xy": [[list(r[0]), [r[1][0], by[1]]] for r in sh.FAR_LEDGES], "x_top_clamp": [list(r) for r in sh.FAR_CLAMPS],
                    "why": "v2.6 slim board: USB-C at x 42, BMD-340 on the underside over x 48.3-58.5, so the second bottom ledge carries the tongue"},
            "rear_stop": {"note": "the rear edge bears on a stop at x 31.97-32.5 (bottom half) for y 18.84-21.0"},
            "front_stop": {"x": [bx[1] + 0.1, bx[1] + 1.2], "y": [18.84, 22.0], "note": "front edge stop block, y 18.84-22.0"},
        },
        "height_limits": {
            "top_mm": round(pk.CELL["z"][0] - 0.5 - pz1, 2),
            "top_why": f"cell above (z {pk.CELL['z'][0]:.2f}) on a 0.5 foam pad",
            "bottom_mm": round(pz0 - pk.WALL - 0.3, 2),
            "bottom_why": "floor at z 1.2 (v2.3: the board sits 1.16 higher in the shell with the FACE4 bore height, same place relative to the bore)",
            "bottom_boss_zone": {"x": [61.86 + pk.XS, 66.0], "y": [19.46, 23.46], "max_mm": round(pz0 - pk.WALL - 0.3, 2),
                                 "why": "v2.2: no head boss any more (the lock face is part of the halves)"},
        },
        "fixed_parts": {
            "usb_c": {"centre_x": pk.USB_X, "front_face_y": pk.USB_Y, "centre_z": pk.USB_Z, "type": "mid-mount 16p (TYPE-C-31-M-14 class), "
                      "receptacle centred on the PCB mid-plane = the housing seam; opening in the far wall: stadium 9.44 x 3.76"},
            "sw1": {"x": pk.BUTTON_XY[0], "y": pk.BUTTON_XY[1], "face": "top", "type": "top-actuated tactile <= 3.5 x 3.5 x 1.5, "
                    "pressed by a printed plunger from the top face"},
            "led": {"x": pk.LED_XY[0], "y": pk.LED_XY[1], "face": "top", "type": "RGB, top-emitting, under a d2 light pipe"},
            "tmag5273": {"x": list(pk.TMAG_X), "y": [pk.YM - 1.0, pk.YM + 1.0], "face": "top", "why": "beside the angle magnet in the "
                         f"4 mm pinion's front bore (x 31.66-32.66, y 33.435, z {pk.ZC:.2f})"},
            "lock_switch": {"part": "Alps SPVS410100 (routed board)", "x": [60.64, 63.94], "y": [35.58, 39.08], "face": "bottom (tongue underside)",
                            "actuator": f"lever toward +x on y {pk.LOCK_PIN_Y}: free 65.72, ON 64.68, end 64.18; d2 pin from the lock face (z {pk.LOCK_PIN_Z:.2f}) preloads it: "
                                        "tip 64.85 ball free, 64.48 locked (0.17 / 0.20 mm margins: bench-tune the pin length)"},
            "sounder": {"x": pk.SOUNDER_XY[0], "y": pk.SOUNDER_XY[1], "face": "bottom", "max_h": 2.5, "port": "3 slots in the floor below"},
        },
        "connectors_no_soldering": {
            "motor": {"near": [34.0, 33.5], "part": "J2 Molex PicoBlade 53398-0471, bottom, vertical (slim board)", "at": list(pk.J2_XY),
                      "why": "the leads run along the floor (notches z 1-5.2, y 34-37.5) to the rear-far corner, then under the board to the plug"},
            "cell": {"near": [61.5, 29.0], "part": "J3 Kyocera AVX 9175 2-way IDC, bottom (routed board)", "at": [61.0, 28.5],
                     "why": "the cell lies above the board with its bare leads at the FRONT end; they drop past the board's front edge into the IDC"},
        },
        "keepouts_top": [
            {"what": "button plunger d3 + collar d4.2", "x": pk.BUTTON_XY[0], "y": pk.BUTTON_XY[1], "d": 4.4},
            {"what": "light pipe d2", "x": pk.LED_XY[0], "y": pk.LED_XY[1], "d": 2.4},
        ],
        "radio": "BMD-340 on the underside, antenna end at the far edge (partly under the cell pouch, metal laminate to y 34.9: range is a bench test), "
                 "> 15 mm to the cartridge water (y <= 17) and to the motor (x <= 27.9); best spot: the antenna wing in the flare",
    }
    out = pk.OUT / "board_A_interface.json"
    out.write_text(json.dumps(iface, indent=1))
    print(out)


if __name__ == "__main__":
    main()
