# OpenTube A v2.3: black nylon parts order (MJF PA12)

> TEST ONLY - NOT FOR HUMAN USE (see ../../DISCLAIMER.md). Bench only, **water only**: never insulin or any other drug, never on a person.

Files: `../out/cart_a_v2_mjf/print/OpenTube_A_bottom.step` / `_top.step` (exact geometry, preferred: the service meshes it) and
`OpenTube_A_*.stl` (mm, pump coordinates; orientation does not matter for MJF). Every file is gated: STL without holes, STEP imports
into SolidCraft, the outer skin has only the wanted openings.
Built with `OP_MJF=1 ../../.venv/bin/python package.py && OP_MJF=1 ../../.venv/bin/python shells.py`; same checks as the FDM
parts, all pass (`../out/cart_a_v2_mjf/print/mjf_report.json`): no part collisions FULL / EMPTY, closed halves, screws, adapter on the
face, outline at the face = the adapter outline, no hole in a lock feature.

## What to order
| File | Part | Volume | Qty |
|---|---|---|---|
| `OpenTube_A_bottom.stl` | bottom half with the lock face (lower half), tongue, 2 pins, 5 screw holes | 9.20 cm3 | 1 |
| `OpenTube_A_top.stl` | top half with the lock face (upper half), groove, 5 nut pockets, button + LED holes | 8.57 cm3 | 1 |
| `OpenTube_A_yoke.stl` | yoke (lead screw nut + stem) | 0.19 cm3 | 1 |
| `OpenTube_A_pusher_tab.stl` | pusher disc **with a breakaway handle** (JLC3DP refuses parts under 2 x 2 x 10 mm; the plain pusher is 8.5 x 8.5 x 2.3): cut the 1.4 x 1.4 handle off the disc back face and file flush (`mjf_pusher_tab.py`, SolidCraft checked) | 0.08 cm3 | 1 |
| (`OpenTube_A_pusher.stl`) | plain pusher, for services without a minimum size | 0.06 cm3 | - |
| `OpenTube_A_button_plunger.stl` | button plunger | 0.07 cm3 | 1 |

Material / process: **MJF (HP Multi Jet Fusion) PA12, dyed black**, standard finish (bead-blasted). SLS PA12 black also works.
A spare pair of halves costs little extra and saves a re-order if a fit needs a touch.

**Not in nylon:** the LED light pipe must be clear (2 mm clear acrylic rod or clear 1.75 filament, 9.06 mm long); the FDM fit dummies
(board, motor, rods, nuts) are not needed.

## Differences to the FDM files (built in)
- Pure rounds on every edge and at the rear end (v2.3: the FDM parts have them too); no 0.15 mm z stretch; no first-layer
  compensation; no groove on the seam (v2.3, owner: the halves butt flush).
- Clearances for MJF (parts mate within about +-0.2 mm): tongue 0.7 in a 1.1 groove (0.2 per side), pin holes d2.45 for d2.0 pins,
  screw holes d2.4, nut pockets AF 4.15 (press fit for AF 4.0 M2 nuts), stem press holes d2.0 for the M2 brass rod (MJF holes come
  out about 0.1 small).

## Hardware per pump (see docs/CART-ORDER.md)
5 x M2 x 12 countersunk (DIN 965 / 963), 6 x M2 nut (5 closing + 1 yoke), 1 x 2 mm steel ball (lock ball), M2 brass rod
(lead screw 31.4 + stem 26.9), pinion / gear / magnet, motor, cell, board.

## Before ordering
1. Print the FDM test coupon `../print/cart_A/TEST5.gcode` (v2.3: FACE4 lock face in both halves) and check with the real
   Accu-Chek adapter: it must sit and lock as on FACE4 (flush all round, no play, does not slip). TEST4 had the 2026-11-27
   outline, 1.16 mm off the bore (loose). Fix `../print/A_lock/make_face.py` first if not - the nylon parts cannot be adjusted
   afterwards.
2. The lock switch reading (adapter locked / free) still needs a bench check with the real board: margins 0.17 / 0.20 mm.

## Printability check 2026-11-29 (`mjf_printability.py` -> `../out/cart_a_v2_mjf/print/printability_report.json`): DO NOT ORDER YET
JLC3DP MJF rules: wall >= 0.8 mm (1.0 recommended), holes >= 1.5, assembly clearance 0.2-0.4, details >= 0.5-0.8, escape holes for
enclosed hollows (none here: every part is one closed shell without inner voids). Wall thickness measured by rays from every B-rep face
into the material (exact OCCT), checked in SolidCraft sections. Findings:
1. **Top half, the 5 nut pockets:** hex AF 4.15 (corners d4.79) inside the d4.4 screw columns: about 0.11 mm wall at the flats and
   the corners break out. Cannot be printed; the nuts would turn when the closing screws are tightened. Fix: local nut boss d6.4
   (0.8 mm wall at the corners) over the nut height + 0.8.
2. **Yoke:** the M2 nut pocket is open toward +x, the delivery direction; the nut pushes against nothing when the pump delivers
   (only friction or glue, and glue holds badly on PA12); the floor behind it (retract side) is 0.4 mm. Fix: capture the nut on both
   sides (side-insert slot, 0.8 mm walls) -> yoke 3.2 instead of 2.0 long; the yoke budget is 2.4 (free length 26.1 - stroke 23.7),
   so the stroke drops by 0.8 mm (1.59 -> about 1.54 ml deliverable), or a DIN 439 flat nut (1.2 high) keeps it to -0.4 mm.
3. **Pusher:** 0.4 mm floor between the stem press hole and the front face. Fix: press hole 0.4 shorter (floor 0.8).
4. **Button plunger:** the retaining collar is 0.6 thick. Fix: 0.8 (it moves down only by the 0.3 button stroke; free below).
Harmless (MJF rounds them): the feathered start / end of the tongue (x 7.0-8 and 61-64, near side) and a feather edge where the
lock face's lowered strip runs out at the far front corner (x 70-71.9, y 48.9): 0.06-0.1 mm tips, no load, no fit surface.
The same findings 1-4 hold for the FDM files (FDM nut pocket AF 4.1 in d4.4: 0.15 mm).

## JLC3DP quote 2026-11-29 (owner's order set, prepared in the owner's browser; saving to the cart needs the JLC3DP login)
MJF PA12-HP, black, dyed black, qty 2 each, customs 'Plastic Enclosure': bottom 7.02, top 6.52, yoke 2.10, button plunger 2.10,
pusher_tab 2.10 USD = **19.84 USD** + 1.50 USD Global Standard Direct Line to DE (9-11 days). JLC3DP Black Friday: 10 USD nylon coupon.
