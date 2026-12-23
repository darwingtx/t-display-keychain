# T-Display Keychain

A 3D-printed keychain that shows images and preset designs on a [LilyGO T-Display](https://lilygo.cc/products/t-display) (ESP32, 1.14" 135x240 screen). Images will be loaded from a web page over Bluetooth or USB.

## Status

- [x] Case: four proposals, not test-printed yet
- [ ] Firmware: show stored images and presets
- [ ] Web page: upload images over Web Bluetooth and Web Serial
- [ ] Rechargeable battery ([read this before buying one](docs/battery.md))
- [ ] Mobile app

## Case proposals

| | Slim | Clean | Console | Tag |
|---|---|---|---|---|
| Size with ring tab (mm) | 30.2 x 71 x 16.5 | 30.2 x 71 x 16.5 | 42 x 71 x 17.5 | 62.8 x 65.5 x 10.9 |
| Largest battery (mm) | 25 x 40 x 5 | 25 x 40 x 5 | 30 x 40 x 6 | 30 x 40 x 6 |
| Battery position | behind the board | behind the board | behind the board | beside the board |
| Screws (M2x6 self-tapping) | 2, plus side snaps | 2, plus side snaps | 4 | 4, plus side snap |
| Best for | smallest in a pocket | plain front, no buttons | retro look, longer runtime | thinnest, room for a sticker |

Battery sizes are the real outer size, including the protection board and tape.

### Slim
![Slim case: front, back and exploded view](docs/images/slim.png)

### Clean
Slim without buttons. Uploading firmware over USB does not normally need them, because the board resets itself. The RESET pinhole stays for recovery. With no button to wake it, the firmware must wake on a timer or a touch pad.

Two more versions of it add controls. See the [wiring guide](docs/wiring.md):

- `clean-touch` (recommended): 3 mm longer, with room for a TTP223 touch module.
- `clean-switch`: with an opening for a power switch, and room for a touch wire.

![Clean case: front, back and exploded view](docs/images/clean.png)

### Console
![Console case: front, back and exploded view](docs/images/console.png)

### Tag
![Tag case: front, back and exploded view](docs/images/tag.png)

## Printing

Files are in `hardware/models/<design>/`: STL to print, STEP to edit. Print one `front`, one `back` and two `button` (Clean has none).

- **EasyThreed X1:** [ready-to-print G-code and settings](hardware/print/easythreed-x1/README.md) for `clean-touch`, in PLA.
- **Material:** PETG if your printer has a heated bed. PLA works too, but can soften in a hot car, and the charger warms the case.
- **Settings:** 0.4 mm nozzle, 0.2 mm layers, 3 walls, 20% infill. The STLs are already oriented, outer face down, no supports.
- **Print `front` first** and test the board in it before printing the rest. If it is tight or loose, change `GAP` in `hardware/case.py`.

The board must have **no header pins soldered**: the case presses on those pads.

## Assembly

1. Put the two buttons in the front shell, flange inside (skip this for Clean).
2. Lower the board in, screen towards the window and USB in its slot.
3. Stick the battery to the back shell with thin foam tape. Cover the back of the board with Kapton tape.
4. Check battery polarity, then plug it in ([how](docs/battery.md#polarity)).
5. Route the wires away from the posts and screws, close the case and tighten gently.

RESET is reached with a paper clip through the hole in the side. Attach the ring to the tab, near the antenna end; test Bluetooth range with the ring on.

## Changing the design

```sh
uv run hardware/case.py         # all designs
uv run hardware/case.py slim    # just one
```

The script stops if a shell collides with the board, buttons, USB plug or battery. Board dimensions come from LilyGO's [STEP model](https://github.com/Xinyuan-LilyGO/TTGO-T-Display/tree/master/3d_file). The USB socket is missing there, so its position was measured from LilyGO's product photo.
