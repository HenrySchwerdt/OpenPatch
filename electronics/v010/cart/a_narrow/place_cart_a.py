#!/usr/bin/env python3
"""Placement of the NARROW cart A board: rule check, and the annealing search that found it (from ../a_slim).

TEST PROJECT, water only.  usage: kpy place_cart_a.py                      place_table.json -> placement.json + rule check
                                  kpy place_cart_a.py --dump problem.txt [START.json]; ./place_sa problem.txt SEED SEC > out.txt
                                  kpy place_cart_a.py --take out.txt         search result -> place_table.json, then check
Tables are in PUMP coordinates [x, y, rotation, side]; placement.json is in the board frame (as ../a). The search minimises weighted
net length (switching node and motor supply first) + the distance of every bypass capacitor to its supply pin, with no two placement
boxes closer than GAP and nothing in the strips, notches, tab slots or the antenna zone."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "bench", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "cup"))
sys.path.insert(0, HERE)
import pcbnew  # noqa: E402
import place_cup as PC  # noqa: E402
import cartgeom_a as G  # noqa: E402

_load = PC.load_fp
PC.load_fp = lambda lib, nm: pcbnew.FootprintLoad(os.path.join(HERE, "CARTA.pretty"), nm) if lib == "CARTA" else _load(lib, nm)
T = pcbnew.ToMM
GAP = 0.10          # required between boxes; the search (place_sa.cpp) aims at 0.20
HEIGHT = {"U5": 1.1, "BZ1": 2.5, "SW1": 1.4, "SW2": 1.0, "J2": 6.5, "J3": 4.6, "U10": 1.45, "U3": 1.45, "L1": 1.2, "U1": 1.9, "U30": 1.2, "F1": 1.25}
U1_ROT = 0           # antenna end toward the head (+x)
BOX = {"BZ1": [-2.3, -2.2, 2.3, 2.2], "J3": [-2.75, -1.75, 2.75, 1.75], "U1": [-7.6, -5.2, 7.6, 5.2], "U30": [-3.67, -3.3, 3.67, 3.3]}
FIXED_P = {"U1": [*G.U1_C, U1_ROT, "B"], "JU1": [G.USB_X, G.USB_MOUTH_Y, 0, "F"], "SW1": [*G.SW1_XY, 0, "F"], "LD1": [*G.LED_XY, 0, "F"],
           "U10": [*G.TMAG_XY, 90, "F"], "SW2": [G.SW2_LEVER_EDGE_X - 1.32, G.LOCK_LINE_Y - 0.10, 270, "B"], "J3": [31.9, 27.2, 90, "F"], "J2": [23.7, 27.2, 0, "F"], "BZ1": [*G.SOUNDER_XY, 0, "B"]}
FLIP = ("R", "C4", "C5", "C6", "C8", "C1", "CL", "D6", "QBA", "U32", "U33", "U34", "U36", "UU1")        # refs that may sit on either side
if os.environ.get("OP_FLIP_DRV") == "1":
    FLIP += ("U7",)                                            # variant: motor drivers may sit on the underside
FINE, ROOM, SEARCH = ("U7A", "U7B", "U36", "U8", "U6", "U5", "U20", "UU1", "U33", "U34", "U32"), float(os.environ.get("OP_ROOM", "0.25")), "--dump" in sys.argv
TOP_ONLY = ("C60", "C61", "C62", "C71", "R55", "R56", "R91")
WEIGHT = {"GND": 0.02, "3V3": 0.12, "BST_SW": 6.0, "VMOT_PRE": 3.0, "VMOT": 1.5, "BST_FB": 3.0, "VBAT": 0.8, "VCELL": 2.0, "VCELL_J": 2.0,
          "USB_DP": 2.0, "USB_DM": 2.0, "ILIM": 3.0, "WDT_DELAY": 3.0, "CHG_PROG": 2.0, "VBUS_P": 1.0,
          "MOT_A1": 1.5, "MOT_A2": 1.5, "MOT_B1": 1.5, "MOT_B2": 1.5}
BYPASS = [("C50", "1", "U30", "4"), ("C81", "1", "U5", "1"), ("C82", "1", "U6", "8"), ("C19", "1", "U7A", "8"), ("C20", "1", "U7B", "8"),
          ("C61", "1", "U7A", "1"), ("C62", "1", "U7B", "1"), ("C60", "1", "U20", "6"), ("C71", "1", "L1", "1"), ("CB1", "1", "U8", "6"),
          ("C41", "1", "U10", "4"), ("CU1", "1", "U3", "4"), ("C70", "1", "U1", "17"), ("C21", "1", "U20", "1"), ("C5", "1", "U3", "3")]


def P(q: list) -> tuple:
    return (*G.b(q[0], q[1]), q[2], q[3])


def geometry(parts: list) -> dict:
    geo = PC.geometry(parts)
    for r, g in geo.items():
        g["crt"], g["h"] = list(BOX.get(r, g["crt"])), HEIGHT.get(r, g["h"])
        m = ROOM if r in FINE and SEARCH else 0.0              # the search keeps lanes free round the fine-pitch parts
        g["crt"] = [g["crt"][0] - m, g["crt"][1] - m, g["crt"][2] + m, g["crt"][3] + m]
    return geo


def ov(a: list, c: list, m: float = 0.0) -> float:
    """overlap depth product (0 = apart by at least m)"""
    w, h = min(a[2], c[2]) - max(a[0], c[0]) + m, min(a[3], c[3]) - max(a[1], c[1]) + m
    return min(w, h) + 0.2 * w * h if w > 1e-6 and h > 1e-6 else 0.0


SLOTS = [[q[0] - 0.15, q[1] - 0.15, q[2] + 0.15, q[3] + 0.15] for q in G.JU1_SLOTS]
CIRC = [[x - d / 2, y - d / 2, x + d / 2, y + d / 2] for x, y, d in G.TOP_KEEPOUT_CIRCLES]
BLOCK = {s: G.STRIPS[s] + SLOTS + [G.JU1_BOX, G.ANT] + (CIRC if s == "F" else []) for s in "FB"}
OWN = {"SW1": 0, "LD1": 1}


def side_ok(ref: str, side: str, h: float) -> bool:
    if ref in ("J2", "J3"):                                   # stand under the high part of the lid, over the cell
        return side == "F"
    return h <= (G.TOP_LIMIT if side == "F" else G.BOTTOM_LIMIT) + 1e-6


def violations(geo: dict, pl: dict) -> list:
    errs = []
    box = {r: PC.box_of(geo[r], pl[r]) for r in pl}
    for r, bb in box.items():
        s = pl[r][3]
        if not side_ok(r, s, geo[r]["h"]):
            errs.append("%s too high for side %s" % (r, s))
        if r in ("U1", "JU1", "SW2"):
            continue
        if r != "U10" and not G.inside(bb, G.OUTLINE, 0.3):
            errs.append("%s outside / at the edge %s" % (r, [round(v, 2) for v in bb]))
        for k, q in enumerate(BLOCK[s]):
            if s == "F" and r in OWN and q is CIRC[OWN[r]]:
                continue
            if ov(bb, q) > 0:
                errs.append("%s in blocked zone %d" % (r, k))
    refs = [r for r in sorted(box) if r != "JU1"]
    for i, a in enumerate(refs):
        errs += ["overlap %s %s" % (a, c) for c in refs[i + 1:] if pl[a][3] == pl[c][3] and ov(box[a], box[c], GAP - 0.02) > 0]
    return errs


HJ = ["APHASE", "BPHASE", "AENBL", "BENBL", "CHG_STAT", "OC_OK", "LATCH_Q", "DOCK_N", "SUP_OK", "LED_R", "LED_G", "LED_B", "SUP_TXD", "SUP_RXD",
      "SUP_BOOT0", "SUP_NRST", "MOT_FWD", "BTN_N", "I2C_SCL", "I2C_SDA", "ARM_CLK", "MCU_EN", "BUZ_A"]


def dump(parts: list, geo: dict, out: str, start: str = None) -> None:
    """problem file of place_sa.cpp (board frame); start table = START or ../a's"""
    src = json.load(open(start or os.path.join(HERE, "..", "a_slim", "place_table.json")))
    idx, L = {p["ref"]: i for i, p in enumerate(parts)}, []
    for p in parts:
        r = p["ref"]
        q = FIXED_P.get(r) or src.get(r) or {"J2": [36.0, 26.0, 90, "B"], "BZ1": [41.0, 23.0, 0, "B"]}.get(r) or [60.5, 24.0, 0, "F"]
        side = "F" if r.startswith("TPS") else q[3]
        x, y = G.b(q[0], q[1])
        L.append("PART %s %s %s %d %d %d %d %s" % (r, x, y, q[2], side == "B", r not in FIXED_P, r.startswith(FLIP) and r not in TOP_ONLY,
                                                   " ".join("%.3f" % v for v in (geo[r]["crt"] if r != "JU1" else [0, 0, 0, 0]))))
    nets = {}
    for p in parts:
        for pad, n in p["pins"].items():
            if n and WEIGHT.get(n, 1.0) > 0 and pad in geo[p["ref"]]["pads"]:
                nets.setdefault(n, []).append((idx[p["ref"]], *geo[p["ref"]]["pads"][pad]))
    u1 = next(p for p in parts if p["ref"] == "U1")
    for n, pins in nets.items():
        if n in HJ and n not in u1["pins"].values():
            pins.append((idx["U1"], 3.0, 0.0))              # not assigned yet: the middle of the pad field
        L.append("NET %s %s %d %s" % (n, WEIGHT.get(n, 1.0), len(pins), " ".join("%d %.3f %.3f" % q for q in pins)))
    for a, pa, i, pi in BYPASS:
        L.append("BY %d %.3f %.3f %d %.3f %.3f 2.5" % (idx[a], *geo[a]["pads"][pa], idx[i], *geo[i]["pads"][pi]))
    outer = G.off_board(0.42)
    for s, k in (("F", 0), ("B", 1)):
        L += ["BLOCK %d %s" % (k, " ".join("%.3f" % v for v in q)) for q in BLOCK[s] + outer]
    open(out, "w").write("\n".join(L) + "\n")


