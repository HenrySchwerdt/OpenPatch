> TEST ONLY - NOT FOR HUMAN USE (see ../../DISCLAIMER.md). Bench only, **water only**: never insulin or any other drug, never on a person.

# Cart A, narrow study: long board, slim body (2026-12-27, updated 2027-01-01)

Owner request: develop the in-line design (`../cart_a_inline`) into a really narrow pump and keep the older designs. Smaller adapters may
follow later. Branch `claude/cart-a-narrow`. **The board is placed and routed (`electronics/v010/cart/a_narrow`). Nothing is built or ordered.**

## Idea
In the in-line design the space above the cell is empty. The board now reaches back into it, so it can be narrower at the front.

| | In-line | Narrow |
|---|---|---|
| Body width | 41.1 mm | **35.0 mm** |
| Head (set by the Accu-Chek adapter) | 49.6 mm | 49.6 mm |
| Length x height | 71.9 x 19 mm | same |
| Board, main area | 30.2 x 19.25 mm | front 28 x 13.2 mm, tail 24 x 9.4 mm |
| USB-C | middle of the far side | rear of the far side |
| Radio | under the cell's front end | at the head end, away from motor and cell |
| Motor and cell connectors | underside | top side, reachable with the lid off |

Drive, forces, stroke, cartridge and lock face (except the detector ball) are the ones of the in-line design (`../cart_a_inline/README.md`, with its open points).

## Head and body are separate
`pk.BODY_FAR` sets the body's width, the head outline comes from `cart_a_v2`. A smaller adapter later needs its own lock face and lock switch
position. The body behind x 44 can stay. The cartridge (d 10.95) and the gear (d 12.6) then set the lower limit of the height.

## Board
The housing model loads outline, screw hole and part boxes from the board's folder (`cartgeom_a.py`, `part_boxes.json`), so both always match.
The way to the lock switch is one 45 degree edge with round corners instead of steps. The angle sensor moved to (30.25, 20.05): the in-line
model draws it without leads at (29.75, 19.97), where its pads would hang over the board edge. `../cart_a_inline` still has that mistake.

## Lock detector: longer stroke (2027-01-01)
An adapter that is locked pushes a steel ball in the lock face; a pin behind it presses the lever of switch SW2 on the underside of the board.
Without that signal the hardware blocks the motor in the forward direction. With the 2 mm ball the margins were smaller than part and print
tolerance (found in the review of the first cart A board), so the switch could report "locked" without an adapter.

| | 2 mm ball | **3 mm ball** | wanted |
|---|---|---|---|
| Stroke | 0.37 | **0.70 mm** | |
| Adapter off: way left to the switching point | 0.17 | **0.40 mm** | 0.40 |
| Locked: way past the switching point | 0.20 | **0.30 mm** | 0.25 |
| Locked: way left to the lever's end stop | 0.30 | 0.20 mm | |

`lock_ball.py` holds the numbers and stops the build if a margin is too small. The bore's axis is 0.35 lower, so it stays under the seam
(0.42 mm web). Every other feature of the print-verified lock face is unchanged, and so is the switch position on the board. Needed: one 3 mm
steel ball and a d3 x 2.18 pin. **Glue the pin to the ball** (one small drop): the lever presses it 1 mm off centre, and alone the short pin could
tilt by up to about 0.09 mm. The older designs keep the 2 mm ball.

**What it does not do:** in the adapter model the ball is already pressed when 12 to 20 degrees of the turn are missing. The signal therefore
means "adapter on and almost turned home", not "latch clicked". A switch that sticks closed is not noticed by the hardware either. Firmware
must require one change of the signal (off, then on) at every cartridge change. Nothing notices an open housing lid.

## Wires (2027-01-01)
- **Cell:** wires toward the rear, up through a slot in a shelf behind the board, along the board, past the far side of the motor plug to J3.
- **Motor:** wires toward the far side, behind a post at the rear wall, above the cell's wires along the board, then up to J2.
- A rib of the lid stands between this lane and the motor and gear. The lid's motor saddle no longer crosses the lane. A new rib of the lid
  holds the board's tail down at the USB socket instead.
