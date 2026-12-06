# Lessons and gotchas

Things that cost time once. Read this before debugging.

## Talking to the Pico
- `mpremote exec`, `run` and `fs ...` **stop the toy program**. Always finish with `mpremote reset`.
- After a plug or reset the USB port can vanish for a few seconds. "no device found" or "port in use" usually means it has
  not re-appeared yet. Wait, then use the explicit port: `.venv/bin/mpremote connect /dev/cu.usbmodem1101 ...`.
- Only one mpremote at a time can hold the port. A long-running command (a timed hold, `run`) blocks every other one.
- MicroPython's `print()` has no `flush=` argument (it raises an error). A command that errors can fail silently if its
  output is only checked later: **confirm the output says it started** before telling someone it is running.

## Wiring
- A Pico pin that is not fully pushed into the breadboard looks like a dead wire. Press it down first.
- Breadboard rows on the Pico's right-hand side are 41 minus the pin number (see `pin-map.md`). Say "pin" or "row" clearly.
- A wire plugged into the same row as the resistor's pin-side leg bypasses the resistor. Check where the grey wire sits.
- A speaker wire broke at its joint once. Use heat shrink and strain relief on the speaker joints.
- Heat shrink must slide over the jumper's plastic end to reach the joint: start with tubing about 4 to 5 mm across and try one piece.

## Powering a new circuit (batteries)
- **Before the batteries go in, measure the resistance between the + and - rails** (meter on 200K, batteries out, battery jumpers plugged in).
  A healthy circuit reads "1" (open) or a high number. 0.00 means a short. (2026-11-11: a leftover yellow jumper higher up the board bridged
  the red and blue rails; it made the battery jumpers hot and smell of plastic. The beep test had missed it because it was done with the battery
  jumpers unplugged.)
- Take the batteries out at the first smell or warmth. Thin jumpers heat in seconds.
- Check the batteries: three fresh alkalines read about 1.5 V each and 4.5 to 4.7 V together. 3.4 V total meant tired or rechargeable cells.
- Don't leave loose measuring jumpers standing in the rails. Probe the bare legs of parts instead, or hold a spare jumper only while measuring.
- Continuity (beep) only works with the batteries out; with cells in, the meter sees their voltage.

## Resistors and lights
- **470R** (470 ohm: yellow, violet, black, **black**, brown) is not **470K** (470,000 ohm: yellow, violet, black, **orange**, brown).
  Read a 5-band resistor starting from the end away from the tolerance (brown or gold) band. On the meter's 200K range a
  470K resistor shows a lone "1".
- Meter in diode mode: the red probe is the positive side. D1 and D2 are both: grey = +, the other wire = -.
- A pin voltage that sags (about 2.1 V instead of 3.3 V) means the LED is conducting. The lights are hard to see: use a dim room.
- Running an LED with no resistor works but is hard on the LED and the pin. Always fit the 470R.

## Sound and timing
- The DFPlayer's BUSY wire still shows the previous clip for a moment after a new play or stop command. Ignore it for about 250 to 400 ms.
- Stepping the volume down before a stop (a fade-out) freezes the Pico for about 0.15 s, which made hard spins miss. It is
  switched off (`FADE_STEPS = []` in `config.py`); a non-blocking version is still to be built.
- Some clips start with a click that is part of the file (the mouse click from pressing Record). Trim it in `prepare_audio.py`.
- The microSD card in use is fake. Do not use it in the finished gift.

## Decisions made on purpose
- Landing on a letter cuts the spin song, and the next spin sings it from the top (the original resumed where it left off).
- A spin is "6 letters in 0.4 s"; rolling letter by letter, even quickly, only announces letters.
- Low volume is 16, high is 26 (low was lowered from 20 because it was too loud).
- CON4-5 and CON4-6 are wired to the Pico (GP14 and ground) so it can see Off while the toy is on USB power. In the finished toy
  they move over to the power circuit instead.
- The lights blink while spinning and stay solid while the landed clip plays.

## Stripboards and the power circuit (2026-11-11)
- On the stripboards the copper strips run **lengthwise**. A Pico must lie **across** the strips (one strip per pin), so it needs a board at least 20 strips wide:
  cut it from the **large** board. The small board (about 10 strips wide) suits the DFPlayer (8 pins per row) and the power parts.
- Breadboard halves: the five holes of a numbered row on one side of the centre gap are joined; the two sides are NOT joined. Nothing needs to cross the gap except by a jumper.
- Name a MOSFET's pins **left, middle and right** (printed side facing you): left = gate, middle = drain, right = source. The metal tab is the drain.
- Body-diode test on a MOSFET (diode setting): black probe on the **tab**, red probe on the right pin reads about 0.5 V; thin pins are hard to probe, so use the tab.
- Never feed the Pico USB and batteries at the same time. On USB the slider's Off reads as Animal (the Pico sees only two mode wires); on batteries Off cuts all power.
- When the toy sleeps, USB serial drops (the computer loses the Pico) until something wakes it. The temporary `AWAKE_LED = True` option lights the Pico's green LED while awake.
- Measuring points: the jumpers' metal tips hide inside the holes. Probe a part's leg, or plug a spare jumper in and probe its free end, and never leave two loose spare jumpers where they could touch.

