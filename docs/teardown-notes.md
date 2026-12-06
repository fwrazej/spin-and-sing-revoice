# Teardown notes

What we found inside our unit. First opened 2026-10-31. Photos are in `photos/`.

## Identity (confirmed)

- Underside moulding: **ITEM NO. 10242** (`IMG_6064`). Right model.
- Main board silkscreen: **"Leap Frog © 2006 · Discovery Ball Main PCB · 303-000905-01 · 00373-00"**,
  date code **2007.01.08**, "R5RoHS" (`IMG_6067`, `IMG_6068`). LeapFrog reused the Discovery Ball
  board name for this toy.

## Main board

- Green side (`IMG_6067`/`6068`): the processor is a **chip-on-board blob** (black epoxy dome in
  the middle). No part number, no memory chip, no programming header. This settles it: the
  factory sounds can't realistically be replaced, so **we replace the electronics** (the
  report's recommended plan).
- Brown side (`IMG_6070`/`6071`) has the labelled connections. **Everything is soldered; there
  are no plug-in sockets.**

| Label | What's there | Our reading |
|---|---|---|
| BAT | White + black wires from the battery box | Battery power. Which colour is + still to be measured |
| VOL | Two green wires | Volume switch: a simple two-wire switch, one Pico input |
| SPK | Two wires to the red housing (speaker) | Speaker. Resistance still to be measured |
| D1 | Grey + brown wires into the toy | "D" = diode: almost certainly **LEDs** (one light circuit) |
| D2 | Purple + grey wires, running with the ribbon | **LEDs** (second light circuit) |
| CON4 | Grey ribbon | One of the two ribbons (wheel and/or mode switch) |
| (left edge) | Wide grey ribbon soldered in a row | The other ribbon |
| C3, C5 | 100 µF 10 V capacitors | Power smoothing for the old circuit. Not needed by us |
| J2 | Wire link | Part of the old circuit |
| RX, TEST, JP1 | Empty positions / empty holes | Factory test or optional parts. Not needed by us |

- Green side, right edge: **five identical 470 kΩ resistors (R11–R15) on five neighbouring
  ribbon lines.** Five matching resistors on five lines is the classic sign of five switch
  inputs, which is exactly what a 27-position wheel code needs (5 on/off signals). Confirmed
  as the wheel lines by the beep test.

## Ribbons

Two ribbons leave the main board (which sits on the orange side):

