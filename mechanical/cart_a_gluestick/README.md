> TEST ONLY - NOT FOR HUMAN USE (see ../../DISCLAIMER.md). Bench only, **water only**: never insulin or any other drug, never on a person.

# Cart A, glue-stick drive (2027-01-01)

Reason: the in-line drive needs a thread cut in the gear and two flats filed on the rod by hand, so no two builds are alike. Here nobody
cuts a thread or files a flat. `cart_a_narrow` stays as it is. Housing and board are drawn. **Not built, not tested.**

## How it works
The gear is clamped between two M2 nuts on an M2 screw. The screw turns in place. A third bought nut sits in the end of a printed hollow
sleeve; two wings in housing rails keep the sleeve from turning, so it moves forward and pushes the stopper. One ball bearing takes the push.

| | In-line (`cart_a_narrow`) | Glue stick |
|---|---|---|
| Made by hand | M2.5 thread in the gear, two filed flats | rod cut to 32.3 mm (the length is not critical to about 0.2 mm) |
| Thrust, greased / dry (calculated) | 34.2 N / 22.4 N | **40.9 N / 28.9 N**; the gate is 27.2 N |
| Per turn | 0.45 mm, 29 ul | 0.40 mm, 26 ul, 56.6 turns for the stroke |
| Length | 71.9 mm | **78.0 mm** (+6.1), same width and height |
| Gear to cell | wall needed | 4.0 mm apart, 2.7 mm from the pinion |

The screw's own straightness and the bought nut set the accuracy. A wobbling gear hardly changes the feed. Each pump still needs a calibration
with water on a scale.

## Parts
M2 x 0.4 rod, 3 x DIN 934 M2 nuts, gear z40 m0.3 with its 1.98 bore as bought, thrust ball bearing **F5-10M** (5 x 10 x 4; the rear clamp nut
turns inside its bore), printed sleeve. Motor, pinion and magnet as before, turned round: the pinion points to the rear.

## Housing
`gluestick_build.py` (about 10 minutes; `quick` skips the skin, lock face and mesh checks). Lock face, cartridge seats, board clamps, button, warning text and
screws come from the narrow housing; the rear is new:
- Bearing seat in the rear wall; the rotating screw tail runs free in a small bush. Lay the finished screw (gear, bearing, clamp nuts) in from above.
- Slots in both halves for the sleeve's wings, 0.15 mm clearance, open at the front so the sleeve can enter the glass.
- Two motor cradles, a front stop at the gearbox and a rear stop. Walls between the gears and the supply leads and cell.
- Rear closing screw now in the far corner, x -1.2, y 29.6. Supply opening in the rear wall, y 23.2 to 26.8.
- Board: `electronics/v010/cart/a_gluestick`.

## Check
- `check.py`: the parts against each other at six positions over the stroke. Forces and sensor field are estimates.
- `gluestick_build.py`: both halves against every part, the sleeve's whole way, screws, skin openings, lock face, closed meshes. Result:
  `../out/cart_a_gluestick/report.json`.

## Open
1. **Direction gate:** the motor is turned round, so the step sequence must be reversed in the firmware, and the real direction checked on every unit before
   water or a cartridge goes in (board README).
2. The M2 rod's fit in the 1.98 bore is unchecked; if it does not pass, the bore needs a 2.0 drill, which does not affect the feed.
3. Lock the two clamp nuts with threadlocker, and test that the gear does not slip at stall.
4. The rotating bearing washer is centred only by its ball groove. Check the play.
5. Pinion to gearbox wall 0.2 mm and to the board edge 0.43 mm: check after printing that nothing rubs.
6. Independent review of the board, JLC package, firmware.

## Safety review of the model (2027-01-01, a model check, nothing was tested)
Not changed yet, to be decided by the owner:
- **The lock face takes a real adapter, and the bay a real cartridge format.** Only the engraved warning is meant to keep this rig away from a person.
- **Cell and supply leads now fit at the same time.** In the narrow design the cable tie takes the cell's place; here it ends at x 0.9 and the cell starts
  at x 2.7. Both use J3, and the motor must not run from the 301030 cell (about 8 C). Proposal: no cell in this design, pocket filled with ribs.
- **J3 takes bare wires, not a plug** (insulation displacement, 26 AWG, 0.7 to 1.0 mm insulation). Connect the supply leads only with the supply off. F1 sits
  behind J3 and does not protect against the leads touching each other.
- **No overvoltage cut-off:** a supply set too high heats the closed case. Supply 3.7 V, 4.2 V at most, 1 A limit, never together with USB.
