# OpenTube A v2.5: black nylon parts order (MJF PA12)

> TEST ONLY - NOT FOR HUMAN USE (see ../../DISCLAIMER.md). Bench only, **water only**: never insulin or any other drug, never on a person.

**HOLD (2026-12-26): do not order yet.** The v2.5 drive bends its screw and push rod (`../CART-A-DRIVE-REVIEW.md`). The print files are now
v2.6: narrow housing for the slim board, screw bore 2.9, new pusher. **The yoke is a brass bar in v2.6, not a nylon part.** The table and
hardware list below are still v2.5 and must be updated before an order (volumes, M2.5 stainless screw, d4 push rod, 0.3 mm insulating cell tray).
v2.6 nylon files regenerated 2026-12-26, geometry gates pass (package, shells, pusher tab). The wall check still has to be reviewed
before an order: samples under 0.8 mm rose from 198 to 238 (bottom) and from 70 to 116 (top), thinnest readings about 0.06 mm.

Files: `../out/cart_a_v2_mjf/print/OpenTube_A_bottom.step` / `_top.step` (exact geometry, preferred: the service meshes it) and
`OpenTube_A_*.stl` (mm, pump coordinates; orientation does not matter for MJF). Every file is gated: STL without holes, STEP imports
into SolidCraft, the outer skin has only the wanted openings.
Built with `OP_MJF=1 ../../.venv/bin/python package.py && OP_MJF=1 ../../.venv/bin/python shells.py`; same checks as the FDM
parts, all pass (`../out/cart_a_v2_mjf/print/mjf_report.json`): no part collisions FULL / EMPTY, closed halves, screws, adapter on the
face, outline at the face = the adapter outline, no hole in a lock feature.

## What to order
| File | Part | Volume | Qty |
|---|---|---|---|
| `OpenTube_A_bottom.stl` | bottom half with the lock face (lower half), tongue, 2 pins, 5 screw holes | 9.24 cm3 | 1 |
| `OpenTube_A_top.stl` | top half with the lock face (upper half), groove, 4 nut pockets in bosses + 1 thread-forming hole, button + LED holes | 8.64 cm3 | 1 |
| `OpenTube_A_yoke.stl` | yoke (lead screw nut in a slot from the top + stem) | 0.19 cm3 | 1 |
| `OpenTube_A_pusher_tab.stl` | pusher disc **with a breakaway handle** (JLC3DP refuses parts under 2 x 2 x 10 mm; the plain pusher is 8.5 x 8.5 x 2.3): cut the 1.4 x 1.4 handle off the disc back face and file flush (`mjf_pusher_tab.py`, SolidCraft checked) | 0.08 cm3 | 1 |
| (`OpenTube_A_pusher.stl`) | plain pusher, for services without a minimum size | 0.06 cm3 | - |
| `OpenTube_A_button_plunger.stl` | button pin d3 with collar d4.2 (v2.5: goes in from the inside before closing) | 0.06 cm3 | 1 |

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
5 x M2 x 12 countersunk (DIN 965 / 963), 5 x M2 nut (4 closing + 1 yoke; v2.4: the front near screw forms its own thread in
the nylon; the yoke nut must be at most 1.6 high, AF 4.0: DIN 934),
1 x 2 mm steel ball (lock ball), M2 brass rod (lead screw 31.15, v2.4), d2 rod (stem 26.7, v2.4), pinion / gear / magnet, motor, cell, board.

## Before ordering
1. v2.5 (2026-11-30): the face of both halves is the test head **KOPF16** (`../print/cart_A/KOPF16.gcode`, one piece, printed like
   KOPF7), the owner's pick after KOPF11-16 on the real adapter ("Perfekt"): symmetric outline 49.63 x 19.0 (0.7 longer at the cup
   end), concave inner hollow edges, the underside wall edge moved into the tube-end gap (`../CART-A-V2-BRIEF.md` section 15,
   `face16.py`). The halves cannot be adjusted afterwards: if KOPF16 is not yet confirmed on the real adapter, print it first.
2. Lock switch: v2.5 fixed the ball seat (the ball stood 0.17 proud and moved 0.07; now 0.473 and 0.373, the 0.37 the board is
   laid out for: margins 0.17 free / 0.20 locked). Bench check with the real board; tune by the pin length (3.08, cut from the d2 rod).