| Ribbon | Wires | Goes to | Job |
|---|---|---|---|
| **Long ribbon (CON4)** | 7, with a **black stripe on one edge** | Across to the green side, to the arc-shaped Mode-PCB | **Mode slider** (confirmed by the board's label and the sliding contacts) |
| **Short ribbon (CON5)** | **6** (counted): black common + 5 code wires | Up into the orange side, past the volume board, deep into the core | **Wheel** (confirmed by beep test, see below): square top blob = common, five code lines beside R15–R11 |

- The black stripe marks **wire 1** of the long ribbon. Ribbon makers do this so wires can be
  numbered: count from the striped edge (1–7) when mapping.

## Reassembly notes

- **Arc-shaped brown board:** 3 *tiny* screws.
- **Main board:** 2 screws, larger than the arc board's.
- Keep the two sizes apart; a long screw in the wrong hole can crack the plastic.
- **Blue base plate (top section):** screws at top right (a longer one), right side middle,
  bottom left (orange side) and left side (hidden behind the main board). All the same size
  apart from the longer top-right one.
- **Red speaker holder:** 2 screws, same size as the base-plate ones. It sits on the two screw
  posts on the orange side; the speaker lifts out once it's off.
- The two halves are a tight fit and need careful wiggling to separate.

## Volume switch board

- Inside the orange side, under the wheel: a small rectangular board labelled **"VOL-PCB"**,
  **00373-30** (`IMG_6078`), carrying the volume slide switch. The two green VOL wires go only
  to this board.
- The short ribbon does **not** end here; it carries on deeper into the core of the toy.

## Mode slider (found 2026-10-31)

- The arc-shaped brown board is labelled **"00373-20 Mode-PCB 2007.02.01"** (and
  303-000905-00) (`IMG_6075`). It's the **mode slider's contact board**.
- The OFF / ABC / ANIMAL / MUSIC slider moves a green/white carrier with **8 metal contacts**
  (two springy plates, `IMG_6073`/`6074`) that slide along the board's copper strips. Each
  slider position puts the contacts on a different combination of strips (like a train's
  pickup shoe on an electrified rail). The rightmost strip is split into three segments, which
  is what tells the positions apart.
- The board has a row of solder pads where the mode ribbon (CON4, 7 wires) is soldered on.
- It's a passive contact switch, so the Pico can read it the same way as the wheel: map each
  slider position with `tools/map_inputs.py mode`.
- The copper strips look worn and dusty. If readings are flaky later, clean them with
  isopropyl alcohol on a cotton bud.
- The purple + grey wires (D2) running beside the arc board go up to the LEDs.

### Mode slider map: continuity test, 2026-11-08

Batteries disconnected, meter on beep, wires numbered CON4-1 to CON4-7 (1 = black-striped edge).
Slider order: **Off, ABC, Animal, Music**. "Closed" means the meter beeps between the two wires.

| Wire pair | Off | ABC | Animal | Music |
|---|---|---|---|---|
| 5 and 6 | open | **closed** | **closed** | **closed** |
| 3 and 4 | open | **closed** | open | open |
| 1 and 4 | open | open | open | **closed** |

What it means:
- **5 and 6 = "slider is on"**: closed in every mode, open in Off. This is the original toy's power
  switch signal. It can drive a battery-side switch for a true zero-drain Off.
- **Mode lines:** wire 4 is a shared (common) wire. ABC joins 3 to 4, Music joins 1 to 4, and
  Animal joins neither (so Animal is "both open" while the slider is on).
- **Not yet tested or explained:** wire 2 (never connected to anything in ABC) and wire 7 (never
  confirmed in Music). Other cells of the full grid (every pair in every position) were not all checked.
- **Early-test caveat:** the first tests (wires 1 and 2, "animal mode") were actually done in ABC,
  because the first click out of Off is ABC. Only the table above is reliable.
- **Slide test (2026-11-08):** meter on beep across wires 5 and 6, slider moved between ABC, Animal and
  Music in both directions. The beep was **continuous, with no drop or stutter**, and stopped only in
  Off. So sliding between modes does not interrupt a power signal taken from 5 and 6. (Tested at slow
  speed by hand; a fast flick was not separately reported.)

## Measurements

Meter: AstroAI AM33D (manual ranging).

| What | How | Result | Meaning |
|---|---|---|---|
| Speaker (SPK) | Ω, 200 range, batteries out, probes on the SPK blobs | **14.7–14.8 Ω** read, minus 0.2–0.3 Ω for the meter leads = **about 14.5 Ω**; steady once contact is good; speaker crackles when probed | Probably a **16 Ω** speaker (a 16 Ω speaker measures about 13–15 Ω). Fine with the DFPlayer: slightly quieter at full volume, easier on the batteries. Crackle confirms we're across the speaker coil |
| Volume switch (VOL) | Continuity (beep), batteries out, probes on the VOL blobs | **High: beeps. Low: no beep** (meter shows wandering numbers, i.e. no solid connection) | Simple on/off switch: **closed on high, open on low**. One Pico input with a pull-up reads it |
| Battery polarity (BAT) | DC volts, 20 range, 3 alkaline AAs in, red on white, black on black | **+4.49 V** (no minus sign) | **White = +, black = −.** 4.5 V is inside both the Pico's (1.8–5.5 V) and the DFPlayer's (3.2–5 V) supply range |
| Lights (D1) | Diode setting (▶\|), batteries out, probes on the D1 blobs, both ways | **Jumpy 1.3–1.9 V both ways, no glow** | Inconclusive: the old board's parts are in parallel. Retest on the bare wire ends once disconnected from the old board, or light it from the Pico through a resistor |
| Lights (D1 and D2), retest on the freed wires (2026-11-08) | Diode setting, probes on each pair of bare wires | **D1 (grey + brown, orange side): the LED lights. D2 (purple + grey, the other side): lights too, maybe slightly dimmer** | **Both are real LEDs.** The meter pushes only about 1 mA, so they are low-voltage types (not blue or white) and a Pico pin through a resistor can drive each. Which probe colour was on which wire (polarity) is not recorded yet |

## Wheel: beep test on the short ribbon (CON5)

Batteries out, mode slider on ABC, beep setting. Black probe on **blob 1 = the square blob at
the top of the right-hand column** (green side), red probe on the blobs beside R15–R11.
✓ = beep.

| Letter | R15 | R14 | R13 | R12 | R11 |
|---|---|---|---|---|---|
| A | ✓ | | ✓ | ✓ | ✓ |
| B | ✓ | (not read) | ✓ | | |

**Result: the pattern changes with the letter, so CON5 is the wheel ribbon.** The square
blob behaves as the common. The smaller blobs below R11 never beep at A or B: not wheel lines (spares, or something else). The full 27-position table will be recorded by the Pico with
`tools/map_inputs.py wheel` rather than by hand. A→B differs on two lines, which isn't the
one-line change Gray code would predict; possibly a hard-to-read contact at B. The Pico
mapping will settle it.

## External reference: ChatGPT board sketch

`docs/chatgpt-board-sketch-v01.pdf`: drawn from photos only (it says so itself). Useful as a
**locator**: page 2 marks where each connection sits on both faces, and it places **CON4's 7
pads in the row along the top of the green side**. Out of date or wrong on: CON4's job (it's
the mode slider, not the spinning half); CON5 pin 1 (the square top blob is the wheel common,
not R15's line); the blobs below R11 (not wheel lines); the 470 kΩ resistors drawn in series
(unverified, and irrelevant once the old board is replaced); and BAT/VOL/SPK, which are now
measured (see above). Our measurements win where they disagree.

## Batteries

- The toy had **mixed batteries** (one Energizer Ultimate Lithium, two different alkalines).
  Don't mix types. And for our build use **alkaline only**: fresh lithium AAs are about 1.8 V
  each (5.4 V for three), above the DFPlayer's 5 V limit.

## Disconnection log (we are now freeing the old board)

Rule: **desolder, don't cut** (wires keep full length), **label each wire** with a tape flag,
one connection at a time, easiest first. The old board is kept, not discarded.

| Connection | Done | Notes |
|---|---|---|
| BAT (white +, black -) | 2026-11-07 | Desoldered from the main board, then **resoldered to the battery box** (user soldered it; joints tested solid, voltage normal). White = +, black = -. Free ends now go to the Pico's power input |
| VOL (2 green) | 2026-11-07 | Desoldered at the main board end; wires still on the VOL-PCB. Main board was unscrewed (2 screws) to reach them |
| SPK (2 beige) | 2026-11-07 | Desoldered at the main board end; wires still on the speaker in the red holder |
| D1 (grey, brown) | 2026-11-07 | Desoldered at the main board |
| D2 (purple, grey) | 2026-11-07 | Keep them long even if unused. Note which wire sat on which pad (LED polarity) |
| CON4 ribbon (7), mode slider | 2026-11-07 | All 7 desoldered from the main board and **flagged CON4-1 to CON4-7**. **CON4-1 = the black-striped edge wire**, CON4-7 = the opposite edge (freed first). The other end is still on the mode slider board |
| CON5 ribbon (wheel) | 2026-11-07 | **6 wires**, all freed from the main board. **CON5-1 = the black wire (the wheel common)** split away from the ribbon on its own and **nearly broke: fragile, handle with care**. **CON5-2 to CON5-6 stayed bonded together as a flat ribbon**, in order from the black-wire edge (2 next to black, 6 at the far edge; originally R15, R14, R13, R12, R11). They'll need separating a few mm at the end before connecting. Far end in the core untouched |

## Still to do

See [STATUS.md](STATUS.md) for the full, current list (this section is old; the wheel is mapped and the lights confirmed). From the teardown specifically:

1. ~~Find the mode slider's common wire on CON4.~~ Done by multimeter 2026-11-08: common = wire 4; wires 5 and 6 = "on" (see above).
2. Map the real wheel (CON5, 27 positions) with the Pico; the mode slider now needs only wires 1 and 3 (read) plus 4 (ground).
3. ~~Confirm D1/D2 are lights.~~ Done 2026-11-08: both light with the meter's diode test. Still to note which wire is + (red probe lit it).

## Main board: fully disconnected (2026-11-07)

Every wire has been freed from the old main board (00373-00): BAT, VOL, SPK, D1, D2, CON4 and
CON5. The board is unscrewed and set aside; keep it. All the toy-side wires are intact and flagged.

## Solderday: joining the toy's wires to breadboard jumpers (2026-11-09)

Each freed wire is joined to the cut end of a breadboard jumper (wire to wire, no soldering onto the
old board), so the toy plugs into the breadboard. Every joint is wrapped in tape or heat shrink.

| Connection | Joined | Tested | Result |
|---|---|---|---|
| Volume (2 green VOL wires) | yes | meter on beep across the two jumper pins | **High beeps, low doesn't**: matches the earlier switch behaviour, so both joints are good |
| Speaker (2 beige) | yes | resistance across the two jumper pins, then six real clips through the DFPlayer at volume 26 | **15.3 to 15.4 Ω** (16 Ω speaker). Clips (A, B, animals 1 and 2, song line 1, pig) all heard: **average-to-high volume, clear, no buzz**. Volume 26 is the top of our test range, so use about 20 to 26 for the two levels |
| Mode slider (CON4 wires 1, 3, 4, 5, 6; wires 2 and 7 left alone) | **Joined: 1, 3, 4, 5, 6** (red jumpers, each flagged with its number; 2 and 7 left unjoined and taped) | meter on beep across jumper pairs, slider through Off, ABC, Animal, Music | **All match the map**: 5-6 beep in ABC, Animal and Music but not Off; 3-4 beep only in ABC; 1-4 beep only in Music; 3-1 never |
| Wheel (CON5: black common + 5 code wires) | **Joined, all six, flagged CON5-1 to CON5-6** (CON5-1 = black common) | meter on beep, CON5-1 against CON5-2 to CON5-6, wheel at A, B, C, D | **All five joins proven.** Beeps (connected to common): A = CON5-2, 5, 6; B = CON5-2, 4, 6; C = CON5-2, 4; D = CON5-2, 3, 4. Every position gave a different pattern. Neighbouring letters can differ by more than one wire, so in-between codes will show while spinning. Jumper colours: volume green, speaker black, mode (CON4) red |
| Battery | no join needed | | The tinned ends plug into the breadboard |

### Wheel wired to the Pico (2026-11-09)

CON5-1 to the ground rail; CON5-2 to CON5-6 on GP6, GP7, GP8, GP9, GP10 (Pico pins 9, 10, 11, 12, 14; pin 13
is a ground pin and stays empty).

- **Lesson (again): a Pico pin that isn't fully seated looks like a broken wire.** CON5-6 (pin 14) read "not
  connected" for a long time although the wire beeped on the meter and the jumper was in the right row.
  Grounding the row with a spare jumper also did nothing. Pressing the Pico firmly into the breadboard fixed it.
- **The meter and the Pico see different things.** At letter A the beep test says CON5-4 is open, but the
  Pico reads it as connected, steadily (1,797 samples over 10 s, all identical: CON5-2, 4, 5, 6 connected).
  The resistance from CON5-1 to CON5-4 at A is about **100 to 200 ohms** (meter on 200K: 00.1 to 00.2):
  a weak contact, too poor to beep but good enough for the Pico's pull-up. So the mapping must use the
  **Pico's codes, not the meter's**; they will differ at some positions.
- Worn or dusty wheel tracks may give marginal contacts. If the mapping tool complains that readings keep
  changing, clean the tracks with isopropyl alcohol on a cotton bud.

### The real wheel chatters (2026-11-09)

`tools/capture_wheel.py` logged the wheel readings with millisecond timestamps while it was turned by hand:
**3,850 reading changes in about 10 seconds**, most lasting under 2 ms. Every click flickers between
neighbouring codes (and unmapped ones) before settling. Real, stable stretches on a letter lasted 30 ms to
seconds. The firmware used to count every flicker as a step, so a single click looked like a fast spin and
started the spin song. Fix: a wheel reading must hold steady for **15 ms** (`WHEEL_HOLD_MS`) before it counts.
Replaying the recording through such a filter turns the 3,850 changes into 16 position changes, in the order
the wheel was actually turned. Tests: `test_contact_chatter_at_a_click_is_not_a_fast_spin` and
`test_a_real_fast_spin_still_sings_through_the_debounce`.

**Spin detection redesign (same day).** A 15 ms debounce alone made the firmware blind at full speed (a letter
can pass faster than 15 ms), so it decided the wheel had stopped mid-spin, cut the song and restarted it.
Now: the song starts after the wheel's raw reading has been changing **continuously for 300 ms**
(`SPIN_RUN_MS`; a gap of 120 ms with no change at all, `QUIET_MS`, ends a run); one click is a burst of about
100 ms, so it never sings. Positions use the 15 ms debounce. Chatter in place with no position change announces
nothing. The song is never cut by a pause in the middle of a spin; only a real stop (400 ms with no change) does.
`tools/capture_wheel.py` records the wheel and `tools/replay_wheel.py` replays a recording through the logic.

**Spin detection, third version (same day).** "Moving continuously for 0.3 s" also matched rolling quickly
from letter to letter by hand, so the song still jumped in between letters. Now a spin is measured by
**distance travelled**: the song starts when the wheel has moved **6 letters net in one direction within
0.4 s** (`SPIN_LETTERS`, `SPIN_WINDOW_MS`). Rolling by hand is about 5 to 10 letters a second, a flick 20+.
Going back and forth never counts. A replay of the recording shows rolling L, M, L, K, J gives no song while
the long spins sing straight through. Tests: rolling quickly never sings, a flick sings within half a second,
back-and-forth never sings.

## Multimeter cheat sheet (this meter)

Sockets: **COM** (black lead always), **VΩmA** (red lead for everything we do; fused, 500 mA max), **10A** (not used; max 10 s in every 15 minutes).
Dial (clockwise from OFF at the top):

| Job | Dial setting | Notes |
|---|---|---|
| Continuity (beep) | the **yellow •)))** symbol, lower right | Beeps below about 50 ohms; a weak contact of 100 to 200 ohms will not beep |
| Resistance | yellow **Ω** section, lower left: 200 (ohms), 2000, 20K, 200K, 20M, 200M | Open probes show "1" |
| **DC current** | **upper right, yellow "A" section: 2000µ, 20m, 200m** (not the "10") | Meter goes **in series** with the battery. Red lead in VΩmA. Idle rig read about 85 mA on 200m |
| DC voltage | **white** labels on the left (20, 200, 2000m, 200m) | The white 200 m at the left is 200 millivolts, not current |

