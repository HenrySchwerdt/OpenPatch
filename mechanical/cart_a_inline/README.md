> TEST ONLY - NOT FOR HUMAN USE (see ../../DISCLAIMER.md). Bench only, **water only**: never insulin or any other drug, never on a person.

# Cart A, second design: in-line drive (2026-12-27)

Owner request: a drive that does not jam, a simpler design, and a pump that does not get bigger. Branch `claude/cart-a-inline`; the
yoke design (`cart_a_v2`, v2.6) stays as it is. **Not built, not ordered. All forces are calculated estimates, nothing is measured.**

## How it works
The M2.5 rod lies on the cartridge axis and pushes the stopper straight. It does not turn: two filed flats slide in a slot of the
housing. The brass gear beside the motor is its nut. The gear turns, the rod moves forward, and one ball bearing takes the push.

```
rear wall | rod tail ... | bearing wall | ball bearing | gear (nut) | key slot | pusher | stopper in the glass
```

The bearing sits where the rod's tail passes anyway, so it costs no length.

## Against the yoke design
| | Yoke (v2.6) | In-line |
|---|---|---|
| Drive parts besides motor and pinion | lead screw, brass yoke, push rod, gear, 2 washers, pusher (7) | rod, gear, ball bearing, pusher (4) |
| Machined part | brass yoke (CNC) | none; two flats filed on the rod, M2.5 thread cut in the gear |
| Side load | 0.58 N per N of push | none from the layout |
| Thrust, greased | 17.5 N (PTFE washer), 25.7 N (ball bearing) | **34.2 N** |
| Against 18.1 N (blocked outlet), gate 1.5 | 0.97 / 1.42 | **1.89** |
| Dry thread | 8.8 N (0.49) | 22.4 N (1.24): **grease is required** |
| Cell | over the board, needs an insulating tray | on the floor behind the board, no tray |
| Cell to the turning pinion | 0.69 mm | 3.2 mm (gear: 5.2 mm) |
| Outside, stroke | same form | same form, same 22.66 mm |

`drive.py` prints the forces. The 27 N (1.49) in `CART-A-DRIVE-REVIEW.md` left out the washer under the gear and the side force.

## Parts to get
| Part | Note |
|---|---|
| Rod | M2.5 x 0.45 stainless threaded rod, 26.9 long, two flats filed to 1.7 across over the whole length |
| Gear z40 m0.3, 2.0 wide | bore 2.0 to 2.05, M2.5 thread cut with a hand tap |
| Ball bearing | F3-8M, 3 x 8 x 3.5 thrust bearing (check the bore: the rod must pass freely) |
| Pusher | printed d8.5 disc, rod glued into its blind hole |
| Motor, pinion, magnet, cartridge, lock parts | as v2.6; set the pinion 0.15 off the gearhead boss |

## Open points
1. **The board needs a small change before it fits:** a 4.5 x 5 mm corner at x 28.75 to 33.2, y 18.25 to 23.2, and the angle sensor moved onto it.
   The sensor then sits 1.0 mm beside the magnet's axis. The model gives 9 to 14 mT and an angle error up to 19 degrees at the pinion,
   which repeats every turn and needs a correction table. The routed board `a_slim` does **not** fit this drive.
2. The sensor sees the motor, not the rod. It finds a stalled motor. It does not find a stripped thread.
3. Measure the real stopper force first. The 8 N are an estimate.
4. The key slot is a plain slot in the printed wall (0.05 to 0.07 play per side). File the rod to fit, and check that it slides.
5. The pull-back turns the rod against the slot only. Test it 50 times without a cartridge.
6. The motor still must not run from the 301030 cell (v2.6 note). The cell bay takes 33 x 11.7 x 2.5 mm, so the E-flite 70 mAh / 14C cell
   fits; it has no protection circuit.
7. Firmware as v2.6: new pin map, volume per step x 1.125 (M2.5 pitch).
8. No drive can be promised never to jam. Stall detection, the stop and the alarm stay required, and so does the hardware interlock.

## Files
- `layout.py`: positions and parts. `build.py`: housing halves and all checks (`build.py parts` for the quick check).
- `drive.py`: forces, thread wear, sensor field. `render_open.py`: open view.
- Output: `../out/cart_a_inline/` (`report.json`, `print/*.step`, `print/placed_*.stl`).
