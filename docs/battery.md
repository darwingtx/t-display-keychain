# Battery

## What to buy

A **3.7 V LiPo cell (4.2 V when full), 500 mAh or more, with a built-in protection board**.

| Design | Largest battery | Typical capacity |
|---|---|---|
| Slim, Clean | 25 x 40 x 5 mm | about 500 mAh |
| Console, Tag | 30 x 40 x 6 mm | about 700 mAh |

**Do not use a "3.2 V" or "3.3 V" rechargeable cell.** Those are usually LiFePO4, which must stop charging at about 3.6 V. The T-Display charges to 4.2 V and would overcharge it. The 3.3 V in the board's documentation is what its regulator gives the ESP32, not the battery voltage.

## Charging

The board already has a charger (TP4054). Plug in the battery and charge over USB-C; no extra module is needed.

- **Charge current is about 500 mA.** It is set by R35 = 2 kΩ (I = 1000 / R). At the usual 1C limit, the cell needs at least 500 mAh. Check the maximum charge current in its datasheet.
- **For a smaller cell**, replace R35: 4 kΩ gives 250 mA, 10 kΩ gives 100 mA.
- **The schematic shows no low-voltage cut-off.** This is why the cell needs its own protection board.
- **Heat:** the charger can dissipate around 0.65 W (5 V in, 3.7 V cell, 0.5 A). Check the temperature during the first charge with the case open. Stop if the cell feels hot.

## Polarity

**A reversed plug can destroy the board.** The socket is a 2-pin, 1.25 mm pitch JST type. Many batteries use the larger 2.0 mm plug, and there is no standard for which wire goes where. Wire colours are not proof.

1. With the battery unplugged and USB disconnected, set a multimeter to continuity. Find which socket pin connects to a GND pin on the board: that is negative.
2. Measure the battery plug in DC volts to find its positive contact.
3. Compare them. If they are swapped, move the contacts in the plug one at a time. Never let the two wires touch.

## Safety

- Never puncture, bend or squeeze the cell. Leave the design's spare room for swelling.
- Keep screws and sharp wire ends away from it. Use only M2x6 screws.
- Charge attended, on a non-flammable surface, and not below 0 °C or above 45 °C.
- Discard the cell at a battery collection point if it is swollen, dented or hot.
- Do not connect a battery to the 3V pin. Do not feed the 5V pin while USB is connected.

## Runtime

Rough estimate, not measured: with the screen on and an average draw of 80 mA, 500 mAh lasts about 5 to 6 hours. The backlight and radio dominate, so the firmware should:

- dim the backlight and turn it off after a timeout;
- turn Bluetooth on only when loading images;
- use deep sleep with wake on a button (Clean: timer or touch pad), and drive GPIO14 low first. [Published measurements](https://done.land/components/microcontroller/families/esp/esp32/developmentboards/esp32s/t-display/) are about 0.3 mA asleep, against about 9 mA if this is not done;
- read the battery on GPIO34 (half the real voltage, with GPIO14 high). The reading is not valid while USB is connected.

At 0.3 mA, 500 mAh lasts about two months. For longer storage, unplug the battery or build the [power switch board](wiring.md). Do not put a small slide switch directly in the battery wire: many are rated for 300 mA or less, and charging takes about 500 mA.

Source for the circuit: LilyGO's [schematic](https://github.com/Xinyuan-LilyGO/TTGO-T-Display/tree/master/schematic). Board revisions may differ.
