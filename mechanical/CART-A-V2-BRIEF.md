> TEST ONLY - NOT FOR HUMAN USE (see ../DISCLAIMER.md). Bench only, **water only**: never insulin or any other drug, never on a person.

# Cart pump A, v2: design brief (2026-11-27; owner go for the package study the same day)

v1 (the current `op_cart.py` A: 70.86 x 49 x 19 box, cap lid, 1 mm pins and fins, head on two screws in thin bosses) is rejected by the
owner: too big, not clean, fragile inside. v2 starts from this brief: every part and function is listed here first, then the package,
then the form, then CAD. Nothing goes into CAD that is not on this list; nothing on this list may be left out of a concept drawing.

## 1. Must contain (functions and parts)
| # | Item | Interface / note |
|---|---|---|
| 1 | Cartridge 1.6 ml ISO 13926-1 (OD 10.95, 43 long, stopper 8) | inserted through the head bore; water only |
| 2 | Original Insight Adapter & Tubing = front end cap | 49 x 19 face; bayonet, 90 deg clockwise; needle into the septum; tubing leaves the far end |
| 3 | Head (tested lock face, KOPF9) | bore, bayonet, lock pocket, seal groove; stays exactly as tested |
| 4 | Adapter-locked detection | 2 mm steel ball in the head + 2 mm pin + side-actuated detector switch (NO, closed = locked, pull-up = fail-safe); ball at y 37.5, z 7.1 (fixed by the adapter's hook block) |
| 5 | Drive | NFP-608 gearmotor (d6 x 16.1), pinion z12 m0.3, gear z40 with the M2 nut, M2 x 0.4 screw, push stem + pusher on the stopper, anti-rotation, washers; stroke 23.7; thrust >= 1.8x need |
| 6 | Angle sensor | magnet d2 x 1 on the pinion face + TMAG5273 |
| 7 | Main board (592 mm2 today) | STM32C011, HJ-840 radio (antenna end at a board edge, away from water and motor), watchdog, supervisor, 2x DRV8838, boost, charger |
| 8 | User interface | USB-C (charge + data), side button SW1, **RGB LED (needs a window / light pipe)**, **sounder BZ1 (needs a sound port)** |
| 9 | Cell | Ampul 301030 LiPo 31.5 x 10.6 x 3.2 (on hand); connected without soldering (connector or spring contacts) |
| 10 | Hardware interlock | motor only with MCU enable AND watchdog AND supervisor AND (LOCKED XOR reverse); unchanged |

## 2. Requirements
| # | Requirement | Source |
|---|---|---|
| R1 | **Clearly smaller than the Accu-Chek Insight** (84 x 52 x 19, 83 ml, user manual App. A) | owner 2026-11-27 |
| R2 | Looks like a designed product, inside and outside: one clean form, the head flows into the body, few seams, no screws on the top face | owner 2026-11-27 |
| R3 | Head and housing seamless where they meet; the head shape is carried into the body | owner 2026-11-26 |
| R4 | Nothing fragile: no free-standing pins or fins; walls and ribs >= 1.6 (FDM 0.4 nozzle); bosses tied into walls | owner 2026-11-27 |
| R5 | Shake-proof: every part held by geometry when the case is closed (no tape-only, no friction-only) | owner 2026-11-26 |
| R6 | Head held robustly (no screws into thin bosses) | owner 2026-11-27 |
| R7 | **Cartridge chamber closed off** from the motor and the electronics (dirt, water from a leak) | owner 2026-11-27 |
| R8 | Simple drive, as few parts as possible | owner 2026-11-27 |
| R9 | USB-C opening in the connector's own shape (stadium), not a rectangle | owner 2026-11-27 |
| R10 | Stack where it helps: drive low, board above, ports at the surface | owner 2026-11-27 (proposal) |
| R11 | Assembly without a soldering iron (spec 1a) | CLAUDE.md |
| R12 | Printable on the Sovol SV01 Pro; visible faces on the bed or vertical, no supports on visible faces | owner |
| R13 | Cartridge change through the head without opening the case; the case opens for service only | v1 |
| R14 | No text or logo on the housing (the warnings live in the docs; no labelling rule applies to the bench device) | owner 2026-11-27 |

## 3. What physics fixes (honest limits)
- **Face**: the adapter sits flush on the head, so the front is 49 x 19 with the cartridge axis 8.74 above the bottom and 11.46 from the
  near side. This is the largest section of the pump.
- **Length**: cartridge 43 (seat to rear end) + stroke 23.7 + drive behind the cartridge = 70.9 body, **80.4 with the adapter** (Insight 84).
  With one screw in line (no yoke, B drive) the cartridge moves back 4.4 mm: 75.3 body, **84.8 with the adapter = as long as the Insight**.
  The yoke drive is one screw + one plain push stem (not two screws); it buys those 4.4 mm.
- **Motor upright** does not fit: gearmotor 16.1 + gear > the inside height (14.6 at most in a 19 body, less in a slimmer one). Lying beside
  the screw it uses the space behind the cartridge that the stem needs anyway at FULL.
- So the bounding box cannot shrink much below 80 x 49 x 19. **R1 is met by volume**: only the head needs 49 x 19; the body behind it can be
  about 37 x 15.6 (gear 12.6 + walls sets the height, drive + stack set the width): roughly **49 ml vs 83 ml (-40 %)**.

## 4. Architecture for the package study (to confirm with the owner)
- Body slimmer than the head; the body flares into the head over the last ~10 mm (the head is the pump's "face").
- **Cartridge chamber** = a closed tube from the head back to a rear bulkhead; the stem passes the bulkhead through a wiper; the chamber
  vents through the adapter (Insight adapter vent, VERIFY) or a labyrinth.
- **Drive bay** behind and beside the chamber: screw, gear, motor parallel to the screw, magnet + TMAG.
- **Electronics bay** beside the chamber, closed: cell at the bottom, board above it (the antenna, LED and button sit right under the top
  face; a cell above the board would shield the antenna).
- Ports: button + LED window on the top face; USB-C at the rear end face (cable does not stand up) unless the owner wants it on top.
- Seam at the cartridge axis (z 8.74): each half carries half saddles; head captured by a collar in a groove; 4 countersunk M2 from below
  into hex nuts; USB-C stadium opening; sounder port on the bottom.
- Lock switch: on a board tongue or a small switch carrier at the pin line (y 37.5, z 7.1), inside the flare.

## 5. Next steps
1. Owner confirms section 4.
2. Package study in CAD: all parts of section 1 placed, collision-free, with the bays and bulkheads; numbers for L x W x H and volume.
3. Form: loft from the head section to the body section, one seam, details (R9, LED, sounder, label); product renders (Blender) from 3 views.
4. Only then: detailed CAD, check, print files.

## 6. Package study result (2026-11-27, `cart_a_v2/package.py`, report `../out/cart_a_v2/package_report.json`)
- Body section 38 x 16.6 (motor edge 36.4 + wall; gear tip 15.04 + wall) with the head's corner shapes, flaring into the 49 x 19 head from
  x 48 (smoothstep, tangent at both ends), rear end rounded R5. Seam at z 8.74.
- Cartridge chamber: partition y 17.25-18.85 from the rear seal ring (x 27.56-28.56, d11.25 around the barrel) to the head. The barrel's open
  rear end and the stem stay in the drive bay; dirt and water from the head side stay in the chamber.
- Drive (v1 yoke drive, screw lane at y 25.6, motor at y 33.4): screw shortened to end inside rib_f (x 32.0).
- Electronics bay beside the chamber: board 29.2 x 17.0, **pcb z 8.34-9.14 so the mid-mount USB-C sits centred ON the seam** (owner
  2026-11-27: a closed opening below the seam left only 0.2-0.7 mm to the parting line; now each half carries half the stadium, no thin
  bridge, and the opening lies fully on the flat far wall). Tongue to the lock switch, switch on the tongue underside (actuator ~7.7,
  the d2 pin at 7.07 covers it). TMAG5273 on the board top at its rear edge (off-axis to the pinion magnet: no separate strip). Cell above
  the board (y 23.8-34.4, z 11.1-14.3, foam pad), clear of the top head boss. SW1 + plunger (x 46.5) and LED + light pipe (x 39.0) on
  the flat top at y 21.5, beside the cell: 3.6 mm wall between the holes (owner 2026-11-27: the first spacing left 0.1 mm). Sounder on
  the board underside, slots in the floor.
- Chamber rear seal wall follows the cavity section (a plain box poked out through the rounded bottom edge in the first render).
- Head fixing: 2 axial M2 through the head face (hidden under the adapter) into bosses of the bottom half (y 21.46, z 3.24) and the top
  half (z 14.04, moved up 0.8 to clear the cell) + the collar in the groove; rear end by non-flexing hooks. No screw visible on the case.
- Check: all parts fit the cavity with 0.2 clearance at FULL and EMPTY; no collisions (intended contacts excluded).
- **Size (with the rear stop ring, below): 81.4 x 49 x 19 with the adapter; envelope 55.9 ml vs the Insight box 83 ml: -33 %.**
- Renders: `cart_a_v2/renders/v2_hero_front.png`, `v2_hero_rear.png`, `v2_xray.png`, `v2_top.png` (Insight footprint in orange),
  `v2_usb.png` (USB-C on the seam).

## 7. Rear stop + review (2026-11-27)
**Rear stop (owner: the cartridge must not slide back further than intended).** Before, only the pusher (via the stopper) held the
cartridge from behind, so pushing a cartridge in would have pushed its stopper. Now a ring wall closes the chamber behind the barrel
(x 27.56-28.56): the barrel's rear end face (r 4.63-5.48) rests on it, only d8.9 stays open for the pusher (d8.4) and the stem. With the
cartridge on the ring its cap face is 0.3 below the head face, exactly the adapter seat of the tested lock. Cost: everything from the
cartridge forward moves +1.0 (yoke travel unchanged, stem 1.0 longer): 81.4 mm with the adapter, full 1.59 ml kept.

**Mechanical / technical review of the package (what holds, what is open):**
- Force path OK: pusher -> stopper -> barrel -> cap -> adapter cup -> bayonet -> head -> 2 axial M2 + collar -> shells; screw thrust ->
  gear washers -> ribs -> shells. Thrust 33 N vs 18.1 N needed (1.83x, v1 drive unchanged). Stem d2 x 24.5 steel: Euler ~2.6 kN.
- M2 x 0.4 screw is self-locking: pressure cannot push the stopper back; the rod only moves under power, behind the interlock.
- Insertion: adapter off (unlocked) -> reverse allowed -> rod home -> cartridge in until it sits on the ring -> adapter on, 90 deg ->
  lock switch closes -> forward allowed -> firmware advances to stopper contact -> prime. Consistent with LOCKED XOR reverse.
- Yoke: the thrust line (stem) is 14.2 mm off the screw axis, ~470 N mm tilting moment at stall. Long rails are impossible (the yoke
  may be at most 2.4 mm long: free length 26.1 minus the stroke 23.7), so as in v1 the yoke is guided by the nut on the screw and the
  stem, whose pusher runs in the glass (lateral load there ~3-6 N, a little extra friction). Price of the 4.4 mm shorter yoke drive.
- Board sits in the parting plane (pcb z 8.34-9.14 around the seam 8.74): clamped between ledges of both halves; its near edge must
  bear on a ledge step at the partition so the USB-C plug force has a stop (detail CAD).
- **Open: antenna.** The cell lies over the board; the HJ-840 antenna end needs >= 3 mm from the pouch (metal laminate), away from the
  water and the motor: give the board a wing into the flare (about x 54-59, y 36.3-39.8) for the antenna end. Electronics to confirm.
- **Open: no soldering (spec 1a).** Cell with a JST-SH lead to a board connector; motor: pre-wired with a connector or spring contacts
  (also open in v1).
- Tolerance: the stop is rigid; the cartridge length tolerance is taken by the adapter's seal on the cap (as on the Insight). A 0.5
  TPU washer on the ring would need the ring 0.5 further back (yoke gap is only 0.3): not planned.
- Option: a small drain at the front of the chamber floor so leak water leaves instead of standing in the chamber.

## 8. Print parts (2026-11-27, `cart_a_v2/shells.py`, report `../out/cart_a_v2/print/shells_report.json`)
Owner: build the print parts, **no text on the housing**. Changes from the package study for printing:
- **Flat top at 19** (the head height): the top half prints roof-down without supports; a rising top in the flare would have needed
  supports on the visible face. The flare stays in plan only. Envelope 61.1 ml (-26 % vs the Insight box).
- Body built from three pieces (rear dome loft, exact prism, flare loft): one loft through all stations waved by up to 2 mm.
- Seam at z 8.74 with a lap joint: the bottom half's inner 0.6 of the wall rises 0.8 above the seam into a groove of the top half.
- Inside, all split at the seam into half-saddles: rear bulkhead (cartridge stop ring d8.9, screw thrust face, motor front seat, wire
  notch), chamber partition, 3 cartridge saddles, rib_f (screw front, magnet window), 2 motor saddles, motor rear stop with 45 deg
  gussets, board edge stop. Bottom only: board ledges (part-free edge strips 19.35-20.35 / 35.3-36.3 on the board), board front and
  rear stops, rear catch bars. Top only: board clamp strips, cell pocket + 2 pressing ribs, plunger guide, light pipe guide, rear hooks
  (plates from the roof). Head: lip ring into the KOPF9 rear groove + 2 bosses for the KOPF9 screws (21.46 / 3.24 and 13.24).
- Ports: USB-C stadium on the seam, button d5.6 + plunger (collar under its guide), LED light pipe hole d2.2, 3 sounder slots.
- Check: every part (FULL and EMPTY, incl. the real yoke and pusher) against both halves: no collisions; every part one valid solid.
- Print files (`mechanical/print/cart_A/`, skirt only, no brim, no supports): **ALLES2.gcode** = everything for one assembly test on
  one bed (3 h 31, `cart_a_v2/bed_all.py`, packed into 127 x 112 around the bed centre for short travel, owner): both halves, KOPF9, yoke, pusher, button plunger + printed stand-ins for the board (plate,
  tongue, USB-C, SW1, LED, TMAG, lock switch, 6 print feet in the bottom parts zone), the motor (body, boss, shaft, pinion, magnet),
  the gear, the screw rod, stem, light pipe and lock pin (d2, flat bottom) and 2 M2 nuts (owner: M2 x 0.4 cannot be printed as a thread
  with a 0.4 nozzle, plain d2 rods test the fit). Single plates: **BODEN2** (1 h 06), **DECKEL2** (1 h 24), **KLEIN2** (11 min) +
  **KOPF9**. The profile's default tree supports are switched off: the parts are designed to print without them.
- Bought / cut parts: M2 threaded rod 31.4 (screw, 0.6-32.0), d2 steel rod 26.9 (stem, press fit into yoke and pusher), M2 hex nut
  (in the yoke pocket), gear z40 + pinion z12 (m0.3) + 2 washers, NFP-608 gearmotor, Ampul 301030 cell + 1 mm foam pad, 2 x M2
  countersunk (head, as KOPF9), clear 1.75 filament or d2 acrylic rod 9 mm (light pipe), 2 mm steel ball + 2 mm pin (lock, as v1).
- Assembly: drive (screw with gear + washers, yoke + stem + pusher, motor) into the bottom half's saddles, board onto its ledges, cell
  + foam into the top half's pocket, plunger + light pipe into their guides; hook the top half in at the rear and swing it down; head on
  (lip into its groove), 2 screws through the face; cartridge in through the head, adapter on.

## 9. Board interface for the electronics (2026-11-27, `cart_a_v2/board_interface.py` -> `../out/cart_a_v2/board_A_interface.json`)
Main rect x 32.6-62.8 / y 19.35-36.3 (pcb z 8.34-9.14, centred on the seam) + tongue x 59.0-63.96 / y 34.5-39.96 (lock switch on its
underside) + an optional antenna wing toward the flared far wall (x 52-59, far edge 37.4-43.8). Part-free strips on both faces along the
partition (y 19.35-20.35) and the far edge (y 35.3-36.3, not at the USB-C x 35-45). Heights: top 1.46 (cell above on foam), bottom 6.84
(floor), 2.8 over the bottom head boss. Fixed: USB-C mid-mount at x 40 (front face y 36.8, centre on the seam), SW1 (46.5, 22.05) and
LED (39.0, 22.05) on top, TMAG5273 on top at x 32.8-34.8 / y 32.4-34.4, sounder underside at (57, 26). **No soldering:** the 4-wire
stepper and the cell plug into JST-SH connectors on the BOTTOM face (too tall for the 1.46 mm top zone): motor leads along the floor
through notches (z 1-5.2, y 34-37.5) in the motor saddles, the rear bulkhead and rib_f to the board's rear-far corner; the cell lead
drops past the board's front edge (gap x 62.9-65.2, y 22-34.5). Print files regenerated with the floor notches (the ALLES2 copy on the
SD card from before has the old notches at z 12.5-15.5: irrelevant for the fit test).

## 10. Real part dimensions (2026-11-27)
NFP-608 drawing: shaft d2.0 with a flat, 2.5 long, front boss d3.5 x 0.8; leads 200 mm with a 1.25 mm pitch connector (board: 4-pin
1.25 mm header on the bottom). Market m0.3 z12 pinions are 4 mm long: pinion x 28.66-32.66, magnet in its front bore, rib_f window d4.8,
rear bulkhead boss hole d3.8, board notch x 32.6-33.0 / y 31.0-36.3, TMAG x 33.2-35.2, far ledge / clamp from x 33.0. Shopping list with
live prices: `docs/CART-ORDER.md` (section "Cart A v2: mechanical order").

## 11. v2.1 after the first fit print (2026-11-27, owner print of ALLES2 + KOPF9)
Owner feedback: the shells fit together, but the head did not go on, one head screw hole sat "behind the rim", the two sides of the
shell printed differently, the head printed worse on the crowded bed. Owner decision: keep the v2 form factor, order the 6-layer board.

What was wrong (measured in CAD):
- **Joint**: the ring (1.15..2.25) sat in KOPF9's groove (0.95..2.45) with only 0.2 mm per side; the groove mouth printed on the bed
  (first layer squeezed with Z_ADJUST -0.15). The earlier package check never tested the head (the KOPF9 STEP gave a bogus boolean).
- **Lower head screw** (z 3.24) ran 0.01 mm past the ring top (z 2.25).
- **Sides**: the section copied the adapter outline (bottom corners 5.8 x 5.1 near, a long 4.3 x 7.9 sweep far): the far bottom edge
  was a shallow overhang (twice the near side's area) and the slicer's "sharpest corner" seam sat on one side only.
- **Seam lap**: only 0.5 mm of outer wall left on the top half at the seam.

v2.1 changes:
- **Body section mirror-symmetric** (`package.SYM_SHAPE`: bottom corners 5.0 x 6.0, top corners 2.8 x 3.8, near = far); it blends into
  the adapter outline over the flare (x 49 -> joint, `morph_w`), so the head stays flush. Plan view and size unchanged
  (81.36 x 49 x 19 with the adapter, envelope 61.8 ml, -26 % vs the Insight box).
- **45 deg print facets** where every corner meets its top / bottom face, and at the rear end (`dome_stations`): no outer overhang
  steeper than 45 deg on either half, both sides equal (`shells_report.json` `overhang_outer_mm2`: 0 / 0 / 0 / 0).
- **Butt seam** with the full 1.2 wall on both halves and a 0.3 x 0.5 shadow groove on the seam line (no thin lap).
- **Head KOPF10** (`cart_a_v2/head.py`, built from make_face.face(), lock face untouched): faceted outline (flush with the shells),
  groove 0.85..2.55 x 2.0 with a 0.3 mouth step (0.3 mm play per side), lower screw at module Y -4.5 (pump z 4.24, 1.0 clear of the
  ring); the shells' ring sticks out 1.0 (was 1.8) with a stepped 0.4 lead-in.
- **No supports, checked**: every print STL was scanned for faces steeper than 45 deg; fixed: ring protrusion (free overhang at its
  bed-side segments), floating board front stop (now stands on the head boss), top board clamps (45 deg gussets to the partition /
  far wall). What is left prints without support: ledges <= 1.4 mm (rear catch bars, hook noses, ring), bridges <= 3.5 mm (lead
  notches, head groove roof 1.7 like KOPF9's 1.5); only the board stand-in bridges its feet (fit dummy). Checked as a real solid against both halves and every part: 0 overlap, ring keeps
  >= 0.25 mm play everywhere.
- **Routed 6-layer board** in the package (outline from `board_outline_a.json`, USB-C x 42, HJ-840, J2 + plug, J3, SPVS410100 lock
  switch, pin tip 64.48 locked): far bottom ledges x 33-35 / 48.2-58, far top clamps x 33-35 / 48.2-53.9; all checks pass.
- **Printing**: halves and head on their own beds (the crowded bed printed worse), rear end toward the bed's back with seam
  "back" (seam on the rear rounding), initial-layer horizontal expansion -0.15 (keeps grooves and holes open): `print/cart_A/`
  BODEN3 (1 h 07), DECKEL3 (1 h 24), KOPF10 (0 h 33), KLEIN3 (0 h 29: yoke, pusher, plunger, light pipe + stand-ins; the board
  stand-in is the routed board, printed upside down on feet).
- Open: the lock switch margins (0.17 mm before ON with the ball free, 0.20 past ON locked) are below FDM tolerance; bench-tune the
  pin length and verify the reading in both states before relying on it.

## 12. v2.2: lock face in the halves, screwed closed (2026-11-28, owner print of v2.1)
Owner feedback on v2.1: the head is never seamless and does not sit well (the one thing that stands out), closing with two rear hooks
feels insecure, no tongue and groove between the halves. Cartridge fit confirmed. Owner decision: integrate the head into the halves;
it must have exactly the Accu-Chek adapter's shape so the skin runs seamless into the adapter.

Why a separate head can never look seamless in FDM: it prints in another orientation (its top / bottom are layered side walls, the
halves' top / bottom are smooth bed faces), the slicer's Z_ADJUST -0.15 prints each half 0.15 low (head 0.15 proud top and bottom),
and the first-layer shrink put a 0.15 notch at its back edge.

v2.2:
- **Lock face zone in both halves** (`head.py`: make_face.face(), unchanged tested geometry, in pump coordinates, fused onto the body
  and split at the seam through the bore axis). From the joint to the face the outline is exactly the adapter outline (the print
  facets fade out over the last 4 mm before it; check `seamless_joint`). The lock ball / pin bore lies just under the seam: a channel
  open to the seam in the bottom half, closed by the top half (no sagging roof).
- **5 hidden M2 screws** from the underside (countersunk, flush) into M2 nuts pressed into the top half (hex AF 4.1 at the seam):
  rear near / rear far (behind yoke and motor), front near (beside the cartridge cone), front far (beside the board tongue), lock face
  zone (between bore and board). M2 x 12 (M2 x 10 also hold, about 1.3 mm in the nut). The rear hooks are gone.
- **Tongue and groove** along the cartridge-side wall (x 7 to the lock face zone): rim to 3.0 from the outside within the seam +-2 with
  45 deg steps, tongue 0.8 x 1.1 on the bottom half, groove 1.1 x 1.3 in the top half, skins >= 0.95. The far side has no room
  (motor, board edge and USB-C 0.4-0.5 mm from the wall): there the screws and board clamps hold.
- **2 alignment pins** d2 in the lock face zone (the only solid spots at the seam, mesh scan) so the bore halves line up.
- **Height**: the print STLs of the halves are stretched by 0.15 in z (compensates Z_ADJUST), so the closed halves come out 19.0.
- **Front test coupon** (`v2_coupon_bed.stl`, G-code TEST4: x >= 64.0 of both halves = lock face zone, its screw and both pins): print it first, screw it together, check that the
  adapter sits flush (outline traced from photos) and that the bayonet turns and holds in the new print orientation.
- **Release checks after the owner's v2.2 findings (2026-11-28):** the owner found 4 rectangular holes at the far-bottom edge of
  the printed bottom half: the motor lead notches were cut from the whole half and broke through the rounded skin. They now cut
  only inside the cavity. New gates in `shells.py`: `skin_openings` (exact CAD: the skin layer 0.35 under the surface minus both
  halves; every leftover piece must be a wanted opening: USB-C, sound slots, screw countersinks, button, light pipe, lock face
  edge under the adapter), `mesh` (each exported STL: no holes; zero-area slivers at the flat rear end are counted, not holes),
  `solidcraft` (each STEP must import into SolidCraft, a second, stricter kernel: it found 3 edge contacts in the top half -
  cell pocket walls / clamp gussets - now overlapping), plus a SolidCraft look at all sides of both halves before any release.
  Rear screws at x 8 (out of the rear dome). Known cosmetic point: the 4 corner countersinks sit on the bottom edge rounding (the
  yoke's travel leaves no flat spot), so small scallops show at the lower edge from the side. G-codes BODEN5 (1 h 36), DECKEL5
  (1 h 53); TEST4 unchanged.
- **Cell (owner measured 2026-11-28): 32 x 9 x 1.5 mm** (listed 30 x 10 x 3.0; the 2 mm extra is the protection board under the
  yellow tape at the lead end). The pocket now runs 2 mm into the back of the lock face zone (`package.CELL_RECESS`, top half only,
  >= 0.6 mm from every lock feature); the lead end faces forward, the leads drop past the board's front edge to J3. A 1.5 mm cell
  gets 2 mm foam under it. New top half G-code DECKEL6 (1 h 54); BODEN5 unchanged.

## 13. v2.3: back to FACE4 (2026-11-28, owner print of TEST4)
Owner on the TEST4 coupon (lock face zone of both halves): the adapter fit is much worse than on **FACE4** (A_lock coupon printed
2026-11-26, the best fit so far); loose, the adapter slips; "everything derived from it got worse". Owner decision: FACE4 is the base,
the face stays in the halves.

What changed after FACE4 (diff of `make_face.py` fd227b4 .. 777782d), all on my side:
1. **Outline off the bore by 1.16 mm across and 0.29 mm along.** FACE4 traced the adapter's underside photo and mirrored it (the
   adapter lies face to face on the pump). The 2026-11-27 re-trace for KOPF8 dropped the mirroring (it read the owner's corner remarks
   1/3 and 7/8 as a mirror error) and moved the outline round the bore: the adapter stood over one side, and the lowered strip along
   the +Y edge became 2.7 instead of 1.5 mm wide, so the adapter's thin wall had 1.2 mm of play.
2. **Lock pocket 1.4 mm shallower** (5.8 -> 4.4) for KOPF9's rear groove, which no longer exists.
3. The face is split at the bore axis and printed on its side in two halves (owner chose to keep this).

v2.3:
- `make_face.py`: the FACE4 outline again (bore 9.90 above the -Y edge, 11.17 from the near end, 48.97 x 19.0), as four superellipse
  corners fitted to the FACE4 trace (max 0.21 mm, 0.14 at the near end; the far end at the measured 19.0, the trace was 0.2 narrower;
  no trace dents); `LOCK_POCKET_DEPTH` 5.8. Every lock feature inside the outline is identical to FACE4 (Boolean difference 0 mm3).
- The body section ends in exactly this outline (`seamless_joint` 0). The pump's inner layout follows the bore: `package.DZ` = +1.16
  for every inner height (board, cell, drive, USB-C, clamps, cell pocket, button / light pipe guides), the cartridge axis moves 0.29
  toward the near side. The board is unchanged (same place relative to the bore and the lock face); the lock pin keeps the switch
  lever line y 37.46 (module X 26.29, 0.29 further into the hollow than KOPF9).
- The adapter dummy for the checks is now built from the current face (`head.adapter_placed()`, cached under a fingerprint of
  `make_face.py` + placement); v2.2 checked against a stale v1 dummy.
- Gate fix: `skin_openings` failed on the v2.3 MJF bottom (the skin layer's outer faces lay exactly on the half's skin and
  OpenCascade returned no intersection, so the whole skin came out 'missing'). The layer now starts 0.02 under the surface; a test
  with a drilled d2 floor hole and a 1 x 1 wall notch reports both.
- Checks (FDM and MJF): package PASS (no fit or collision, FULL / EMPTY), shells PASS (parts, screws, closed halves, adapter on the
  face from the current face, seamless joint 0, skin openings, zone holes, STL holes 0, SolidCraft STEP import, outer overhang 0),
  SolidCraft views of all sides + the closed face end looked at.
- **Smooth (owner 2026-11-28: the seam groove does not look seamless, the corners neither, "alles smooth"):**
  - no groove on the seam any more (v2.1-v2.2 shadow groove 0.3 x 0.5); the halves butt flush, aligned by the 2 pins, the tongue +
    groove and the 5 screws;
  - **bug found:** since v2 the shells were lofted through `section_yz(L, W, d)` with its defaults, i.e. the adapter's corners with
    45 deg print facets along the whole body (the mirror-symmetric v2.1 body and the facet fade only existed in the package model).
    The facets met the round lock face zone with a 0.71 mm step at every corner. The `seamless_joint` gate compared the package
    section, not the loft, so it never saw it. Now the shells loft through `package.section_at` (the form the package check and the
    renders use) and the gate compares the real loft section at the joint with the zone outline (0.0 mm);
  - pure rounds on every edge for the FDM parts too (`package.PURE_ROUNDS`); the outer-overhang scan is reported, not a pass
    condition (the lowest part of each bed-side round overhangs: a little sag is possible on the FDM test parts, none on nylon);
  - FDM slicing with adaptive layers (0.08-0.24 mm, finer on the rounds).
  G-codes: **TEST5** (1 h 12, lock face zone of both halves: print this first), BODEN6 (2 h 53), DECKEL7 (2 h 38). Nylon volumes:
  bottom 9.20, top 8.57 cm3.

## 14. v2.4: nylon printability fixes (2026-11-30, `cart_a_v2/mjf_printability.py`)
The printability check against JLC3DP's MJF rules (wall >= 0.8, 1.0 recommended) found four spots that would not print or not hold
(`cart_a_v2/ORDER-NYLON.md`); the owner's FDM print showed the first one (nut pockets reduced to thin spikes). Owner: normal M2 nut,
a slightly shorter stroke is fine.
1. **Top half nut pockets:** the hex (AF 4.15) sat in the bare d4.4 screw column, 0.11 mm wall at the flats, the corners broke
   out. Every nut pocket now sits in a hex boss, 0.8 round the hex, from the seam to 0.8 above the pocket (`shells.nut_bosses`,
   the pocket hex grown by 0.8). Room measured per screw (0.8 wall + 0.2 clearance to every part,
   FULL and EMPTY, 0.8 to the skin and to the lock face zone's voids):
   - rear near (8.0, 3.8): unchanged;
   - rear far (8.0, 34.0): hex turned 30 deg, a flat toward the motor rear stop;
   - front far (63.0, 42.8) -> (63.0, 43.2): away from the board tongue edge;
   - lock face zone (66.4, 22.0): the board front stop's part above the seam moved from the bottom to the top half (it cut into the
     boss: halves overlapped 0.6 mm3); it now merges with the boss;
   - front near (62.6, 3.8): no spot has 0.8 round a nut between the cartridge cone, the zone's bore and the skin (best 0.70 mm,
     searched x 62-64.4, y 2.6-4.4, every hex rotation; at x 64 the pocket opened into the lock face bore). **No nut there:** the M2
     screw forms its thread in a d1.7 hole of the top half's column (PA12 / PLA take M2 thread-forming screws well; 2 mm of thread
     with the M2 x 12, the hole is deep enough for an M2 x 16). The owner had suggested dropping this screw; it is the only one that
     holds the near side of the lock face closed (zone screw and pins are on the far side of the bore), so it stays, without a nut.
   The tongue keeps 0.2 off each boss; the bosses fill the groove there.
2. **Yoke:** the nut pocket was open toward the delivery side (the nut pushed against nothing) with a 0.4 floor behind it. Now the
   M2 nut (DIN 934, AF 4.0 x 1.6) drops into a 1.7 slot from the top, held between two 0.8 walls (the front one takes the delivery
   thrust), flats against the slot sides; the screw through it keeps it in. Yoke 3.3 long (was 2.0). Travel: 0.2 off the rear wall
   at FULL (was 0.4), 0.2 off the rear bulkhead at EMPTY (was 0.3): **stroke 22.66 (was 23.66) = 1.52 ml deliverable (was 1.59)**,
   -0.07 ml (the owner's -0.05 estimate assumed the yoke could use the whole end gaps). Stem (d2 rod) 26.7 long.
   **Strength (review 2026-11-30):** the stem is 14.5 mm off the screw axis, so the bar carries a couple thrust x 14.5 (262 N mm at
   the 18 N design thrust, 478 at the 33 N stall). The v2.3 bar (2.0 deep, 5.5 high, W 3.7 mm3) would have seen up to 71 MPa at
   18 N, above PA12's ~48 MPa. Now 3.3 deep and 8.0 high (W 14.5 mm3): about 18 MPa at 18 N, 33 MPa at stall.
3. **Pusher:** the stem press hole stops at the disc back face (1.5 deep): 0.8 floor under the front face (was 0.4).
4. **Button plunger:** retaining collar 0.8 thick (was 0.6), downward; it travels only the 0.3 button stroke.
5. **Full thin-wall list (every sample, not only the 25 worst):** tongue 0.7 -> 0.8 (MJF groove 1.2, 0.2 play per side) with square
   ends at the screws (the cylinders had cut 0.07 feathers) and the groove kept out of the tapped column; rear wall behind the lead
   screw pocket 0.45 -> 0.8 (pocket from x 0.8, lead screw 31.15 long, rear end at x 0.85); sound slot bars 0.8; board rear stop
   solid in each half (a free 0.5 post / 0.4 shelf); cell recess from y 24.9 and the cell far wall out to the clamps' face (0.09
   slivers). Left on purpose: the lock face details identical to KOPF7 (ball lip 0.3, pocket web 0.2-0.3, latch roof 0.37-0.7),
   the 0.6 motor seat floor in the bulkhead and a few feather edges without load (`cart_a_v2/ORDER-NYLON.md`).

Mechanics review of the parts in the housing (2026-11-30, owner question): thrust path pusher -> stem -> yoke -> nut -> screw ->
gear -> washer_r -> bulkhead unchanged and consistent; the stem is now pressed 3.3 into the yoke (was 2.0) and 1.5 into the pusher
(was 1.9; the pusher only has to follow on retract, a drop of superglue if it slips). Fit points for the first nylon assembly:
- gear axial stack: washer 0.2 + gear 2.0 + washer 0.2 = exactly the 2.4 between bulkhead and rib_f (no nominal play); with
  MJF +-0.2 the gear can be pinched: if it does not turn freely, leave out the front washer (it only takes the small retract load;
  the delivery thrust goes through the rear washer), the firmware's lost-motion take-up covers the play on reversal;
- pinion / gear mesh: centre distance 7.8 = exactly (12 + 40) x 0.3 / 2; the screw has 0.2 radial play in its d2.4 bearings, the
  tooth force pushes the gear away from the pinion; check by hand that the motor turns the gear without a tight spot;
- the yoke nut must be at most 1.6 high (DIN 934); measure the brass nuts from the threaded rod set;
- firmware: no cart preset exists yet; when it is made: ratio 40 / 12, pitch 0.4, bore d9.25 (67.2 mm2), 22.66 mm = 1.52 ml.

**Lock face vs the owner's best-fit print (2026-11-30):** the owner identified the head that fitted best by photo: **KOPF7**
(`print/cart_A/KOPF7.gcode`, git e46e479: 2 countersunk face screws, lock-ball hole, FACE4 lock features). The FACE4.gcode print
of 2026-11-26 was an older state. Compared in module coordinates (bore at the origin, 6.6 deep): the lock features of the v2.4
lock face are identical to KOPF7 and to FACE4 / u8.png (fd227b4) (0 mm3 either way, 1 mm inside the outline); the outline is within
0.46 mm of KOPF7 (mean 0.04: KOPF7 had two small kinks at the near-end corners where the trace was snapped to the flat faces,
smoothed here) and within 0.21 mm of FACE4. The real MJF halves (zone x 65.26-71.86 of bottom + top) add no material to FACE4;
they only remove the intended holes (2 pins, zone screw + nut, lock-ball channel, cell recess behind the face). KOPF8 / KOPF9 (the
unmirrored re-trace) were up to 3 mm off: the loose ones.

## 15. v2.5: the housing on the KOPF16 face (2026-11-30, `cart_a_v2/face16.py`)
The owner fitted test heads KOPF11 to KOPF16 one after the other on the real adapter and took KOPF16 ("Perfekt, anhand dieses
Kopfes und der Form musst du das Gehaeuse bauen"). The face of both halves is now KOPF16; `face16.py` holds it and
`package.py` installs it into make_face at import, so the lock face zone, the shell sections and every gate use one geometry.
- **Outline:** the far (tube) half is the flattened-shell photo trace (KOPF14). The owner says the outline is mirror-symmetric about
  its transverse axis (both corners of each long edge alike, the tube slot aside), so that half is mirrored onto the near half;
  the shell photo and its own mirror image agree within 0.1-0.2 mm (median). It is 0.7 longer at the cup end (owner: the adapter
  stood ~1 mm over): 49.63 x 19.0, bore 11.86 from the near end. It is sampled at 192 rays from its centre, within 0.024 of the
  traced outline, so the shell sections can use the identical polygon.
- **Inner hollow edges (near wall, hook):** a concave quarter round over the full 2.4 depth ("innen muss nach innen gecurved sein"),
  from v2.4's face-level edge to v2.4's floor wall. It never adds material.
- **Underside wall edge ("Aussenwand"):** stays a convex quarter round as on KOPF14, moved into the gap the owner found at the tube
  end. Its face-level start is one smooth curve 2.7 / 3.6 / 4.85 from the edge (side / tube-end corner / across the tube end); the
  adapter's raised part starts at 3 / 4 / 5.1. There is at least a 0.6 round below it, the wall moves in up to 0.8 at the corner
  and 0.5 at the tube end (7.26 there; the adapter is at 7.7).
- Bore position, bayonet, windows, lock pocket, latch groove and strip are v2.4 / KOPF7 unchanged (head_test gate: 0 mm3 outside
  the hollow-edge zone).
- **Body:** behind the flare it is the symmetric v2.3 body. Over the flare (x 49 -> joint), `package.section_at` now blends point by
  point (both sections sampled at the same rays) into the KOPF16 outline, which it meets exactly at the joint (seamless gate 0).
  The cup end of the head reaches y -0.69 (was 0), the far end y 48.94; the inner layout hangs on the bore and is unchanged.
- **Consequences in the halves:**
  - Pin 2 moved from y 31.0 to 30.0. The concave near wall left 0.56 between its hole and the hollow near the floor; now >= 1.0.
    x stays: the cell recess is behind it.
  - The latch groove's 0.7 roof used to end against the hook's convex round. The concave round cut it to a knife edge (0.08 at the
    MJF check). It now ends square at the hollow's face-level edge: full 0.7 up to there, as far as the hollow let it on the
    KOPF15 / KOPF16 prints.
  - The underside round is built in 48 slices evaluated at mid-slice; slice-top values had notched the wall below the round's end
    (0.06 slivers).
- **Gates:** package FDM / MJF pass (fit, no collisions), shells FDM / MJF pass (seamless joint, zone holes, skin, screws, one
  closed body each), pusher tab pass, KOPF16 head_test pass (0 mm3 outside the hollow-edge zone), SolidCraft one closed body per
  half. Bottom half 9.24 cm3, top 8.64 cm3.
- **Lock ball (owner: "die Oeffnung ... war nicht rund"; and the travel check):**
  - Before: the channel was a round bore plus a slot up to the seam (so the FDM halves print without a roof), so the ball could
    wander toward the seam. The d1.7 opening was a 0.3 ring below the floor, so the ball stood only 0.17 over the floor. The
    locked adapter (0.1 over the floor) pushed it 0.07, while the lock switch needs 0.37 (pin tip 64.85 free -> 64.48 locked, ON at
    64.68).
  - Now: a plain round bore (wholly in the bottom half, 0.62 under the seam; d2.35 in MJF, 2.15 FDM) and a conical seat whose
    d1.7 rim is the floor surface. The ball stands 0.473 proud, so 0.373 travel: margins 0.17 free / 0.20 locked, checked against
    the adapter model (`head.ball_free_top`, report `head_report.json`).
- **Button:** the plunger could not be assembled (cap d5.0 above and collar d4.2 below a d3.4 guide). It is now a d3 pin with the
  d4.2 collar under the guide, put in from the inside before the halves are closed (it cannot fall out). Its top is flush with
  the top face in a d5.6 x 0.5 finger dimple; pressed it goes 0.35 down (0.1 air + switch travel), still 0.15 above the dimple
  floor.
- **Light pipe:** a d2 rod in a d2.2 hole through the top face: a drop of glue holds it.

## 16. v2.6: narrow body that continues the head (2026-12-26)
Owner: the housing was bigger than the head and did not continue its shape. It must be nowhere bigger than the head.
- **Section:** the body is the KOPF16 outline itself with its flat middle shortened from y 20 on. Roundings, height (19.0) and the near side
  (y -0.69) are the head's. Body 41.14 wide, head 49.63, total length 71.86. Only the USB side steps in, over x 49 to 65.
- The transition cannot start earlier, because the USB plug sits at x 42.
- **Why narrow again:** the slim board (`electronics/v010/cart/a_slim`) is 19.25 mm deep instead of TubeD's 32.4.
- **Drive** of `CART-A-DRIVE-REVIEW.md`: screw M2.5, bore 2.9, brass bar yoke 10 x 3, push rod d4, pusher hub d6.6.
- **End stop** in the top half between the cell and the pinion, so the cell cannot slide onto the teeth. `cell_tray`, a 0.3 mm polyimide
  or FR4 sheet folded to a U under the cell, is a required part.
- **Unchanged:** lock face, bore, bayonet, lock pocket, ball seat.
- **Gates (FDM):** package pass (fit, no collisions FULL / EMPTY), shells pass (one closed body per half, no unwanted skin opening).
