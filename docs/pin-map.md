# Pin map (Pico on the breadboard, as of 2026-11-09)

> **History.** The Pico's toy wires now live on Board P (stripboard), and the same pins are used there: see `stripboard-layouts.md` for the finished boards and the six joining wires. The pin numbers and what each pin does below are still right.

One page with every Pico pin we use. Pin numbers are the physical pins (USB socket at the top, pins 1 to 20 down the left,
pins 21 to 40 up the right). On the breadboard, **left-hand rows are numbered by pin** (row 9 = pin 9). **Right-hand rows are
41 minus the pin number** (pin 21 sits in row 20, pin 23 in row 18, pin 39 in row 2). Say "pin" when you mean the Pico and
"row" for the breadboard, to avoid mixing them up.

| Pin | Name | Connected to |
|---|---|---|
| 1 | GP0 (UART TX) | 1 kohm resistor, then DFPlayer RX |
| 2 | GP1 (UART RX) | DFPlayer TX |
| 3 | GND | free for toy grounds. (The DFPlayer's GND no longer goes here: since 2026-11-11 it goes through Q2.) |
| 4 | GP2 | DFPlayer BUSY |
| 5, 6 | GP3, GP4 | free |
| 7 | GP5 | **gate of the second MOSFET (Q2), the sleep switch**: HIGH = DFPlayer powered (added 2026-11-11) |
| 8 | GND | the **switched ground**: joined to the first MOSFET's drain row (2026-11-11); D2 purple when the lights are on the Pico |
| 9 | GP6 | wheel CON5-2 |
| 10 | GP7 | wheel CON5-3 |
| 11 | GP8 | wheel CON5-4 |
| 12 | GP9 | wheel CON5-5 |
| 13 | GND | wheel common CON5-1, and one green volume jumper |
| 14 | GP10 | wheel CON5-6 |
| 15 | GP11 | mode slider CON4-3 (ABC) |
| 16 | GP12 | mode slider CON4-1 (Music) |
| 17 | GP13 | the other green volume jumper |
| 18 | GND | mode slider common CON4-4 (CON4-6 moved to the battery + rail on 2026-11-11) |
| 19 | GP14 | free (CON4-5 moved to the power circuit's MOSFET gate on 2026-11-11) |
| 20 | GP15 | D2 light: pin -> 470R resistor -> free row where the grey (+) wire sits |
| 21 | GP16 | D1 light: pin -> 470R resistor -> free row where the grey (+) wire sits (right-hand side, row 20) |
| 23 | GND | D1 beige/brown (-) (right-hand side, row 18) |
| 39 | VSYS | battery + from the master-switch rig's red rail (2026-11-11); also the DFPlayer's VCC |

Other connections that are not Pico pins: the factory speaker's two black jumpers go to DFPlayer SPK_1 and SPK_2 (never to GND);
the DFPlayer's own GND connects to Pico GND. CON4-2 and CON4-7 are unused and taped. Settings live in `firmware/config.py`;
the readings each position gives are in `firmware/maps.py` and `docs/wheel-codes.md`. Mode readings (GP11, GP12), from 2026-11-11 (two mode wires):
ABC 01, Animal 11, Music 10 (the Pico never sees Off: the power switch cuts its power). Volume (GP13): 0 = high, 1 = low.

## Since 2026-11-11 (power circuit on the breadboard)
Battery + goes to the red rail of the MOSFET rig, battery - to the blue rail. Q1 (master switch): gate row = CON4-5 with a 100k to the blue rail, source row = blue rail,
CON4-6 = red rail, drain row = the switched ground = Pico ground (row 8) and Q2's source row. Q2 (DFPlayer switch): gate row = GP5 (pin 7) with a 10k to its source row,
drain row = the DFPlayer's GND. The Pico reads only two mode wires now (GP11, GP12). Lights are not plugged in at the moment. The finished boards are drawn in `stripboard-layouts.md`.