## Identifying unlabelled wheel wires (2026-11-11)
The CON5 flags fell off, and one wire was soldered into the wrong hole before it was noticed. A flag-free way to tell the CON5 wires apart (batteries out, meter on beep, one probe on the black common CON5-1):
wheel on **E**: only CON5-5 does not beep; **G**: only CON5-6; **C**: CON5-3, 5 and 6; **H**: CON5-4 and 6; CON5-2 always beeps. Beeps between two code wires are normal (the wheel joins both to the common), so
check a soldered board by testing the strips against the common's strip, not wire against wire. Re-flag wires the moment they are identified, and check the flag out loud before soldering.

## The planner is drawn from the pale-green (component) side (2026-11-12)
The stripboard planner shows the board as you see it from the **pale-green side**, with the copper strips drawn as if see-through. For Board D the user prepared the board as if the picture were
the copper-side view, so the DFPlayer ended up at the opposite end. It was caught before any soldering; the layout was mirrored and re-checked instead of starting a new board. Before
cutting or drilling anything, say which side you are looking at and which end each part goes at; if in doubt, put the loose part on the board the way it will really sit and check the photo.

## Soldering the stripboards (2026-11-12 and 13)
- **A joint that will not take solder is a flux or cleanliness problem, not a heat problem.** Use the flux pen, tin the wire end and the pad separately, then join them with a short touch (about 350 C). Holding the iron on longer scorched Board D's copper and board
  (a patch next to the DFPlayer end) and smeared solder across three strips. If a hole will not take solder, stop, let it cool, clear it, and try again with flux; or bridge with a short wire.
- After any solder mess, **meter the strips in the area**: the strip must beep along its length and not beep to the strips next to it.
- **Pull-test every joint, and strain-relieve the ones that move.** Wire 3's Board D end broke off its joint while the board was being put away. Heat shrink and a dab of hot glue on the long wires.
- **A joint is not "done" until it is checked against the list.** On 2026-11-13 wire 4 was assumed to be soldered and was never made. Tick the planner's `#j` list only after the meter check, and re-count the wires before powering.
- **Capacitor check on the meter:** a charging electrolytic reads low and climbs slowly; red probe on the plus (long) leg. A reading that is **negative** and creeps toward zero means leftover charge or the probes the wrong way round: discharge it (touch both legs for 2 s) and repeat with the red probe on the plus leg.
- **The DFPlayer's pin rows are 7 holes apart** (0.7 in), not 6. Measure from a photo or the real module before drawing a layout.
- **Say which side you are looking at.** The planner shows the pale-green side; soldering happens on the copper side, which is the mirror image left to right. Name rows (1 to 9 from the top) and "toward the DFPlayer" or "toward the capacitor" rather than left and right.
- When blocked waiting for parts, passive meter tests (end-to-end beep, neighbours) are still worth doing; powered tests wait.

## Testing the finished boards on USB (2026-11-24)
- **The Pico's USB port name can change** after a replug (`/dev/cu.usbmodem1101`, `...2101`). List the devices first (`ls /dev/cu.usbmodem*`) and use whichever shows.
- **The toy sleeps after 60 s of nothing, and its USB connection drops.** An `mpremote` command that hangs with no output usually means it is asleep: unplug and replug USB, then run the command within a minute.
- **`mpremote run` stops the toy program and leaves pins as they were set;** the toy only runs on its own again after a reset or replug.
- **A finger on the DFPlayer's bare pins starts a track by itself** (the unused IO and ADKEY pins are touch-sensitive). It is not a response to the Pico.
- **If the DFPlayer is powered but sends nothing, measure at the module's own pins, not at the strip under the board.** With the Pico driving GP0 low, the RX pin on top of the module should read about 0 V; 3.3 V there means the socket is not gripping the pin (or the socket joint is cold), even if the strip underneath reads 0 V. We fixed it by reflowing the socket joints and soldering the module's RX and TX pins to their sockets.
- **Voltage checks find a floating ground fast:** the DFPlayer's VCC to its own GND should read about 5 V; 0.9 V meant its ground was floating (a speaker/ground solder bridge on Board D rows 7 to 9). The three joints there are diagonal neighbours: keep them apart.
- **Liquid electrical tape over a solder joint makes it unsolderable and hides a broken joint.** Peel it off (do not heat it) and clean with isopropyl before re-soldering; use heat shrink or hot glue for strain relief instead.
- **When letters read wrong in a pattern, find which wheel wire is stuck** with the beep test at one letter (K: only CON5-2 and CON5-3 join the common) before changing firmware.
- **A DFPlayer that has power and a good RX line but will not answer may only need a real power cut** (GP5 low for 3 s, then high) rather than a quick restart (2026-12-03, cause unproven).
- **With the DFPlayer switched off (low-side switch), its ground floats up and its pins read high.** A voltage reading taken while the switch is off or the toy is asleep (about 0.9 V across the module) is not a fault: hold GP5 high first.
- **A switch that is stuck on one setting usually means one of its wires pulled out of the board, not a broken switch** (2026-12-06: VOL-b out of pin 3). The Pico's live input readings (mode and volume bits) show it at once.

- **Two wires in each other's holes look like a wiring fault that depends on the slider position** (2026-12-06: CON4-4 and CON4-3 swapped, so Music never worked and pins 15 and 16 beeped only in Music). Test each wire against its neighbours in every switch position, and flag wires with tape the moment they are identified.
- **A bent MOSFET tab touching the DFPlayer's header pins shorts the battery** (the tab is the drain, the switched ground). Insulate the tab with tape.
- **A wheel line stuck open makes some slow clicks 'register nothing'**: the Pico reads the new position as the same letter as the last, so nothing new is announced.
