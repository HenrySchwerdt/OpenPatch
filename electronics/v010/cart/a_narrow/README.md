> TEST ONLY - NOT FOR HUMAN USE (see ../../../../DISCLAIMER.md). Bench only, **water only**: never insulin or any other drug, never on a person.

# Narrow cart A board (2026-12-27)

Long, narrow board for the 35 mm wide body (`mechanical/cart_a_narrow`). Same circuit and parts as `../a_slim`, new outline, placement, module
pin map and routing. **Not ordered, not built.** The wide board's
schematic was reviewed (`../a/README.md`, 2026-11-28); this board and its changes were not.

| | `../a_slim` | **narrow** |
|---|---|---|
| Front part | 30.2 x 19.25 mm | 28 x 13.2 mm |
| Tail over the cell | - | 24 x 9.4 mm |
| Housing body width | 41.1 | **35.0** |
| USB-C | middle of the far side | rear of the far side |
| Radio | antenna at the far edge, partly under the cell | antenna at the head end, away from motor and cell |
| J2 motor, J3 cell | underside | top, reachable with the lid off |

## Outline
`cartgeom_a.py` is the one source: the housing model loads the same outline, screw hole and fixed positions, and `part_boxes.json` (written by
`place_cart_a.py`) gives it the size of every placed part. The way to the lock switch is one 45 degree edge with round corners. The first
draft had steps there: sharp inner corners crack more easily and squeeze the tracks.

## Angle sensor
U10 sits at x 30.25, y 20.05. The first housing model drew it without leads, 0.5 mm nearer to the magnet, where its pads would have hung over the
board edge. Calculated field here: about 5 to 10 mT over a turn, unambiguous, repeating angle error up to about 17 degrees: the firmware needs a
correction table. Estimate, to be measured.

## Interlock
Unchanged from `../a_slim`: motor supply only with MCU enable AND watchdog latch AND supervisor permit AND (adapter locked XOR reverse),
`../../INTERLOCK.md`. The net list differs from `a_slim` only in which module pad carries which signal (`pin_assign.json`), so **firmware for
`a_slim` must not run on this board**.

## Lock switch (2027-01-01)
Two findings of the 2026-11-28 review are closed here, without moving a part or a track:
- **Stroke (HIGH):** solved in the housing with a 3 mm ball and pin, margins now 0.40 / 0.30 mm (`mechanical/cart_a_narrow/README.md`). The
  values are calculated, not measured.
- **Contact current:** 30 uA was below the switch's minimum of 50. RDK is now 39 k (C25783) and RLK 3.9 k (C51721): 77 uA, closed level still 0.3 V.

Still open from that review: the XOR gate U33 has no Schmitt input but gets slow edges (now about 0.4 and 4 ms), and the other MEDIUM / LOW points.
**Bring-up gate:** with the adapter off `DOCK_N` must read high and the forward direction must stay dead, on every unit, before anything else.

## Routing and checks (2026-12-27)
6 layers: signals on F, In2, In3, In4 and B, ground on In1 and in every free area, a 3V3 area on In4. 73 parts, 157 vias.
- KiCad DRC with all track errors: **0 errors, 0 unconnected**. Net list check: board == `netlist_cart_a.json` (73 parts).
- Net list against `a_slim`: same parts, same connections, only 23 module pads carry another signal, and RDK / RLK have new values.
- Supply tracks 0.3 mm, motor coils 0.2 mm, signals 0.1 mm.
- Warnings left, all looked at: 12 close courtyards (the housing's part boxes do not collide), silkscreen near pads or edges, and two vias in
  the J2 pads that the DRC calls dangling but the router tool kept because they carry a connection.

The first placement stayed at 4 open connections beside the motor drivers. The search now keeps 0.2 mm more room round the fine-pitch parts.
The last motor connection needed the VMOT via beside U7B moved by hand script.

## Open before any order
1. Independent review of schematic and layout (interlock, charger, boost).
2. USB D+ / D- run about 54 and 44 mm at 0.1 mm without controlled impedance: fine for full speed on paper, test it.
3. 3V3 tracks are 0.1 mm between the areas. Check the voltage drop with the radio on.
4. J2 and J3 contacts sit over the cell: insulating sheet and foam between board and cell are required.
5. JLC package, stock check and part rotation check are not done. Firmware pin map (`PINMAP-A.md`) and sensor correction are not done.
6. The motor must not run from the 301030 cell (fire risk, see `docs/STATUS.md`).

## Files
`cartgeom_a.py`, `place_cart_a.py` + `place_sa.cpp` (search), `build_cart_a.py`, `cart_a_narrow.kicad_pcb` (routed),
`cart_a_narrow_placed.kicad_pcb` (before routing), `renders/`. The other scripts are links to `../a` and `../a_slim`.
