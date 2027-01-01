# Project status & handover

> This file is the **entry point for every new session** (another machine, another Claude subscription, another person).
> It is updated on every push. Last updated: **2027-01-01 (cart A narrow: longer lock switch stroke, wire guides, branch claude/cart-a-narrow)**.

## Cart A, narrow study (2026-12-27, branch `claude/cart-a-narrow`)
Owner request: develop the in-line design into a really narrow pump, keep the older designs, smaller adapters may follow. Details and open
points: `mechanical/cart_a_narrow/README.md`. **Board routed on paper, not built, not ordered, not reviewed.**
- The board reaches back over the cell: body 35.0 mm wide (was 41.1). Head 49.6 (set by the adapter), length and height unchanged.
- Same in-line drive and lock face. USB-C at the rear of the far side, radio at the head end, motor and cell connectors on the top side.
- **Board** `electronics/v010/cart/a_narrow/` (README, PINMAP-A): all 73 parts placed, 6 layers, DRC 0 errors, 0 unconnected, net list check OK,
  same circuit and hardware interlock as `a_slim`. New module pin map: `a_slim` firmware must not run on it. Smooth 45 degree edge to the lock
  switch instead of steps. JLC package, independent review and firmware are open.
- **Lock detector (2027-01-01):** the known HIGH finding (margins 0.17 / 0.20 mm) was still in this design. Now a 3 mm ball and pin, stroke 0.70,
  margins 0.40 / 0.30 (calculated). RDK / RLK 39 k / 3.9 k for enough contact current. Board layout unchanged. The older designs keep the
  finding. The signal comes 12 to 20 degrees before the end of the turn; firmware must require off-then-on at every cartridge change.
- **Wires (2027-01-01):** guided by a slot, a post and a rib in the lid. The motor plug's height is still an estimate.
- **Board fit (2027-01-01):** one board corner stood in the housing wall (0.31 mm3 per half) and the check had skipped it. Fixed, check tightened,
  full build passes. Do not print halves exported before this fix.
- **Glue-stick drive (2027-01-01, `mechanical/cart_a_gluestick`, board `electronics/v010/cart/a_gluestick`):** the screw turns, a bought M2 nut sits in
  a printed sleeve. No thread cutting, no filing. 78.0 mm long (+6.1), calculated thrust 40.9 N greased. Housing and board are drawn and pass their
  checks; not built, not ordered. The narrow in-line design stays. **Gate:** the motor is turned round, so the firmware's step order must be reversed and
  the real direction checked on every unit before water or a cartridge goes in.
- **Safety review of the model (2027-01-01):** added a wall between gears and cell bay, a rear opening with a cable-tie stop for bench supply
  leads, and WATER ONLY / NEVER ON A PERSON on both halves. Open: cell leads and protection circuit, lock signal comes early, stuck lock switch.
- The scripts in `cart/a` and `cart/a_slim` that read the housing interface file currently stop with `KeyError: 'x'` (its format changed).
  The committed boards are not affected; `a_narrow` does not use that file.
- Needs an insulating sheet and foam between cell and board. No screw at the rear far corner. The 33 mm E-flite cell does not fit.
- Body width (`pk.BODY_FAR`) and head outline are separate, so a smaller adapter later changes the head, not the body.

## Cart A, second design: in-line drive (2026-12-27, branch `claude/cart-a-inline`)
Owner request: must not jam, simpler, not bigger. Details: `mechanical/cart_a_inline/README.md`. Not built, not ordered; forces are estimates.
- The M2.5 rod runs on the cartridge axis and is held against turning by two flats. The gear is the nut and pushes on one ball bearing (F3-8M).
  4 drive parts instead of 7, no CNC yoke, same outer form and stroke as v2.6. The cell lies on the floor, 3.2 mm from the pinion (was 0.69).
- **Correction to the v2.6 thrust figure:** the 1.49 left out the washer under the gear and the side force of the offset rod. With both, the
  yoke drive reaches about 0.97 (greased, PTFE washer) to 1.42 (greased, ball bearing) of the 18.1 N needed: **below the 1.5 gate**. The
  in-line drive reaches 1.89 greased and 1.24 dry, so grease is required (`cart_a_inline/drive.py`).
- **The routed `a_slim` board does not fit it yet:** it needs a 4.5 x 5 mm corner with the TMAG5273 moved onto it, and an angle correction.
- Hold: no yoke, no nylon housing and no board order until the owner has chosen a design and the stopper force is measured.

## Cart A v2.6: slim board, narrow housing, new drive (2026-12-26)
Nothing is ordered, nothing is built. All strength numbers are calculated estimates.
- **Board** `electronics/v010/cart/a_slim/` (README, COST, PINMAP-A): main part 30.2 x 19.25 mm (TubeD: 31.6 x 32.4), 6 layers. DRC 0 errors,
  0 unconnected, netlist check OK, CPL 66 / 66. Radio BMD-340, supervisor STM32C011F6P6, drivers DRV8837, a PTC at the cell connector. All 39 BOM
  lines were in stock at JLC on 2026-12-26 (lowest: J3 94, BMD-340 223). Estimate for 5 boards: about 396 EUR.
- **Housing** (`mechanical/cart_a_v2`, brief section 16): body 41.1 mm wide instead of 53.3 (TubeD), nowhere larger than the 49.6 x 19 head.
  The body uses the head outline with a shorter flat middle, near side flush. The KOPF16 lock face is unchanged.
- **Drive** in the shells and the package: M2.5 stainless screw, brass bar yoke, d4 push rod, bore 2.9 (`mechanical/CART-A-DRIVE-REVIEW.md`).
- **Cell protection:** an end stop in the top half between the pouch cell and the pinion, and a new required part `cell_tray` (0.3 mm polyimide
  or FR4, folded to a U) between the cell and the steel USB shell / board.
- **Do not run the motor from the pouch cell yet (fire risk).** The boost draws up to about 0.7 A, that is about 8 C on 90 mAh and 11 C on
  the realistic 60 mAh. The cell has no stated discharge rating, its protection chip is unverified, and the PTC does not trip there. Use a
  current-limited bench supply until a cell with a data sheet (at least 1 A continuous, stated short-circuit cut-off) is chosen.
- **Open:** thrust margin 1.49 against the 1.5 gate (gate not changed); firmware needs the new pin map, the DRV8837 drive scheme and the volume
  per step x 1.125 before it may drive this board; antenna range and VBAT rise time on the bench; lock switch margins 0.17 / 0.20;
  warning text on the housing (R14 says none, the owner decides).
- Correction: the older 6-layer board (HJ-840, STM32C011F4U6) is not blocked for good, a JLC pre-order for the supervisor was prepared on
  2026-11-29. The slim board needs no pre-order.
- **FDM fit check (2026-12-26, owner request):** G-codes `mechanical/print/cart_A/BODEN7.gcode` (bottom half, 4 h 00, 11 g) and
  `DECKEL8.gcode` (top half, 3 h 37, 10 g) from `mechanical/cart_a_v2/slice_halves.py`. No brim, no raft, no supports (a skirt loop
  beside the part only): the downward faces are bridges of at most 5.7 mm or 0.3 mm steps. Layers 0.08 on the outer rounds, up to
  0.16 on upright walls, outer wall 20 mm/s. Fit only: the printed halves are for checking parts by hand. Obsolete: BODEN6, DECKEL7.
- **Cell search:** no 10 mm wide cell with a verified 1 A rating found. Nearest: E-flite EFLB0701S, 70 mAh, 14C (about 1 A), listed 33 x 11.7 x
  2.54 mm: about 1.1 wider and 1 longer than the pocket, and hobby packs normally have no protection circuit. Not chosen; the 301030
  stays for the fit check. The motor still must not run from the 301030 (see the cell overload note).

## Cart A: drive review, HOLD on the nylon order (2026-12-26)
Details: `mechanical/CART-A-DRIVE-REVIEW.md`. Proposal only, the owner decides.
- The v2.5 yoke drive bends its d2 push rod and M2 brass screw for good, by calculation already at the needed 18 N.
- Proposal: M2.5 stainless screw, brass 10 x 3 bar as yoke, d4 push rod, screw bore 2.9. Thrust margin 1.49, just below the 1.5 gate.
- Firmware: the volume per step rises by 1.125 with the M2.5 pitch. Change the constant before any dosing test.
- TubeD two-layer board: DRC clean, no safety part removed. Open: thin 3V3 / VBUS traces, split ground, new pin map, lock margin.
- Safety check, open: pouch cell 0.69 mm beside the turning pinion without a wall (fire risk), no warning text on the housing, no fuse.
- The released 6-layer board cannot be ordered at JLC (radio 1, supervisor 0 in stock on 2026-12-26).

## Cart A v2.5: the housing on the KOPF16 face (2026-11-30, mechanical)
The owner, on test head KOPF16 (KOPF11-16 fitted one after the other on the real adapter): "Perfekt, anhand dieses Kopfes und der
Form musst du das Gehaeuse bauen". Both halves now carry the KOPF16 face (`mechanical/CART-A-V2-BRIEF.md` section 15).
- `mechanical/cart_a_v2/face16.py` holds the face (outline + hollow edges); `package.py` installs it into make_face at import, so the
  zone, the shell sections and every gate use one geometry.
- Outline: symmetric (far half traced, mirrored), 49.63 x 19.0, 0.7 longer at the cup end. The body section blends point by point
  into it over the flare and meets it exactly at the joint.
- Hollow edges: the inner edges are concave, the underside wall edge convex and moved into the tube-end gap. Bore, bayonet, lock
  pocket, latch groove and strip are unchanged.
- In the halves: pin 2 moved to y 30.0 (wall to the concave near wall). The latch roof's knife-edge end at the hook is cut square.
- Owner: "die Oeffnung in dem Kopf ... war nicht rund". Check: the lock ball stood 0.17 proud and moved 0.07 when locked; the
  switch needs 0.37. Now a round bore (no slot to the seam) and a conical seat with its d1.7 rim in the floor: 0.473 proud,
  0.373 travel, margins 0.17 / 0.20 (bench check with the board, tune the pin length).
- Button: the plunger could not be assembled. It is now a d3 pin with a collar, put in from the inside, in a finger dimple.
- Gates: package FDM / MJF, shells FDM / MJF, pusher tab and KOPF16 head_test all pass; SolidCraft: one closed body per half.
- Nylon order files regenerated (`mechanical/out/cart_a_v2_mjf/print/`; `cart_a_v2/ORDER-NYLON.md` v2.5). Still to do before
  ordering: the owner confirms KOPF16 on the real adapter (`print/cart_A/KOPF16.gcode`) and logs in to JLC3DP themselves.

## Cart A v2.4: nylon printability fixes + mechanics review (2026-11-30, mechanical)
The JLC3DP MJF check (`mechanical/cart_a_v2/mjf_printability.py`) blocked the nylon order with 4 findings; the owner's FDM print
showed the first one (nut pockets reduced to spikes) and warps too much to fit the adapter or a cartridge: nylon is the way.
All fixed (`mechanical/CART-A-V2-BRIEF.md` section 14). Owner: normal M2 nut, a slightly shorter stroke is fine.
- Top half: every nut pocket in a hex boss with 0.8 wall (was 0.11 in the bare d4.4 column); front far screw +0.4 away from the
  board tongue, rear far hex turned 30 deg, the board front stop above the seam now in the top half. The front near screw (between
  cartridge cone, lock face bore and skin: best 0.70 wall for a nut anywhere) has no nut: it forms its thread in a d1.7 hole.
  Board outline unchanged.
- Yoke: nut captured on both sides (slot from the top, 0.8 walls), 3.3 long, **stroke 22.66 mm = 1.52 ml** (was 23.66 / 1.59).
  Review found the v2.3 yoke bar too weak for the thrust couple (stem 14.5 off the screw: up to 71 MPa at 18 N in PA12 ~48):
  now 8.0 high x 3.3 deep, about 18 MPa. Stem 26.7 (was 26.9); the yoke nut must be at most 1.6 high (DIN 934).
- Pusher press hole 0.4 shorter (0.8 floor), button plunger collar 0.8.
- Fit points for the first nylon assembly: gear axial stack has no nominal play (leave the front washer out if the gear pinches),
  check the pinion / gear mesh turns freely by hand. Firmware: a cart preset must use 22.66 mm = 1.52 ml.
- Full thin-wall list (every sample): tongue 0.8 with square ends, rear wall behind the lead screw 0.8 (screw 31.15), sound slot
  bars 0.8, board rear stop solid, two slivers at the cell pocket removed. Left on purpose: the lock face details identical to
  KOPF7 (ball lip 0.3, pocket web 0.2-0.3, latch roof 0.37-0.7: check the lock on the first nylon set), a 0.6 motor seat floor.
- **Lock face reference = KOPF7** (owner photo 2026-11-30: the head that fitted best; FACE4.gcode of 2026-11-26 was an old state).
  v2.4 lock features = KOPF7 = FACE4 (0 mm3), outline within 0.46 mm. Owner: KOPF7's far (tube) end was a rounded rectangle, not
  the original, the lower edge there runs differently -> **KOPF11** (`cart_a_v2/head_test.py`, `print/cart_A/KOPF11.gcode`, 32 min,
  on the SD card): the far end follows the adapter photo trace again (big round, the edge set back with a 1.1 mm step where the
  tube leaves), lock features unchanged. **Nylon order waits** for the owner's KOPF11 test; then the halves get that outline.
- Owner on KOPF11 with the real adapter: "fast perfekt"; the round at the underside far corner is 2-3 mm short (a gap) and the
  step at the far edge is a dent the original does not have (it was perspective). **KOPF12** (`print/cart_A/KOPF12.gcode`): +Y far
  round and far edge from the trace, no step, underside far corner = the KOPF7 R5 again. Owner also: a few spots not fully
  seamless (to be named).
- Owner on KOPF12 (looking at the outline): no dent anywhere (v2.4 had a 0.1 mm concave stretch at the near end), every corner rounded
  outward with its own radius; the underside far corner is not a rounded-rectangle corner. KOPF13 tried the far end from the
  close-up underside photo (rectified): wrong, the raised parts distort it (owner). **KOPF14** (`print/cart_A/KOPF14.gcode`): the
  owner took an adapter apart (insert and underside bosses out) and photographed the flat shell next to a ruler; the far end from
  both photos (agree within 0.16 mm mean, `print/A_lock/adapter_outline_shell.json`), near end and long edges KOPF7, convex, the
  tube slot bridged. Far edge straight down to ~3.4 above the underside, an R ~3 corner, the underside edge rising slightly over its
  last 4 mm. Rebuilt the same day from the owner's photo of the shell lying free (+ the slot-end-free photo; the first photo had
  that corner at the ruler, too square): near end matches KOPF7 within 0.16 mm mean, the two photos agree within 0.3 mm, the far
  end moved 0.16 mm mean / 0.47 max. Printed: owner "fast perfekt".
