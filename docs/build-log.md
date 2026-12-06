# Build log

This is the author's running log of one build (2026-10 to 2026-12), kept as it was written, so you can see what went wrong and how it was fixed. Photos mentioned here (IMG_xxxx) are not included, and the planner link is for the author's own copy: open `tools/stripboard-planner.html` from this repo instead. For the finished design read the other files in `docs/`.

Last updated 2026-12-03. **Start here.**

## 2026-12-03: THE TOY RUNS ON BATTERIES ON THE FINISHED BOARDS (read this first)
- **Battery wires soldered to Board D and checked** (plus beeps to the capacitor's row 7 leg, not row 6; minus beeps to Q1's right leg, not rows 1 or 2; between the pack wires, cells out: "1" in Off, about 100 k in ABC).
- **First battery power-up, no USB: the user reports "everything is perfect"** (asked about silence in Off, "Spin a letter!" on ABC, letters and lights). All toy wires are now on the boards.
- **Still to verify:** several sleep-and-wake cycles, all three modes in full, volume switch, asleep current. **Still to build:** strain relief on every long wire, genuine microSD, trim click, case fit, shake test.

## 2026-12-07 (approx): THE TOY IS SEALED AND WORKING
- **The case is closed and the toy works on batteries, including being tossed around** (user report: "sealed, working, tossed around, working, every single thing working").
- The last fixes before sealing: the **MOSFET tab touching the DFPlayer's header pins** (bent; insulate and clear it), **Q1's legs reflowed** (a cracked joint stopped the master switch), **mode wires** (CON4-1 in pin 16, and the **common CON4-4 and CON4-3 had been swapped between pins 15 and 18**; swapped back and flagged), **VOL-b out of pin 3**, and the **CON5-6 line (pin 14)** that made the wheel skip letters.
- **Still to do:** a **genuine microSD card** with the final clips (the card in the toy is the fake one, see risks), trim the click on a few clips, optional fade-out, asleep-current measurement and a final long run on fresh alkaline batteries, back up `photos/` and `recordings/`, and tell the recipient: alkaline AA only, never lithium.

### 2026-12-06: boards being fitted into the case; volume fixed
- While fitting the boards (battery pack unplugged), the **volume switch was stuck on low**. The Pico saw mode changes but the volume pin never read high: **VOL-b (the green wire) had pulled out of pin 3** on Board P. Re-soldered; the user then heard loud and quiet, and the log showed volume 26. (Pin 3 sits between the GP1 and GP2 wires: keep solder off pins 2 and 4.)
- On USB, the Off position reads as Animal ("Spin an animal"): normal, the Pico cannot see Off.
- **Pattern: every long toy wire has pulled out at least once while the boards were handled. Strain relief on all of them is now the top job before the case is closed** (hot glue or heat shrink at each joint, wires tied in a loom, leave slack).

### Earlier the same day: sound, wheel and lights working on USB
- **Both faults from 2026-11-24 are fixed.** Pins 13/14 on Board P are separated and D1's beige wire is back in. CON5-1 (black) had also come loose today and was re-soldered into pin 13.
- **User reports it is all working** on USB: sound, and the wheel on ABC (asked to check K, G, C and W). The live log did not capture those landings, so the evidence is the user's ears. Both lights work (user, earlier today). The Pico has the normal wheel order `WHEEL_PINS = [6, 7, 8, 9, 10]` (read back from the Pico today).
- **One unexplained DFPlayer silence today:** it did not answer the Pico, although it had 5 V at its own VCC/GND pins and its RX pin followed GP0. It answered again after its power was cut for 3 s, then passed two wiring tests and played a clip. Cause not proven (stuck module, or a contact nudged while probing). If it recurs: consider having the firmware power-cycle the DFPlayer when it gets no reply.
- **(done) Battery wires on Board D, how it was done:** (1) find the pack's plus wire with the meter (cells in, ends touching nothing, DC volts; a positive reading means the red probe is on plus), mark it, take every cell OUT, USB unplugged; (2) plus: **row 7, the end hole away from the DFPlayer, right beside CON4-6** (planner column 1); must beep to the capacitor's plus leg and NOT to row 6; (3) minus: **row 3, same column as CON4-5, on the power side of the cut** (planner column 15); must beep to Q1's right leg and NOT to rows 1 or 2. Rows 3 and 7 continue past the cut as the DFPlayer's RX and speaker lines: never solder a battery wire there. (4) Rail check between the pack wires, cells out: open or climbing in Off, high (around 100 k) in a mode. First battery power-up is also the first real test of the master switch (Q1, R3, CON4-5/6) on the boards. Cells come out again before any USB session. On batteries, let it sleep and wake about 5 times to see whether the DFPlayer always comes back.
- **Then:** strain relief on every long wire, rail check, then batteries with USB unplugged, a full test of all three modes, asleep current, genuine microSD, case fit.

