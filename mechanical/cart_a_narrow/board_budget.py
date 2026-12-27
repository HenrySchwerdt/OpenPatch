#!/usr/bin/env python3
"""Does the electronics fit the long, narrow board? Greedy packing of every part of a_slim (land pattern + clearance) into the free zones.
A feasibility check, NOT a placement: nets, routing and decoupling distances are ignored. Run: ../../.venv/bin/python board_budget.py"""
from __future__ import annotations

import json
import re

import narrow_layout as nl
import package as pk

SRC = pk.MECH.parent / "electronics" / "v010" / "cart" / "a_slim"
GAP, GRID = 0.35, 0.1                         # clearance added round each part (routing room is judged by the fill figure)
FE = nl.BOARD_FAR
FIXED = {"U1": nl.RADIO, "J2": nl.J2[:2], "J3": nl.J3[:2], "JU1": ((pk.USB_X - 6, pk.USB_X + 6), (24.9, FE)), "SW2": ((60.3, 63.96), (35.5, 39.5)),
         "U10": ((28.8, 30.7), (18.4, 21.5)), "SW1": ((44.4, 48.6), (20.4, 24.0)), "LD1": ((37.9, 40.1), (20.9, 23.2)),
         "BZ1": ((41.3, 45.7), (24.8, 29.2))}


def sizes() -> dict[str, tuple[float, float, str]]:
    table, out = json.loads((SRC / "place_table.json").read_text()), {}
    for f in (SRC / "cart_a_slim.kicad_pcb").read_text().split("\n\t(footprint ")[1:]:
        ref = re.search(r'"Reference" "([^"]+)"', f).group(1)
        pads = [tuple(map(float, p)) for p in re.findall(r'\(pad "[^"]*" \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+)[^)]*\)\s*\(size ([-\d.]+) ([-\d.]+)\)', f)]
        if pads:
            w, h = (max(p[i] + p[i + 2] / 2 for p in pads) - min(p[i] - p[i + 2] / 2 for p in pads) for i in (0, 1))
            out[ref] = (w, h, table.get(ref, [0, 0, 0, "F"])[3])
    return out


def on_board(x: float, y: float) -> bool:
    if (x - nl.MID_SCREW[0]) ** 2 + (y - nl.MID_SCREW[1]) ** 2 < 2.9 ** 2:
        return False
    if nl.USB_SLOT[0][0] - 0.3 < x < nl.USB_SLOT[0][1] + 0.3 and y > nl.USB_SLOT[1][0] - 0.3:
        return False
    if x > nl.ANTENNA_X - 0.4 and y < nl.RADIO[1][1] + 0.6:                # keep-out over the antenna, all layers
        return False
    return any(a + 0.3 <= x <= b - 0.3 and c + 0.3 <= y <= d - 0.3 for (a, b), (c, d) in nl.BOARD_BOXES) and not (x > 33.4 and y < 20.35)


def main() -> None:
    xs, ys = [4 + GRID * i for i in range(610)], [18 + GRID * i for i in range(225)]
    free = {s: [[on_board(x, y) for y in ys] for x in xs] for s in "FB"}
    total = {s: sum(map(sum, free[s])) * GRID ** 2 for s in "FB"}
    parts = sizes()

    def fits(s: str, i: int, j: int, n: int, m: int) -> bool:
        return i + n <= len(xs) and j + m <= len(ys) and all(all(free[s][a][j:j + m]) for a in range(i, i + n))

    def take(s: str, i: int, j: int, n: int, m: int) -> None:
        for a in range(max(i, 0), min(i + n, len(xs))):
            for b in range(max(j, 0), min(j + m, len(ys))):
                free[s][a][b] = False

    side = {"U1": "B", "SW2": "B", "BZ1": "B"}
    for ref, ((x0, x1), (y0, y1)) in FIXED.items():
        take(side.get(ref, "F"), round((x0 - 4) / GRID), round((y0 - 18) / GRID), round((x1 - x0) / GRID), round((y1 - y0) / GRID))
    lost, count = [], 0
    for ref, (w, h, s0) in sorted(parts.items(), key=lambda t: -t[1][0] * t[1][1]):
        if ref in FIXED:
            continue
        done = False
        for s in (s0, "B" if s0 == "F" else "F"):
            for a, b in ((w, h), (h, w)):
                n, m = round((a + GAP) / GRID), round((b + GAP) / GRID)
                spot = next(((i, j) for i in range(len(xs) - n) for j in range(len(ys) - m) if free[s][i][j] and fits(s, i, j, n, m)), None)
                if spot:
                    take(s, *spot, n, m)
                    done = True
                    break
            if done:
                break
        count += done
        if not done:
            lost.append(ref)
    print(f"placed {count} loose parts + {len(FIXED)} fixed; no room for: {lost or 'none'}")
    for s in "FB":
        left = sum(map(sum, free[s])) * GRID ** 2
        print(f"side {s}: usable {total[s]:.0f} mm2, still free {left:.0f} mm2 ({left / total[s]:.0%})")


if __name__ == "__main__":
    main()
