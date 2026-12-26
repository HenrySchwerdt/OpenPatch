> TEST ONLY - NOT FOR HUMAN USE (see ../../../../DISCLAIMER.md). Bench only, **water only**: never insulin or any other drug, never on a person.

# Slim cart A board (2026-12-26)

Why: the released 6-layer board (`../a/cart_a6.kicad_pcb`) cannot be built from JLC stock (radio HJ-840: 1, supervisor STM32C011F4U6: 0; only by
pre-order). The two-layer TubeD layout avoids those parts, but is 32.4 mm wide and made the housing larger than the lock head. This board uses parts
in stock and stays narrow: **main area 30.2 x 19.25 mm**, 6 layers, 0.8 mm.

| | `../a` 6 layers | TubeD 2 layers | **slim** |
|---|---|---|---|
| Main area, mm | 30.2 x 16.95 | 31.6 x 32.4 | **30.2 x 19.25** |
| Housing body width (head: 49.6) | 38.0 | 53.3 | **41.1** |
| Ground | full plane | islands | **full plane (In1)** |

## State (2026-12-26): routed, not ordered
- KiCad 10 DRC: **0 errors, 0 unconnected**. Netlist check: board == `netlist_cart_a.json` (73 parts).
- Warnings left: 51 courtyard overlaps (placement boxes keep at least 0.1 mm), silkscreen, 4 dangling router ends that carry a connection.
- 6 layers: In1 GND plane, In4 3V3 pour, GND pour on the other layers. About 140 vias 0.40 / 0.20, some filled in pads.
- JLC package `jlc/`: 39 BOM lines, 66 placements, CPL check 66 / 66 OK. Cost estimate for 5 boards about 396 EUR (`COST.md`).
- Pads and nets were checked against the data sheets by script. Nobody has built this board yet.

**Fire risk: do not run the motor from the pouch cell yet.** The boost peak (about 0.7 A) is 8 to 11 C for the Ampul 301030, which has no stated
discharge rating. The PTC does not protect against that, nor does it cover the cell leads. Use a current-limited bench supply.

## Changes against `../a` (`netlist_cart_a.py` makes them, nothing else changes)
| Part | Was | Now | Note |
|---|---|---|---|
| U1 radio | HJ-840 | u-blox BMD-340-A-R (C5456944) | same nRF52840, underside, antenna end at the far edge. New pin map: `PINMAP-A.md` |
| U30 supervisor | STM32C011F4U6 | STM32C011F6P6TR (C7021404) | same ports, TSSOP-20 |
| U7A / U7B drivers | DRV8838 | DRV8837DSGR (C39159) | IN1 / IN2 instead of PH / EN, see below |
| J2 motor | right angle | vertical 53398-0471 (C17617036) | no plug zone beside it |
| F1 | - | PTC 0.75 A hold (C883110) | between the cell connector and the rest of the board. Does not protect the cell and its leads |

## Interlock
Unchanged: motor supply only with MCU enable AND watchdog latch AND supervisor permit AND (adapter locked XOR reverse), `../../INTERLOCK.md`.
The DRV8837 changes the drive, not the chain. IN1 is the old PHASE line, which the supervisor watches. A coil's direction always follows IN1, so
the MCU cannot step the motor without the supervisor seeing it. nSLEEP stays on `MOT_ALLOW`: without the permit both bridges are off.
**The PH / EN firmware must not run on this board** (`PINMAP-A.md`).

## Open, before any order
- **Radio range.** The antenna end lies partly under the cell pouch and the ground plane is smaller than u-blox's reference. Bench test.
- **3V3 load.** u-blox advises at most 5 mA of external load on the module's 3V3 output. Keep the supervisor clock low and measure it.
- **BMD-340 supply ramp.** Early silicon (-00) needs VBAT to rise within 1 ms.
- **J3 stock is 94** (cell connector). Recheck before an order; one order needs 5 to 10.
- Lock switch margins stay 0.17 / 0.20 mm (`../a/README.md`): check both states on every unit.
- Connector and F1 heights in the housing model are estimates.

## How it was closed
Freerouting is not repeatable, so `cart_a_slim.kicad_pcb` is the source of truth, not the scripts. Steps: `build_cart_a.py` ->
`cart_a_slim_placed.kicad_pcb`; `OP_P4=0 ./flow_cart_a.sh 16` (12 open); `finish_route_a.py` (5 open); by hand: R56 moved 0.65 and R74 0.85 mm, five vias
set and the tracks in their way re-routed with `island_route_a.py`; `route_v3.py finish`, `gnd_stub_a.py`, `zone_fix.py`, `prune_dangling_a.py`,
`pour_3v3_a.py`.

## Files
`cartgeom_a.py` (outline, zones), `netlist_cart_a.py`, `place_cart_a.py` + `place_sa.cpp` (placement search), `pinassign_cart_a.py`, `build_cart_a.py`,
`gen_bmd340_fp.py` (land pattern from the data sheet), `pinmap_cart_a.py`. The other scripts are links to `../a`.