## History: where we stopped on 2026-11-24
- **All six joining wires are in and meter-checked** (2026-11-20). The toy's own wires on Board D are done for the speaker (both wires, copper, 16 ohm coil checked) and CON4-5 and CON4-6; battery plus and minus are **not** soldered yet. **First powered tests on USB ran:** the DFPlayer answers, the horse plays through the factory speaker, the Pico sees the wheel and the spin song starts.
- **OPEN FAULT 1: pins 13 and 14 on Board P are bridged somehow.** At wheel K, only CON5-2 and CON5-3 should join the common, but the CON5-6 hole (Pico pin 14) beeps to pin 13 (the black common): it is stuck closed, so letters that need that line open are misread (G says F, C says B, W says V, Y laughs; S says P, T says W, L says O). Next: look at the copper-side joints of pins 12, 13 and 14 for a solder blob or stray strand (photo in `photos/`), clear it, then re-run the K test (pin 13 against pins 9 to 14: 9 and 10 beep, 11, 12 and 14 do not) and a guided wheel test.
  The firmware was briefly changed to swap GP9 and GP10 (a suspected swap of the CON5-5 and CON5-6 wires); that is reverted in the repo (`WHEEL_PINS = [6, 7, 8, 9, 10]`) but **the Pico still holds the swapped version until `tools/deploy.sh` is run** (it was unplugged when we stopped). Redeploy after the bridge is fixed.
- **OPEN FAULT 2: D1's beige wire has come out of Board P** (pin 23, right-hand edge, the row across from CON4-4). Re-solder with fresh copper (cut back, flux, tin, short touch, pull-test, strain relief).
- **Recovered today:** CON5-1, CON5-5, CON5-6 and CON5-3 had pulled out of Board P (liquid electrical tape had coated the holes; peel it off, never heat it) and were re-soldered. A **speaker short** (rows 7, 8 and 9 on Board D, a solder bridge across the speaker and ground joints) was found by the meter and cleared. The DFPlayer's **RX and TX pins were not making contact in their sockets** (RX read 3.3 V at the pin while the strip under it was 0 V); reflowing the socket joints helped, and both pins are now soldered to their sockets.
- **Still to do after the two faults:** battery wires on Board D (plus and minus), strain relief on every long toy wire (hot glue or heat shrink: joints keep pulling out), then the battery test, the asleep current, a genuine microSD card, and fitting it in the case.
- The toy must not touch the DFPlayer's bare pins (a finger on them starts a track by itself). Everything else in `docs/` is detail.

**Goal:** re-voice a 2006 LeapFrog Spin & Sing Alphabet Zoo (ITEM NO. 10242) with our own recordings, as a gift. Keep the case, wheel,
mode slider, volume switch and speaker; replace the electronics with a Raspberry Pi Pico (brain) + DFPlayer Mini (plays MP3s from a microSD card).

## Where we are, in short

- **The whole toy works on the breadboard, on batteries, with no USB.** Wheel (27 positions), mode slider (ABC / Animal / Music), volume
  (low 16, high 26), factory speaker, all 91 clips, spin song (blinks the lights, restarts from line 1 after each landing), letter or animal on landing.
  The power circuit (a MOSFET master switch driven by the slider, plus a second MOSFET the Pico uses to cut the DFPlayer when idle) is proven on the breadboard:
  the toy sleeps after 60 s and wakes on a wheel click (the first answer takes about 1.5 s). **Not yet measured:** the asleep current (best done on the finished boards).
