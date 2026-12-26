#!/usr/bin/env python3
"""CNC order files of the v2.6 brass yoke: STEP (tapped hole drawn at the M2.5 core diameter 2.05, as CNC services expect) and a dimensioned
drawing (PNG + PDF). Part axes: x = length from the push rod end, y = height, z = thickness, z 0 = rear face (away from the cartridge).
TEST PROJECT, water only."""
from pathlib import Path

from build123d import Align, Axis, Box, Cylinder, Pos, Solid, export_step, fillet, import_step
from PIL import Image, ImageDraw, ImageFont

import package as pk
import shells as sh

OUT = Path(__file__).resolve().parents[1] / "out" / "cart_a_v2" / "cnc_yoke"
THICK, HEIGHT = pk.YOKE_L, pk.YOKE_H
LENGTH = sh.YOKE_Y[1] - sh.YOKE_Y[0]
ROD_X, SCREW_X = pk.YC - sh.YOKE_Y[0], pk.YS - sh.YOKE_Y[0]
CORNER, TAP_CORE = 2.5, 2.05
RELIEF_DEPTH = THICK - sh.THREAD_L
BOTTOM = (Align.CENTER, Align.CENTER, Align.MIN)
FONT = "/System/Library/Fonts/Helvetica.ttc"


def yoke_part() -> Solid:
    bar = Box(LENGTH, HEIGHT, THICK, align=(Align.MIN, Align.CENTER, Align.MIN))
    bar = fillet(bar.edges().filter_by(Axis.Z), CORNER)
    holes = [Pos(ROD_X, 0, -1) * Cylinder(pk.ROD_D / 2, THICK + 2, align=BOTTOM),
             Pos(SCREW_X, 0, -1) * Cylinder(TAP_CORE / 2, THICK + 2, align=BOTTOM),
             Pos(SCREW_X, 0, -1) * Cylinder(pk.SCREW_BORE / 2, RELIEF_DEPTH + 1, align=BOTTOM)]
    for h in holes:
        bar = bar - h
    return bar.solids()[0]


def dim(d, a, b, text, font, off=(0, 0)):
    """Dimension line a-b with end ticks and a centred label."""
    d.line([a, b], fill="black", width=2)
    horizontal = a[1] == b[1]
    for p in (a, b):
        d.line([(p[0], p[1] - 10), (p[0], p[1] + 10)] if horizontal else [(p[0] - 10, p[1]), (p[0] + 10, p[1])], fill="black", width=2)
    m = ((a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1])
    d.text(m, text, fill="black", font=font, anchor="mm")


def drawing() -> Image.Image:
    s, w, h = 45, 1700, 1180
    im = Image.new("RGB", (w, h), "white")
    d = ImageDraw.Draw(im)
    f, small = ImageFont.truetype(FONT, 28), ImageFont.truetype(FONT, 24)
    x0, yc = 170, 420
    X, half = (lambda v: x0 + v * s), HEIGHT / 2 * s
    d.rounded_rectangle([X(0), yc - half, X(LENGTH), yc + half], CORNER * s, outline="black", width=4)
    circ = lambda x, dia, **k: d.ellipse([X(x) - dia / 2 * s, yc - dia / 2 * s, X(x) + dia / 2 * s, yc + dia / 2 * s], **k)
    circ(ROD_X, pk.ROD_D, outline="black", width=4)
    circ(SCREW_X, pk.SCREW_BORE, outline="black", width=4)
    circ(SCREW_X, TAP_CORE, outline="black", width=3)
    for x in (ROD_X, SCREW_X):
        d.line([(X(x), yc - half - 25), (X(x), yc + half + 110)], fill="gray", width=1)
    d.line([(X(0) - 25, yc), (X(LENGTH) + 25, yc)], fill="gray", width=1)
    dim(d, (X(0), yc + half + 50), (X(ROD_X), yc + half + 50), f"{ROD_X:.2f}", f, (0, -22))
    dim(d, (X(ROD_X), yc + half + 100), (X(SCREW_X), yc + half + 100), f"{SCREW_X - ROD_X:.2f} ±0.03", f, (0, -22))
    dim(d, (X(0), yc + half + 165), (X(LENGTH), yc + half + 165), f"{LENGTH:.2f} ±0.05", f, (0, -22))
    dim(d, (X(0) - 60, yc - half), (X(0) - 60, yc + half), f"{HEIGHT:.0f} ±0.05", f, (-52, 60))
    d.text((X(ROD_X), yc - half - 60), "Ø4.0 +0.05 / +0.01 through", fill="black", font=f, anchor="mm")
    d.text((X(SCREW_X) - 60, yc - half - 60), "M2.5 x 0.45 - 6H", fill="black", font=f, anchor="mm")
    d.text((X(LENGTH / 2), yc), "4x R2.5", fill="black", font=f, anchor="mm")
    d.text((X(LENGTH / 2), yc - half - 130), "REAR FACE (view on the counterbore side)", fill="black", font=f, anchor="mm")
    sx = X(LENGTH) + 170                                       # section through both holes: rear face left
    t = THICK * s
    d.rectangle([sx, yc - half, sx + t, yc + half], outline="black", width=4)
    rb, rc, dep = pk.SCREW_BORE / 2 * s, TAP_CORE / 2 * s, RELIEF_DEPTH * s
    d.rectangle([sx, yc - rb, sx + dep, yc + rb], outline="black", width=3)
    d.rectangle([sx + dep, yc - rc, sx + t, yc + rc], outline="black", width=3)
    dim(d, (sx, yc + half + 50), (sx + t, yc + half + 50), f"{THICK:.1f} ±0.05", f, (0, 28))
    dim(d, (sx, yc - half - 30), (sx + dep, yc - half - 30), f"{RELIEF_DEPTH:.1f}", f, (0, -22))
    d.text((sx + t / 2, yc - half - 95), "SECTION at M2.5", fill="black", font=f, anchor="mm")
    d.text((sx + t / 2, yc + half + 125), "counterbore Ø2.9", fill="black", font=small, anchor="mm")
    notes = ["OpenTube A v2.6 yoke. Dimensions in mm. Scale: none.", "Material: brass (C360 / HPb59-1 / CuZn39Pb3). Finish: as machined, deburred. Quantity: see order.",
             "Counterbore Ø2.9 x 1.2 deep from the REAR face, then M2.5 through the remaining 1.8 mm.",
             "Both hole axes perpendicular to the 21.9 x 10 faces within 0.03. General tolerance ISO 2768-m.",
             "TEST ONLY - NOT FOR HUMAN USE. Bench rig part, water only."]
    for i, n in enumerate(notes):
        d.text((90, 940 + i * 42), n, fill="black", font=small)
    return im


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    part = yoke_part()
    step = OUT / "OpenTube_A_yoke_brass.step"
    export_step(part, str(step))
    back = import_step(str(step))
    size = back.bounding_box().size
    if not back.is_valid or len(back.solids()) != 1:
        raise SystemExit("STEP re-import failed")
    im = drawing()
    im.save(OUT / "OpenTube_A_yoke_brass_drawing.png")
    im.save(OUT / "OpenTube_A_yoke_brass_drawing.pdf", resolution=150)
    print(f"{size.X:.2f} x {size.Y:.2f} x {size.Z:.2f} mm, {back.volume:.1f} mm3, rod {ROD_X:.2f}, screw {SCREW_X:.2f}, mass {back.volume * 8.5e-3:.2f} g")


if __name__ == "__main__":
    main()
