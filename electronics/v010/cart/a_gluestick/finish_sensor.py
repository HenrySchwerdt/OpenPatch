#!/usr/bin/env python3
"""Ground vias on the sensor tongue, then refill every pour.  usage: kpy finish_sensor.py BOARD   (after the router)"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew
import cartgeom_a as G

MM, T = pcbnew.FromMM, pcbnew.ToMM
OX, OY, R, CLR = 100.0, 80.0, 0.2, 0.12
WANTED = ((-2.15, 23.55), (-0.3, 22.6), (0.55, 26.1), (-3.0, 26.0), (2.6, 24.6))      # near U10's ground pads, C41 and the tongue's neck

b = pcbnew.LoadBoard(sys.argv[1])
gnd = b.FindNet("GND")
items = [t for t in b.GetTracks()] + [p for f in b.GetFootprints() for p in f.Pads()]
placed = []
for wx, wy in WANTED:
    spots = sorted(((i * 0.1, j * 0.1) for i in range(-9, 10) for j in range(-9, 10)), key=lambda q: math.hypot(*q))
    for dx, dy in spots:
        bx, by = G.b(wx + dx, wy + dy)
        pos = pcbnew.VECTOR2I(MM(OX + bx), MM(OY + by))
        ring = pcbnew.SHAPE_CIRCLE(pos, MM(R + CLR))
        if not G.inside([bx - R, by - R, bx + R, by + R], None, 0.3) or any(math.dist((bx, by), q) < 0.8 for q in placed):
            continue
        if any(it.IsOnLayer(l) and it.GetEffectiveShape(l).Collide(ring) for it in items for l in (pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.In4_Cu, pcbnew.B_Cu)
               if it.Type() == pcbnew.PCB_PAD_T or it.GetNetname() != "GND" or it.Type() == pcbnew.PCB_VIA_T):
            continue
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(pos); v.SetNet(gnd); v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetWidth(MM(2 * R)); v.SetDrill(MM(0.2))
        b.Add(v)
        placed.append((bx, by))
        break
print("ground vias", len(placed), "of", len(WANTED), [tuple(round(c, 2) for c in G.p(*q)) for q in placed])
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(sys.argv[1])
