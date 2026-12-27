# OpenTube A: drive review and TubeD board review (2026-12-26)

> TEST ONLY - NOT FOR HUMAN USE (see ../DISCLAIMER.md). Bench only, **water only**: never insulin or any other drug, never on a person.

State: **in the CAD since v2.6 (2026-12-26), not built, not ordered.** All numbers are estimates from calculation, not measurements.

## 1. Finding: the released yoke drive (v2.5) bends its screw and push rod
The push rod sits 14.47 mm beside the lead screw. The earlier reviews sized only the yoke for the tilting couple. The same couple also
bends the rod and the screw (`cart_a_v2/drive_bending.py`, worst case over the stroke and the thread play):

| Design | Load | Push rod | Lead screw | Thrust margin (gate 1.5) |
|---|---|---|---|---|
| v2.5: d2 rod, M2 brass | needed 18.1 N | 313 MPa, x0.69 to yield | 337 MPa, x0.74 | 1.82 |
| | stall 33.0 N | 571 MPa, x0.38 | 614 MPa, x0.41 | |
| d4 rod, M2 stainless | needed 18.1 N | 39 MPa, x5.5 | 304 MPa, x1.48 | 1.82 |
| | stall 33.0 N | 71 MPa, x3.0 | 555 MPa, **x0.81** | |
| **d4 rod, M2.5 stainless** | needed 18.1 N | 39 MPa, x5.5 | 147 MPa, x3.1 | **1.49** |
| | stall 27.0 N | 58 MPa, x3.7 | 219 MPa, x2.1 | |

Below x1 the part bends for good. The PA12 yoke also fails in the solid model (factor about 0.5 against a target of 2, with creep).

## 2. Proposed drive
| Part | v2.5 | Proposal |
|---|---|---|
| Lead screw | M2 x 0.4 brass, 31.15 long | **M2.5 x 0.45 A2-70**, 31.15 long |
| Yoke | PA12 with an M2 nut | **brass flat bar 10 x 3 mm**, 21.9 long, tapped M2.5, corners R2.5, starts at x 1.6 |
| Push rod | d2 steel | **d4 stainless**, 26.5 long |
| Pusher | hub d4.0, hole for d2 | hub d6.6, hole 3.95 |
| Gear z40 | bore on the M2 screw | bore opened to 2.5 |
| Both halves | screw bore 2.3 | **screw bore 2.9** along the screw line; the lock face is untouched |

Finite element results (Claude 3D Builds, target factor 2): yoke 6.0 running / 3.3 at 33 N, push rod 5.3 / 2.9.
Smallest gaps in the model: yoke to top half 0.18, to bottom half 0.29, screw to its pocket 0.05 (it is a bearing there, check that it
turns), pusher to glass 0.37, yoke to gear at EMPTY 1.6.

**Correction (2026-12-27):** every thrust margin on this page leaves out the washer under the gear and the side force of the offset rod. With both,
this drive reaches 0.97 (greased, PTFE washer) to 1.42 (greased, ball bearing), below the 1.5 gate. See `cart_a_inline/README.md` and `drive.py`.

**Open points**
- **Thrust margin 1.49 is just below the project's 1.5 gate** (friction 0.15 assumed). Greasing the thread helps; measure the stopper
  force first, the 8 N seal force is itself an estimate. The gate was not changed.
- The delivered volume per motor step rises by 0.45 / 0.40 = **1.125**. The firmware must get the new pitch before any dosing test.
  With the old constant the pump would deliver 12.5 % too much.
- v2.6: `cart_a_v2/package.py` and `shells.py` now build this drive in the narrow housing. The TubeD housing (53.3 mm) is dropped.

## 3. TubeD two-layer board, replaced by `electronics/v010/cart/a_slim` (untracked `electronics/v010/cart/a/TubeD-2L-Review`, 2026-12-24)
Checked independently with KiCad 10: 31.56 x 32.35 mm, 2 layers, **0 DRC errors, 0 warnings, 0 unconnected**. Netlist against the
6-layer board: same circuit, no safety part removed. Changed: radio HJ-840 -> E73-2G4M08S1C (C356849), supervisor STM32C011F4U6 -> F6P6
(C7021404), RDK 100k -> 47k, RLK 10k -> 4.7k.
- No continuous ground plane: GND is in 15 + 12 islands (largest about 220 mm2). Radio range and motor noise need a bench test.
- 3V3 runs entirely in 0.1 mm traces (107 mm), VBUS_P in 0.1 mm: widen both before an order.
- The E73 moves GPIOs, so the firmware needs a new pin map.
- Still open from its own review: the lock switch margin 0.17 / 0.20 mm.
- Stock at JLC on 2026-12-26: HJ-840 **1**, STM32C011F4U6 **0** (the released 6-layer board cannot be ordered); E73 141, F6P6 578,
  **DRV8838 15** (10 boards need 20).

## 4. Safety check of the model (2026-12-26): flagged, nothing changed yet
This check can miss things. Someone qualified must check the design before it is built or used.
1. **Cell next to the pinion (fire risk):** 0.69 mm between the pouch cell and the turning brass pinion, no wall between them at the
   pinion's height. The real cell (1.5 mm thick, on soft foam) can slide over the teeth. Proposal: a stiff insulating tray (0.3 mm FR4
   or polyimide) under the cell, folded up at the pinion side, plus an end stop.
2. **No warning on the housing:** it takes a standard cartridge and an infusion adapter, but nothing on it says that it is a test rig.
   Proposal: engraved "TEST ONLY - WATER ONLY - NEVER CONNECT TO A PERSON" on both halves. This changes requirement R14 (no text or
   logo), so the owner decides.
3. **Cell short circuit:** no fuse on the board, and the cell's own protection is unverified. Test the cut-off or add a small
   resettable fuse at the cell connector.
4. **Lock switch:** margins of 0.17 / 0.20 mm for a switch the motor interlock relies on. Check both states on every unit.

### Second safety check, v2.6 (2026-12-26)
1. **No warning on the housing: still open**, worst point. The owner decides (R14). Text: "TEST ONLY - WATER ONLY - NEVER CONNECT TO A PERSON".
2. **Cell over bare metal:** the pouch could rest on the edge of the steel USB shell. Changed: `cell_tray` (0.3 mm polyimide / FR4) is now a
   part of the package, 0.38 above the USB shell. The foam must fill the remaining height without squeezing the cell (a 1.5 mm cell needs
   about 2 mm). Measure the gap at assembly.
3. **Cell overload: open.** About 0.7 A at the boost peak is 8 to 11 C for this cell. No run from the cell until a rated cell is chosen;
   use a current-limited bench supply. Insulate each bare lead separately and never cut both together.
4. Lock switch margins 0.17 / 0.20: check both states on every unit.
5. The end stop between cell and pinion works only while the cell sits at its drawn height, so the foam and the tray are required.

## 5. Before ordering
Do not send `cart_a_v2/ORDER-NYLON.md` with the v2.5 drive. The owner decides on sections 2 and 4, then the shells are rebuilt and gated.
