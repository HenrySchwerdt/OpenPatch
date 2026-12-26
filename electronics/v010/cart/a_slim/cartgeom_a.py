"""Geometry of the SLIM cart pump A board (TEST PROJECT, bench only, water only). Same names as ../a/cartgeom_a.py, whose helpers it uses.

Pump coordinates in mm (x = length, 0 rear; y = width, USB side high; z = height); board frame bx = x - X0, by = Y1 - y.
Against ../a: the far edge and the USB-C move SHIFT = 2.3 outward (y 36.3 -> 38.6, the housing body grows 38.0 -> 40.3), the antenna wing is
gone, the BMD-340 module sits on the UNDERSIDE with its antenna end on the far edge."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(HERE, "..", "a"))
import importlib.util as _u  # noqa: E402

_s = _u.spec_from_file_location("cartgeom_a_wide", os.path.join(HERE, "..", "a", "cartgeom_a.py"))
_A = _u.module_from_spec(_s)
_s.loader.exec_module(_A)

SHIFT = 2.3
X0, Y1, BOARD_T, PCB_Z, CORNER_R = _A.X0, _A.Y1, 0.8, _A.PCB_Z, _A.CORNER_R
TOP_LIMIT, BOTTOM_LIMIT = 1.46, 8.0
MAIN = {"x": [32.6, 62.8], "y": [19.35, 36.3 + SHIFT]}
TONGUE = {"x": [59.0, 63.96], "y": [34.5, 39.96]}
NOTCH = {"x": [32.6, 33.0], "y": [31.0, MAIN["y"][1]]}
USB_X, USB_MOUTH_Y = 42.0, 36.8 + SHIFT
SW1_XY, LED_XY, LOCK_LINE_Y = _A.SW1_XY, _A.LED_XY, _A.LOCK_LINE_Y
SW2_LEVER_EDGE_X = TONGUE["x"][1] - 0.02
b, p, _fillet, pip, seg_dist, rect_b = _A.b, _A.p, _A._fillet, _A.pip, _A.seg_dist, _A.rect_b

# BMD-340: body 10.2 (x) x 15.0 (y), antenna end flush with the far edge; RF keep-out = the last 4.4 mm (data sheet figure 12)
U1_C = (53.4, MAIN["y"][1] - 7.5)
U1_X = (U1_C[0] - 5.1, U1_C[0] + 5.1)
U1_Y = (U1_C[1] - 7.5, U1_C[1] + 7.5)
ANT_SIDE = 0.4                                  # copper-free margin beside the module (left: USB shield tab, right: lock switch)
ANT = rect_b(U1_X[0] - ANT_SIDE, U1_X[1] + ANT_SIDE, U1_Y[1] - 4.4, 45.0)
TOP_KEEPOUT_CIRCLES = [(*b(*SW1_XY), 4.4), (*b(*LED_XY), 2.4)]


def usb_notch_pump() -> list:
    cx, hw, hs, ye = USB_X, 4.57, 3.15, MAIN["y"][1]
    d1, d2 = USB_MOUTH_Y - 6.22, USB_MOUTH_Y - 7.00
    return [(cx - hw, ye), (cx - hw, d1), (cx - hs, d1), (cx - hs, d2), (cx + hs, d2), (cx + hs, d1), (cx + hw, d1), (cx + hw, ye)]


def outline_pump() -> list:
    (x0, x1), (y0, y1) = MAIN["x"], MAIN["y"]
    tx0, tx1, ty0, ty1 = *TONGUE["x"], *TONGUE["y"]
    r = CORNER_R
    pts = [((x0, y0), r), ((x1, y0), r), ((x1, ty0), r), ((tx1, ty0), r), ((tx1, ty1), 0.2), ((tx0, ty1), 0.5), ((tx0, y1), 0.5)]
    pts += [(q, 0.5) for q in reversed(usb_notch_pump())]
    pts += [((NOTCH["x"][1], y1), r), ((NOTCH["x"][1], NOTCH["y"][0]), 0.2), ((x0, NOTCH["y"][0]), 0.2)]
    return _fillet([q for q, _ in pts], [rad for _, rad in pts])


OUTLINE_P = outline_pump()
OUTLINE = [b(x, y) for x, y in OUTLINE_P]


def edge_dist(x: float, y: float, poly: list = None) -> float:
    return _A.edge_dist(x, y, poly or OUTLINE)


def inside(bb: list, poly: list = None, m: float = 0.3) -> bool:
    return _A.inside(bb, poly or OUTLINE, m)


# part-free strips per side (board-frame boxes): housing ledges (bottom) and clamps (top)
FAR_Y = (MAIN["y"][1] - 1.0, MAIN["y"][1])
NEAR = rect_b(MAIN["x"][0], MAIN["x"][1], 19.35, 20.35)
STRIPS = {"F": [NEAR, rect_b(33.0, 35.0, *FAR_Y)], "B": [NEAR, rect_b(33.0, 35.0, *FAR_Y), rect_b(59.0, 60.3, 37.0, TONGUE["y"][1])]}
JU1_SLOTS = [rect_b(USB_X + s * 5.58 - 0.4, USB_X + s * 5.58 + 0.4, USB_MOUTH_Y - yy - 0.95, USB_MOUTH_Y - yy + 0.95)
             for s in (-1, 1) for yy in (2.14, 6.74)]
JU1_BOX = rect_b(USB_X - 4.89, USB_X + 4.89, USB_MOUTH_Y - 8.82, USB_MOUTH_Y + 0.3)

if __name__ == "__main__":
    print("outline", len(OUTLINE_P), "size", MAIN["x"][1] - MAIN["x"][0], "x", MAIN["y"][1] - MAIN["y"][0], "module", U1_X, U1_Y, "ANT", ANT)
