#!/usr/bin/env python3
"""Build cart/a_narrow/<OP_NAME>.kicad_pcb from netlist_cart_a.json + placement.json (KiCad python).  usage: kpy build_cart_a.py [placement.json]

TEST PROJECT, water only. Same helpers and design rules as ../a/build_cart_a.py (0.10 / 0.10, vias 0.40 / 0.20 filled + capped, copper to edge
0.20). 6 layers, 0.8 mm: F.Cu parts + signal, In1 solid GND plane, In2 + In3 signal, In4 3V3 plane, B.Cu parts + signal.
Wider than ../a: VBUS 0.30 (was 0.10), VCELL / VBAT / VMOT / switching node 0.30, motor 0.20, 3V3 = plane.
Antenna (cartgeom_a.ANT): no copper on any layer under and beside the last 4.4 mm of the BMD-340 module.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "..", "bench", "tools"))
sys.path.insert(0, os.path.join(ROOT, "cup"))
sys.path.insert(0, HERE)
import pcbnew  # noqa: E402
import benchlib as bl  # noqa: E402
from benchlib import Board, write_project  # noqa: E402
from place_cup import xf  # noqa: E402
import cartgeom_a as G  # noqa: E402

MM = bl.MM
T = pcbnew.ToMM
V010FP = os.path.join(ROOT, "footprints", "V010.pretty")
CARTA = os.path.join(HERE, "CARTA.pretty")
_orig = Board.load_fp


def _load(self, lib, nm):
    if lib == "V010":
        return pcbnew.FootprintLoad(V010FP, nm)
    if lib == "CARTA":
        return pcbnew.FootprintLoad(CARTA, nm)
    return _orig(self, lib, nm)


Board.load_fp = _load
LAYERS = int(os.environ.get("OP_LAYERS", "6"))
bl.TRACK, bl.CLEAR, bl.VIA_D, bl.VIA_H = 0.10, 0.10, 0.40, 0.20
POWERNETS = ("VCELL_J", "VCELL", "VBUS_P", "VBAT", "VMOT", "VMOT_PRE", "BST_SW")
POWER_W = 0.30
MOTORNETS = ("MOT_A1", "MOT_A2", "MOT_B1", "MOT_B2")
MOTOR_W = 0.20
NAME = os.environ.get("OP_NAME", "cart_a_narrow")
PCB = os.path.join(HERE, NAME + ".kicad_pcb")
def via(b, pos, net, d=0.40, h=0.20):
    v = pcbnew.PCB_VIA(b.b); v.SetPosition(pos); v.SetNet(net); v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetWidth(MM(d)); v.SetDrill(MM(h)); b.b.Add(v)
    return v


def trk(b, a, c, net, w, layer=pcbnew.F_Cu):
    t = pcbnew.PCB_TRACK(b.b); t.SetStart(a); t.SetEnd(c); t.SetLayer(layer); t.SetWidth(MM(w)); t.SetNet(net); b.b.Add(t)


def pv(x, y):
    """pump coordinates -> KiCad VECTOR2I"""
    bx, by = G.b(x, y)
    return pcbnew.VECTOR2I(MM(bl.OX + bx), MM(bl.OY + by))


# POFV boards: middle pins of the fine-pitch parts (a signal pad with a neighbour pad on both sides) are walled in once their neighbours
# are routed; each gets a filled via at the outer end of its pad (routing runs showed U8.2 / U34.2 left open on 4 and 6 layers)
MID_PADS = [("U8", "2"), ("U34", "2"), ("U33", "2"), ("U32", "2"), ("U36", "5"), ("U5", "5"), ("U6", "2"), ("U6", "7"), ("UU1", "5"), ("U20", "2")]


def in_pad_vias(b, fps, targets, rv=0.2, clr=0.1):
    """filled via inside each listed pad wherever the other face leaves room (tried along the pad); pads without room are left to the
    router. Vias go through all layers, so the parts on both faces decide."""
    allpads = [(q, T(q.GetDrillSizeX())) for f in fps.values() for q in f.Pads()]
    vias = [(v.GetPosition(), v.GetNetCode()) for v in b.b.GetTracks() if v.Type() == pcbnew.PCB_VIA_T]
    done, left = 0, []
    for ref, pd in targets:
        w, h = T(pd.GetBoundingBox().GetWidth()), T(pd.GetBoundingBox().GetHeight())
        rx, ry = max(w / 2 - rv, 0.0), max(h / 2 - rv, 0.0)
        cand = sorted(((i / 4 * rx, j / 4 * ry) for i in range(-4, 5) for j in range(-4, 5)), key=lambda q: math.hypot(*q))
        for dx, dy in cand:
            pos = pd.GetPosition() + pcbnew.VECTOR2I(MM(dx), MM(dy))
            ring_, hole = pcbnew.SHAPE_CIRCLE(pos, MM(rv)), pcbnew.SHAPE_CIRCLE(pos, MM(0.1))
            bx, by = T(pos.x) - bl.OX, T(pos.y) - bl.OY
            ok = G.inside([bx - rv, by - rv, bx + rv, by + rv], G.OUTLINE, 0.32) and not in_ant(bx, by, 0.05)
            for q, drill in allpads if ok else []:
                other = q.GetNetCode() != pd.GetNetCode() or q.GetNetCode() <= 0
                for lay in (pcbnew.F_Cu, pcbnew.B_Cu):
                    if other and q.IsOnLayer(lay) and (q.GetEffectiveShape(lay).Collide(ring_, MM(clr + 0.005)) or q.GetEffectiveShape(lay).Collide(hole, MM(0.205))):
                        ok = False
                if drill > 0 and math.hypot(T(q.GetPosition().x - pos.x), T(q.GetPosition().y - pos.y)) < drill / 2 + 0.35:
                    ok = False
            ok = ok and all(math.hypot(T(v.x - pos.x), T(v.y - pos.y)) > (2 * rv + clr + 0.005 if n != pd.GetNetCode() else 0.46) for v, n in vias)
            if ok:
                via(b, pos, pd.GetNet())
                vias.append((pos, pd.GetNetCode())); done += 1
                break
        else:
            left.append("%s.%s" % (ref, pd.GetNumber()))
    print("vias in pads:", done, "left to the router:", left)


def pad_vias(b, fps, targets=MID_PADS, rv=0.2, clr=0.1):
    """filled via at the outer end of each listed pad, if it keeps clr to every other-net pad (any layer) and hole clearance"""
    allpads = [(f, pd) for f in fps.values() for pd in f.Pads()]
    vias = [(T(v.GetPosition().x), T(v.GetPosition().y), v.GetNetCode()) for v in b.b.GetTracks() if v.Type() == pcbnew.PCB_VIA_T]
    done, skipped = 0, []
    for ref, num in targets:
        f = fps[ref]
        pd = [p for p in f.Pads() if p.GetNumber() == num][0]
        cx, cy = T(f.GetPosition().x), T(f.GetPosition().y)
        px, py = T(pd.GetPosition().x), T(pd.GetPosition().y)
        sx, sy = T(pd.GetBoundingBox().GetWidth()), T(pd.GetBoundingBox().GetHeight())
        ux, uy = px - cx, py - cy
        if abs(ux) >= abs(uy):                          # pad row along y: outward is +-x
            x, y = px + math.copysign(max(sx / 2 - rv, 0.0), ux), py
        else:
            x, y = px, py + math.copysign(max(sy / 2 - rv, 0.0), uy)
        def free(x, y, r, layers=(pcbnew.F_Cu, pcbnew.B_Cu), hole=True):
            c = pcbnew.SHAPE_CIRCLE(pcbnew.VECTOR2I(MM(x), MM(y)), MM(r))
            for g, q in allpads:
                if q.GetNetCode() == pd.GetNetCode() and q.GetNetCode() > 0:
                    continue
                for lay in layers:
                    if q.IsOnLayer(lay) and q.GetEffectiveShape(lay).Collide(c, MM(clr)):
                        return False
                if hole and q.GetDrillSizeX() > 0 and math.hypot(T(q.GetPosition().x) - x, T(q.GetPosition().y) - y) < T(q.GetDrillSizeX()) / 2 + 0.1 + 0.25:
                    return False
            if hole and any(math.hypot(vx - x, vy - y) < 2 * rv + clr and vn != pd.GetNetCode() for vx, vy, vn in vias):
                return False
            bx, by = x - bl.OX, y - bl.OY
            return G.inside([bx - r, by - r, bx + r, by + r], G.OUTLINE, 0.32) and not in_ant(bx, by)
        layer = pcbnew.B_Cu if f.GetSide() == pcbnew.B_Cu else pcbnew.F_Cu
        if free(x, y, rv):
            via(b, pcbnew.VECTOR2I(MM(x), MM(y)), pd.GetNet())
            vias.append((x, y, pd.GetNetCode())); done += 1
            continue
        # no room in the pad (the other face has a part there): short stub outward to a via
        n = math.hypot(ux, uy) or 1.0
        ox, oy = (math.copysign(1.0, ux), 0.0) if abs(ux) >= abs(uy) else (0.0, math.copysign(1.0, uy))
        hit = None
        for d in (0.6, 0.75, 0.9, 1.1, 1.3):
            for ang in (0, 25, -25, 45, -45):
                ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
                dx, dy = ox * ca - oy * sa, ox * sa + oy * ca
                L = (sx / 2 if ox else sy / 2) + d - 0.2          # via centre beyond the pad's outer end
                x2, y2 = px + dx * L, py + dy * L
                if not free(x2, y2, rv):
                    continue
                if all(free(px + t * (x2 - px), py + t * (y2 - py), 0.06, (layer,), hole=False) for t in (0.4, 0.6, 0.8)):
                    hit = (x2, y2)
                    break
            if hit:
                break
        if not hit:
            skipped.append("%s.%s" % (ref, num))
            continue
        q2 = pcbnew.VECTOR2I(MM(hit[0]), MM(hit[1]))
        trk(b, pd.GetPosition(), q2, pd.GetNet(), 0.12, layer)
        via(b, q2, pd.GetNet())
        vias.append((hit[0], hit[1], pd.GetNetCode())); done += 1
    print("pad vias / stubs:", done, "skipped (no room):", skipped)


def rule_area(b, name, layers, rect=None, poly=None, tracks=True, vias=True, fills=True):
    z = pcbnew.ZONE(b.b); z.SetIsRuleArea(True); z.SetZoneName(name)
    z.SetDoNotAllowTracks(tracks); z.SetDoNotAllowVias(vias); z.SetDoNotAllowZoneFills(fills); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    z.SetLayerSet(layers)
    ch = z.Outline(); ch.NewOutline()
    pts = poly or ((rect[0], rect[1]), (rect[2], rect[1]), (rect[2], rect[3]), (rect[0], rect[3]))
    for x, y in pts:
        ch.Append(MM(bl.OX + x), MM(bl.OY + y))
    b.b.Add(z)


def lset(layers):
    s = pcbnew.LSET()
    for l in layers:
        s.AddLayer(l)
    return s


def copper(b):
    return [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu] + ([pcbnew.In3_Cu, pcbnew.In4_Cu] if LAYERS == 6 else []) + [pcbnew.B_Cu]


def keepouts(b):
    cu = copper(b)
    rule_area(b, "ANT_KEEPOUT", lset(cu), G.ANT)
    hx, hy = G.b(*G.HOLE[:2])
    rule_area(b, "SCREW_KEEPOUT", lset(cu), poly=[(hx + 2.85 * math.cos(k * math.pi / 12), hy + 2.85 * math.sin(k * math.pi / 12)) for k in range(24)])
    # edge band 0.30 mm on every copper layer (Freerouting does not know the 0.2 mm copper-to-edge rule)
    poly, BAND = G.OUTLINE, 0.30
    for i in range(len(poly)):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % len(poly)]
        dx, dy = x1 - x0, y1 - y0
        Ls = math.hypot(dx, dy)
        if Ls < 1e-6:
            continue
        ux, uy = dx / Ls, dy / Ls
        nx, ny = -uy, ux
        if not G.pip((x0 + x1) / 2 + nx * 0.05, (y0 + y1) / 2 + ny * 0.05, poly):
            nx, ny = -nx, -ny
        e = BAND if Ls > 0.2 else 0.05
        pts = [(x0 - ux * e - nx * 0.2, y0 - uy * e - ny * 0.2), (x1 + ux * e - nx * 0.2, y1 + uy * e - ny * 0.2),
               (x1 + ux * e + nx * BAND, y1 + uy * e + ny * BAND), (x0 - ux * e + nx * BAND, y0 - uy * e + ny * BAND)]
        rule_area(b, "EDGE_KEEPOUT_%d" % i, lset(cu), poly=pts, fills=False)


def in_ant(bx, by, m=0.3):
    a = G.ANT
    return a[0] - m < bx < a[2] + m and a[1] - m < by < a[3] + m


def gnd_fanout(b, fps, rv=0.2, trk_w=0.12, clr=0.11):
    """short stub + via next to every SMD GND pad (In1 is the GND plane), so the router leaves GND alone"""
    pads = [(f, pd) for f in fps.values() for pd in f.Pads()]
    boxes = []
    for f, pd in pads:
        bb = pd.GetBoundingBox()
        boxes.append((T(bb.GetLeft()), T(bb.GetTop()), T(bb.GetRight()), T(bb.GetBottom()), pd))
    for f in fps.values():                         # NPTH holes too (SW2 location lugs, USB pegs)
        for pd in f.Pads():
            if pd.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                bb = pd.GetBoundingBox()
                boxes.append((T(bb.GetLeft()) - 0.1, T(bb.GetTop()) - 0.1, T(bb.GetRight()) + 0.1, T(bb.GetBottom()) + 0.1, None))
    vias = [(T(v.GetPosition().x), T(v.GetPosition().y)) for v in b.b.GetTracks() if v.Type() == pcbnew.PCB_VIA_T]
    tracks = [t for t in b.b.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T]

    def clear_of_pads(x, y, own, r):
        return not any(q is not own and math.hypot(max(x0 - x, 0, x - x1), max(y0 - y, 0, y - y1)) < r for x0, y0, x1, y1, q in boxes)
    n = 0
    for f, pd in pads:
        if pd.GetNetname() != "GND" or pd.GetAttribute() != pcbnew.PAD_ATTRIB_SMD or f.GetReference() == "JU1":
            continue
        if f.GetReference().startswith(("TPR",)):
            continue
        px, py = T(pd.GetPosition().x), T(pd.GetPosition().y)
        if any(math.hypot(vx - px, vy - py) < 0.9 for vx, vy in vias):
            continue
        layer = pcbnew.B_Cu if f.GetSide() == pcbnew.B_Cu else pcbnew.F_Cu
        done = False
        for d in (0.45, 0.55, 0.7, 0.9, 1.1, 1.4):
            for k in range(16):
                a = k * math.pi / 8
                x, y = px + d * math.cos(a), py + d * math.sin(a)
                if not clear_of_pads(x, y, pd, rv + clr):
                    continue
                if any(math.hypot(vx - x, vy - y) < 2 * rv + clr + 0.1 for vx, vy in vias):
                    continue
                if not all(clear_of_pads(px + t * (x - px), py + t * (y - py), pd, trk_w / 2 + clr) for t in (0.25, 0.5, 0.75)):
                    continue
                bx, by = x - bl.OX, y - bl.OY
                if not G.inside([bx - rv, by - rv, bx + rv, by + rv], G.OUTLINE, 0.32):
                    continue
                if in_ant(bx, by):
                    continue
                if any(t.GetNetname() != "GND" and _seg_d(x, y, t) < rv + clr + T(t.GetWidth()) / 2 for t in tracks):
                    continue
                p = pcbnew.VECTOR2I(MM(x), MM(y))
                via(b, p, pd.GetNet())
                trk(b, pd.GetPosition(), p, pd.GetNet(), trk_w, layer)
                vias.append((x, y)); n += 1; done = True
                break
            if done:
                break
    return n


def _seg_d(x, y, t):
    a, c = t.GetStart(), t.GetEnd()
    return G.seg_dist(x, y, (T(a.x), T(a.y)), (T(c.x), T(c.y)))


def silk(b):
    def t(txt, x, y, size, layer=pcbnew.F_SilkS, rot=0.0, thick=0.08):
        bx, by = G.b(x, y)
        b.text(txt, bx, by, size, layer=layer, rot=rot, mirror=(layer == pcbnew.B_SilkS), thick=thick)
    for k, line in enumerate(("OPENPATCH CART-A", "WATER ONLY", "NOT FOR HUMAN USE", "TEST ONLY")):   # top, over the antenna zone
        t(line, 59.1 + 0.95 * k, 26.4, 0.6, rot=90, thick=0.1)
    pl = json.load(open(os.path.join(HERE, "placement.json")))
    j2 = G.p(*pl["J2"][:2])
    t("4B- 3B+ 2A- 1A+ J2", j2[0], j2[1] + 2.6, 0.5, pcbnew.B_SilkS)      # read from below: pin 4 is on the left
    parts = {p["ref"]: p for p in json.load(open(os.path.join(HERE, "netlist_cart_a.json")))}
    j3 = {p.GetNetname(): p.GetPosition() for f in b.b.GetFootprints() if f.GetReference() == "J3" for p in f.Pads() if p.GetNumber() in ("1", "2")}
    assert parts["J3"]["pins"]["1"] == "VCELL_J"
    for net, mark in (("VCELL_J", "+"), ("GND", "-")):
        x, y = G.p(T(j3[net].x) - bl.OX, T(j3[net].y) - bl.OY)
        t(mark, x + 1.6, y, 0.9, thick=0.18)


def main():
    plf = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "placement.json")
    parts = json.load(open(os.path.join(HERE, "netlist_cart_a.json")))
    pl = json.load(open(plf))
    xs = [q[0] for q in G.OUTLINE]; ys = [q[1] for q in G.OUTLINE]
    b = Board(NAME, max(xs), max(ys), layers=LAYERS)
    b.b.GetDesignSettings().SetBoardThickness(MM(G.BOARD_T))
    b.poly_outline(G.OUTLINE)
    b.poly_outline(G.HOLE_B)                              # hole for the closing screw
    for p in parts:
        ref = p["ref"]
        x, y, rot, side = pl[ref]
        f = b.add(ref, p["value"], tuple(p["fp"]), x, y, 0, side=side, pins={k: v for k, v in p["pins"].items() if v}, lcsc=p["lcsc"], mpn=p["mpn"],
                  bom=p["bom"], note=p["note"], hide_ref=True)
        f.SetOrientationDegrees(rot if side == "F" else (rot + 180) % 360)
        b.parts[ref].update(dnp=p["dnp"], group=p["group"], board="CART_A")
    fps = {f.GetReference(): f for f in b.b.GetFootprints()}
    keepouts(b)
    first = [("JU1", q) for q in fps["JU1"].Pads() if q.GetNumber() in ("A7", "B7")] + [("J2", q) for q in fps["J2"].Pads() if q.GetNumber() != "MP"]
    in_pad_vias(b, fps, first + [("U1", q) for q in fps["U1"].Pads() if q.GetNetname()])
    pad_vias(b, fps)
    print("gnd fanout vias:", gnd_fanout(b, fps) if os.environ.get("OP_FANOUT", "1") == "1" else "skipped")
    silk(b)
    b.rules(power_nets=POWERNETS, power_w=POWER_W, track=0.10)
    ns = b.b.GetDesignSettings().m_NetSettings
    mc = pcbnew.NETCLASS("Motor")
    mc.SetClearance(MM(0.10)); mc.SetTrackWidth(MM(MOTOR_W)); mc.SetViaDiameter(MM(0.40)); mc.SetViaDrill(MM(0.20))
    ns.SetNetclass("Motor", mc)
    for n in MOTORNETS:
        ns.SetNetclassPatternAssignment(n, "Motor")
    for ref, num in (("JU1", "S"), ("UU1", "2")):
        for pd in fps[ref].Pads():
            if pd.GetNumber() == num:
                pd.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    d = b.b.GetDesignSettings()
    d.m_CopperEdgeClearance = MM(0.2); d.m_MinThroughDrill = MM(0.2); d.m_ViasMinSize = MM(0.4); d.m_HoleToHoleMin = MM(0.25); d.m_TrackMinWidth = MM(0.1)
    bad = 0
    for p in parts:
        ref = p["ref"]; st = pl[ref]; f = fps[ref]
        pads = [pd for pd in f.Pads() if pd.GetNumber()]
        if not pads:
            continue
        pd = pads[0]
        lf = Board.load_fp(b, *p["fp"])
        lp = [q for q in lf.Pads() if q.GetNumber() == pd.GetNumber()]
        lp = min(lp, key=lambda q: 0)
        cands = [q for q in lf.Pads() if q.GetNumber() == pd.GetNumber()]
        ax, ay = T(pd.GetPosition().x) - bl.OX, T(pd.GetPosition().y) - bl.OY
        ok = False
        for q in cands:
            ex, ey = xf(T(q.GetPosition().x), T(q.GetPosition().y), st[2], st[3])
            if abs(ax - (st[0] + ex)) <= 0.02 and abs(ay - (st[1] + ey)) <= 0.02:
                ok = True
        if not ok:
            bad += 1
            print("TRANSFORM MISMATCH", ref, st, (round(ax, 2), round(ay, 2)))
    print("transform mismatches:", bad)
    b.save(PCB)
    json.dump(b.parts, open(os.path.join(HERE, "parts.json"), "w"), indent=1)
    write_project(os.path.join(HERE, NAME + ".kicad_pro"), POWERNETS, POWER_W, track=0.10, edge=0.2, clear=0.10)
    pj = os.path.join(HERE, NAME + ".kicad_pro"); dd = json.load(open(pj)); r = dd["board"]["design_settings"]["rules"]
    r.update(min_through_hole_diameter=0.2, min_via_diameter=0.4, min_track_width=0.1, min_hole_to_hole=0.25, min_hole_clearance=0.2, min_via_annular_width=0.1)
    cl = dd["net_settings"]["classes"]
    cl.append(dict(cl[0], name="Motor", track_width=MOTOR_W, priority=1))
    dd["net_settings"]["netclass_patterns"] += [{"netclass": "Motor", "pattern": n} for n in MOTORNETS]
    json.dump(dd, open(pj, "w"), indent=2)
    print(NAME, "written", len(b.parts), "parts,", LAYERS, "layers")


main()