Readings like "-00.0" on a setting that should show "1" mean the dial is not where you think: check the label under the pointer.
Never have USB and the batteries connected to the Pico at the same time.


## Breadboard wiring as of 2026-11-09 (everything on the Pico's left-hand rows)

| Row (Pico pin) | Pico name | Toy wire |
|---|---|---|
| 9 | GP6 | CON5-2 |
| 10 | GP7 | CON5-3 |
| 11 | GP8 | CON5-4 |
| 12 | GP9 | CON5-5 |
| 13 | ground | CON5-1 (wheel common) and one green volume jumper |
| 14 | GP10 | CON5-6 |
| 15 | GP11 | CON4-3 (ABC) |
| 16 | GP12 | CON4-1 (Music) |
| 17 | GP13 | the other green volume jumper |
| 18 | ground | CON4-4 (slider common) and CON4-6 |
| 19 | GP14 | CON4-5 (open only in Off) |

CON4-2 and CON4-7 stay unplugged. Mode readings (GP11, GP12, GP14): ABC 010, Animal 110, Music 100, Off 111.

## Light polarity (2026-11-09)

Meter on the diode setting: **red probe on the grey wire and black probe on the purple wire lit D2.** In the diode
setting the red probe is the positive side, so **D2: grey = + (anode), purple = - (cathode).** (Confirm with the Pico
when it is wired.) D1 (grey + brown): polarity not recorded yet. Plan: each light is driven by a Pico pin through a
470 ohm resistor, with the other wire to ground: D2 on GP15 (left-hand row 20), resistor from row 20 to row 23.

