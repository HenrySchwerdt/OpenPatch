> TEST ONLY - NOT FOR HUMAN USE (see ../../DISCLAIMER.md). Bench only, **water only**: never insulin or any other drug, never on a person.

# Cart A, narrow study: long board, slim body (2026-12-27)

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

Drive, forces, stroke, cartridge and lock face are the ones of the in-line design (`../cart_a_inline/README.md`, with its open points).

## Head and body are separate
`pk.BODY_FAR` sets the body's width, the head outline comes from `cart_a_v2`. A smaller adapter later needs its own lock face and lock switch
position. The body behind x 44 can stay. The cartridge (d 10.95) and the gear (d 12.6) then set the lower limit of the height.

## Board
The housing model loads outline, screw hole and part boxes from the board's folder (`cartgeom_a.py`, `part_boxes.json`), so both always match.
The way to the lock switch is one 45 degree edge with round corners instead of steps. The angle sensor moved to (30.25, 20.05): the in-line
model draws it without leads at (29.75, 19.97), where its pads would hang over the board edge. `../cart_a_inline` still has that mistake.

## Open points
1. **Board:** routed, DRC clean, but not reviewed by anyone independent, not built. Its own open points are in its README.
2. **Cell under the board:** a 0.3 mm insulating sheet (polyimide or FR4) and foam between cell and board are required. The in-line design
   does not need this.
3. The cell bay is 32.7 x 12 x 3.4 mm. The 33 mm long E-flite cell does not fit. The motor still must not run from the 301030 cell.
4. Antenna: about 4 mm to the cartridge wall, lock switch beside it. Test the range on the bench.
5. The rear far corner has no screw (the cell is there). The nearest are at x 4.5 / y 15 and x 37.5 / y 28.3. Check the seam on a print.
6. A closing screw now goes through the board (hole d 5.0), and the rear screw head sits 0.7 deep.
7. The step from body to head is larger. The flare starts 4 mm earlier so that it stays soft.

## Checks (2026-12-27)
`narrow_build.py`: pass. No collisions with a full or empty cartridge, one closed solid per half, no openings in the skin other than the planned
ones (USB, button, light pipe, screws, three 5 x 0.7 mm sounder slots in the floor). Smallest gaps: pinion to cell 2.4, motor to cell 1.5 mm.
The first run found the board slot cutting through the outer wall beside the USB port; it now stays inside the skin.

## Files
`narrow_layout.py` (positions), `narrow_build.py` (halves and checks; `narrow_build.py parts` is the quick check), `render_compare.py`. Output: `../out/cart_a_narrow/`.
