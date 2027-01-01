#!/usr/bin/env python3
"""Narrow board -> glue-stick board: new outline, U10 + C41 moved, their old tracks removed. All other parts and tracks stay as they are.
usage: kpy move_sensor.py clean IN OUT ; kpy move_sensor.py add IN OUT     (two runs: KiCad's python breaks after Remove)"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew
import cartgeom_a as G

MM, T = pcbnew.FromMM, pcbnew.ToMM
OX, OY = 100.0, 80.0
SIGNALS = ("I2C_SCL", "I2C_SDA")
STUB = (123.5, 129.6, 98.95, 103.2)               # the old sensor corner (KiCad mm)


def pt(bx, by):
    return pcbnew.VECTOR2I(MM(OX + bx), MM(OY + by))


def near(p):
    return STUB[0] <= T(p.x) <= STUB[1] and STUB[2] <= T(p.y) <= STUB[3]


def clean(b):
    dead = [z for z in b.Zones() if z.GetZoneName().startswith("EDGE_KEEPOUT")]
    hx, hy = G.b(*G.HOLE[:2])
    for d in b.GetDrawings():
        if d.GetLayer() == pcbnew.Edge_Cuts:
            c = d.GetBoundingBox().GetCenter()
            if math.hypot(T(c.x) - OX - hx, T(c.y) - OY - hy) > 3.2:
                dead.append(d)
    gone = []
    for t in b.GetTracks():
        bx, by = T(t.GetEnd().x) - OX, T(t.GetEnd().y) - OY
        ax, ay = T(t.GetStart().x) - OX, T(t.GetStart().y) - OY
        off = any(not G.pip(x, y, G.OUTLINE) or G.edge_dist(x, y, G.OUTLINE) < 0.2 + T(t.GetWidth() if t.Type() != pcbnew.PCB_VIA_T else t.GetWidth(pcbnew.F_Cu)) / 2 for x, y in ((ax, ay), (bx, by)))
        if off or (near(t.GetStart()) and near(t.GetEnd()) and t.GetNetname() in SIGNALS + ("3V3", "GND")):
            gone.append((t.GetNetname(), t.GetClass(), round(ax, 2), round(ay, 2), round(bx, 2), round(by, 2)))
            dead.append(t)
    for g in gone:
        print("removed", *g)
    for d in dead:
        b.Delete(d)


def add(b):
    poly = G.OUTLINE
    for a, c in zip(poly, poly[1:] + poly[:1]):
        s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(pt(*a)); s.SetEnd(pt(*c)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.05))
        b.Add(s)
    cu = pcbnew.LSET()
    for q in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.In4_Cu, pcbnew.B_Cu):
        cu.AddLayer(q)
    for z in b.Zones():
        if not z.GetIsRuleArea():
            bb = z.GetBoundingBox()
            o = z.Outline(); o.RemoveAllContours(); o.NewOutline()
            for x, y in ((min(T(bb.GetLeft()) - OX, G.TONGUE[0][0] - 4.5), T(bb.GetTop()) - OY), (T(bb.GetRight()) - OX, T(bb.GetTop()) - OY), (T(bb.GetRight()) - OX, T(bb.GetBottom()) - OY),
                         (min(T(bb.GetLeft()) - OX, G.TONGUE[0][0] - 4.5), T(bb.GetBottom()) - OY)):
                o.Append(MM(OX + x), MM(OY + y))
    for ref, (x, y), rot in (("U10", G.TMAG_XY, 90.0), ("C41", G.C41_XY, 90.0)):
        f = b.FindFootprintByReference(ref)
        if ref == "C41" and f.IsFlipped():
            f.Flip(f.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        f.SetPosition(pt(*G.b(x, y))); f.SetOrientationDegrees(rot)
        print(ref, f.GetLayerName(), [(p.GetNumber(), p.GetNetname(), round(T(p.GetPosition().x) - OX + G.X0, 2), round(G.Y1 + OY - T(p.GetPosition().y), 2)) for p in f.Pads()])


if __name__ == "__main__":
    board = pcbnew.LoadBoard(sys.argv[2])
    {"clean": clean, "add": add}[sys.argv[1]](board)
    board.Save(sys.argv[3])
