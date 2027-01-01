> TEST ONLY - NOT FOR HUMAN USE (see ../../../../DISCLAIMER.md). Bench only, **water only**: never insulin or any other drug, never on a person.

# Cart A board for the glue-stick drive (2027-01-01)

The narrow board (`../a_narrow`) with the angle sensor U10 and its capacitor C41 moved to a small tongue at the rear, beside the turned motor's
magnet. Circuit, hardware interlock, pin map and every other part and track are unchanged. **Not ordered, not built, not reviewed.**

- Outline: `cartgeom_a.py` (only the differences from `../a_narrow/cartgeom_a.py`). The old sensor corner is gone, so the front edge is straight there.
- Result: 73 parts, 6 layers, KiCad DRC 0 errors, 0 unconnected, net list check OK. One 1.3 mm end of the old I2C_SDA track stays: the pull-up hangs on it.
- Made with: `move_sensor.py clean`, `move_sensor.py add`, `finish_route_a.py` (4 connections), `finish_sensor.py`, then removal of old track ends one
  at a time with a DRC after each.

## Angle sensor
Calculated field 3.1 to 6.3 mT (narrow board: about 5 to 10), unambiguous over the turn, repeating angle error up to about 20 degrees: the firmware
needs a correction table. Gap from the board edge to the pinion: 0.43 mm. Estimates, to be measured.

## Direction of the motor: gate before the first run
The motor is turned round here, so **the same step sequence moves the sleeve the other way than in the in-line drive**. The interlock only knows the
firmware's stated direction (`MOT_FWD`), not the real one. With the wrong sequence, "reverse", which the hardware allows without the adapter, would push.
Which sequence pushes was never measured on either drive. So the firmware needs its own step order for this board, and on every unit, before water or a
cartridge goes in: command forward and see that the sleeve moves forward; command reverse and see that it moves back. Stop if not.