**D2 confirmed lit from the Pico (2026-11-09):** GP15 (left-hand row 20) -> 470 ohm resistor -> row 23 -> **grey wire (+)**;
**purple wire (-)** -> Pico ground, row 8. Bright. (Row 18 was full.) The firmware drives D2 on `LIGHT_PINS = [15]`:
on while the spin song plays, off when the wheel lands or the mode goes to Off. D1 is not wired yet.

**Light behaviour (set 2026-11-09 at the user's request):** the light **blinks while the wheel is spinning** (song time,
`LIGHT_BLINK_MS` = 200 ms on / 200 ms off) and stays **solid while the letter or animal clip it landed on is playing**, then
goes off. Off when the slider is in Off or the toy goes idle.

**D1 polarity (2026-11-09):** meter on the diode setting, **red probe on the grey D1 wire and black probe on the beige (brown)
D1 wire lit it.** So **D1: grey = + (anode), beige/brown = - (cathode).** Plan: D1 on GP16 (Pico pin 21, right-hand side, bottom
end) through a 470 ohm resistor, the other wire to the right-hand ground pin 23.

**D1 lights from the Pico (2026-11-09):** GP16 (Pico pin 21, right-hand side) drives D1 (grey + into the pin's row, beige/brown - to right-hand ground
pin 23). It is hard to see: it needs a dim room and the right angle. **Both lights are currently wired WITHOUT a resistor** (the first D1 test used a
470K resistor by mistake: yellow-violet-black-ORANGE-brown = 470,000 ohm; D2's resistor had been bypassed). Both lights need a real **470R**
(yellow-violet-black-BLACK-brown, about 00.5 on the meter's 200K range) between the pin and the LED. Not done yet. `LIGHT_PINS = [15, 16]`: both
blink together while spinning and stay solid while the landed clip plays.

**2026-11-09, later:** the user fitted real 470R resistors to both lights while everything was unplugged. Not tested yet: when reconnected, the grey wire must sit in the resistor's far row, not in the pin's row.

## Photos added 2026-11-10 (state before the final phase)

`IMG_6108` to `IMG_6113` (kept out of git, GPS tags). What they show: heat shrink on the CON4 joints (red, one yellow, one black) and the
CON5 joints (green, black, blue); the toy's back (blue half, red hub cover) with both wire bundles hanging out; the breadboard with the
Pico and DFPlayer; and the delivered parts (four TO-220 MOSFETs, a bag of blue capacitors, black socket strips, both stripboards, strips
running along the long side). Noted: many CON flags are folded so the number is hidden: rewrite them. Still to check: MOSFET markings (IRLZ44N),
capacitor markings (470 uF 25 V). **Not yet photographed: the empty inside of the case, the old main board's space, and the battery
compartment, all needed for the fit check.**
