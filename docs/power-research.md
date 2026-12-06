# Power and battery life: research notes

> **History, 2026-11-13.** The designs below were built on the breadboard and proved (stages 1 to 3, sleep and wake, battery run). They are now being built on the stripboards (`stripboard-layouts.md`); the asleep current is the one number still to be measured on the finished boards. Current state: `STATUS.md`.

Written 2026-11-08, before any soldering to the real toy. **Nothing here has been measured on our own
hardware yet.** Every number is from the web or is my estimate, and is labelled as such.

## The problem

The original toy sits in a toy box for months on 3 AA batteries and still works, because its sealed chip
sleeps on micro-amps and the mode slider has a real Off position. The Pico and the DFPlayer do not do
that by themselves. If we do nothing, the batteries are flat in about two days.

## What we know (and how reliable it is)

| Item | Figure | Source / confidence |
|---|---|---|
| Alkaline AA capacity | about 2,800 mAh to 0.8 V per cell at a 25 mA drain | Energizer E91 data sheets (copies on rapidonline, farnell, etc.). Reliable, but our electronics stop working well before 0.8 V per cell, so **plan on about 2,000 mAh** (my estimate) |
| Pico awake, MicroPython | about 26 mA | One forum post ([Pimoroni](https://forums.pimoroni.com/t/pico-rgb-keypad-min-power-draw/25317)). Anecdote, no setup given. **Measure it** |
| Pico `lightsleep` in MicroPython | about 1.5 to 1.9 mA average (about 1 mA at best, 0.3 mA "dormant" with raw register tricks) | [Stanford measurement](https://cs.stanford.edu/people/nick/low-power-pico), [MicroPython pull request 8832](https://github.com/micropython/micropython/pull/8832), [Core Electronics forum](https://forum.core-electronics.com.au/t/pi-pico-sleep-dormant-states/12584/11). Real measurements, but not on our version or our board |
| DFPlayer standby | about 20 mA | Commonly quoted ([done.land](https://done.land/components/audio/playback/dfplayermini)); not a bench measurement |
| DFPlayer "sleep" command | reports range from 0.4 µA to no saving at all | Forum posts that disagree. **Don't rely on it** |
| DFPlayer playing | roughly 60 to 200 mA, depending on volume and wiring | Forum posts; one user's 200 mA fell to 60 mA once the speaker was wired correctly |

## Our own measurements (2026-11-08, cheap meter on its 200 mA range, in series with 3 AAs into VSYS)

| State | Reading | Notes |
|---|---|---|
| Whole rig idle (Pico running our firmware, DFPlayer with card, speaker connected) | **about 85 mA** (84.5 to 86) | **About double my 46 mA estimate.** At 2,000 mAh that is roughly **a day** of idle battery life |
| Same rig, a clip playing (volume 20) | peaked about **102 mA** | A slow meter may miss short peaks. Playing costs only about 17 mA more than idle |
| Pico alone, running our firmware (DFPlayer VCC and its serial wire disconnected) | **about 18.5 mA** (about 20 mA while the LED was on for the first few seconds) | So the **DFPlayer's idle draw is about 66 mA** (85 minus 18.5), far above the roughly 20 mA quoted online. May be a clone chip, the speaker amplifier, or the card. Not investigated |
| Pico alone in timed light sleep (`tools/sleep_test.py`: wake every 50 ms, read the 8 input pins, sleep again) | **about 1.2 to 1.3 mA** (steady) | Measured after the 10 s awake window. About 15 times less than awake. Wake-by-polling works; no pin interrupt needed |

Pack voltage under load was not recorded.

**Implication:** cutting the DFPlayer's power saves about 66 of the 85 mA. Even then, the Pico awake
(18.5 mA) would flatten the batteries in about 4.5 days, so the Pico must sleep as well.

## What each design gives (planning figure 2,000 mAh; our measured currents, my arithmetic)

| Design | Idle draw | Idle battery life |
|---|---|---|
| A. Do nothing: Pico awake + DFPlayer on | **85 mA** (measured) | **about 1 day** |
| A2. DFPlayer power cut, Pico left awake | about 18.5 mA (measured) | about 4.5 days |
| B. DFPlayer power cut when idle, Pico in light sleep | about 1.25 mA (measured; plus switch leakage, not measured) | **about 67 days (9 to 10 weeks)** |
| C. As B, plus a true "off": the Off position of the mode slider disconnects the batteries | about 0 | shelf life (months to years) |

Before measuring, my guesses were under 2 days, about 6 weeks and shelf life. Measuring made A worse
and B better.

Playing time is small by comparison: about 15 minutes a day at about 150 mA is roughly 40 mAh a day, so
roughly 7 weeks of daily play per set of batteries. Idle drain is the thing that matters.

## Findings that shape the design

1. **Don't trust the DFPlayer's own sleep.** Cut its power instead. A small switch (a MOSFET, an
   electronic switch with no moving parts) controlled by a Pico pin can do that.
2. **A powered-off DFPlayer can still leak power backwards through the UART wires.** Forum reports show
   it drawing current from the microcontroller's TX pin ([thread](https://forum.arduino.cc/t/dfplayer-draws-current-from-the-tx-pins/692691)).
   The fix is software: before cutting power, set the Pico's TX pin to a plain input. Keep the 1 kΩ
   resistor on the Pico-TX-to-DFPlayer-RX wire, and put nothing in series on the DFPlayer-TX wire.
3. **Where the switch goes matters.** A "low-side" N-channel MOSFET (between the DFPlayer's GND and
   ground) can be driven straight from a 3.3 V Pico pin, which is simplest. A "high-side" P-channel one
   is awkward to drive from 3.3 V when the battery is 4.5 V. **Part choice waits for measurements; buy nothing yet.**
4. **Pico sleep should use timed `lightsleep`, not pin wake-ups.** Wake every 50 to 100 ms, glance at the
   wheel pins, go back to sleep. A spinning wheel lasts seconds, so nothing is missed, and it avoids
   unproven GPIO-wake support in MicroPython. **Measured: about 1.25 mA with 50 ms wake-ups.**
5. **The mode slider's Off position might double as a real power switch (the best idea so far, unproven).**
   If the slider connects a wire to the common in every mode but not in Off, that connection could hold a
   battery-side switch (a P-channel MOSFET) closed. In Off the slider is open, the switch opens, and the
   whole circuit draws nothing, just like the original toy. This works only if (a) the slider's contacts
   do behave that way and (b) we find which of its 7 wires is the common. **A multimeter check settles it
   with no soldering.** **Update 2026-11-08: confirmed by multimeter.** Wires 5 and 6 of CON4 are
   connected in ABC, Animal and Music, and open in Off. See the map in `teardown-notes.md`. The slide
   test also passed: the connection stays unbroken while moving between modes, and drops only in Off.
6. **Battery voltage fits.** Three fresh alkalines give about 4.5 to 4.8 V. The DFPlayer accepts 3.2 to
   5.0 V and the Pico's VSYS pin accepts 1.8 to 5.5 V. Lithium AAs would be too high (already in the risks).
7. **Soldering risk is lower than the risk table says.** Every wire from the old board is already freed,
   so the plan is wire-to-wire joints (jumper halves to the toy's wires), not soldering onto fragile pads.

## Things that can be settled before any soldering

1. **Multimeter on the mode slider** (CON4's 7 wires): which wires connect in Off and in each mode.
   This decides whether finding 5 is possible. Free.
2. **Current measurements on the breadboard** with the multimeter in series with the battery pack: Pico
   awake, DFPlayer idle, DFPlayer playing, Pico in timed light sleep. Free, needs care (fused mA range).
3. **Fit check**: measure the case cavity and mock up the Pico (51 × 21 mm) and DFPlayer (about 21 × 21 mm)
   in card. Free.
4. **Firmware**: implement the `sleep` action (stop sounds, set TX to input, cut DFPlayer power, timed
   light sleep, wake on wheel or mode change) and test it with the pretend controls.

## Not researched

- Other microcontroller boards with lower sleep current than the Pico (possible fallback if the Pico's
  1 to 2 mA is judged too high and finding 5 fails).
- Exact MOSFET or load-switch parts.

## Leading circuit design (on paper, not built or tested)

Using **two identical logic-level N-channel MOSFETs** (one kind of part to buy), both "low-side"
(switching the ground side, which can be driven simply):

1. **Master switch (hard Off):** a MOSFET between the toy's ground and the battery −. A 100 kΩ resistor
   holds its gate low (off). CON4 wire 5 goes to the gate, wire 6 to battery +. When the slider is in any
   mode, wires 5 and 6 connect and the gate goes to battery voltage (on). In Off the gate drops to zero
   (off) and nothing draws any current. The slider only passes a trickle (about 45 µA through the resistor).
2. **DFPlayer switch:** a second MOSFET between the DFPlayer's GND and the toy's ground, with its gate on a
   Pico pin. The Pico turns the DFPlayer on only when it needs to play a sound. Before cutting power the
   firmware sets the Pico's serial TX pin to a plain input, so no current leaks into the unpowered DFPlayer.
3. **Mode reading:** wire 4 (the common) to ground; the Pico reads wire 3 (ABC) and wire 1 (Music) with
   pull-ups; neither pulled low means Animal.
4. **Idle:** the Pico sleeps in 50 ms steps (about 1.25 mA). After about a minute idle it stops sounds and
   cuts the DFPlayer; spinning the wheel wakes it.
5. **Smoothing:** a 220 to 470 µF capacitor across the supply helps ride out brief dips (a loud sound, or
   a batteries-nearly-flat sag) so the Pico doesn't reset.

Notes on the part: the [IRLZ44N](https://www.radiolocman.com/datasheet/data.html?di=90811) is the usual
beginner's logic-level choice. Its datasheet gives a gate threshold of 1 to 2 V and on-resistance of
0.035 Ω at a 4 V gate (0.025 Ω at 5 V). No figure is published at 3.3 V, so the DFPlayer switch (driven
at 3.3 V from the Pico) should be tested on the breadboard first; the master switch is driven at battery
voltage (about 4.5 V) and is comfortable. Beware counterfeit or mislabelled parts from marketplaces. **No parts bought yet.**

Still to check before building: that the master MOSFET holds the whole rig on at full speaker volume
(a voltage-drop check), what the DFPlayer draws with the switch in the path, and the leakage when off.


## Stage 1 built and working on the breadboard (2026-11-11)

Master switch with a test LED (D2 + 470 ohm) as the load: red/blue rails from 3 fresh alkaline AAs (4.7 V); CON4-6 to the + rail; CON4-5 to the
IRLZ44N gate with a 100 kohm resistor from gate to the - rail; source to the - rail; drain is the "switched ground" (here returning D2's LED).
The IRLZ44N checked genuine first (diode test 0.56 V source to drain with the tab/black on the drain). The LED lights with the slider in any mode. 
Problems met on the way, all in `lessons-and-gotchas.md` terms: weak/rechargeable cells (3.4 V total), a stray jumper bridging the rails (battery jumpers hot,
plastic smell), and the source-to-minus jumper missing (so the MOSFET could not conduct). Next: Stage 2 (Pico and DFPlayer behind the switch) and Stage 3 (DFPlayer cut by a
second MOSFET under Pico control).

## Stage 2 working on batteries (2026-11-11)

The Pico and DFPlayer now run from 3 fresh alkaline AAs through the master switch, with **no USB**: switched ground = the MOSFET's drain row joined to a Pico ground
(row 8), battery plus from the red rail to the Pico's VSYS (pin 39). Slider on Off: nothing happens. One click to ABC: D2 (still the test load in the MOSFET rig) lights and the
toy says "Spin a letter!". Wheel, three modes, spin song, landing letters and the speaker all worked on batteries; the user heard no resets. Not yet done: the 470 uF capacitor
across the supply, measuring the running current, Stage 3 (second MOSFET cutting the DFPlayer under Pico control, plus the `sleep` code), and moving both lights back to the Pico (D1 on GP16, D2 on GP15).
