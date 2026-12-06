# Wheel codes (real toy, mapped 2026-11-09)

What the Pico reads from the wheel at each of its 27 positions. These come from `firmware/maps.py`
(`WHEEL_MAP`), which `tools/map_inputs.py wheel` writes, so **edit by re-mapping, not by hand**.

## How to read the table

- The five wheel code wires go to Pico pins as follows (CON5-1, the black wire, is the common and goes to ground):

| Wire | CON5-2 | CON5-3 | CON5-4 | CON5-5 | CON5-6 |
|---|---|---|---|---|---|
| Pico pin | GP6 (pin 9) | GP7 (pin 10) | GP8 (pin 11) | GP9 (pin 12) | GP10 (pin 14) |

- **Code** is five digits in that order (GP6, GP7, GP8, GP9, GP10). **`0` = that wire is connected to the common
  (ground), `1` = open** (the Pico's internal pull-up holds an open wire high).
- **Wires joined to the common** lists the CON5 numbers that read `0`, e.g. `2, 4, 5, 6` means CON5-2, CON5-4,
  CON5-5 and CON5-6 are connected.
- **Track** is the clip number in each mode's folder (`01/` ABC, `02/` Animals, `03/` Music): track 1 = A ... 26 = Z,
  27 = the spiral.

| Position | Track | Code | Wires joined to the common |
|---|---|---|---|
| A | 1 | `01000` | 2, 4, 5, 6 |
| B | 2 | `01010` | 2, 4, 6 |
| C | 3 | `01011` | 2, 4 |
| D | 4 | `00011` | 2, 3, 4 |
| E | 5 | `00010` | 2, 3, 4, 6 |
| F | 6 | `00000` | 2, 3, 4, 5, 6 |
| G | 7 | `00001` | 2, 3, 4, 5 |
| H | 8 | `00101` | 2, 3, 5 |
| I | 9 | `00100` | 2, 3, 5, 6 |
| J | 10 | `00110` | 2, 3, 6 |
| K | 11 | `00111` | 2, 3 |
| L | 12 | `10111` | 3 |
| M | 13 | `10110` | 3, 6 |
| N | 14 | `10100` | 3, 5, 6 |
| O | 15 | `10101` | 3, 5 |
| P | 16 | `10001` | 3, 4, 5 |
| Q | 17 | `10000` | 3, 4, 5, 6 |
| R | 18 | `10010` | 3, 4, 6 |
| S | 19 | `10011` | 3, 4 |
| T | 20 | `11011` | 4 |
| U | 21 | `11010` | 4, 6 |
| V | 22 | `11000` | 4, 5, 6 |
| W | 23 | `11001` | 4, 5 |
| X | 24 | `11101` | 5 |
| Y | 25 | `01101` | 2, 5 |
| Z | 26 | `01001` | 2, 4, 5 |
| spiral | 27 | `01100` | 2, 5, 6 |

## Notes

- **A clean Gray code:** each position differs from the next by exactly one wire, except **Z to the spiral**
  (two wires), which a ring of 27 positions cannot avoid.
- **Position A is told apart from the spiral only by the CON5-4 contact**, which is weak at A (100 to 200 ohms;
  the meter's beep test calls it open but the Pico reads it as connected). If A and the spiral ever swap while
  the wheel sits still, clean the wheel tracks with isopropyl alcohol on a cotton bud.
- **The meter and the Pico can disagree.** The beep test only fires below about 50 ohms; the Pico sees weaker
  contacts too. Always map with the Pico, never from meter readings.
- **The wheel chatters** at every click (thousands of flickers in a short spin). The firmware handles it with a
  15 ms debounce and judges a spin as 6 letters travelled in 0.4 s. See `teardown-notes.md` and `spinlogic.py`.
- The first four letters read with the meter (CON5-2 to CON5-6 against CON5-1) on 2026-11-09 were
  A = 2, 5, 6; B = 2, 4, 6; C = 2, 4; D = 2, 3, 4. B, C and D match the table. A differs only by the weak CON5-4 contact.
