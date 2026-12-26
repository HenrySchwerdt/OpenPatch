#!/usr/bin/env python3
"""BMD-340 GPIO assignment for the slim cart A placement (kpy pinassign_cart_a.py) -> pin_assign.json (read by netlist_cart_a.py).

Optimal assignment (Hungarian) of the 23 free signals to module pads by distance to the parts they go to. Rules from the data sheet table 2:
pads marked "low frequency I/O only (< 10 kHz)" never carry I2C or the supervisor UART and cost a little for everything else; the crystal
(P0.00 / P0.01) and NFC pads stay free. VMOT_SENSE is fixed on pad 20 (P0.04 = AIN2, as on ../a)."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
from scipy.optimize import linear_sum_assignment  # noqa: E402
import place_cart_a as PA  # noqa: E402
import place_cup as PC  # noqa: E402

LOW_FREQ = {9, 10, 11, 12, 15, 19, 48, 49, 50, 53, 54, 57, 58, 59, 60, 61, 62, 63, 64}
FAST = {"I2C_SCL", "I2C_SDA", "SUP_TXD", "SUP_RXD"}
PADS = [n for n in range(6, 65) if n not in {13, 14, 16, 17, 18, 20, 25, 26, 29, 30, 39, 43, 44, 45, 46, 47, 55}]


def main() -> None:
    parts = json.load(open(os.path.join(HERE, "netlist_cart_a.json")))
    pl = json.load(open(os.path.join(HERE, "placement.json")))
    geo = PA.geometry(parts)
    pos = [PC.pad_pos(geo["U1"], str(n), pl["U1"]) for n in PADS]
    cost = np.zeros((len(PA.HJ), len(PADS)))
    for i, sig in enumerate(PA.HJ):
        pts = [PC.pad_pos(geo[p["ref"]], pad, pl[p["ref"]]) for p in parts if p["ref"] != "U1" for pad, net in p["pins"].items() if net == sig]
        for j, n in enumerate(PADS):
            near = min(abs(x - pos[j][0]) + abs(y - pos[j][1]) for x, y in pts)
            mean = sum(abs(x - pos[j][0]) + abs(y - pos[j][1]) for x, y in pts) / len(pts)
            cost[i, j] = near + 0.3 * mean + (1.0 if n in LOW_FREQ else 0.0) + (1e3 if n in LOW_FREQ and sig in FAST else 0.0)
    r, c = linear_sum_assignment(cost)
    a = {PA.HJ[i]: str(PADS[j]) for i, j in zip(r, c)}
    json.dump(dict(sorted(a.items())), open(os.path.join(HERE, "pin_assign.json"), "w"), indent=1)
    print("cost %.1f" % cost[r, c].sum(), a)


if __name__ == "__main__":
    main()