- **The stripboard phase is under way** (two small boards, drawn in the planner and connection-checked by script; details in [stripboard-layouts.md](stripboard-layouts.md)):
  - **Board P (the Pico) is finished and tested live on USB** (2026-11-12): sockets, 21 track breaks, both 470 R light resistors, and every toy wire (wheel, mode slider, volume, both lights).
    Wheel, mode and volume read the same codes as on the breadboard, and D1 and D2 both light from the Pico. Still missing: its wires to Board D.
  - **Board D (DFPlayer and power) is built and meter-checked** (2026-11-12 and 13): DFPlayer sockets, the DFPlayer plugged in, both MOSFETs, the three resistors, the 470 uF capacitor and the three link wires
    (red, blue, green). It was prepared mirrored by mistake (see lessons); the layout was mirrored to match, so the DFPlayer is at the **right** end as seen from the pale-green side.
    A scorched patch next to the DFPlayer end (from a failed solder attempt) was cleaned and repaired; afterwards the VCC strip was checked separate from the strips above and below it and the red wire beeps from it to battery plus. No short between battery plus, battery minus and switched ground.
  - **Joining the two boards: six numbered wires.** Status on 2026-11-13: wires **1 (GP0) and 2 (GP1/TX) are soldered at both ends and meter-checked**; **3 (GP2/BUSY)** is attached on Board P but its Board D end
    broke off and needs re-soldering; **4 (GP5 to the Q2 gate), 5 (VSYS to battery plus) and 6 (GND to switched ground) are not made yet.** The planner's "How they join" page (`#j`) draws all six on the real boards with tick boxes.
  - **Blocked on solder** (more ordered 2026-11-13). Nothing powered can be tested until wires 4, 5 and 6 are in.
  - **Also not done on Board D:** the toy's own wires (battery plus and minus, CON4-5, CON4-6, speaker a and b) are not soldered to it yet.
- **Firmware state on the Pico** (`firmware/config.py`): `PLAYER_POWER = 5` (GP5 drives the DFPlayer switch), `IDLE_MS = 60000`, `AWAKE_LED = False`
  (test option), `FADE_STEPS = []` (fade-out off), `MODE_PINS = [11, 12]` (ABC 01, Animal 11, Music 10; the Pico never sees Off), `LIGHT_PINS = [15, 16]`,
  `VOLUME_LEVELS` low 16 / high 26. 45 desktop tests pass (`.venv/bin/pytest`, re-run 2026-11-13).
- **Breadboard:** the old Pico breadboard rig still exists but its toy wires are now cut and soldered onto Board P, so the toy no longer runs from it.

## Next steps, in order

1. **When the solder arrives:** re-solder wire 3 at Board D (row 2, far end), make wire 4 (GP5 to the Q2 gate, Board D row 4), wire 5 (VSYS to battery plus, Board D row 7) and wire 6 (GND to switched ground, Board D row 2, left end).
   Meter-check each one: the two ends beep to each other, and the end does not beep to the strip next to it. Tick them off on the planner's `#j` page.
2. **Solder the toy's own wires to Board D** (attach points in `stripboard-layouts.md`): battery plus and minus, CON4-5, CON4-6, speaker a and b. With strain relief (heat shrink, a dab of hot glue): wire 3 broke off its joint
   while the board was being put away.
3. **Before any power:** resistance check between battery plus and battery minus (see `lessons-and-gotchas.md`); confirm the capacitor's stripe (minus) leg is on row 6 (still unconfirmed by photo).
4. **Powered test on USB** (batteries out; never USB and batteries together): `tools/wiring_test.py`, then `tools/clip_test.py`, then `tools/guided_test.py` in all three modes.
5. **Battery test, then measure the asleep current** (expect about 1 to 2 mA) and check the lights are off while asleep. Optional: fit the 1N5822 diode against USB back-feed.
6. Genuine microSD card, final clips copied (trim the click on a few clips first), fit it in the case, padding and strain relief, a shake test, gift.

## Still open (not started or not finished)

