"""Geometry of the board for the glue-stick drive (TEST PROJECT, bench only, water only): the narrow board with the angle sensor moved to a
small tongue at the rear, beside the motor's magnet. Everything else comes from ../a_narrow/cartgeom_a.py. Pump coordinates as there."""
import importlib.util
import os

_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "a_narrow", "cartgeom_a.py")
_spec = importlib.util.spec_from_file_location("narrow_board_geometry", _path)
n = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(n)

TMAG_XY = (-2.15, 23.6)                          # U10 beside the magnet (x -2.65 to -1.65); pads along y
C41_XY = (0.55, 24.7)                            # its capacitor
TONGUE = ((-3.9, 1.0), (21.5, 26.9))


def outline_pump(k: int = 4) -> list:
    u, m, far = n.USB_X, n.USB_MOUTH_Y, n.FAR
    (x0, x1), (y0, y1) = TONGUE
    usb = [((u + 4.57, far), 0.5), ((u + 4.57, m - 6.22), 0.4), ((u + 3.15, m - 6.22), 0.3), ((u + 3.15, m - 7.0), 0.3),
           ((u - 3.15, m - 7.0), 0.3), ((u - 3.15, m - 6.22), 0.3), ((u - 4.57, m - 6.22), 0.4), ((u - 4.57, far), 0.5)]
    return n.fillet([((x0, y0), 0.5), ((x1, y0), 0.6), ((x1 + 1.6, 23.1), 0.6), ((28.75, 23.1), 0.8), ((28.75, 19.35), 0.8), ((62.8, 19.35), 0.5), ((62.8, 33.3), 1.0),
                     ((n.LEVER_X, 34.5), 1.0), ((n.LEVER_X, 39.96), 0.25), ((58.4, 39.96), 2.0), ((50.94, far), 4.0), *usb, ((4.8, far), 1.4), ((4.8, y1), 1.0), ((x0, y1), 0.8)], k)


n.TMAG_XY, n.outline_pump, n.OUTLINE_P = TMAG_XY, outline_pump, outline_pump()
n.OUTLINE = [n.b(x, y) for x, y in n.OUTLINE_P]
globals().update({k: v for k, v in vars(n).items() if not k.startswith("_") and k not in ("n",)})


def edge_dist(x, y, poly=None):
    return n.edge_dist(x, y, poly or n.OUTLINE)


def inside(bb, poly=None, m=0.3):
    return n.inside(bb, poly or n.OUTLINE, m)