- The roof over the motor plug is 0.85 mm thick (1.2 elsewhere), which leaves 1.35 mm above the plug instead of 1.0. **The plug height of 6.5 is an
  estimate. Measure the real plug with its wires before printing in nylon.**
- The wires are drawn as boxes (4 x 0.8 mm and 2 x 1.0 mm), so the collision check covers them.

## Bench supply, gear wall, warning text (2027-01-01, `bench_safety.py`)
From a safety review of the model. All of it is calculated or judged, nothing is tested.
- **Bench supply instead of the cell:** the motor's boost is fed from the cell connector J3 only; USB just charges. The rear wall now has a
  3.4 x 2.0 mm opening at the joint for two leads (up to 1.6 mm thick each). Leave the cell out, lay the leads in with their plug on, put a
  cable tie round them inside the cell bay (it is meant to stop a pull and takes the cell's place), then run them like the cell's wires to J3.
  Supply: 3.7 V, never above 4.2 V, current limit 1 A (the boost's peak is estimated at 0.7 to 0.9 A). Check the polarity at J3 first.
  **Never plug in USB while the supply is connected:** the charger shares its line.
- **Wall between the gears and the cell bay:** 1.1 mm upright, sloped above the cell, 0.9 mm from the pinion and 1.1 mm from the gear.
- **Text on both halves:** WATER ONLY / NEVER ON / A PERSON, cut 0.4 mm deep. The build checks that 0.7 mm of wall stays behind every letter.
- Still open from the review: the cell's leads may be too thin for J3's contacts, its protection circuit is unconfirmed (use a protected cell with
  a factory plug; never cut both leads at once), and the outlet takes a real adapter.

## Assembly order
For a bench supply, leave out the cell and lay in the leads as above. The insulating sheet stays. With a cell (logic only, never the motor):
Motor, rod, gear and cartridge parts; cell (wires to the rear, into the slot); foam and insulating sheet; board; plug in the motor, then the
cell; lay the wires behind the post and into the lane; lid. Look into the lane from the USB side before tightening the screws.

## Open points
1. **Board:** routed, DRC clean, but not reviewed by anyone independent, not built. Its own open points are in its README.
2. **Cell under the board:** a 0.3 mm insulating sheet (polyimide or FR4) and foam between cell and board are required. The in-line design
   does not need this.
3. The cell bay is 32.7 x 12 x 3.4 mm. The 33 mm long E-flite cell does not fit. The motor still must not run from the 301030 cell.
4. Antenna: about 4 mm to the cartridge wall, lock switch beside it. Test the range on the bench.
5. The rear far corner has no screw (the cell is there). The nearest are at x 4.5 / y 15 and x 37.5 / y 28.3. Check the seam on a print.
6. A closing screw now goes through the board (hole d 5.0), and the rear screw head sits 0.7 deep.
7. The step from body to head is larger. The flare starts 4 mm earlier so that it stays soft.

## Checks (2027-01-01)
`narrow_build.py`: pass. No collisions with a full or empty cartridge, one closed solid per half, no openings in the skin other than the planned
ones (USB, button, light pipe, screws, three 5 x 0.7 mm sounder slots in the floor). Smallest gaps: pinion to cell 2.4, motor to cell 1.5 mm.
Found on 2027-01-01 by a second CAD program: the rounded corner of the board's sensor tongue (x 33.4 to 34.9, y 18.15 to 19.3) stood 0.31 mm3
deep in the wall of each half, so the board would not have fitted. Cause: the check skipped board against housing below 0.5 mm3. The corner now
has 0.2 mm air, and any overlap of board and housing stops the build (checked: the old halves fail this rule, the new ones pass).
Halves exported before this fix must not be printed.
The first run found the board slot cutting through the outer wall beside the USB port; it now stays inside the skin.

## Files
`narrow_layout.py` (positions, room for the wires), `lock_ball.py` (lock detector), `narrow_build.py` (halves and checks; `narrow_build.py parts` is the quick check), `render_compare.py`. Output: `../out/cart_a_narrow/`.
