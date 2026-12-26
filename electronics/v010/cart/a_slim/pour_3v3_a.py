#!/usr/bin/env python3
"""kpy pour_3v3_a.py board.kicad_pcb: turn the GND pour on In4 into a 3V3 pour and refill, so the 3V3 net (0.1 mm tracks) is backed by copper.
In1 stays the solid ground plane. TEST PROJECT, water only."""
import sys

import pcbnew


def main() -> None:
    b = pcbnew.LoadBoard(sys.argv[1])
    net = b.FindNet("3V3")
    changed = [z for z in b.Zones() if not z.GetIsRuleArea() and z.GetLayer() == pcbnew.In4_Cu and z.GetNetname() == "GND"]
    for z in changed:
        z.SetNet(net)
        z.SetZoneName("3V3_In4")
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    for z in b.Zones():
        if not z.GetIsRuleArea():
            print(z.GetZoneName(), z.GetNetname(), "%.0f mm2" % (z.GetFilledArea() / 1e12))
    pcbnew.SaveBoard(sys.argv[1], b)


if __name__ == "__main__":
    main()
