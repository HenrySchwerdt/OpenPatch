> TEST ONLY - NOT FOR HUMAN USE (see ../../DISCLAIMER.md). Bench only, **water only**: never insulin or any other drug, never on a person.

# Cart A, glue-stick drive: package study (2027-01-01)

Reason: the in-line drive needs a thread cut in the gear and two flats filed on the rod by hand, so no two builds are alike. Here nobody
cuts a thread or files a flat. `cart_a_narrow` stays as it is. **Not built, not tested. There is no housing and no board for this drive yet.**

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

## Check
`check.py`: six positions over the stroke, parts against each other, the rails and the outer wall. No collision. Forces and sensor field are estimates.

## Open
1. Housing: move the rear closing screw (the bearing and gear take its place), new motor seats, rails, bearing seat, lead opening and ring slots.
2. Board: the angle sensor moves to the rear beside the magnet (modelled field 6 to 12 mT), so the board needs a new corner and new routing.
3. The M2 rod's fit in the 1.98 bore is unchecked; if it does not pass, the bore needs a 2.0 drill, which does not affect the feed.
4. Lock the two clamp nuts with threadlocker, and test that the gear does not slip at stall.
5. The rotating bearing washer is centred only by its ball groove. Check the play.