## Printability check 2026-11-29 (`mjf_printability.py` -> `../out/cart_a_v2_mjf/print/printability_report.json`): fixed in v2.4
JLC3DP MJF rules: wall >= 0.8 mm (1.0 recommended), holes >= 1.5, assembly clearance 0.2-0.4, details >= 0.5-0.8, escape holes for
enclosed hollows (none here: every part is one closed shell without inner voids). Wall thickness measured by rays from every B-rep face
into the material (exact OCCT). The 2026-11-29 run only listed the 25 worst samples per part; v2.4 lists every sample below 0.8,
clustered by place. Findings and what v2.4 (`../CART-A-V2-BRIEF.md` section 14) did:
1. Top half nut pockets 0.11 mm in the d4.4 columns -> hex bosses with 0.8 wall; front near screw without a nut (thread-forming).
2. Yoke nut pocket open toward the delivery side, 0.4 floor -> nut captured between two 0.8 walls (stroke 22.66 = 1.52 ml).
3. Pusher 0.4 floor -> 0.8.   4. Button plunger collar 0.6 -> 0.8.
5. Tongue 0.7 thick -> 0.8 (groove 1.2 wide, skins 0.9); tongue ends square (the screw cylinders cut it to 0.07 feathers); the groove
   no longer cuts the tapped column (was 0.6).
6. Rear wall behind the screw pocket 0.45 -> 0.8 (pocket from x 0.8, lead screw 31.15 long).
7. Sound slot bars 0.7 -> 0.8.   8. Board rear stop: a free 0.5 post above the seam and a 0.4 shelf below -> solid in each half.
9. Zone screw boss / cell recess sliver 0.09 (from the new boss) -> recess from y 24.9.   10. Cell far wall / clamp gusset
   slivers 0.09-0.12 -> wall to the clamps' face.
Left as they are (reasons):
- **Lock face details, identical to KOPF7 (the owner's best-fit print) on purpose:** the lock-ball retaining lip 0.3 (the ball has to
  stand 0.47 proud through an opening 0.05 smaller than the ball, a thicker lip would sink it), a 0.2-0.3 web between the lock pocket
  and the hollow, the latch groove roof 0.37-0.7. MJF resolves about 0.5: these may come out rounded or merged. They printed on the
  FDM KOPF7 (G-code checked: extrusion at the web). Check the lock and the switch ball on the first nylon set.
- Bulkhead motor seat: a 0.6 ring floor (d3.8-6.2) round the gearhead boss, supported all round, no load.
- Feather edges, no load, no fit surface: the lowered strip run-out at the far front corner of the face (bottom, 0.06), the rim
  chamfer steps at the joint near the front near screw (top, 0.07 / 0.21).

## Printability check v2.5 (2026-11-30, same script, all samples)
Bottom 198 samples under 0.8 (v2.4 289), top 70 (v2.4 60). No hole under 1.5 mm; every part is one closed shell. What is left:
- **Top half:** the rim chamfer feathers by the front near screw (x 56-65, y 2-3, z 12-13; also in v2.4, no load); 3-4 samples
  0.11-0.26 where the concave hook round's 0.1-0.2 slice steps meet the latch groove's wall (below MJF resolution, no load).
- **Bottom half:**
  - the strip run-out feathers at the far front corner (y 48-49, 0.06-0.08, as in v2.4);
  - readings of 0.07 at the ball seat's cone/bore edge: the ray method across a concave edge, no wall there.
- The latch groove roof is 0.7 thick as in KOPF7 (lock face detail, left on purpose).

## JLC3DP quote 2026-11-29 (owner's order set, prepared in the owner's browser; saving to the cart needs the JLC3DP login)
MJF PA12-HP, black, dyed black, qty 2 each, customs 'Plastic Enclosure': bottom 7.02, top 6.52, yoke 2.10, button plunger 2.10,
pusher_tab 2.10 USD = **19.84 USD** + 1.50 USD Global Standard Direct Line to DE (9-11 days). JLC3DP Black Friday: 10 USD nylon coupon.
