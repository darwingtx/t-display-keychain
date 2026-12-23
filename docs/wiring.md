# Wiring

Read [the battery guide](battery.md) first. None of these circuits has been built and tested yet.

| | Option A: touch module | Option B: power switch |
|---|---|---|
| Case | `clean-touch` | `clean-switch` |
| You need | TTP223 module (HW-763), 3 thin wires | Perfboard, AO3401A MOSFET, 100 k resistor, SS12D00-type slide switch, copper tape |
| Soldering | Easy | Small parts |
| Turns fully off | No, it sleeps | Yes, on battery |

**Start with option A.** It wakes the screen or changes the image with a touch on the back. Build option B only if you want to store the keychain for months without unplugging the battery.

## Option A: TTP223 touch module

The engraved ring on the back cover marks where to touch.

![Clean-touch case: front, back with touch mark, and exploded view](images/clean-touch.png)

![Touch module wiring and placement](images/wiring-touch.svg)

| Module | T-Display pad |
|---|---|
| VCC | 3V (top right, seen from the screen side) |
| I/O (or SIG, OUT) | 37 |
| GND | G (top left, seen from the screen side) |

This is for the red HW-763 board (11 x 14 x 1 mm). Pin order and size vary on other TTP223 boards, so read the labels.

1. Measure the module. The pocket fits 11 x 14 mm. For another size, change `TOUCH_MODULE` in `hardware/case.py`.
2. Remove its header pins if it has them.
3. Leave the solder pads A and B open, as they come. The output is then normally high only while touched. If yours stays on after a touch (self-lock mode), one of the pads is bridged: remove that solder. Which pad does what varies by module.
4. Solder the three wires, about 40 mm long and 30 AWG. On the module, bring them in from the component side and trim them flush on the flat side. On the T-Display, solder from the back and keep the front bumps low.
5. Power the board over USB without the battery. Measure the I/O pin: about 0 V, and about 3.3 V when touched. **Do not connect VCC to 5V**; the ESP32 pins only accept 3.3 V.
6. Lay the module in the pocket with the flat side against the back cover, the components facing the T-Display and the three holes next to the battery. VCC, I/O and GND then line up with their pads and no wires cross. Test the touch through the cover, then fix it with thin double-sided tape.

The firmware should wake on GPIO37 going high, and ask for a long touch so it does not wake in a pocket.

## Option B: power switch on perfboard

![Power switch wiring, perfboard and placement](images/wiring-switch.svg)

Many small slide switches are rated for 300 mA or less, but charging takes about 500 mA. The MOSFET carries that current and the switch only controls it.

1. Cut 3 x 3 holes from a 2.54 mm perfboard with separate round pads (not strips). Sand the edges smooth.
2. Fit the switch from the component side. Trim its pins to 1 mm.
3. On the solder side, add the MOSFET and the resistor (0805 or 1206). Join only the pairs shown.
4. Check with a multimeter, **with no battery**: there must be no continuity between A3, B3, B2 and B1, except that the switch joins B2 to B1 (ON) or to B3 (OFF).
5. Solder C1 to the T-Display G pad, and GPIO27 to the copper tape. Cover the tape with Kapton so it cannot touch the metal button under it.
6. Unplug the battery. Cut **only the red wire**, and insulate the battery end at once. Leave the black wire whole.
7. Solder the plug's red wire to A3. Solder the battery's red wire to C3 last.
8. Before plugging in, measure the plug: battery voltage when ON, and close to 0 V when OFF (a multimeter can show a small leakage reading).
9. Cover the board with Kapton. Glue the switch in place before the battery goes in, and let it cure.

Charge with the switch **ON**. When OFF, current can still reach the battery through the MOSFET, but it charges poorly and makes heat.

The switch opening fits a body of about 8.6 x 3.7 x 3.5 mm with a 4 mm lever. Measure yours first. Check that the key ring does not push the lever.

## Both options

- Never solder on the battery tabs or near the cell.
- Wires near the top of the board are close to the antenna. Keep them short and test Bluetooth range before closing the case.
