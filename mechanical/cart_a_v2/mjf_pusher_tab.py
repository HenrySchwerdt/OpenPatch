#!/usr/bin/env python3
"""Cart pump A, nylon order helper: the pusher with a breakaway handle. TEST ONLY - water only, never on a person.

JLC3DP refuses parts smaller than 2 x 2 x 10 mm for MJF and resin (quote 2026-11-29); the pusher is 8.5 x 8.5 x 2.3. A 1.4 x 1.4 mm
handle, 10.5 long, sits on the back face of the disc (the annulus between the d4 boss and the d8.5 rim, 0.7 clear of the boss),
parallel to the axis: cut it off after printing and file the stub flush. Front face, rim and press hole stay untouched.
Run: OP_MJF=1 ../../.venv/bin/python mjf_pusher_tab.py  -> ../out/cart_a_v2_mjf/print/OpenTube_A_pusher_tab.stl / .step
"""
from __future__ import annotations

import json
import os

if os.environ.get("OP_MJF") != "1":
    raise SystemExit("run with OP_MJF=1 (MJF clearances)")

from build123d import Align, Box, Pos, export_step

import package as pk
import shells as sh

HANDLE = {"len": 10.5, "w": 1.4, "into_disc": 0.2, "r_center": 3.4}


def build():
    pusher = sh.extra_parts()["pusher"]
    c0 = 27.56 + pk.XS                     # pusher disc back face at c0 - 0.5, front face at c0 + 0.3 (shells.extra_parts)
    back = c0 - 0.5
    h = HANDLE
    x0 = back + h["into_disc"] - h["len"]
    tab = Pos(x0, pk.YC + h["r_center"] - h["w"] / 2, pk.ZC - h["w"] / 2) * Box(h["len"], h["w"], h["w"], align=(Align.MIN,) * 3)
    return pusher + tab


def main() -> None:
    part = build()
    out = sh.OUT
    stl, stp = out / "OpenTube_A_pusher_tab.stl", out / "OpenTube_A_pusher_tab.step"
    mesh = sh.export_closed(part, stl, 0.005, 0.05)
    export_step(part, str(stp))
    bb = part.bounding_box()
    rep = {"solids": len(part.solids()), "valid": part.is_valid, "volume_cm3": round(part.volume / 1000, 3),
           "bbox_mm": [round(bb.max.X - bb.min.X, 2), round(bb.max.Y - bb.min.Y, 2), round(bb.max.Z - bb.min.Z, 2)],
           "mesh": mesh, "handle": HANDLE}
    rep["pass"] = rep["solids"] == 1 and rep["valid"] and mesh["open_edges"] == 0 and max(rep["bbox_mm"]) >= 10.0
    (out / "pusher_tab_report.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