- [ ] Wires 3 to 6 and the toy wires on Board D (above). Stripboards tested together.
- [ ] Capacitor orientation on Board D double-checked (plus leg on row 7, stripe leg on row 6).
- [ ] Asleep current measured. Optional 1N5822 Schottky diode (protects the batteries from USB back-feed): not fitted. **Never run USB and batteries together.**
- [ ] A **genuine microSD card** (the current one is fake, see risks); copy the final files (`prepare_audio.py --card`, then `dot_clean -m`, then eject).
- [ ] Trim the click at the start of some clips (it is in the file: the mouse click from pressing Record, e.g. 01/020); fix in `tools/prepare_audio.py`, re-run, re-copy.
- [ ] Rebuild the fade-out so it never freezes the Pico (the volume-step version made hard spins miss; it is switched off).
- [ ] Fit in the case: padding (thin polyethylene or EVA foam; no conductive foam, no loose fluff near the wheel), strain relief, speaker front kept clear, battery door and microSD slot reachable. Dry-fit both finished boards in the two board spaces.
- [ ] Wires CON4-2 and CON4-7 are unexplained (meter shows nothing in any position); left unjoined and taped. D1/D2 are the only lights.
- [ ] Optional: more of the 91 clips could be listened to one by one (only a few were).
- [ ] Back up `photos/` (git-ignored: GPS tags) and `recordings/` separately.

## Done and verified

| Area | What | Evidence |
|---|---|---|
| Identity | Genuine 10242, made early 2007 | `teardown-notes.md` |
| Approach | Original chip sealed in epoxy, can't be reprogrammed: replace the electronics | photos IMG_6067/6068 |
| Wheel | CON5, 27 positions mapped and working (clean Gray code except Z to spiral) | `wheel-codes.md`, `firmware/maps.py` |
| Spin logic | 15 ms debounce, a spin = 6 letters in 0.4 s, landing after 400 ms still; same behaviour in all three modes | 45 tests, `guided_test.py`, user listening |
| Mode slider | CON4: 4 common, ABC = 3-4, Music = 1-4, Animal = neither; 5-6 closed in every mode, open in Off | `teardown-notes.md` |
| Volume | closed = high (26), open = low (16) | listening |
| Speaker | 16 ohm factory speaker reused | meter + listening |
| Audio | 90 clips recorded, 91 finished MP3s; silent test: all 91 start and finish at the right length | `tools/clip_test.py` |
| Whole toy (breadboard) | guided test passes in all three modes (intro, slow clicks, spin song, landing, song restarts from line 1) | `tools/guided_test.py` |
| Lights | D1 and D2 are LEDs (grey = +, purple or beige = -); blink while spinning, solid while the landed clip plays | `teardown-notes.md` |
| Power (breadboard) | master switch (Q1) proven; battery run proven; sleep and wake proven | `power-research.md`, `sleep-circuit-build.md` |
| Fit survey | old main board 6.25 x 3.5 cm; two board spaces about 3 cm wide either side of the speaker box; length and depth confirmed OK by the user | photos IMG_6116 and IMG_6117 |
| Board P | built, every toy wire verified live on USB, both lights lit from the Pico | `stripboard-layouts.md` build log |
| Board D | built; meter checks passed: link wires, no short between battery plus, battery minus and switched ground (capacitor charging only), the repaired patch (VCC strip) is separate from its neighbours | `stripboard-layouts.md` build log |
| Joining wires 1 and 2 | soldered at both ends; each beeps end to end and does not touch its neighbours | 2026-11-13 meter checks |

## Risks and open questions

| # | Risk | Severity | Note |
|---|---|---|---|
| 1 | Board D and the joining wires are not yet tested with power | Medium | Meter-check every wire first; resistance check between the rails before USB or batteries; test on USB before batteries |
| 2 | Board D uses all 9 strips and all 25 holes along the small board, so there is no slack | Low | Layout verified by meter; wires attach on the copper side |
| 3 | The microSD card in use is **fake** (sold as 512 GB, only about 100 MB real) | Medium | Use a genuine 8 to 32 GB card in the gift |
| 4 | Wheel contacts are worn (heavy chatter; at letter A the CON5-4 contact is weak) | Low | Handled by the debounce; clean the tracks with isopropyl alcohol if A and the spiral ever swap at rest |
| 5 | After a sleep, the first touch is answered after about 1.5 s | Low | The DFPlayer needs that long to read the card |
| 6 | Loose wires or joints under a child's handling | Medium | A joint (wire 3) already broke off during storage. Strain relief, heat shrink, hot glue, padding, shake test |
| 7 | Alkaline batteries only: lithium AAs (about 5.4 V for three) exceed the DFPlayer's 5 V limit | Low | Say so on the gift |
| 8 | Short circuits when powering a new circuit (one already happened on the breadboard) | Medium | Resistance check between the rails before the batteries go in: `lessons-and-gotchas.md` |
| 9 | Heat damage when soldering (one patch of Board D scorched and was repaired) | Low | Flux, tin wire and pad separately, short touches, keep heat off the DFPlayer sockets; more solder is on order |

