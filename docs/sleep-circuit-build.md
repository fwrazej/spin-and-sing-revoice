# Stage 3: the sleep circuit (build guide)

Goal: after a minute with nothing happening, the Pico cuts the DFPlayer's power and naps (about 1 mA instead of about 85 mA).
Touching the wheel or a switch wakes it. The firmware is already written (`firmware/main.py`, `sleep_until_touched`) and stays
**switched off** (`PLAYER_POWER = None` in `config.py`) until this circuit exists.

## The idea

A second IRLZ44N (Q2) sits between the DFPlayer's ground and the toy's switched ground. A Pico pin (GP5) drives its gate; a 10 kohm
resistor keeps the gate low when the Pico is asleep. Gate high = DFPlayer powered. Q1 (the master switch) is unchanged.

```
DFPlayer GND ---- Q2 drain
                  Q2 source ---- switched ground (Pico GND, row 8; same net as Q1's drain row)
                  Q2 gate ---- Pico GP5 (pin 7)  and  10 kohm to Q2's source row
```
The DFPlayer's other wires stay as they are (VCC on VSYS, TX/RX/BUSY to the Pico, speaker on SPK_1/SPK_2). The speaker pins are never
connected to ground.

## Build it one small step at a time (batteries out and USB unplugged while wiring)

1. **Check the second MOSFET** (diode setting, black probe on the tab, red probe on the right pin: about 0.5 V; tab to middle pin beeps).
2. Place it in three neighbouring rows, call them G (left pin), D (middle) and S (right pin).
3. **10 kohm resistor** (check: reads about 10.0 on the 200K range) between row G and row S.
4. **Jumper from row S to the Pico ground row 8** (the switched ground).
5. **Jumper from row G to the Pico's GP5** (left-hand row 7).
6. **Move the DFPlayer's ground wire:** take it off the Pico ground and plug it into row D. (This is the step that is easy to forget: if the
   DFPlayer is still grounded directly, the circuit does nothing.)
7. Resistance check between the red and blue stripes (batteries out): "1" in Off, about 98 in a mode.
8. Plug in USB, set `PLAYER_POWER = 5` in `firmware/config.py`, deploy (`tools/deploy.sh`). The toy should behave exactly as before.
9. **Sleep test:** temporarily set `IDLE_MS = 15000`, deploy, leave the toy alone for 15 seconds (USB serial drops while it sleeps),
   then touch the wheel. After about 1.5 s the toy should answer as usual. Set `IDLE_MS` back to 60000 afterwards.
10. **Measure the idle current** on batteries (meter in series with the battery plus, 20 mA range): expect about 1 to 2 mA asleep.

## Known trade-offs
- After a sleep, the first touch takes about 1.5 s to be answered (the DFPlayer needs that long to read the card).
- If the toy is on USB while it sleeps, the computer loses the connection. Press the wheel to wake it.

## Result (2026-11-11)
Built on the breadboard exactly as above (second IRLZ44N on the other half of the board: its source row joined to the first MOSFET's drain row, the DFPlayer's GND moved onto
its drain row, gate on GP5 with a 10 kohm pull-down; the 10K measured 9.7). With `PLAYER_POWER = 5` the toy behaves as before on USB, and with `IDLE_MS = 15000`
it went quiet and woke on a wheel click, answering after about 1.5 s. `IDLE_MS` is back at 60000. **Not yet measured:** the asleep current on batteries
(best done on the finished stripboard).
