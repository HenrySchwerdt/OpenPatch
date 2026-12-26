#!/usr/bin/env python3
"""Footprint of the u-blox BMD-340-A-R radio module (LCSC C5456944) -> CARTA.pretty/BMD340.kicad_mod (plain python3).

TEST PROJECT, water only. Land pattern = data sheet UBX-19033353 R13 figure 12 (68 pads 0.5 x 0.5), numbering = figure 2 (top view), both
checked pad by pad against the EasyEDA footprint JLC places with. Local frame: origin = module body centre, y down, antenna end at -x
(x -7.5 .. -3.1 = RF keep-out, no copper on any layer)."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
L, W, ANT_X = 15.0, 10.2, -3.1


def land() -> dict:
    """pad number -> (x, y up) as drawn in figure 12"""
    rows = [((45, 43, 41, 39, 37, 35, 33, 31), -2.85, 4.4), ((1, 3, 5, 7, 9, 11, 13, 15), -2.85, -4.4),
            ((44, 42, 40, 38, 36, 34, 32), -2.30, 3.5), ((2, 4, 6, 8, 10, 12, 14), -2.30, -3.5),
            ((60, 59, 58, 57, 56), -1.75, 2.6), ((48, 49, 50, 51, 52), -1.75, -2.6)]
    cols = [((68, 67, 66, 65, 64, 63, 62, 61), 6.85, 3.85), ((29, 27, 25, 23, 21, 19, 17), 5.95, 3.3),
            ((28, 26, 24, 22, 20, 18), 5.05, 2.75), ((55, 54, 53), 4.15, 1.1)]
    out = {30: (5.95, 4.4), 16: (5.95, -4.4), 46: (-2.85, 1.65), 47: (-2.85, -1.65)}
    out.update({n: (x0 + 1.1 * i, y) for ns, x0, y in rows for i, n in enumerate(ns)})
    out.update({n: (x, y0 - 1.1 * i) for ns, x, y0 in cols for i, n in enumerate(ns)})
    assert sorted(out) == list(range(1, 69))
    return out


def rect(x0: float, y0: float, x1: float, y1: float, layer: str, w: float) -> str:
    p = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return "".join('  (fp_line (start %.3f %.3f) (end %.3f %.3f) (stroke (width %.2f) (type solid)) (layer "%s"))\n'
                   % (*p[i], *p[(i + 1) % 4], w, layer) for i in range(4))


def main() -> None:
    s = ('(footprint "BMD340" (version 20240108) (generator "cart_a_slim_gen")\n  (layer "F.Cu")\n  (descr "u-blox BMD-340-A-R nRF52840 module, '
         'LGA-68 15.0 x 10.2 x 1.9, antenna end at -x: no copper on any layer x -7.5 .. -3.1")\n  (attr smd)\n')
    s += '  (fp_text reference "REF**" (at 0 -5.8) (layer "F.SilkS") (effects (font (size 0.6 0.6) (thickness 0.1))))\n'
    s += '  (fp_text value "BMD340" (at 0 5.8) (layer "F.Fab") (effects (font (size 0.6 0.6) (thickness 0.1))))\n'
    s += rect(-L / 2, -W / 2, L / 2, W / 2, "F.Fab", 0.1) + rect(-L / 2, -W / 2, ANT_X, W / 2, "F.Fab", 0.05)
    s += rect(-L / 2 - 0.15, -W / 2 - 0.15, L / 2 + 0.15, W / 2 + 0.15, "F.CrtYd", 0.05)
    s += '  (fp_circle (center -2.85 5.35) (end -2.72 5.35) (stroke (width 0.12) (type solid)) (fill none) (layer "F.SilkS"))\n'   # pin 1
    for n, (x, y) in sorted(land().items()):
        s += '  (pad "%d" smd rect (at %.3f %.3f) (size 0.5 0.5) (layers F.Cu F.Paste F.Mask))\n' % (n, x, -y)
    open(os.path.join(HERE, "CARTA.pretty", "BMD340.kicad_mod"), "w").write(s + ")\n")


if __name__ == "__main__":
    main()