## Decisions and why

- **Replace the electronics, don't hack the chip.** **Pico + DFPlayer Mini + microSD**; keep the original 16 ohm speaker and AA batteries.
- **Spin song stored one line per file** (the DFPlayer can't resume a file). Landing on a letter cuts the song and the next spin starts it again from line 1 (changed at the user's request).
- **Music mode** sings our animal song while spinning and plays just the animal sound on landing.
- **The toy never makes sounds by itself;** it sleeps after about a minute idle.
- **Lights:** blink while spinning, solid while the landed clip plays, off otherwise (user's spec).
- **Two stripboards** because the case's two board spaces are about 3 cm wide each. The strips run lengthwise on the stripboards, so the Pico must lie **across** them: Board P is cut from the large board so its strips run along the short side.
- **Toy wires are soldered straight into the strip holes beside each Pico pin** (no plug sockets), and the long breadboard jumpers are cut short.
- **CON4-5 and CON4-6 drive the power switch** (so the Pico reads only two mode wires and never sees Off).
- **The six wires joining the boards are numbered 1 to 6** (GP0, GP1/TX, GP2/BUSY, GP5/Q2 gate, VSYS/battery plus, GND/switched ground); the planner's `#j` page is the picture of them.
- **Board D is built mirrored** (DFPlayer at the right end as seen from the pale-green side) rather than starting over; the layout was mirrored to match.
- **Test clips use the Mac's voice** (placeholders); real recordings are in `recordings/` (git-ignored).

## How the user likes to work (also in my memory notes)

One small step at a time and wait for the result; name wires by the user's own labels (CON5-2, CON4-1, and now wires 1 to 6); say **left, middle and right** for the MOSFET's pins (never G, D, S);
**centimetres**, not millimetres; when asked "just tell me which wires go where", give a plain table; when blocked (waiting for parts) say what can still be tested; when a diagram is wanted, draw the real boards in the planner;
confirm a Pico command actually ran before saying it is on.

## Files

| File | What it holds |
|---|---|
| `STATUS.md` | This page |
| `stripboard-layouts.md` | The two stripboard layouts in words (cuts, parts, wires, attach points), the six joining wires, and the build logs of both boards |
| `pin-map.md` | Every Pico pin as wired on the **breadboard** and what is plugged into it (the finished boards follow `stripboard-layouts.md`) |
| `sleep-circuit-build.md` | The second MOSFET (sleep circuit), step by step, with the result |
| `power-research.md` | Battery-life research, designs, measurements, the stage 1 and stage 2 results |
| `lessons-and-gotchas.md` | Things that cost time once (USB port, resistor labels, row numbering, powering safely, soldering, decisions made on purpose) |
| `wheel-codes.md` | The wheel's 27 codes as the Pico reads them |
| `teardown-notes.md` | Everything found inside the toy: measurements, polarity of the lights, the breadboard wiring tables, the photo log |
| `original-behaviour.md` | What the original toy does, and what ours does instead |
| `recording-script.md` | Every clip to record, with its file name |
| `final-parts-order.md` | The parts order (a single shop) with caveats |
| `desk-test-wiring.md` | The early breadboard wiring and the dress rehearsal |
| `layouts/board-p.json`, `layouts/board-d.json` | The stripboard layouts as the planner reads them (generated by `tools/make_layouts.py`) |
| `../tools/stripboard-planner.html` | The stripboard planner page: open it in a browser (`#p` Board P, `#d` Board D, `#j` how they join) |
| `../deep-research-report.md` | The original research that chose this approach |
| photos | not included in this repo |