- Owner on KOPF14 with the real adapter: the cup end stands ~1 mm short; seen from the tube end a 1.5-2 mm gap between our convex
  edge into the hollow and the adapter's convex round ("unseres muesste nach innen gehen"); at the tube end ours stands ~1 mm over on
  one side and short on the other (maybe not fully locked); on the adapter the raised round part starts 3 mm from the edge along the
  underside, ~4 mm at the tube-end corner; the outline is mirror-symmetric about its transverse axis (both corners of each long
  edge alike, the slot aside; the shell photo and its mirror image agree within 0.1-0.2 mm median). **KOPF15**
  (`print/cart_A/KOPF15.gcode`, `head_test.py KOPF15`): the KOPF14 far half mirrored onto the near half, 0.7 longer at the cup end
  (49.63 x 19.0). Hollow edges, settled with the owner after five drafts ("unten" = the underside, the hollow's outer wall): the
  underside wall edge stays KOPF14's convex quarter circle, also where it meets the far end face ("90 Grad Kreis nach aussen ...
  nur an der Aussenwand"); every inner hollow edge (near wall, hook) is concave instead ("innen muss nach innen gecurved sein,
  ueberall"): a concave quarter round over the full 2.4 depth from KOPF14's face-level edge to KOPF14's floor wall, never more
  material than KOPF14. Every other lock feature identical to v2.4 (0 mm3). SolidCraft: one closed body, 49.63 x 19.0 x 6.6.
  Printed (SD card): owner "immer noch ne Luecke", and a dent at the underside of the tube end.
- **KOPF16** (`print/cart_A/KOPF16.gcode`, `head_test.py KOPF16`): KOPF15 with only the underside wall edge moved into that gap.
  Its convex round ("nach aussen") now starts 2.7 from the edge along the side, 3.6 round the tube-end corner and 4.85 across the
  tube end (KOPF14/15: 2.0, 1.4 where the pump-photo curve dips, 0.2-1.3 at the corner, 4.24); the adapter's raised part starts at
  3 / 4 / 5.1 (owner's measure / photo). Wall at the floor as KOPF14 except at least a 0.6 round below the start (moves in up to
  0.8 at the corner) and 0.5 in at the tube end (7.26 there, adapter 7.7). Lock features elsewhere 0 mm3; SolidCraft one closed
  body, 49.63 x 19.0 x 6.6. Owner to test: gap and dent at the tube end gone, locks fully?
- The FDM G-codes TEST5 / BODEN6 / DECKEL7 are v2.3 (old screw places / pockets); the lock face zone itself is unchanged.

## Cart A v2.3: back to FACE4 (2026-11-28, mechanical)
Owner on TEST4: the adapter sits loose and slips; FACE4 (`u8.png`, A_lock coupon of 2026-11-26) had the best shape and fit, everything
derived later fitted worse. Cause (diff fd227b4 .. 777782d): the 2026-11-27 outline re-trace dropped the mirroring and put the
outline 1.16 mm across / 0.29 mm along off the bore (adapter over one side, lowered strip 1.2 mm too wide), and the lock pocket was
1.4 mm shallower. Owner: FACE4 is the base, the face stays in the halves. v2.3 (`mechanical/CART-A-V2-BRIEF.md` section 13): the
FACE4 outline and bore position (smooth corner fit, max 0.21 mm from the trace), pocket 5.8; every lock feature inside the outline
is identical to FACE4 (Boolean difference 0). The inner layout follows the bore (+1.16 in z, cartridge 0.29 toward the near side);
the board is unchanged. Owner: everything smooth: no seam groove any more, pure rounds on every edge (FDM too), and a bug fixed
(the shells were lofted with the adapter corners + 45 deg facets along the whole body, a 0.71 mm step at every corner of the
joint; the seamless gate checked the package model instead of the loft). All gates pass (package, shells FDM + MJF, SolidCraft
import + views). Print **TEST5** (1 h 12, adaptive layers) first; full halves BODEN6 (2 h 53) / DECKEL7 (2 h 38). TEST4, BODEN5,
DECKEL6 and older are obsolete.

Live cart check 2026-11-29 (`docs/CART-ORDER.md`, last section, nothing ordered): motors already ordered by the owner;
AliExpress 22.21, GHW 26.25 (incl. the 2 gear thrust washers + d2 silver steel for the lock pin, missed in the first cart),
Amazon 31.75: **80 EUR in carts** for 2 pumps; nylon about 20-30 per set (estimate). TEST5 / BODEN6 / DECKEL7 are on the printer card.
**STM32C011F4U6TR is a JLC pre-order part** (stock 0, min 5, about 9.85 USD, about 11 days): pre-order it, then order the board;
it ran out because it was only flagged low (35 on 2026-11-24), not reserved. HJ-840 68 / cell IDC 94: reserve them with it.
Nylon live quote (JLC3DP, 2026-11-29): 2 sets MJF PA12 black 17.74 USD + 1.50 shipping to DE; the pusher is below JLC3DP's
10 mm minimum (print it FDM). **Board: JLC, not PCBWay** (owner's PCBWay account quote 2026-11-29: 6 layers with filled vias
570.57 USD for 5 PCBs + 88 assembly, about 750 EUR, against about 304 EUR at JLC; the earlier 48.82 USD was a 2-layer price).
Owner 2026-11-29: mechanics from Amazon (boards: see the JLC line above). **Amazon basket bought** (73.85 EUR): every mechanical part except the diametric
2 x 1 magnet (not on amazon.de: AliExpress). Before the board order: J2 plug check with the real motor (ordered), the HIGH review
finding (lock switch margin) and J3 lead gauge -> revision A1; PCBWay promos found: PCBA shipping up to 29 USD free (1-20 pcs),
5 USD new-member coupon; no PCBWay Black Friday code found (JLC's runs to 2 Dec).
Smallest board order: JLC assembles at least 2 boards; 5 PCBs + 2 assembled about 304 EUR, 5 assembled about 375 EUR
(`electronics/v010/cart/a/COST.md`, current Standard PCBA fee tiers).

## Cart A v2.2: lock face in the halves, screwed closed (2026-11-28, mechanical)
Owner print of v2.1: head never seamless / not sitting well, two rear hooks too weak, no tongue and groove; cartridge fits. Owner:
integrate the head, exactly the Accu-Chek adapter shape at the face. v2.2 (`mechanical/CART-A-V2-BRIEF.md` section 12): the tested
lock face (make_face.face()) is part of both halves (seam through the bore axis), outline = adapter outline from the joint to the
face; 5 hidden M2 screws from the underside into pressed-in nuts; tongue and groove along the cartridge side; 2 alignment pins in
the lock face zone; halves stretched 0.15 in z against the slicer's Z_ADJUST. Print the front test coupon first (adapter flush,
bayonet in the new print orientation). Shopping list: M2 x 12 countersunk + 5 nuts per pump (`docs/CART-ORDER.md`).
Black nylon order set (owner: MJF PA12 black, Black Friday): `OP_MJF=1` build in `mechanical/out/cart_a_v2_mjf/print/OpenTube_A_*.stl`
(pure rounds, MJF clearances, no z stretch; all checks pass), order note `mechanical/cart_a_v2/ORDER-NYLON.md`. TEST4 + BODEN4 +
DECKEL4 are on the printer card. Board order still blocked by the STM32C011 (JLC stock 0 for F4U6 and F6U6 on 2026-11-28).
Owner print found 4 unwanted holes (lead notches through the skin): fixed; new release gates (skin openings, STL holes, SolidCraft
import, SolidCraft views of all sides). BODEN5 / DECKEL5 replace BODEN4 / DECKEL4. Owner budget December 200 EUR: mechanics + nylon
now, board in January (5 bare + 2 assembled, about 315 EUR, E). Independent schematic review done: no blocker, one HIGH (lock
switch margin) + 5 MEDIUM fixes for a board revision A1 (`electronics/v010/cart/a/README.md`). Owner's cell measures 32 x 9 x 1.5:
pocket lengthened 2 mm into the lock face zone, new top half DECKEL6.

## Cart A v2.1 housing + head KOPF10 after the first fit print (2026-11-27, mechanical)
Owner print of ALLES2: shells fit, but the head did not go on, a head screw hole sat behind the joint ring, the two sides printed
differently. Causes (CAD): ring in KOPF9's groove with only 0.2 mm play and the groove mouth squeezed on the bed; lower screw 0.01 mm
past the ring; asymmetric adapter-outline section (far bottom edge a shallow overhang, seam on one side); 0.5 mm wall at the seam lap.
v2.1 (`mechanical/CART-A-V2-BRIEF.md` section 11): mirror-symmetric body section blending into the adapter outline over the flare,
45 deg print facets (0 outer overhang on both halves), butt seam with a shadow groove, new head **KOPF10** (`cart_a_v2/head.py`:
groove 0.85..2.55 + mouth step, lower screw at z 4.24, lock face untouched), routed 6-layer board in the package (USB-C x 42, far
ledges / clamps re-cut). Checks: package PASS, shells PASS incl. the head as a real solid (0 overlap, >= 0.25 mm ring play).
G-codes `mechanical/print/cart_A/` BODEN3, DECKEL3, KOPF10, KLEIN3 (printed one by one, seam on the rear end, first-layer expansion
-0.15). Same size: 81.36 x 49 x 19 mm, -26 % vs the Insight box. Open: lock switch margins (0.17 / 0.20 mm) need a bench check.
Supports stay off, now checked by an overhang scan of every print STL (ring protrusion 1.0, front stop on the boss, clamp gussets);
BODEN3, DECKEL3, KOPF10, KLEIN3 are on the printer SD card (byte-compared).

## Cart A v2 main board routed (2026-11-27, electronics)
`electronics/v010/cart/a/` (README there). Same chip set and **unchanged hardware interlock** as B; netlist A = B minus the pigtail /
wire pads, plus TMAG5273 on the board (U10 at (34.47, 33.38)), lock detector switch **Alps SPVS410100** on `DOCK_N` (RLK 10 k + CLK
100 nF debounce), motor header **Molex PicoBlade 53261-0471** (J2, PicoBlade family assumed for the NFP "JST 1.25" lead), cell
**AVX 9175 2-way IDC** (J3, no soldering, + / - on the silkscreen), top tact SKSGACE010; 72 parts, 59 nets, 38 BOM lines. Firmware pin
map `PINMAP-A.md` / `cart_a_pins.json`. **4 layers (preferred): `cart_a.kicad_pcb`, DRC 0 errors / 0 unconnected** on master, CLEAN,
DEV, only with In1 as a second signal layer (GND pours on all four; the In1-GND-plane version stopped at 7 opens after 12 placement
passes). **6 layers (fallback): `cart_a6.kicad_pcb`, DRC 0 / 0.** Both: netlist check passes, JLC packages (`jlc*`, `jlc-a6*`) with CPL
verified 65 / 65. Cost for 5 boards (E): 366 EUR (4 L, PCB price to re-quote incl. filled via-in-pad) vs 392 EUR (6 L). **Open:**
STM32C011 out of stock at JLC (0); USB-C moved +2.0 mm (housing opening x 37.28-46.72); lock switch operates at 1.05 mm, not 0.25;
J2 sits at x 48.2-54.4 (plug under the board), not near (34, 33.5); top clamp interrupted over the HJ-840 (x 53.9-59.0); 29 courtyard
overlaps (min pad gap 0.18 mm) to confirm in JLC's DFM; owner picks 4 or 6 layers.
Coordinator review (same day): DRC re-run 0 / 0 on both boards and the netlist check pass; part positions match the README. **Lock-switch margin is the weak point**: with the proposed pin preload the switch is 0.17 mm short of ON when free and 0.20 mm past ON when locked, smaller than FDM part tolerance; the head needs more lock-pin stroke (or a different detector) before the reading can be trusted. The 4-layer saving is about 26 EUR for 5 boards before the via-in-pad surcharge, not the hoped 100 EUR: get a real JLC quote.

## Site: OpenPatch + OpenTube product family (2026-11-27, site)
Owner: the site presents both pumps. Home = family section (one card per pump, side-by-side table, both interlock formulas); nav
"OpenPatch" (former "Product", `design/`) + new **OpenTube** page (`opentube/`, cart pump A v2: renders, numbers read at build time from
`mechanical/out/cart_a_v2/package_report.json`, `shells_report.json` and the v2 brief; lock sequence; yoke drive; Insight footprint;
adapters: Accu-Chek Insight in development, mylife YpsoPump planned; honest status). Brief and order list rendered as docs. Build passes,
screenshots 375 / 768 / 1440 light + dark regenerated. Known and older: the OpenPatch 3D viewer shows an empty canvas (model loads as one
part `assembly_1`); `tools/render/render_heroes.py compose` would drop the 5 OpenTube manifest entries (warned in the build log).

## Variant B parked (2026-11-27, owner)
Only the cart pump A (original Insight adapter, v2 housing in `mechanical/cart_a_v2/`) is developed further. Variant B is parked: its files
stay as the template for A's board flow; nothing is ordered or changed for B (decision log 2026-11-27).

## Cart A v2 print parts (2026-11-27, mechanics)
`mechanical/cart_a_v2/shells.py` builds the printable halves from the package study: flat top at 19 (top half prints roof-down without
supports), seam at the cartridge axis with a lap joint, half-saddles / bulkheads split at the seam, cartridge stop ring, chamber
partition, board ledges + clamps, cell pocket, hooks at the rear, lip + 2 screw bosses for the unchanged KOPF9 head, USB-C stadium on the
seam, button plunger and light pipe, no text (owner). Check: all parts at FULL and EMPTY against both halves, no collisions, every part one
valid solid. Owner: all on one bed, no brim, with stand-ins to assemble once: `mechanical/print/cart_A/ALLES2.gcode` (3 h 31, packed into 127 x 112 at the bed centre, on the SD card; both
halves, KOPF9, yoke, pusher, plunger, board/motor/gear dummies, d2 rods for screw/stem/light pipe/lock pin, 2 M2 nuts; skirt only, no
supports); single plates BODEN2 / DECKEL2 / KLEIN2 + KOPF9. Envelope 61.1 ml (-26 % vs the Insight box). Bought parts and assembly: brief section 8. **Open:** print + fit
test; antenna wing and motor/cell connectors on the A board.

## Cart A v2: design brief, package study, renders (2026-11-27, mechanics)
Owner rejected the v1 A housing (too big, not clean, 1 mm pins and fins, head on screws in thin bosses, no cartridge compartment) and asked
for a product-design pass: clearly smaller than the Insight, clean inside and outside, nothing fragile, cartridge chamber closed off from
motor and electronics, simple drive, stack where it helps. `mechanical/CART-A-V2-BRIEF.md` lists every part and requirement first (incl. the
lock detection, RGB LED window and sounder port that v1 forgot). Package study `mechanical/cart_a_v2/package.py` (build123d): body section
38 x 16.6 (the head's corner shapes), flaring into the 49 x 19 head from x 48, rear end R5; chamber partition + rear seal ring around the
barrel; board 29.2 x 17 + tongue beside the chamber with its centre on the seam, cell 31.5 x 10.6 x 3.2 stacked above it; screw lane +2.0
in y; USB-C stadium centred on the seam (owner: no thin bridge between port and seam), button + LED light pipe on the flat top, sounder
slots in the floor; head held by 2 axial M2 through its face (under the
adapter) + collar, rear by hooks (no visible screws). Check: every part fits the cavity with 0.2 clearance at FULL and EMPTY, no collisions.
**Size: 81.4 x 49 x 19 with the adapter (Insight 84 x 52 x 19); envelope 55.9 ml vs the Insight box 83 ml (-33 %).** Rear stop ring
(owner): the barrel rests on a d8.9 ring wall behind it (pusher d8.4 passes), +1.0 length, full 1.59 ml kept; review + open points in
the brief section 7 (antenna wing into the flare, motor/cell connection without soldering, yoke rails, board stop for the USB plug). Renders
(`mechanical/cart_a_v2/render.py`, Blender 5.2 Cycles): `mechanical/cart_a_v2/renders/v2_*.png` (white top / graphite bottom, x-ray, top view
with the Insight footprint). v1 files and KOPF9 unchanged. **Open:** owner review of the form; then detailed CAD (shell halves, hooks,
collar, saddles, board ledges), check, print files.

## Cart A head outline from the adapter photo, unmirrored (2026-11-27, mechanics)
Owner printed KOPF6/7: the lock and shape are close but not seamless (dents at the near corners 1/3, the high-wall side 7/8 has a long sweep, not a rounded corner). Cause: the earlier trace was mirrored and its corners were snapped (kinks). New `make_face.outline()`: parametric adapter base outline read on the owner's top-down underside photo of 2026-11-27 (49 x 19, cup 8.74 / 10.26 from the long edges and 11.46 from the near end), mapped WITHOUT mirroring: near corners big (5.8 x 5.1, high-wall side) and small (2.5 x 3.6), near edge slanted 0.4, far end a superellipse sweep 4.3 x 7.9 on the high-wall side and a 3 x 4 corner on the strip side. Lock features unchanged (tested). `mechanical/print/cart_A/KOPF8.gcode` = head with the new outline (33 min). **Open (housing follows only after KOPF8 fits):** the bore moves 1.16 towards the bottom (zc 9.9 -> 8.74), so the crosswise cell under the board no longer fits beside the cartridge, and the far bottom edge gets the 7.9 mm sweep; decide between a smaller cell (e.g. 20 mm long) or cell on top / board below.
Same day (owner: the head should sit a little INTO the housing, plus the screws): the housing gets a ring lip on its front edge (inset 1.15-2.25 from the outline, 1.8 forward), the head a matching rear groove (0.95-2.45 x 2.0, prints as a 1.5 mm bridge face up); lock pocket 4.4 deep (clear of the groove); the front lid screw is gone (the head is screwed to bottom AND lid and holds the lid front); rear-left lid screw moved clear of the big near-end round. Housing section now from exact build123d offsets (`cart_A_section_insets.json`, no more vertex-normal slivers); bore offset -0.76 (zc 8.74), cup 11.46 from the near end. `mechanical/print/cart_A/KOPF9.gcode` = head with outline + rear groove (34 min). **cart_check A FAILs only on the cell**: with the cartridge 1.16 lower the 31.5 mm crosswise cell hits the cartridge (y 12.2-13.8) and the far bottom sweep (y > 42.9); free crosswise length 17.0-42.6 = 25.6 mm. Owner decision pending: shorter cell vs cell/board swap.

## Cart A on main: measured cartridge + tested lock face, smaller (2026-11-26, mechanics)
The cart pump work (branches `claude/insight-cart-pump-a5b548` and `claude/cart-board-route`: CAD, research, B board, order package) is merged into main. Variant A now uses the measured cartridge (43 long, barrel 32, stopper 8: **1.55 ml deliverable**, stroke 23.07) and the tested FACE4 lock face as its own 6.6 mm front module (`mechanical/out/v010-cart/A/print/cart_A_front_module.stl`, from `print/A_lock/make_face.py --module`), bonded onto the flat housing front. Adapter 49 x 19, cap 0.3 below the face, yoke 2.0. **A = 70.3 x 49 x 19 mm, 79.8 with the adapter (Insight 84 x 52 x 19)**, `cart_check.py` A PASS. B FAILs only its own length target (84.7 with the Luer cap vs 84) because the measured cartridge is 3 mm longer; B is not being worked on. The FACE4 front module is now a real body in the cart A assembly (placed STEP from `make_face.py --module DIR --at x,y,z`), and the old photo-estimated adapter is replaced by an adapter dummy derived from the tested face (body 9.5 thick ESTIMATE, raised parts = the face's lowered areas, cup 11.25 / 8.4 x 4.9 with the two lugs turned 90 deg into the undercut, seal ring d15 x 1, tubing stub) plus the needle d0.6 x 3.5 through the cartridge septum (ESTIMATE: measure cup depth and needle length). Lock hall moved behind the module. Cartridge shape per ISO 13926-1:1998 Table 1 (1.6 ml row, read from the ISO sample page and the SCHOTT table): barrel 10.95 / 9.25 up to the shoulder, shoulder cone 4.0 to the neck d5.6, collar 7.15 x 2.9 under a 7.5 x 4.9 aluminium crimp cap with a d3 septum window; the stopper can travel to the shoulder start, so **1.59 ml** deliverable (stroke 23.66); A = 70.9 x 49 x 19, 80.4 with the adapter, PASS. Shake-proof (owner): with the lid on every loose part is held: lid ribs 0.15 above the cartridge over both cradles and over both motor saddles, a lid pin on each board post (part-free pads on both board faces), the cell in a floor frame (+ double-sided tape under it); screw and gear stay captured in the rib slots by the lid caps, the yoke rides the screw in its floor channel; the cartridge is held axially by the stopper and the adapter cup. cart_check A PASS. Seamless (owner): housing, FACE4 front module and adapter share one end-face section (the traced adapter outline, stretched to 19 and with flat long faces) over the whole length (`clip_to_section`; the module writes `cart_A_section.json`), bore 0.4 towards the silver side (zc 9.9). Consequences: far edge rounded R5 along the whole pump, so the cell moved inward (y to 43.7) into a 0.6 floor pocket under the cartridge lane, cradles at +3 / +9, SW1 on the board TOP face (button above the R5 zone), lid screws moved clear of the rounds, lock hall 11 from the adapter end. Lid tabs (screw bosses, rib caps, hold-downs) now reach the cap-lid roof: before, they ended at the parting line and floated (11 loose shells in the lid). `A_lock/KOPF5.gcode` = the head with the final outline (37 min). cart_check A PASS. Joint (owner 2026-11-27: the head must be connected, not glued): the module has a rear skirt (3.5 long, 1.2 thick, 0.2 inside the shell walls) with an outward ridge that sits in a 0.6 deep groove of bottom and lid, so the closed lid traps the head; the front lid screw goes through the skirt (boss foot on the skirt) and clamps bottom, head and lid together; no glue. The module print file now includes the skirt (`out/v010-cart/A/print/cart_A_front_module.stl`, print face down: the 45 deg lip prints without supports). cart_check A PASS. Superseded the same day (owner asked whether it holds: ridge engagement ~0.4, 0.6 wall behind the groove, load across the print layers, up to ~33 N at motor stall): the skirt and groove are gone (full 1.2 walls); the head is screwed on with 2 x M2 x 10 DIN 965 countersunk from the face (on the plateau beside the bore, under the adapter) into a floor boss of the bottom and a roof boss of the lid, both 3.4 long behind the head; the screws pull along the load. Assembly: bottom with parts, lid + 3 screws from below, head on, 2 screws from the front. The head prints face up again (as the tested coupons). cart_check A PASS. One-piece tube housing (lock printed face up in the body, parts in from the rear) kept as a later option. Housing print files (owner 2026-11-27, each part on its own): `mechanical/print/cart_A/` BODEN.gcode (bottom, floor on the bed, buildplate supports only under the USB / button openings and the curved lower edges, 1 h 18), DECKEL.gcode (lid, outer face on the bed, no supports, 51 min), KOPF6.gcode (head with the 2 countersunk holes, face up like the tested coupons, 33 min); PLA profile, Z -0.15. Screws for assembly: 3 x M2 x 8 pan head (lid from below), 2 x M2 x 10 DIN 965 countersunk (head from the front). Adapter-locked detection without a magnet (owner 2026-11-27): 2 mm steel ball in the hollow floor of the head (like the original pump's ball), where the adapter's hook block arrives only in the last ~6 deg; held by a d1.7 opening (cap ~0.47 proud), pushed back ~0.37 when locked; a 2 mm pin behind it presses a long-travel detector switch on a tongue at the board's east edge (closed = locked, fail-safe pull-up). Lock hall and magnet removed from A. cart_check A PASS. `mechanical/print/cart_A/KOPF7.gcode` = head with the ball bore (34 min) for a bench test (ball + a 2 mm pin, watch it move only at the end of the turn). Board A plan: `electronics/v010/cart/BOARD-A-PLAN.md` (interface from the CAD, switch requirements, open points: antenna corner, 4 layers, TMAG strip and cell connection without soldering). JLC Black Friday Nov 18 - Dec 2 (ET): claim coupons, do not rush the A board order. cart_check A PASS. Open: renders not regenerated, motor and cell to verify on samples, compaction (owner: lots of empty space; end face fixed at 49 x 19, length fixed by cartridge + stroke).

## Cart A cartridge: owner measurements (2026-11-26)
Ruler, on the standard 1.6 ml pump cartridge (NovoRapid PumpCart format; bench use only with an empty, rinsed cartridge and water): overall length 43, rear end to the shoulder 32 (so shoulder to cap face 11), crimp cap OD 7.5, stopper length about 8, a yellow line 30 from one end (which end: to confirm). Glass OD: owner ruler 10-10.5; published figures: 10.9 for PumpCart and Penfill (same diameters, PumpCart 22 shorter; bionicwookiee.com 2022-08-29), ISO 13926-1 1.6 ml row OD 10.95 / ID 9.25 (SCHOTT table). ID 9.25 is the only value that fits both formats (1.6 ml -> 23.8 stroke in 32 - 8 = 24 free barrel; 3 ml Penfill -> 44.6 in about 45), so OD 10.95 / ID 9.25 / stroke 23.8 are kept, the cradle bore stays tunable with the bore ladder coupon. The cart A CAD (branch `claude/insight-cart-pump-a5b548`, `mechanical/V010-CART.md`) still uses the ISO 13926-1 estimates (barrel 33.5 + neck/cap 6.3, cap 7.8, stopper 6.5): the cartridge is about 3 mm longer than modelled. Stroke for 1.6 ml stays 23.8 if the bore is 9.25 (to confirm with the OD).

## Cart A adapter lock: round-5 puck coupons from hand measurements (2026-11-25, mechanics)
Round 4 coupons (`LOCK3.gcode`) did not fit: the photo-derived adapter cup (d10.3, lugs 0.5) was too small. Owner measured the real Insight adapter with a ruler: cup d11-11.5, d13 over the lugs, cup 5 mm above the face (incl. ~1 mm seal), lugs at the cup tip 1-1.5 thick with chord widths 4.5 and 6.5, adapter 49 x 19, cup centre 11-11.5 from the near end, far half raised 4 mm with a ramp from 21 to 25 mm. So the pump side is a round lock boss of about d19 with the rest of the end face recessed 4 mm. `mechanical/print/A_lock/make_pucks.py` builds that boss alone (6 variants: bore 11.7/12.0 x lip 2.4/2.9/3.4, keyed windows, 360 deg undercut, lip underside bevelled 45 deg because the lug hook flank is bevelled). The lugs have a straight outer edge in top view, so the windows are flat-ended slots and the groove is d15.2 (the lug corners sweep r 7.27). Single best puck (bore 12.0, lip 2.9) as `A_lock/PUCK6.gcode` (15 min) for fast iteration). PUCK6 fitted (lug lock OK, a bit catchy). `A_lock/PUCK7.gcode` adds a d15.6 x 0.8 seal recess so the adapter sits flush, bore 12.2, lip 3.5, windows +0.3, groove 2.1 high). Owner printed the 6-variant plate: puck 4 (bore 12.0, lip 2.4, no seal recess) fitted best. Its seal held the adapter ~0.8 mm high, so with the 0.8 mm seal recess the lip grows by the same amount: `A_lock/PUCK8.gcode` = bore 12.4 (owner: a little easier in and out), lip 3.2, seal recess d15.6 x 0.8), sliced as `A_lock/PUCK5.gcode` (face up, no supports, Z -0.15). PUCK8 fitted; owner: seal recess a touch deeper, then the lock is done. Final lock in `make_pucks.py` (FINAL_BORE 12.4, FINAL_LIP 3.5, seal recess d15.6 x 1.1). Pump end face coupon: `A_lock/make_face.py` -> `A_lock/FACE1.gcode` (34 min, face up). Owner 2026-11-26 marked the lowered areas on a pump-end photo: the end face is flat except a round area at the far end around the window and a thin strip along the right (entry) edge from ~10 mm below the bore, joined by a small square. These take the adapter's raised parts: the hook-shaped boss at the tube end (traced from photo p26, incl. the hook lobe) and the thin wall along its entry-side edge (1.6 wide, 45 deg ramp at u 20.6..24.6). Lowered 4.3 deep, swept over the clockwise 90 deg turn (adapter goes on from the right). Final lock in the bore, windows across the width. Round 2 (owner): the far-end left (front) side stays at full height with a gentle curve, outline measured from two pump-end photos (corner radii 3.0 / 7.5 / 5.5 / 2.5, rounder on the silver side), and a rectangular latch groove (X 15..20.5, 3 tall, 1.2 deep, closed on top) in the side wall of the entry-edge strip where the adapter's wall snaps in. Round 3 (owner): no turning sweep (the strip ramp is one flat 45 deg face, nothing grows towards the bore), outline refitted to the photo with its tilt removed, hollow rim rounds over and curves down (r 2), its left boundary retraced from the photo, a pocket for the lock at the top of the curved left side (X 24..26.2, Y -7.7..-5) and the notch where it meets the far edge. FACE1 printed and tested by the owner: the adapter stuck ~15 deg before the end of the turn (boss inner wall against the face beside the hollow). `A_lock/FACE2.gcode` (36 min): the boss footprint is now swept over the last 30 deg of the clockwise turn, the hollow rim rounds outwards (r 1.5) so the floor keeps the boss's full footprint, left boundary retraced on the photo. FACE2 still caught at C (front); owner: move the hollow's near edge 1-2 mm towards the bore. `A_lock/FACE3.gcode` (HOLLOW_UP 1.5, boss sweep widened to 45 deg after the owner showed the catch point again on the FACE1 print, latch groove enlarged (X 13.6..21 from the foot of the slope into the hollow, 1.6 deep, 3.2 tall), no seal key slot, lock notch merged with the hollow (no thin pillar), FACE3 printed: adapter turns fully and holds; owner measured gaps A (hollow) = B (strip) = 2 mm and the ramp offset C = 2.5 mm. `A_lock/FACE4.gcode` (38 min): hollow and strip 2.4 deep instead of 4.3, strip slope starts 2.2 mm later, lock pocket widened to X 23.2..27.4, latch groove Z 0.7..3.0, no notch at the far-front corner, outer front edge sharp, the edge into the hollow rounded over r 2.0, outline traced from the owner's top-down adapter photo (long edges made parallel, mirrored, `A_lock/adapter_outline.json`; far end a straight line with two r 5 corners) (owner photo of the original pump end, side view: both top corners of the front wall rounded), lock pocket kept as a 5.8 deep pocket inside the hollow).

## Firmware drive preset 0x27 for the 20.5 x 5.9 cup bore (2026-11-24, firmware-rs + ios)
- Follows mechanics 7879e22 (bore 20.5 x 5.5 -> 5.9). **New preset id, not an in-place change:** `0x27` `nfp-608-26-45-cup59-miter-1-1` (`drive_cal::NFP_608_2645_CUP59_MITER_1_1`): stadium area 86.14 + (355/113)(3481/400) = 5 129 283 / 45 200 mm^2 = 113.4797 mm^2 (`bore_area_x100` 11348), exact **897 624 525 / 119 554 uU = 0.0075081 U/step** (was 0x26: 840 503 125 / 119 554 = 0.0070303 U/step, +6.8 %); 133 steps per U, take-up 0.33 mm = 3.74 U = 499 steps (same lead, same steps). 0x26 stays unchanged for pods with the old 5.5 tank; a record with one id and the other's numbers is refused. No suction draw on either (`allows_draw` false for 0x26 and 0x27).
- `scripts/build.sh` default and the drive guard: `drive-nfp-608-26-45-cup59-miter-1-1` (0x26 via `DRIVE=drive-nfp-608-26-45-cup-miter-1-1`). Supervisor `Config::CUP59_MITER_1_1`: hour cap 1920 steps (14.42 U), minute cap 226 steps (1.7 U), recomputed from the core (the 0x26 caps 2051 / 241 would pass 6.8 % more volume on a 5.9 pod). Reservoir capacity stays the nominal 100 / 200 U (CAD tank 132.5 / 239.3 U) until the bigger tank is confirmed on the bench.
- Golden wire vectors (`docs/vectors/wire-v1-scenarios.json`) regenerated on 0x27 (DRIVE_CAL 7508 uU/step, prime 67 steps = 0.5 U rounded like the app). iOS: 0x27 accepted (first in `firmwarePresets`), 0x26 still accepted, simulator pod = 0x27.
- Tests: `cargo test --workspace` 960 passed, 0 failed, 2 ignored (+16 new: `preset_cup59.rs` 14, supervisor agreement 1, cup59 checks in the wire vectors); thumbv7em builds (bench-e73, nrf52840-dk, cup-v4) with the new drive OK; `swift test` (OpenPatchCore) 258 passed (+1). The OpenPatchKit Xcode target was not test-run (LoopKit package not resolved on this Mac).
- **Open:** `mechanical/cup_check.py` still compares the CAD bore with preset 0x26 (regex on `Nfp608_26_45CupMiter1_1`), so its TARGET line stays until it points at `Nfp608_26_45Cup59Miter1_1` (mechanics agent). Bench-verify U/step on the 5.9 tank (balance) before any dosing run.

## Cup pod: challenge-review mechanics pass, bigger tank at the same size (2026-11-24, mechanics)
- Research (2026-11-24): Asian Luer infusion sets (bench/water only) and cheap CGMs vs. iOS/Trio BLE access: `docs/research-asia-sets-cgm.md`.
- Owner: "couldn't the tank be bigger?" Outer size kept (OP-100 **47.96 x 36.6 x 8.5**, OP-200 66.78 x 36.6 x 8.5); the stroke now fills the length (`cup.outer_length`). **OP-100 132.5 U (was 100), OP-200 239.3 U (was 200)**, bore 20.5 x 5.9, U/step 0.007508. Both sizes PASS `check.py --variant v010 --drive cup --assembly`, H 8.5. Details: `mechanical/V010-CUP.md` (challenge-review pass), `mechanical/challenge-review/CHALLENGE.md`.
- Applied: #1 fill channel now opens into the bore (probed on the exported STL; the old STL is reported blocked at x 32.70); #2 3.5 mm in-pod slide reserve removed (pocket 8.4, L-springs 0.05 mm, dock + hall + screw E +3.5); #3 micro-margins (collar kept 1.0, the west board tab sets the dry rim); #4 thrust model with collar friction, PTFE shim + greased thread: **1.68x** (9.1 / 5.4 N; dry 1.05x, so grease + shim are mandatory); #5 pocket-mouth seal plate + hidden ePTFE vent; #6 single seal bead (S2); review #9 floor/roof 0.7 over the tank, bore 5.9 (moulds regenerated); #8 motor offset removed, empty keep-outs deleted, honest packing with named voids; flush button key (pad 35.37); USB-C outer counterbore (overmold 0.5 from the mouth, frame in the board gap); 23G centring hub (needle-to-septum stack 0.56 vs 0.8 capture). BUY-LIST Z13-Z15 added (PTFE shim, ePTFE vent, grease), G8 dropped; PARTS-LOCK rows 4, 7, 12, 18 corrected, 23-25 added.
- **Board revision (electronics agent, with the H8 SW1 move):** west tab x 7.33-9.53 (was 7.8-10.0), screw W (8.43, 21.5); side_b leg west end x 38.9 (was 35.4); hall finger x 41.36-44.36; dock hall U4A (42.86, 11.75); screw E (40.90, 20.0); main body, north edge, USB-C notch, east tab, NE corner unchanged. Parts to move: finger parts +3.5, R74 off the cut leg, BZ1 / U6 / RBZ out of the new screw-E ring. `mech.json -> elec_interface.board_outline_changes_2026_11_24`.
- **Open / required before dosing:** ~~firmware preset 0x26 still has the 20.5 x 5.5 area~~ done: new preset 0x27 (see above; `cup_check` must be pointed at it). Measure the Insight Flex head (A, B, C, J/K, latch): every dock number is still a photo estimate. Source the 0.05 mm 301 FH foil, PTFE film, ePTFE vent disc. Check a real USB-C plug and the mouth plate on the 1:1 print. Skipped: tank wall 0.5 (#10), front wall 2.0 (#11), guard spring -> silicone sleeve, Rev B dock in lane 2 (#14), ko_side_b shrink; 2:1 print files in `mechanical/print/` are from the old geometry.

## Every part in JLC stock: 2 x DRV8838 instead of the DRV8835 (2026-11-24, owner decision, electronics)
- Owner: everything we use must be in JLC stock. Live check of all 34 BOM lines: only DRV8835DSSR (C129328) was at 0. Replaced by **2 x DRV8838DSGR (C86667, stock 1457)**: same PHASE/ENABLE truth table (TI SLVSBA4F rev F), so nets, firmware pin map, phase sequence and supervisor counting are unchanged (firmware: comments only, tests green). U7A coil A, U7B coil B, nSLEEP and VCC on 3V3, C20 / C62 added (`electronics/v010/INTERLOCK.md` I.6b, FMEA FM6-U7-3).
- Board re-routed around the drivers: **0 DRC errors, 0 unconnected** on master and both variants; JLC packages `jlc/` and `jlc-dev/` regenerated (56 placements, 34 lines, 22 extended); `COST.md` from a new live snapshot: parts 17.2 USD per board, order of 5 about 300 EUR delivered. SPICE re-run: case 4 still PASS (0.184 A per coil).
- Leftovers done: print-kit board model regenerated from the routed board (`mechanical/print/OP-100/cup_board_model.stl`, north edge 35.5); button coordinates in `ASSEMBLY-CUP.md` (window x 32.4-34.5, nub x 32.6-33.4 at SW1 x 33.0); `check.py` without arguments no longer crashes (KeyError 'purge': the stale `out/` params of the superseded `integrated` variant predate the purge groove). It now reports that old design honestly: FAIL wall `plunger_groove_to_socket_wall` 0.05 mm in its stale CAD output (regenerating needs SolidCraft on the Mac; the cup pod check `--variant v010 --drive cup` passes).
- Order blockers: none in the design. Low stock: STM32C011 35, HJ-840 85 (order spares). Still to check on the quote page: fees for filled vias in pads and 0.15 mm drills; bottom-side rotations in the 3D preview (U4A, BZ1, U7A, U7B).

## Cup board fully routed, DRC 0 (2026-11-22, electronics)
- `electronics/v010/cup/cup.kicad_pcb` is routed on the 2 mm deeper outline (`cupgeom.py` Y1 = 35.5, placement shifted +2.0 for every part north of by 8.55): **0 DRC errors, 0 unconnected** on the master and on both variants (`variants/cup_clean.kicad_pcb`, `variants/cup_dev.kicad_pcb`). Flow and the hand fixes: `cup/ROUTING-GUIDE.md` (negotiation 100 iterations, greedy rip-up with rollback in `rr_route.py --greedy`, then 0.05 mm hand fixes, a filled via in U36 pad 2, solid zone connection for 7 starved GND pads).
- Pad labels A+ / A- / B+ / B- / + / - no longer overlap (`silk_labels.py`); the DEV test pads keep 0.21 mm from foreign drills (`variants.py`).
- JLC packages regenerated: `jlc/` (CLEAN) and `jlc-dev/` (DEV); `ORDER.md`, `COST.md` updated. (The DRV8835 stock blocker was resolved on 2026-11-24, see above.) The board uses filled vias in pads (POFV, 71) and 0.15 mm via drills: check the JLC quote page for fees.
- Open: print-kit board model (`print_model.py`), stale button x values in `ASSEMBLY-CUP.md`, two mechanics PNGs.

## Cup pod 2 mm wider for board routing (2026-11-22, owner decision, mechanics)
- `cup.lane2_extra` = 2.0: lane 2 = cell + 0.4 + 2.0 = 13.0 mm (y 22.8-35.6), pod width 34.6 -> **36.6** (OP-100 47.96 x 36.6 x 8.5, OP-200 66.78 x 36.6 x 8.5). Tank (bore 20.5 x 5.5), strokes and all x positions unchanged; cell stays on the south side of lane 2. Moved +2.0 in y: board north edge (pcb_y 22.9-35.5), USB-C receptacle y 28.35-35.7 / opening in the wall at y 35.7, button nub face y 35.4, north ledge (41.5, 34.1), wall shelf / lid wall rib from y 34.9, NE lid corner post. Both sizes PASS `check.py --variant v010 --drive cup`. Open: the board outline in `electronics/` (owner) and the print-kit board model still use the old 33.5 north edge.

## Cup v4 firmware: bootloader ACL, supervisor flashing, pump app port (2026-11-24, firmware-rs)
- **Done, host tested** (`cargo test --workspace`: 937 passed, 2 ignored; +63 tests): (1) the bootloader write/erase-protects its own code with the nRF52840 ACL before the jump (`openpatch_boot_policy::acl`, `docs/bootloader-v2.md`; the state page and the UICR rollback counter cannot be ACL-protected, documented); (2) new crate `openpatch-supflash`: nRF-side STM32C011 flashing through the ROM bootloader (signed + not downgraded image via boot-policy, flash-guard preconditions, entry/autobaud retries, Get ID 0x443, RDP probe + one unprotect, erase, 256-byte writes, read-back + digest check, exit to normal boot on every path), tested against a simulated bootloader; embedded driver left as an integration point; (3) the pump application builds for `board-cup-v4` (`openpatch_core::cup_ctl` + `hal/cup.rs`, new `Hal::motor_capacity` deferral, nRF WDT, RGB UI, supervisor status link). `scripts/build.sh` builds the cup bootloader and app.
- **Needs hardware** (all `TODO(verify-on-hardware)`, list in `firmware-rs/docs/stubs.md` items 9-11): ACL PERM read-back / BusFault, ST AN2606/AN3155 facts (not readable here) and all flasher timeouts, every `CupCfg` timing, WDT vs. the DFU soft reset, RC LF clock with BLE. **Open:** supervisor challenge/response (a supervisor that needs it never permits), cup POST proofs (`Unsupported`), stuck dock hall check, supervisor image storage / minimum version. The bring-up binary now arms after `MCU_EN` (the supervisor refuses an arm with `MCU_EN` low).

## Cup pod housing vs main board (2026-11-20, electronics worktree, mechanics)
- Board review fixes applied in `op_cup.py` / `op_cup_asm.py` (both sizes PASS `check.py --variant v010 --drive cup --assembly`, H 8.5): USB-C opening moved east (x 18.8-28.2, centred x 23.5 / z 5.7 on the board mid-plane); cell shifted 1.5 mm east (x 9.37-40.87, lead end WEST, VERIFY on sample) for a wire channel x 7.5-9.4; board 3-point support at z 5.3 (2 ledges + west wall shelf) with 3 lid hold-down ribs; **board screwed down with 2 x M1.2 x 4 brass** (W 8.9/21.5 on a board tab, E 37.40/20.0 in the side_b leg); lane-2 motor saddle lip cut to z 5.2 (230 degree wrap kept); side button moved to the +Y lid wall (flex window, VERIFY stiffness). Spec §1a records the soldered motor + cell exception. All coordinates: `mechanical/V010-CUP.md` (board interface table) and `mech.json -> elec_interface`. `cup_packing.py` no longer counts the rim gaskets as contents (it reported 0 free area before).

## Take-up is a travel, converted per preset (2026-11-19, electronics worktree, firmware-rs)
- Fixed bug: `plunger_um_to_mu` used a global 74.63 mm^2 area, so the 0.33 mm take-up after a reversal was 350 steps on the cup pod instead of 499. Each `Preset` now carries `bore_area_x100` (cup 106.26 mm^2); `LOST_MOTION_TOTAL_UM` / `TAKEUP_UM_AFTER_REVERSAL` is a travel, `Preset::travel_um_to_steps` converts it exactly (rounded up), `PumpConfig::takeup_um` replaces `takeup_mu`. Applied after every assisted fill / draw. Golden vector `docs/vectors/wire-v1-scenarios.json` regenerated (one more cup prime retry); Swift golden count 40 -> 41. Open: the real cup backlash is still unmeasured.

## iOS / Trio kit drives the cup pod (2026-11-19, ios worktree)
- `OpenPatchKit` now runs the v0.1.0 cup pod end to end from Trio on the bench (water only): wire parity with `firmware-rs` by golden frames of a real cup pod (`docs/vectors/wire-v1-scenarios.json`) and a source-parsing parity suite, encrypted session wired with keychain-stored pairing secret, `LAST_SEQ` resync, DRIVE_CAL `0x26` accepted / unknown refused / preset shown, assisted pressure fill only (no draw), prime take-up retry, uncertain-delivery recovery from status + history, new alerts; 257 core + 80 kit tests green; loop + balance compare: `ios/BENCH-LOOP.md`, `ios/tools/bench_compare.py`. Not run against a real pod; open: firmware take-up volume uses the 74.6 mm^2 bore area (cup bore 106 mm^2), Trio has no pump-history export.

## v0.1.0 cup pod, layout A (2026-11-19, mechanical worktree)
- `generate.py --variant v010 --drive cup` / `check.py --variant v010 --drive cup`: transverse motor at the rear spanning both lanes, miter pair z16:z16 (2 gears), rod ends at gear B, cup plunger, tank (un-frozen for this variant: bore 20.5 x 5.5, fill septum underside + outlet in the front wall), dock at the right end of lane 1 (pocket 11.9 x 9.8, 3.5 mm slide, 301 FH U-clip, spring needle guard), reserved volumes for battery/board/USB-C. OP-100 47.96 x 34.6 x 8.5, OP-200 66.78 x 34.6 x 8.5 (bore 20.5 x 5.5; 45 / 52 mm and 32 mm width targets missed; cell = Ampul 301030, see mechanical/battery-selection.md). Details: `mechanical/V010-CUP.md`. Decision needed: re-freeze the CNC tank (`out/v010-cup/reservoir-cnc`), clip material (301 FH foil), Insight Flex measurements (all dock values TODO-MEASURE).

## MILESTONE 1 (2026-11-19, cloud session) — what changed since the handoff below

Done and verified (merged to `main`):
- **Parts & cost:** `docs/PARTS-LOCK.md` rows verified against live listings (nothing promoted to LOCKED), `docs/SHOPPING.md` (AliExpress-first ≤ 200 € build + detailed iteration list), `docs/05-cost-model.md`. Verdict: first bench pump (pod + controller) ≈ 230–300 € with all cuts, marginal pump 65–95 €; the integrated v0.1.0 pod removes the second board.
- **Spec:** §1d cost target, §7a diagnostics & hardware independence (incl. HW step budget HW-A, no service override for latched codes), §8a modular dock insert on a frozen pod interface, §6 DASH mode = clean-room only.
- **firmware-rs:** 371 host tests green (+28). TMAG5273 verified against TI SLYS045C — **real angle-decode bug fixed**, CRC/torn-read/ID checks. Draw mode on `board-bench-e73` with the new gate `VMOT = MCU_EN AND LATCH AND (DOCKED OR DIR_REVERSE)`; forward-while-undocked refused. Drive-feature guard. Occlusion setter (lower only), `Hal::motor_fault`, peak-current CSV column. Open: STSPIN220 MODE/DIR latch at STBY rise (electronics to confirm).
- **Protocol v1.1 §5.2 session key agreement** (`docs/04-protocol.md`): X25519 pairing secret + per-connection ephemeral X25519/HKDF, key confirmation; Rust (feature `key-agreement`, 364 tests) + Swift (167 tests, runs on Linux with Swift 6.0.3), shared vectors `docs/vectors/`. Kit/UI wiring still open.
- **Diagnostics design** `docs/06-diagnostics.md`: 150 codes, 32-bit structure, FRU + action, propagation, protocol additions, work packages WP-0…WP-8 (implementation in progress).
- **v0.1.0 integrated pod architecture** `docs/v010/ARCHITECTURE.md` (+ calc scripts): E73 module, 4-layer 0.8 mm board in a 22 mm tail, charge pads instead of Qi, 40 mAh cell, buzzer fits; OP-100 ≈ 66.9 × 32 × 8.5 mm. Spec changes proposed there are **not yet applied**.
- **Mechanical simulation suite** `mechanical/sim/` (`python3 mechanical/sim/run_all.py` → REPORT.md): 14 PASS / 9 WARN / 20 FAIL on the current CAD — thrust 3.2 N at 105 mA (< 5 N), carriage tongue too thin, lid touches reservoir, gear centre without backlash, dead volume 2.2 U, duckbill bypass, occlusion undelivered 2.5–5.2 U. Fixes handed to the mechanical owner; **gear ratio decision: drop 15:12, use 16:20 step-down if orderable, else 18:18**.
- **Licensing:** dual licence (`LICENSE.md`): CC BY-NC-SA 4.0 hardware/docs, PolyForm Noncommercial software, ios/ GPL-3.0, dock insert CERN-OHL-P-2.0; draft commercial Fair-Price licence (`COMMERCIAL-LICENSE.md`: price ≤ cost + 30 %, 5 % trial levy, sponsor recoupment + 20 % capped return), `CLA.md`, `CONTRIBUTING.md`. Needs legal review.
- **Tooling on Linux:** SolidCraft 0.44.1 (AppImage, `solidcraft-cli`), KiCad 10.0.8, Swift 6.0.3 all work in the cloud container (see `docs/SETUP.md`).

In progress (next milestones, each merged separately when green): mechanics (parallel-motor layout, sim fixes, modular dock insert, `check.py`), bench controller board (interlock incl. readbacks, over-current cut, DRC 0), diagnostics implementation (WP-0/1/4/5), virtual-pod simulator (`firmware-rs/openpatch-sim`), vendor-accurate component models (`mechanical/components/`), website redesign (engineering-notebook style, licence page, fault-code explorer), regulatory technical file (`regulatory/`), security programme (`security/`: threat model, formal handshake proof, fuzzing, supply chain).

## HANDOFF (2026-11-19) — previous handoff (partly superseded by milestone 1)

**Setup:** see `docs/SETUP.md` (all tools, macOS/Linux/Windows).

**Current architecture (decided):** Rev A = bench split (pod with mechanics + small pod sensor board, FFC to a ~40 × 50 mm bench controller board with nRF52840 module). Drive = **NFP-608-26.45 geared stepper + sleeve coupler + M1.6 leadscrew**, refill = **automatic draw mode** (motor reverses, duckbill check valve in the outlet). Reservoir = **frozen CNC polypropylene part** (spec §3a), septum/valve/needle in a separate end cap. Cannula = Accu-Chek Insight Flex, horizontal slide-on dock (dimensions not public → dock fit-test coupon). Firmware = **Rust** (`firmware-rs/`, Embassy). Two-pod system (48 h per pod). Tests with **water only** (never insulin or any drug; decision 2026-11-19), never a person.

**State at handoff (2026-11-19, agents stopped mid-task; everything is on `main`):**

> ⚠️ **Gear-ratio mismatch (being resolved in milestone 2: 16:20 or 18:18, firmware preset follows):** the last (unverified) CAD snapshot `mechanical/out/bench/OP-100_layout_annotated.png` uses a **z18 : z18** gear pair (1:1, centre 5.40, envelope 44.9 × 32.0 × 8.5 mm), while spec §4 and the firmware default feature `drive-nfp-608-26-45-g15-12` assume **15 : 12**. Pick one, update spec §4, `mechanical/parts.md` and the firmware build default (`drive-nfp-608-26-45-g1-1` for 18:18) together — a mismatch means a 25 % dosing error.


| Area | State | Verified | What the next agent must do |
|---|---|---|---|
| `firmware-rs/` | **Done** | 343 host tests incl. 32 differential tests vs C pass; builds for bench (E73), DK, syringe rig | Open items in `firmware-rs/docs/stubs.md`: session key agreement, TMAG5273 register map vs datasheet, DFU transport. Default drive feature: `drive-nfp-608-26-45-g15-12`. |
| `ios/`, `site/`, docs | Done | Swift 143 + 49 tests; site live on Pages | Update site numbers once mechanics/electronics are final. |
| `mechanical/` | **Interrupted** while switching from the coaxial layout (committed earlier in `1d2ebf5`, OP-100 69.2 × 27) back to **motor beside the reservoir + GHW 15:12 gear pair** (spec §4). The working-tree changes of that switch are committed as WIP, the last pipeline run did not finish. | Not verified (`check.py --variant bench` must be re-run) | Finish the parallel-motor layout (target OP-100 ≈ 42 × 27 × 8.5), run `python3 generate.py --variant bench && python3 check.py --variant bench`, regenerate `out/bench/fab/`, annotated top view, and report the new pod-board fields in `out/bench/OP-*.layout.json`. Frozen CNC reservoir (`reservoir_frozen`, `out/bench/fab/reservoir-cnc/`) must not change. |
| `electronics/bench/` | **Interrupted.** Controller board routed earlier (render in `fab/jlcpcb/controller/`), but **pending changes not applied/verified**: STSPIN220 current limit for the NFP motor, PicoBlade 4-pin motor header, SMA parts removed, silkscreen overlap cleanup, and the **new interlock MOT_ALLOW = MCU_EN AND TPL5010_LATCH AND (DOCKED OR DIR_REVERSE)**. Pod sensor board not built yet (waits for the final mechanical layout). | No DRC report for the current state | Apply the changes above, DRC 0 on the controller, build the pod sensor board from the final layout.json (TMAG5273 mandatory, dock hall, optional DRV5032 pair, FFC), export JLCPCB packages, `pin-assignment.md`, `ORDER.md`, `COST.md`; then an **independent layout review** (antenna keep-out on all layers, motor current loop, shunt Kelvin, decoupling, unbroken GND) and fix findings. Keep `firmware-rs` pin map in sync. |

**Next steps (in order):**
0. **Parts lock** (`docs/PARTS-LOCK.md`): place the sample order for all LOCK-AFTER-SAMPLE / CANDIDATE parts, measure, update the table + spec, then freeze CAD/PCB around them. Resolve the gear ratio (15:12 recommended) first.
1. Finish mechanics and electronics as described in the table above; get everything green: `check.py --variant bench`, KiCad DRC 0 for both bench boards, `cargo test --workspace`, `npm run build`.
2. Independent DFM review of the CNC reservoir drawings; independent PCB layout review; fix findings.
3. Write `SHOPPING.md`: one complete bench iteration (JLCPCB boards, JLC3DP prints, PCBWay CNC reservoir ×2 per size, NFP motors, M1.6 rod/nuts, magnets, duckbill valves, 30G needles, silicone, FFC, programmer) with links, qty, prices.
4. User: print the dock fit-test coupon first, test against a real Insight Flex head, enter the winning variant.
5. First order, bench tests per `docs/02-safety.md` §3; log real prices in `docs/05-cost-model.md`.
6. **CAD detailing pass** (only after the layout/dimensions are final): vendor-accurate motor model from the NFP drawing (pins, bosses, D-shaft), KiCad STEP of both boards with components, involute gear teeth from module/tooth count, cosmetic threads, fillets/chamfers/draft, properly shaped snap arms, lid lettering + fill-window scale, then photoreal SolidCraft path-traced renders (iso, exploded, section) for the website and docs. Current models are deliberately simplified envelopes for fit/interference checks.
7. Rev B: integrated pod (bare nRF54L15, HDI), motor with FPC tail (group buy), battery + Qi, no cables inside the pod (spec §1c).

## Goal

An open-source patch insulin pump ("OpenPatch"). It is detachable, plugs onto an Accu-Chek Insight Flex cannula and is held by Velcro. Further key points:
- Filling by syringe, inductive charging.
- Sizes: 70, 100 and 200 U.
- Build height ≤ 8.5 mm.
- Controlled from Trio, either through a dedicated kit or through DASH emulation.
- Cheap to build: **at least one working iteration ordered every month** (JLCPCB/JLC3DP primary, PCBWay secondary).
- Assembly **without a soldering iron**.
- Goal: smaller than anything on the market.

All dimensions and components are in [spec/design-parameters.md](../spec/design-parameters.md). That is the **single source of truth**.

## Status per subproject

| Area | Status | Verified | Open |
|---|---|---|---|
| Mechanics ([mechanical/](../mechanical/)) | **Bench pod (Rev A) done**: `generate.py --variant bench`, horizontal slide-on Insight Flex dock (needle at z 3.0, 2 PA12 snap arms), pod sensor board 15.5 × 25.9 mm (same for all sizes), FFC exit, fab package `out/bench/fab/` (~$31–41/iteration incl. dock fit-test coupon `out/fab/dock-coupon/`, 6 needle-free variants) | `check.py --variant bench`: OP-70/100/200 PASS, 35 bodies interference-checked | Insight Flex dimensions are not public (researched twice): fit-test coupon + mm-paper photos. Squeeze release not implemented (pull-off). Dock hall switches ~4 mm early with DRV5032FA → higher threshold part. **Integrated variant is parked until Rev B** (new dock collides with battery/PCB/RF keep-out; `check.py` default variant fails). |
| Electronics ([electronics/](../electronics/)) | KiCad 10 board generated from netlist + mechanical layout; ISP1807 footprint verified (vendor lib + DS1807 R19); WCSP parts swapped (BQ51013B VQFN, MCP73832 + LDO); dock Hall in interlock; TPL5010 2 s | DRC: **63 errors, routing ~81 %** | **NOT ORDERABLE**: 17.1 × 29 mm board does not route (see `electronics/fab/STATUS.md`); TMAG5273 only SOT-23-6; no real spring contact fits; 4L min 0.8 mm at JLC; ISP1807 consigned; ~$420/iteration. Firmware must follow the charger swap (no I2C charger) and the final dock pin. |
| Firmware ([firmware/](../firmware/)) | Portable C core + Zephyr/NCS v3.4.2 app for `openpatch_reva` and `nrf52840dk/nrf52840` (MCUboot, signed BLE DFU, NVS). Per-drive calibration (0.0261 U/step for 5:1, Kconfig, CRC-checked, reported in `GetStatus`). Two-pod: dock detection, 44/52 h wear timer, `SetPairing`/`Activate`/`Release`. | 173/173 host tests; `scripts/build.sh all` builds both targets | Open: app-layer AES-CCM, DASH mode, BQ25120A config, TMAG5273/STSPIN220 registers vs datasheet, Rev A `dock-gpios` pin placeholder, delivered-since-activation resets on reboot. Untested on hardware. |
| iOS/Trio ([ios/](../ios/)) | `OpenPatchKit` (LoopKit PumpManager) managing a pod pair A/B as one pump, swap flow (`PairSwapCoordinator`), wear/spare alerts; calibration read from the pod (refuses to dose if unknown) | 143 core tests + 49 kit tests (iOS simulator, LoopKit `f974241`) | No encryption; not tested against real hardware; HUD tile missing. Integration: `ios/INTEGRATION.md`. |
| Website ([site/](../site/)) | **Apple-style redesign live**: https://henryschwerdt.github.io/ai-insulin-pump/ — path-traced SolidCraft renders, scroll story, size comparison, disclaimer | Build ok, initial JS 2.2 kB gzip, viewer 144 kB on demand, screenshots 375/768/1440 light+dark | STL per size ~11 MB for the viewer (decimate later); exploded render has transparency artifacts; re-render via `site/scripts/render-product.sh` (~12 min). |

## Key decisions (with rationale)

1. **No custom ASIC.** Instead the **ISP1807** radio module (nRF52840, 8 × 8 × 1 mm, integrated antenna) for Rev A. An ASIC costs far more than 100 k€, and the antenna layout on the mini board would be the biggest risk. For Rev B the nRF54L15 as a bare chip is planned.
2. **Stadium reservoir 16 × 5 mm** instead of a cylinder, so that a build height of 8.5 mm becomes possible.
3. **Spindle next to the reservoir** with a carriage arm. Inline, the pump would be about twice as long.
4. **Qi coil Ø 17.6 mm.** With Ø 20 it would be 2.4 mm longer.
5. **Drive:** In Rev A a 5:1 geared stepper (0.0261 U per step, verified with encoder). In Rev B an **SMA ratchet drive** is planned (Omnipod principle, patent US6656159 expired). This makes the pump about 6–7 mm narrower and would be the smallest 200 U patch on the market. Refillability via a releasable pawl; the SMA wire is a wear part.
6. **No pressure-and-valve dosing**, because it flows out freely on a valve failure. Also **no piezo pump**, because it is not validated for insulin.
7. **Omnipod 5 is not emulated.** That would require signed P-256 transcripts and a key manager with App Attest. The DASH mode modeled on nightscout/ESP-Sim (GPL-3.0) is sufficient for Trio.
8. **CAD tools:** SolidCraft for 3D (CLI/MCP: `solidcraft-cli`), CADCraft for 2D (DXF/DWG; CADCraft cannot do 3D).
9. **Basal with 48 half-hour segments**, compatible with DASH.

## Decision log (user)

- 2026-11-27 (owner): **Cart A main board: order the 6-layer version** (`electronics/v010/cart/a/cart_a6.kicad_pcb`, JLC package
  `jlc-a6/` / `jlc-a6-dev/`), not the 4-layer one (small saving, In1 not a solid plane). **Keep the v2 form factor** (no wider v3 body).
- 2026-11-27 (owner): **Only cart variant A (original Accu-Chek Insight adapter) continues; variant B (printed bayonet cap + Luer needle) is
  parked.** B's routed board (`electronics/v010/cart/`), CAD (`op_cart.py` variant B) and order notes stay in the repo unchanged as the
  template for A's board flow (same chip set, interlock and scripts); no further work, orders or fixes for B unless the owner reopens it.
- 2026-11-19 (coordinator, cloud session): **Coaxial comparison model** (`generate.py/check.py --variant v010`, `mechanical/V010.md`). **Superseded for v0.1.0 by the owner's cup pod, layout A (`--drive cup`)**; it is kept only as a measured comparison. It has one coaxial rod, a closed wide bore of 25.7 × 4.7 mm with a 1.0 mm wall, the motor in the rear zone, no idler, a ring magnet with TMAG, USB-C in the rear wall, a clear lid on a flat gasket joint with 6 screws, and the fill septum on the underside (d3.2).
  - **Verified from a clean checkout:** `check.py --variant v010` PASS for both sizes. That covers fluid boundary, H14, one-rod, 54 bodies with no interference and 12 dock inserts. `--assembly` reports 0 blocking findings.
  - **Length targets missed:** OP-100 is **58.2 mm** against 45, OP-200 is **66.9 mm** against 54. The cause is the dry tail of the translating screw. All levers together reach about 49 / 58 mm. Compared with the cup pod (OP-100 47.96 / OP-200 66.78 × 34.6 mm), the coaxial model is 10 mm longer at OP-100, about equal at OP-200, but 2.6 mm narrower. The length-closure study was stopped in favour of the cup pod.
  - **Other open findings:** thrust margin 1.14 (target ≥ 2); the U/step firmware constant must be rescaled for the 116 mm² bore; the POWER board (572 mm²) does not fit the ~190 mm² pocket; the ring magnet is a custom part; the TMAG needs the A2 range plus a lookup calibration; the v010 dock inserts are not interchangeable with the bench inserts (z interface changed); cannula dome height still unmeasured.
- 2026-11-19: **v0.1.0 radio = Insight SiP ISP1807** (8 × 8 × 1, integrated certified antenna, consigned to JLC) on a MAIN board ≤ 400 mm²; button = small side-actuated tact switch on the POWER board edge (coordinator choice; a magnet tap near the TMAG would disturb the angle sensor). Partition per electronics/v010/MINIATURIZATION.md §11.
- 2026-11-19: **New hazards H14/H15** (docs/02-safety.md): manual septum injection while docked would bypass all limits → septum must be unreachable when docked (spec §3e); reverse while docked → interlock becomes `DOCKED XOR DIR_REVERSE`.
- 2026-11-19: **Only the integrated v0.1.0 pod is built** (spec §4c); the bench controller board is parked as a fallback/debug fixture (not ordered).
- 2026-11-19: **Drive = coaxial translating leadscrew + closed reservoir** (spec §3d); **OP-200 keeps 200 U at ≈ 54 mm** (user), OP-100 ≤ 45 mm via wider bore + compact front.
- 2026-11-19: **v0.1.0 safety chain uses a tiny independent supervisor MCU** (+ hardware over-current cut + two series switches; spec §7a) to reach ~300 mm² board area. Motor candidates for v0.1.0 in spec §4b (Zhaowei Ø3.4 geared stepper, samples first). The first v0.1.0 board (185 parts, 54 × 29 mm) did not route.
- 2026-11-19: **USB-C (waterproof) for charging + flashing; split boards allowed** (spec §2d); charge pads and cradle dropped.
- 2026-11-19: **v0.1.0 sizes: OP-100 and OP-200 only** (OP-70 dropped; spec §2c).
- 2026-11-19: **Size targets v0.1.0: OP-100 ≤ 45 mm, OP-200 ≤ 52 mm** incl. battery + electronics (spec §2b); first v0.1.0 CAD was 74 mm (OP-100) — rejected.
- 2026-11-19: **No check valve; Omnipod-style pressure fill** (spec §3c): syringe pushes through the septum while the motor retracts at a fixed rate; self-locking leadscrew prevents free flow; fluid module = clamp ring + septum + needle. Supersedes the automatic suction draw mode.
- 2026-11-19: **Transparent lid, no fill-window slot** (spec §2a): clear SLA lid with an engraved scale.
- 2026-11-19: **Independent design review** (`docs/REVIEW-2026-11-19.md`): top problems = seal friction budget, off-axis push lever, end cap not sealed to the reservoir, uncontrolled air path in draw mode, ~2.2 U lost motion at reversals, stick-slip basal accuracy, firmware current-sense scaling 3× wrong, TMAG angle plane, push-rod length, manufacturability/doc conflicts. All dispatched to the owners. **Before ordering the full pod: a ~20 € seal/leak/septum/lost-motion test-coupon order** settles the biggest unknowns.
- 2026-11-19: **Plunger coupling = central push rod, closed reservoir** (spec §3b). The side-slot coupling leaked (slot in front of the seal at a full reservoir). The user preferred unchanged dimensions via magnetic coupling, but the magnet simulation gives ~1.2 N vs ~7 N needed, so it was rejected; the user then left the choice open. Then the user required the same form factor: a same-envelope sealed drive (push band around the open end etc.) is being studied; push rod = fallback only. An independent full design review (docs/REVIEW-2026-11-19.md) checks every subsystem for whether it works as a pump.
- 2026-11-19: **Water only.** The pump must never be filled with insulin or any other drug, not even for bench tests into containers. Supersedes the earlier decision that allowed insulin bench tests into containers (commit 7c95570). Website gets a non-dismissable top banner on every page.
- 2026-11-19: **Goal v0.1.0 beta = integrated pod without the bench controller board**, parts ~98 % final before ordering, as much verification as possible in simulation (virtual pod, mechanical calcs, SPICE), then one order and bench tests only (still a test sample, never worn). The bench controller board stays as an optional test fixture.
- 2026-11-19: **Cost target ≤ 200 € all-in per complete pump, AliExpress-first** (spec §1d).
- 2026-11-19: **Hardware safety independent of software + component-level diagnostics**: discrete interlock, over-current cut, readbacks for every safety element, structured fault codes forwarded through every layer, Trio shows the faulty component and asks to replace it (`docs/06-diagnostics.md`, in progress).
- 2026-11-19: **Drive = geared stepper NFP-608-26.45 + sleeve coupler + leadscrew, refill = automatic draw mode** (app selects amount, motor retracts and draws insulin through the septum; duckbill check valve in the outlet). SMA ratchet and half-nut dropped for buildability.

- 2026-11-19: **Buildability beats minimal size**: builders are not watchmakers. If an off-the-shelf micro linear stepper actuator (motor + gearhead + leadscrew + slider, ideally FPC/ZIF) with a full drawing, ≥ 5 N and ≤ 0.03 U/step is found, it replaces the SMA ratchet (SMA stays a later option for minimal size). Research: `mechanical/linear-actuator-selection.md`.

- 2026-11-19: **Rev A = bench split** (pod sensor board + separate bench controller board, see spec §4a), because the integrated 17 × 29 mm board does not route.
- 2026-11-19: **Embedded firmware moves to Rust now** (Embassy on nRF52840, `firmware-rs/`). The C/Zephyr code in `firmware/` stays as the tested reference (173 tests) for differential testing until the Rust firmware passes the same bench tests; then it is retired. Unfinished C bench-target work is kept in `git stash` ("wip: stopped C bench-target agent").

- 2026-11-18: **Rev A = bench test sample only** (water tests, never on the body). Keep the size; battery ~17–26 mAh; no piezo (alarms via BLE/Trio only). Real buzzer + larger battery come in Rev B (SMA drive frees space).

## Next steps (in order)

1. Finish the KiCad layout: verify the ISP1807 footprint, routing, DRC 0 errors, Gerber/CPL/BOM in `electronics/pcbway/`, `ORDER.md`.
2. Finish mechanics Rev A: spring contacts, pressure ribs, `out/pcbway/`, `ASSEMBLY.md`.
3. Compile the firmware for `openpatch_reva` and `nrf52840dk/nrf52840` and test it on the DK.
4. **User:** measure the cannula with calipers (measurement sheet), then adapt the cannula pocket.
5. Bring costs to ≤ 500 € (3 instead of 5 boards, cheaper housings or motors) and then order.
6. Test bench: gravimetric delivery accuracy with water (see `docs/02-safety.md` §3).
7. Rev B: SMA ratchet drive, nRF54L15 as a bare chip, target 55 × 25 × 8.5 mm.

## How to continue (for a new Claude session)

- Read `CLAUDE.md` first, then this file, then `spec/design-parameters.md`.
- Run tests:
  - Firmware: `cmake -S firmware -B /tmp/fw && cmake --build /tmp/fw && ctest --test-dir /tmp/fw`
  - iOS: `cd ios/OpenPatchKit/OpenPatchCore && swift test`
  - Mechanics: `cd mechanical && python3 generate.py && python3 check.py`
  - Website: `cd site && npm ci && npm run build`
- After every unit of work, update this file and push.

- 2026-11-19 (user, design review): **v0.1.0 layout = two lanes.** Lane 1 in one row rear→front: transverse motor + right-angle gear → one rotating rod + cup plunger (concept B) → closed CNC tank → end cap (fill septum on the underside) → dock directly after the end cap (place-down pocket + 3–4 mm slide, 12 × 10 mm, U-clip like the original Insight connector, spring-steel clips). Lane 2 (+Y): battery, board, USB-C, piezo, button. Superseded: slot/carriage drive, second shaft, full-length dock tunnel, frozen dock interface.
- 2026-11-19 (user): size levers for the two-lane layout: **dock in lane 2 beside the end cap** (lane 1 ends at the end cap) and **wider/taller tank bore ≈ 22 × 5.5** (un-freezes the not-yet-ordered CNC reservoir) to hit OP-100 ≤ 45 mm / OP-200 ≤ 52 mm.
- 2026-11-19 (user): **no separate end cap** — fill septum (angled, from below) and side outlet + needle hub are integrated in the CNC tank front wall; plunger travels to the front wall (near-zero dead volume); dock = place-down pocket + 2 spring-steel clips. Lane 1 as wide as possible (tank bore ~24 × 5.5), lane 2 narrow. Target OP-100 ≈ 30–40 mm long.
- 2026-11-19 (user, confirmed sketch A — supersedes "dock in lane 2"): top view +X right, +Y up: **motor transverse at the far LEFT spanning both lanes** (nothing left of it); lane 1 (bottom) left→right: bevel pair (rod ends at gear B, magnet in gear B) → cup plunger → tank (septum under the front wall, outlet through the front wall) → **dock at the RIGHT END of lane 1 (bottom right)**; lane 2 (top, narrow): battery, board, piezo, button, USB-C.
- 2026-11-19 (firmware-rs): drive preset `nfp-608-26-45-cup-miter-1-1` (id 0x26, 840503125/119554 uU = 0.00703 U/step, bore 20.5 x 5.5 per CAD json) is the build.sh default for the cup pod; older presets kept for bench. `FillMode::Draw` (suction) is refused on it (no check valve), assisted pressure fill kept; tests in `openpatch-core/tests/preset_cup.rs`.
- 2026-11-19 (user): **motor locked = NFP-608-26.45-SGM** for the prototype (fits, 0.00703 U/step, ~8.6 N computed). Motor supply via 5 V boost + bulk cap (cell peak current), undervoltage lockout ~3.4 V; first bench test = thrust at 3.4 V and 5 V. Shorter Ø5 motor deferred.
- 2026-11-20 (user): **side-pressable button** with the case closed: side-actuated SMD tact switch at an outer board edge + thin flexing zone (≈ 0.4 mm, cut-out hinge) in the side wall, no hole; critical actions need a long press (emergency stop 3 s). Also: all electronics on the main board (SMD sounder on the board instead of the lid piezo); try to drop the TMAG rear strip by relocating the angle magnet; route on 6 layers, then shrink the board.
- 2026-11-20 (user): electronics path = **reduce the part count (≤ ~90), then hand/scripted routing**; fallback: routing guide for a manual KiCad finish (user or freelancer). The 132-part v4 board does not place/route at 528 mm² (see electronics/v010/cup/FIT-CHECK.md).
- 2026-11-20 (user): **dock hall sensor stays** (DRV5032FA, part of the HW cut path latch AND DOCKED; blocks motor reverse while docked). Main MCU → **HJSIP HJ-840** SiP (nRF52840, 6.2×7×1.0 mm, LCSC C50052094, JLC-stocked) replacing the consigned ISP1807; no consigned parts at all; sounder fitted (4×4×2 mm, board underside); no debug connector (bare SWD pads, USB DFU).
- 2026-11-20 (user): motor socket J1 dropped; motor lead plug cut, 4 wires soldered to pads at the board's west edge next to the motor (like the cell leads). Motor driver to be swapped STSPIN220 → DRV8835 (26.5 Ω coil, full steps, no chopper needed); part audit (PART-AUDIT.md) to remove legacy parts.
- 2026-11-20: **Buy list for the cup pod hardware** (2 pods + spares, carts AliExpress / GHW-Modellbau / Amazon.de / nfpshop): `docs/BUY-LIST.md`. Key finding: no m0.3 z16 miter pair exists; m0.3 z12 (OD 4.02, drawing read) or m0.4 z12 instead, CAD `cup.gears` must change; 12 further spec mismatches listed there (§6).
- 2026-11-20: handoff written: docs/HANDOFF-2026-11-20.md (current design + ordered open work). Branch merged into main.
- 2026-11-20 (cloud coordinator): **Independent netlist review of the 45-part cup board.** Verdict: the architecture is sound, but these fixes are needed before ordering. They have been passed to the board agent.
  - **C1:** R26 10 k → 6.8 k. The TPL5010 interval was 7.6 s instead of 2 s.
  - **C2:** U33 NAND → 74AUP1G86 XOR, so the hardware gate becomes `DOCKED XOR DIR_REVERSE` (spec §7, H15; the board implemented OR).
  - **C3:** add 4.7 µF on the HJ-840 REG0 3V3 rail and verify the load on the bench.
  - **M1:** U36 → 3-input AND including `MCU_EN`, plus a pull-down. This restores the CLAUDE.md rule "motor only with MCU enable AND watchdog" in hardware.
  - **M4/M5:** supervisor recovery pads and interlock test pads.
  - **M6:** capacitors rated 10 V.
  - **Minor:** I2C pull-ups, cell and motor polarity silkscreen, regenerated pin map, part audit and FMEA.
  - **Bench item:** measure the dock-hall margin at pre-slide and undocked positions.
- 2026-11-20: **Cup CAD on real BUY-LIST parts.**
  - m0.3 z12:z12 miter, so U/step is unchanged.
  - Nut AF 3.5 DIN 934, no thrust sleeve (gear B tapped on the rod), bonded bush, tube collar/bush/hub, flat silicone ring.
  - `elec_interface` unchanged.
  - OP-200 target in `cup_check` aligned to 54 mm.
  - Dropping the TMAG rear strip is not feasible: about 0.3 mT at the board (`mechanical/studies/cup_magnet_tmag.py`).
  - Clean checkout PASS. OP-100 47.96 / OP-200 66.78 × 34.6 × 8.5 mm.
  - Open: thrust margin 1.65 (< 2); steel rod behind the angle magnet (compare with brass on the bench); head washers do not fit (silicone dab); guard spring is not a catalogue part.
- 2026-11-20: **firmware-rs for the cup v4 board.** 845 host tests green; diag catalogue 154 codes, schema 3; Swift core 257 green.
  - DRV8835 full-step phase driver.
  - `board-cup-v4` pin map from `netlist_v4.py`.
  - VDDHDIV5 battery reading and REGOUT0 3.3 V.
  - Burst stepping; cell limits are placeholders until measured on the bench.
  - Occlusion by angle shortfall only (new warning 5-53-004).
  - New crate `openpatch-supervisor`: phase-edge step budget, permit/latch, mandatory POST vector (declared reverse with forward phases → permit drop), ROM-bootloader flashing only with the motor supply cut.
  - New crate `openpatch-boot-policy`: Ed25519 signed manifest v2, rollback counter in UICR.
  - LED state machine.
  - Open: port the pump application to the cup board, the STM32C0 platform shell, USB DFU glue.
- 2026-11-20: **SPICE of the corrected cup board** (`electronics/v010/cup/sim/REPORT.md`, `run_all.sh`).
  - **Passed:** enable logic 32/32 (docked XOR reverse now blocks docked + reverse in hardware), TPS2553 limit 0.552 A, FAULT → latch clear → cut in < 1 µs, TPL5010 timeout cut, 3V3 collapse cut, DRV8835 full step 0.18 A per coil.
  - **Model note:** the TI TPS61023 model is not physical in ngspice, so a labelled behavioural model is used.
  - **Hardware findings passed to the board agent:**
    - F1: 100 k pull-up on `DOCK_N`. Without it, an open hall joint enables forward motion undocked.
    - F3: second 10 µF on VBAT.
    - F5: 100 k pull-up on `SUP_NRST`.
    - F6: 100 nF at the DRV8835 VM pin.
    - F4: ILIM doc range 0.50–0.62 A.
  - **Firmware follow-ups:**
    - F2: loaded-VBAT abort below 2.8 V, and a 3.7 V rest threshold until the cell ESR is measured.
    - F7: STM32C011 BOR at its highest level, `SUP_PERMIT` held low for 10 ms after any reset.
- 2026-11-20: **Firmware SPICE follow-ups (F2/F3/F7).** 874 Rust tests, diag catalogue 155 codes / schema 4, Swift 257. New safety limits are tightenings only (spec §7):
  - no motor start below 3.7 V resting VBAT (interim until the cell ESR is measured);
  - stop a move when the loaded VBAT after the first step is below 2.8 V (new code `A-A0-004` CELL_SAG_UNDER_LOAD);
  - boost enable needs ≥ 3.4 V;
  - `SUP_PERMIT` is held low for ≥ 10 ms after any reset or brown-out;
  - BOR = highest is part of supervisor provisioning.
- 2026-11-20: **Remaining German translated and a language check added to CI.**
  - Translated: electronics README, cost doc, schematic and layout scripts with their regenerated BOM, netlist and reports; mechanical op_* comments and generated JSON.
  - New check `tools/check_language.py` with `tools/language-allowlist.txt`, run as the `language` job in security-ci.
  - Kept on purpose: iOS de.lproj, proper nouns, and the verbatim shop titles in BUY-LIST.
  - Temporary allowlist for `electronics/v010/**` and `firmware-rs/**` while the board work runs; no German was found there.
  - Known pre-existing issues: `mechanical/check.py` with default arguments raises `KeyError: 'purge'` (the cup and v010 variants are fine); `electronics/schematic/check_netlist.py` messages quote stale pins.
- 2026-11-20: **Cup board: hand placement and routing state (not orderable yet).** Owner decisions:
  - test pads on a break-off strip: SWD J10-J14 plus 6 interlock test points;
  - 4 SWD recovery pads under the finger;
  - two export variants, "dev" with the strip and "clean" without it;
  - stay with the nRF52840 and flash it once over SWD; JLC programming service as an option.
  - **Placement:** `electronics/v010/cup/manual_place.py` replaces the annealing placement. Every mechanical rule is checked on the library courtyards, including the USB through-hole slots. Pre-route DRC: 0 errors.
  - **Fixes:**
    - The antenna keep-out covered the HJ-840 feed pads. A7 and A8 are now bridged on F.Cu, which replaces the 0 ohm + 2 DNP pi network, so the circuit is unchanged.
    - Filled via in every used module pad (0.35/0.15, JLC POFV). Rows A/B and P0.00/P0.01 are not used. GPIOs are reassigned and `firmware-rs/openpatch-bench/src/board/cup_v4.rs` is updated; the cup bring-up firmware builds for thumbv7em.
    - Underside-capable packages, all in JLC stock: TPS2553DRVR (WSON-6; pinout checked in the TI datasheet: 1 OUT, 2 ILIM, 3 FAULT, 4 EN, 5 GND, 6 IN, pad GND), 2 x SN74AUP1G08DCKR, USBLC6-2P6, 2N7002W, 1N4148WS.
  - **Routing (Freerouting):**
    - 37 connections open, copper DRC clean.
    - Freerouting plateaus at 36-48 open and leaves the inner layers of the bridge unused.
    - An In4 3V3 plane made it worse (63 open).
    - A pre-routed D+ loop makes Freerouting hang.
  - **Open items:**
    - Route the 37 remaining connections: by hand in KiCad, or by a scripted bus of the 14 bridge nets on In2-In4.
    - DRV8835 has JLC stock 0: use JLC global sourcing, or HT8835A after a check.
    - Confirm the JLC via-in-pad and 0.15 mm drill pricing.
    - Regenerate the JLC dev/clean packages after routing.
    - Update FIRMWARE-PINMAP.md.
- 2026-11-24 (owner, after the 2:1 test print of the cup housing): **stadium USB-C opening, open-end dock, button cap, shell joint without a gap.** Mechanics only; `elec_interface` board outline, screws, supports and the SW1 position are unchanged. Both sizes PASS `check.py --variant v010 --drive cup --assembly` (OP-100 47.96 / OP-200 66.78 x 36.6 x 8.5).
  - **USB-C:** stadium opening 9.0 x 3.4 (R1.7 ends, x 19.0-28.0, z 4.0-7.4) with a 0.3 x 45 deg outer chamfer; stadium gasket recess and stadium silicone frame (inner 8.5 x 2.8, outer 10.6 x 5.0, 0.4 thick).
  - **Dock:** pocket open to the underside AND the +X end face (U-slot 9.8 x 4.4), the head slides in from the end like on the Insight pump; lintel above the opening, lead-in chamfers at the end and 0.4 mm chamfers on the bottom edges. The U-clip (its bridge blocked the end) became two 301 FH L-springs whose tabs sit in slots of two anchor blocks at the open end (arm 7.55 unchanged, 350 MPa). Slide 3.5, slide stop, needle + guard, dock hall (39.36, 11.75), roof z 4.4-4.9 under the board unchanged. Stencil DXF renamed `fab/stencil/dock_springs_301FH_0p10.dxf`; dock coupon rebuilt open-ended.
  - **Side button:** flex window + nub removed; printed button cap (new STL `OP-100_button_cap.stl`, stem d1.6, key recessed 0.2, flange bar inside) in a hole through the +Y LID wall at x 33.0 / z 6.35, O-ring 1.5 x 0.5 silicone in a d2.4 x 0.5 counterbore (20 % squeeze, BUY-LIST Z12, not yet sourced), stroke 0.30 to actuate. A d3.0 cap / ID 2.0 O-ring does not fit between the shell joint, the lid roof and the R1.8 top fillet.
  - **Shell joint (gap in the print):** cause = lid face designed 0.4 above the rim for the flat sheet gasket, and the lid roof resting on the corner posts (0.05 below the roof), so even without the gasket the lid stood 0.35 mm proud (0.7 mm at 2:1). Now the lid sits on the rim (hard stop, flush seam), seal = cast silicone ring 0.32 x 0.4 (Z4, STL `OP-xxx_lid_gasket.stl`) in a 0.45 x 0.45 rim groove, pressed by a 0.30 x 0.13 lid tongue: 20 % squeeze, 78 % fill. Post tops 0.1 below the roof, hold-down ribs 0.05 above the board. A bought 0.8-1.0 mm cord would need +2 mm width and length (no inside clearance at the walls): not taken.
  - Pre-order review inputs: (H8) the routed board puts the SW1 tip at y 35.65-35.77 / z ~6.7 against the agreed tip <= 35.35: the cap pad was extended to z 6.35-7.05 (cap axis 6.35, offset below the actuator), but **SW1 must move back 0.45 mm on the board (board y 82.30)**, the 0.9 mm wall has no room left for it (passed to the electronics side, OPEN); (M7) USB-C keep-out widened to x 18.8-28.2, y 26.6-35.7.
  - Open / VERIFY: SW1 move on the board (H8), SW1 body front face < y 35.2, thin spots (groove walls 0.225 / 0.175, 0.15 under the groove over the dock opening, 0.19 under the fillet behind the button counterbore: SLA only), seal-ring mould not designed, O-ring Z12 to source. The 2:1 print files in `mechanical/print/OP-100_x2/` are from the old geometry and were not regenerated.
- 2026-11-24: **"Cart" pump variant (branch `claude/insight-cart-pump-a5b548`, mechanics + research, cup files untouched).** A simpler tubed bench pump around an Accu-Chek Insight-class 1.6 ml glass cartridge and the original Insight Adapter & Tubing, NFP motor + spur pair m0.3 z12:z40 + translating M2 piston rod, Ampul 301030, USB-C, **cup main board unchanged**, same interlock with "adapter locked" on the DOCKED input. CAD `mechanical/op_cart.py` / `cart_gen.py` / `cart_check.py` (PASS), params `cart`, outputs `mechanical/out/v010-cart/`: **75.8 x 27.65 x 15.2 mm (82.3 with adapter) vs Insight 84 x 52 x 19** (42 % of its box volume). Research with sources: `docs/insight-research.md` (no cartridge / adapter drawings are public: all those dimensions are ESTIMATE, measure a sample first; empty cartridge candidate = YpsoPump Reservoir, fit UNVERIFIED; US9205190B2 covers a gear threaded on a piston rod, check before publishing hardware). Design note `mechanical/V010-CART.md`, buy list §7. Water only.
- 2026-11-24: **Cart pump: variants A and B + FDM fit-test kit (branch `claude/insight-cart-pump-a5b548`).** Owner decisions: reservoir = Insight cartridge in both variants; A = original Insight Adapter & Tubing, B = printed bayonet cap with a standard Luer-lock 27G needle + Luer tubing set (FlexLink); minimal design, FDM, no screws on top, sealed button, new board outline with the cup chip set. Research update (`docs/insight-research.md` §7): the cartridge is the ISO 13926-1 pen-cartridge format (1.6 ml row OD 10.95 / ID 9.25, neck 5.5, collar 7.15, h1 5.0 VERIFIED for the ISO rows; mapping to the Insight cartridge ESTIMATE). CAD: board now on top of lane 2 (60.0 x 10.6, over motor and cell), so lane 1 sets the length: **72.8 x 27.25 x 16.1 mm (A with adapter 79.3; Insight 84 x 52 x 19 VERIFIED)**; length = cartridge 38.8 + stroke 23.8 + drive / walls (telescopic screw would save about 10 mm). Both variants PASS `cart_check.py`. Printable STLs (laid flat, +0.2-0.3 fits, dummies, coupons): `mechanical/out/v010-cart/{coupons,A/print,B/print}/`; print + fit guide and the dimension table in `mechanical/V010-CART.md`; motor comparison and parts in BUY-LIST §7. Water only.
- 2026-11-24: **Cart pump A: flat Insight adapter (owner's photo).** The Insight Adapter & Tubing is a flat, elongated, domed body (about 40 x 12 x 9.5, ESTIMATE from the manual renders) with a short connector cylinder under one end; it lies flush along the pump's end face after a 90 deg turn. Variant A now has a 40 mm wide end face with a 1.0 mm adapter bed and the connector port: **A = 73.8 x 40.0 x 16.1 mm, 82.3 with the adapter seated** (Insight 84 x 52 x 19); B unchanged (72.8 x 27.25 x 16.1). New coupons `coupon_A_front_bore_*` (front-end slice with bed + port). Both PASS `cart_check.py`. Measure the adapter first: it sets A's width.
- 2026-11-24: **Cart pump A = Insight end cap (owner option A) after a thorough adapter research pass.** Roche design patents US D720,449 "Pump adapter" (8 views) and US D689,523 (pump end face without the adapter) + manual figures: the Insight Adapter & Tubing is the pump's 52 x 19 end cap (about 52 x 19 x 9.5), needle in the centre of a round nose (~13 OD) about 12.5 from one end, 2 lugs on the long axis, inserted at 90 deg and turned clockwise to the stop, key step ~2.8 on the tubing half, tubing out of the far end ~2 above the underside (all ESTIMATE, unscaled drawings; `docs/insight-research.md` §7.6). Variant A now shares one outer block with the adapter: **80.9 x 52 x 19 mm complete (Insight 84 x 52 x 19)**; the length floor (cartridge + stroke) is the same physics as the Insight's. B body 71.4 x 27.25 x 16.1. Drive shortened (slider through the rear rib, pusher 0.8). A coupons 12.9 / 13.3 / 13.7. Both PASS.
- 2026-11-24: **Cart pump: board outline, per-pump cost, order package.** One common cart board for A and B: 57.0 x 10.6 x 0.8 (cup chip set, 4 layers target), outline for electronics from `mechanical/cart_board.py` -> `mechanical/out/v010-cart/board/` (KiCad Edge.Cuts with the USB-C notch, keep-outs, interface JSON); routing open. Cost (`docs/CART-ORDER.md`): about 276 EUR for 1 pump, **82 EUR each at 5, 61 at 10, about 49 at 20**; the board (fixed JLC fees) dominates, mechanics 15-20 EUR; ~40 EUR needs 20-30 boards per order + basic-part swaps (+ optionally the GM12 motor). Cup pod for comparison about 160-170 EUR per pod at 5. Variant B bench set: Venofix A 25G (0.59 EUR) + male-male Luer coupler; B takes any standard Luer-lock set without CAD change (BUY-LIST §7a).
- 2026-11-24: **Cart pump B: realistic soft-cannula set.** Owner wants a Teflon-cannula set with adhesive + inserter and a standard Luer lock (not a butterfly). Best lead: Zhengzhou Phray "Luer lock insulin pump infusion set" (US$2.5, MOQ 50, ~EUR 4 delivered; listing now HTTP 410, all fields UNVERIFIED, bench water only) -> request paid samples and confirm a right-hand Luer (DANA-compatible sets may be left-hand). EU fallback: Accu-Chek FlexLink PZN 01022512 (~13.7 EUR, often out of stock) or mylife Orbit soft PZN 18031001 (16.40 EUR). Yili / Sunton leads are gravity IV sets. `docs/insight-research.md` §7.8, BUY-LIST K8 / K9.
- 2026-11-25: **Cart pump A: size + design pass (yoke drive, tapered pebble shell, own front board, renders).** A now drives through a rotating M2 screw **beside** the cartridge (z40 gear on its front end beside the barrel) and a printed yoke with a brass nut that pushes a d3 stem + pusher; only the yoke (2.5) sits behind the cartridge. **A = 78.1 x 52 x 19 mm complete (body 68.6 + adapter 9.5), was 80.9; Insight 84 x 52 x 19.** Honest limit: cartridge to the seat 39.8 + stroke 23.8 + yoke 2.5 + walls 2.5. The telescopic screw is rejected (it always needs a key or coupling spanning the stroke behind the plain rubber stopper). Shell: one closed line + arc outline (taper = two tangent R17.5 arcs), full 52 only in the front 38 mm (adapter end), +Y side tapers to 38 at the rear, rear corners R8, front R4, top / bottom edges R2, one parting line (cap lid 3.5 deep), screws only from below, USB-C + button recessed in the straight +Y wall. A has its own board outline **20.5 x 28.9** (1.32x the cup board area) over a crosswise cell; B keeps the 57.0 x 10.6 strip (`cart_board.py` writes both). Photoreal renders `docs/renders/cart/cart_A_{iso,iso_usb,top,exploded}.png` (`tools/render/cart_render.py`). A and B PASS `cart_check.py`; A print kit regenerated (new `print_yoke.stl`). Water only.
- 2026-11-25: **Cart pump B main board routed (6 layers, DRC 0 errors / 0 unconnected), JLC package ready** (`electronics/v010/cart/`, branch `claude/cart-board-route`). 57.0 x 10.6 x 0.8, cup chip set and interlock unchanged, netlist = cup netlist with the 2026-11-24 pre-order fixes minus the dock hall (adapter-lock hall on a pigtail, pads LK1-3). 4 layers did not route (every module net passes the 4.4 mm strip south of the USB-C), so 6 layers with filled vias in the HJ-840 and USB D- pads. Mechanics change: side button moved from board x 51.5 to 31.0 (it sat under the HJ-840), cart_check PASS A + B. HJ-840 pins re-assigned for the cart (I2C_SCL on C6 / P0.13); firmware feature `board-cart-v1` (`cart_v1.rs`, generated) builds. **JLC bottom-side CPL rule corrected** for the cart export: bottom = 180 - KiCad - delta (verified pad by pad, `verify_cpl.py`, and matches Bouni/kicad-jlcpcb-tools); the cup export's H3 rule (KiCad + delta) turns bottom parts at KiCad 0 / 180 deg by 180 deg (cup: BZ1, SW1 and others) -> **re-check the cup CPL before ordering**. Cost (live JLC, `electronics/v010/cart/COST.md`): board 70.5 / 45.2 / 32.5 EUR per pump at 5 / 10 / 20, pump about 101 / 69 / 52 EUR; STM32C011 (35) and HJ-840 (85) stock is low and shared with the cup order. Open: TMAG and lock-hall strips, variant A board (20.5 x 28.9), land-pattern checks as for the cup.
- 2026-11-25: **Cart pump A: twist-lock fit coupon matrix.** `mechanical/cart_lock_coupons.py` -> `mechanical/out/v010-cart/coupons/A_lock/`: 11 face-up slices (52 x 19 x 10) of the real A front end, ID = notch count on the base rim: 1 generous (all clearances +0.4), 2 nominal, 3 / 4 bore 12.9 / 13.7, 5 / 6 entry notches -10 / +10 deg, 7 notches +0.4 wide, 8 keyed notches 5 + 1.5 (patent reading), 9 groove 0.4 deeper, 10 counterbore d15.9 x 1.5, 11 key pocket +0.4; `A_lock_bed.stl` (all 11, 119 x 168, fits 280 x 240). README explains the receiver (bore, notches, groove = axial hold, key step = rotation stop, no seal) and lists which reference views set which dimension (lug height / thickness / depth have no source at all). Optional `receiver.cbore_d` / `entry_w` added (unset in the design). Water only.
- 2026-11-25: **Cart pump A: lock rebuilt from the owner's real adapter (3 photos).** The Insight adapter has a flat underside with a protruding **cup** (OD ~10.3, ~4.7 proud) whose **rim lips** are the bayonet lugs, a white seal ring (~13.5), a raised far half beyond an arc r ~24 and a hook latch; it goes on at 90 deg and turns 90 deg down to flush. Our A receiver is now a cup socket (`receiver.type = cup_bayonet`): 2 retaining tabs (10.7) with entry gaps at +-Y, a lip ring (11.6) under them, flat seal face, a 2.3 face recess outside r 23.7 and 2 latch catch notches. The old lug / groove / key-step model (patent reading) is replaced; `docs/insight-research.md` §7.9. A_lock coupons rebuilt: 12 variants (tabs 10.4 / 11.3, cup length +-0.5, lip ring 12.2, entry gaps turned 90 deg, wider gaps, catch r 22.5 / 25.5, deeper recess, generous); README lists the 10 caliper measurements. Open conflict: the cartridge barrel (10.95) does not pass the 10.7 tabs (load from the top unless the real cup is >= 11.0). A and B PASS `cart_check.py`. Water only.
- 2026-11-25: **Cart pump A: receiver rebuilt on the ORIGINAL Insight pump's end face (owner photos, pump + adapter).** The original's bore has 2 windows and retaining tabs wide enough for the cartridge to pass (tabs now 11.3, undercut 12.5, cup lip ~11.9), a shallow seal seat (14.6 x 0.5), a curved rim at r ~12 with the face lower beyond it (recess 2.5 outside r 12) and a spring steel ball detent ~10 from the bore that drops into one of the adapter's 2 underside holes (our face: 2 pockets for a 2 mm ball). The cartridge-loading conflict of the previous model is gone. A_lock coupons rebuilt: 15 variants (generous, nominal, tabs 11.0 / 11.6, undercut 12.0 / 13.0 and +-0.5 in height, windows +-20 deg and keyed 110 / 50, ball pockets far / near, rim r 13, recess 0.8 deeper); README lists the 10 caliper measurements and asks for a square top-down photo with a ruler. `docs/insight-research.md` §7.10. A and B PASS `cart_check.py`. Water only.
- 2026-11-25: **Cart pump A: wide twist-lock coupon matrix (no measuring tools on the owner's side).** Nominal from 7 photos of the original pump (incl. a close-up into the bore and the adapter mid-turn: pivot on the bore, swings down over the battery side) + 3 of the adapter, scaled from the 52 x 19 end face / 19 adapter width / 10.95 cartridge; ball detent nominal now 9.0 along / 4.5 across. 25 coupons (8 mm deep): generous, nominal, tabs and undercut +-0.4 / +-0.8, undercut height +-0.5, windows +-10 / +-20 deg, +0.5 wide, keyed, ball pockets +-1 along / across, rim r 11 / 13, recess +0.8; `A_lock_bed.stl` (all, 219 x 168) and `A_lock_bed_first.stl` (IDs 1-9). README: how to judge the fit (goes in at 90 deg, turns, flush, holds, wobble, click). A PASS `cart_check.py`. Water only.
- 2026-11-25: **Cart pump A: round 3 of the adapter lock = keyed lug bayonet with stops.** Owner: the adapter cup has 2 outward hook lugs on its long axis (keyed ~5.1 / ~3.1, ~0.5 radial, ~1.4 tall); the pump rim has 2 matching windows (lugs drop in with the adapter at 90 deg), an undercut behind the rim and an end stop at flush. Receiver rebuilt: rim 10.7, windows 5.6 / 3.6 at +-Z, 2 undercut pockets d11.7 (3.1 to 4.9 deep) running 90 deg clockwise to a stop face, optional snap bump. 25 coupons (window width / angle, undercut diameter / height, rim ID, stop 80 / 100, snap bump, keying mirrored / unkeyed, lug height, ball, rim radius, recess, generous); `A_lock_bed.stl` + `A_lock_bed_first.stl`. A PASS `cart_check.py`. Water only.
- 2026-11-25: **Cart pump A lock coupons, first plate reworked (review by the coordinating session):** entry (window) angle varies with the stop kept at flush: 70 / 80 / 90 / 105 / 120 deg (mid-turn photo ~60-70 deg, manual 90 / 120 marks); first plate IDs 1-10 = generous, nominal (keyed windows across the thickness at 90 deg), entry 70 / 80 / 105 / 120, windows +0.2 / +0.5, undercut height -0.3 / +0.3; 25 coupons in all (bed 244 x 168). Water only.
