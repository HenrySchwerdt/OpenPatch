"""Cart A narrow: wall between the gears and the cell bay, lead opening for a bench supply, warning text. TEST ONLY - water only, never on a person.

From the safety review of 2027-01-01. The motor must not run from the small cell, so the supply's two leads get their own opening at the rear;
a cable tie round them inside the cell bay is the strain relief, and it takes the cell's place, so the two cannot be fitted together."""
from __future__ import annotations

from build123d import Align, Face, FontStyle, Location, Plane, Solid, Text, Vector, Wire, extrude

import package as pk
import shells as sh

B = pk.box
GEAR_BAY_X = (23.7, 26.6)                       # between the motor's front stop and the front bulkhead, 0.2 into both
SHIELD = ((17.9, -1.0), (17.9, 6.9), (21.0, 6.9), (23.3, 9.2), (24.0, 9.2), (24.0, -1.0))      # y, z; the cell tunnel is cut out of it later
LEAD_Y, LEAD_Z0, LEAD_CHAMFER = (24.8, 28.2), 7.9, 0.5                                        # two leads, each up to 1.6 thick
TEXT_LINES, TEXT_SIZE, TEXT_PITCH, TEXT_DEPTH = ("WATER ONLY", "NEVER ON", "A PERSON"), 4.8, 5.3, 0.4
TEXT_C = (20.8, 15.2)                           # middle of the text on both halves, clear of screws, light pipe and the thin roof over the plug
TEXT_BOX = ((5.0, 36.7), (7.0, 23.0))
TEXT_MIN_WALL = 0.7                             # solid wall that must stay behind the letters


def _prism_x(x: tuple[float, float], yz) -> Solid:
    return Solid.extrude(Face(Wire.make_polygon([Vector(x[0], y, z) for y, z in yz], close=True)), Vector(x[1] - x[0], 0, 0))


def shield() -> Solid:
    return _prism_x(GEAR_BAY_X, SHIELD)


def lead_opening() -> Solid:
    """Notch in the bottom half's rear wall, open at the joint: leads with their plug on can be laid in. The top half closes it."""
    (y0, y1), z, c = LEAD_Y, LEAD_Z0, LEAD_CHAMFER
    return _prism_x((-1.0, 1.9), ((y0, z + c), (y0 + c, z), (y1 - c, z), (y1, z + c), (y1, 12.0), (y0, 12.0)))


def text_cut(top: bool) -> list[Solid]:
    """Letters cut 0.4 deep, following the curved skin. They read from outside on both halves."""
    plane = Plane(origin=(*TEXT_C, 17.0 if top else 2.0), x_dir=(1, 0, 0), z_dir=(0, 0, 1 if top else -1))
    core, out = sh.loft(TEXT_DEPTH, pk.X_JOINT), []
    for i, line in enumerate(TEXT_LINES):
        flat = plane * Location((0, (1 - i) * TEXT_PITCH, 0)) * Text(line, TEXT_SIZE, font="Arial", font_style=FontStyle.BOLD, align=(Align.CENTER, Align.CENTER))
        out += (extrude(flat, 4.0) - core).solids()
    return out


def faults(halves: dict[str, Solid]) -> list:
    """The letters must sit in their box, and the wall behind them must be whole."""
    out, layer = [], sh.loft(TEXT_DEPTH + 0.02, pk.X_JOINT) - sh.loft(TEXT_DEPTH + TEXT_MIN_WALL, pk.X_JOINT)
    for name, z in (("top", (15.0, 20.0)), ("bottom", (-1.0, 4.0))):
        for s in text_cut(name == "top"):
            b = s.bounding_box()
            x, y = (b.min.X, b.max.X), (b.min.Y, b.max.Y)
            if not (TEXT_BOX[0][0] <= x[0] and x[1] <= TEXT_BOX[0][1] and TEXT_BOX[1][0] <= y[0] and y[1] <= TEXT_BOX[1][1]):
                out.append([name, "letter outside the text field", [round(v, 2) for v in (*x, *y)]])
            rest = (layer & B(x, y, z)) - halves[name]
            v = sum(q.volume for q in rest.solids()) if rest else 0.0
            if v > 0.01:
                out.append([name, "wall behind a letter is not whole", [round(q, 2) for q in (*x, *y, v)]])
    return out


def is_wanted(piece: dict) -> bool:
    (x0, x1), (y0, y1), (z0, z1) = piece["x"], piece["y"], piece["z"]
    lead = x1 < 0.6 and LEAD_Y[0] - 0.1 <= y0 and y1 <= LEAD_Y[1] + 0.1 and z0 >= LEAD_Z0 - 0.1 and z1 <= pk.SEAM_Z + 0.1
    letter = TEXT_BOX[0][0] <= x0 and x1 <= TEXT_BOX[0][1] and TEXT_BOX[1][0] <= y0 and y1 <= TEXT_BOX[1][1] and (z0 > 18.0 or z1 < 1.0)
    return lead or letter
