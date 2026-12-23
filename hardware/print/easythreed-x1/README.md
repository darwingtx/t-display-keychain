# Ready-to-print files for the EasyThreed X1

`clean-touch/front.gcode` and `clean-touch/back.gcode` are sliced for a stock X1: 100 x 100 x 100 mm, 0.4 mm nozzle, no heated bed. Checked in software, **not test-printed yet**.

| | front | back |
|---|---|---|
| Slicer time estimate | about 1 h | about 1 h 15 min |
| PLA | 6.5 g | 8.7 g |

PLA at 195 °C, 0.2 mm layers, 3 walls, 20% infill, 5 mm brim, no supports, 30 mm/s at most.

## Printing

1. Level the bed and clean it. A thin layer of glue stick helps, because the bed is not heated.
2. Copy the files to the microSD card and print `front.gcode` first. Watch the first layer.
3. **Check that it is not mirrored.** Some X1 printers left the factory with X and Y swapped. Hold the front with the screen window towards you and the ring tab up: the small RESET hole must be on the right side. If it is on the left, stop and fix the printer wiring before printing more.
4. Remove the brim, also from the touch ring and screw holes on the back cover (a needle works).
5. Test the board in the front shell, then print `back.gcode`.

PLA softens at around 55-60 °C: do not leave the keychain in a hot car, least of all with the battery inside.

## Changing settings

The three JSON files are OrcaSlicer profiles. To slice again from the repository root:

```sh
P=$PWD/hardware/print/easythreed-x1
orca-slicer --load-settings "$P/machine.json;$P/process.json" --load-filaments "$P/filament.json" \
  --arrange 1 --orient 0 --slice 0 --outputdir out hardware/models/clean-touch/front.stl
```

If the first layer does not stick, try 200-205 °C in `filament.json` before anything else.

Machine limits were cross-checked with [JacekJagosz's X1 profile](https://github.com/JacekJagosz/Easythreed-X1-PrusaSlicer-config) and [these X1 notes](https://sharedmemorydump.net/easythreed-x1).