def main() -> None:
    parts = json.load(open(os.path.join(HERE, "netlist_cart_a.json")))
    geo = geometry(parts)
    if "--dump" in sys.argv:
        a = sys.argv[sys.argv.index("--dump") + 1:]
        dump(parts, geo, *a[:2])
        return
    if "--take" in sys.argv:                                   # place_sa output -> place_table.json
        rows = [q.split() for q in open(sys.argv[sys.argv.index("--take") + 1])]
        t = {r: [*(round(v, 3) for v in G.p(float(x), float(y))), int(a), s] for r, x, y, a, s in rows}
        json.dump({r: FIXED_P.get(r) or q for r, q in t.items()}, open(os.path.join(HERE, "place_table.json"), "w"))
    t = json.load(open(os.path.join(HERE, "place_table.json")))
    pl = {r: P(q) for r, q in t.items() if not r.startswith("_")}
    errs = violations(geo, pl)
    for e in errs:
        print("RULE", e)
    missing = [p["ref"] for p in parts if p["ref"] not in pl]
    print("missing", missing, "violations", len(errs))
    json.dump({r: list(v) for r, v in pl.items()}, open(os.path.join(HERE, "placement.json"), "w"), indent=1)
    boxes = {}                                                # for the housing check (mechanical/cart_a_narrow): pump coordinates
    for r, q in pl.items():
        x0, y0, x1, y1 = PC.box_of(geo[r], q)
        (xa, ya), (xb, yb) = G.p(x0 + 0.1, y1 - 0.1), G.p(x1 - 0.1, y0 + 0.1)
        boxes[r] = {"x": [round(xa, 3), round(xb, 3)], "y": [round(ya, 3), round(yb, 3)], "side": q[3], "h": geo[r]["h"]}
    json.dump(boxes, open(os.path.join(HERE, "part_boxes.json"), "w"), indent=1)
    raise SystemExit(1 if missing else 0)


if __name__ == "__main__":
    main()
