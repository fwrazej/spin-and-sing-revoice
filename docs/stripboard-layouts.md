# Stripboard layouts (drawn 2026-11-11; Board P built and tested, Board D built and meter-checked, joining wires in progress)

Two small boards, one in each "board space" of the case's back half (each zone is about 3 cm wide). The strips run **lengthwise**
on both stripboards, so a Pico must lie **across** the strips (one strip per pin). Layouts are drawn in the stripboard planner
(`tools/stripboard-planner.html`, published page; `#p` and `#d` choose the board, `#j` is the "How they join" picture of both boards and the six wires). They are generated and **connection-checked** by
`python3 tools/make_layouts.py`, which also writes `docs/layouts/board-p.json` and `board-d.json`. Coordinates below are
(column, strip), counted from 0; columns run along the strips.

## Board P: the Pico (cut from the LARGE stripboard)
Cut so the strips run along the **short** side: **11 holes along the strips (28 mm) by 24 strips (61 mm)**.

- **Pico** on two 20-way sockets: left pins in column 1, right pins in column 8, strips 2 to 21 (USB end at strip 2).
- **Cuts** in column 4 on strips 2 to 22 (20 cuts under the Pico, plus strip 22 so the two light resistors stay apart).
- **R1** (470 R, D2): stands between strip 21 (GP15) and strip 22, column 2. **R2** (470 R, D1): same, column 9 (GP16).
- Wires soldered in the outer holes (column 0 on the left, column 10 on the right), by strip:

| Strip | Pico pin | Left (column 0) | Right (column 10) |
|---|---|---|---|
| 2 | GP0 | to board D: GP0 | |
| 3 | GP1 | from board D: TX | VSYS: wire from board D plus |
| 4 | GND | VOL-b | |
| 5 | GP2 | from board D: BUSY | |
| 8 | GP5 | to board D: gate of Q2 | |
| 9 | GND | D2 purple (-) | |
| 10 to 13 | GP6 to GP9 | CON5-2, 3, 4, 5 | |
| 14 | GND | CON5-1 | GND: wire to board D (switched ground) |
| 15 | GP10 | CON5-6 | |
| 16 | GP11 | CON4-3 | |
| 17 | GP12 | CON4-1 | |
| 18 | GP13 | VOL-a | |
| 19 | GND | CON4-4 | D1 beige (-) |
| 22 | (after R1 / R2) | D2 grey (+) | D1 grey (+) |

## Board D: DFPlayer and power (the SMALL stripboard, 25 holes by **9 strips**, confirmed by the user 2026-11-11; strips 0 to 8 are all used)
**AS BUILT, mirrored (2026-11-12).** The planner draws the board as seen from the **pale-green (component) side**. The user first prepared the board as if the picture were the
copper-side view, so the DFPlayer sits at the **right end** when you look at the pale-green side. Seen from the copper side, the cut column and the DFPlayer holes are exactly where
the first plan drew them; only the power parts move. The layout below is the original, mirrored to match, and passed the connection checks (`tools/make_layouts.py`). Columns are
counted from the LEFT as you look at the pale-green side (0 to 24), strips 0 (top) to 8.

- **DFPlayer:** left pin row (VCC, RX, TX, ..., SPK_1, GND, SPK_2) in column 16, right pin row (BUSY, ..., GND, IO_1) in column 23 (the real module's rows are **7 holes apart**; the first plan said 6, which changes nothing electrically), strips 1 to 8; strip 0 has no pin.
- **Cuts:** strips 1 to 8 at column 19 (between the pin rows; **already cut**), strips 0 to 8 at column 15 (separates the power area from the left pin row; **cut 2026-11-12**).
- **Q1** (master switch, IRLZ44N): column 12, strips 0 (gate), 1 (drain), 2 (source). **Q2** (DFPlayer switch): column 4, strips 3 (gate), 4 (drain), 5 (source).
- **R3** 100k between strips 0 and 2 (column 10). **R4** 10k between strips 3 and 5 (column 2). **R5** 1k between strips 0 and 2 (column 17): GP0 to RX.
- **C1** 470 uF between strips 5 and 6 (column 9): **minus leg on strip 5, PLUS leg on strip 6.** (The user counts rows from 1, so strip 5 = row 6 and strip 6 = row 7: **row 7 is battery PLUS.** The first planner drawing had the + mark on the wrong leg; fixed 2026-11-12.)
- **Links on the copper side:** DFPlayer VCC (column 18, strip 1) to column 13, strip 6; DFPlayer GND (column 17, strip 7) to column 6, strip 4;
  column 0, strip 5 to column 0, strip 1 (Q2's source joins the switched ground).
- **Strips as nets (power area, columns 0 to 14):** 0 = Q1 gate (CON4-5), 1 = switched ground, 2 = battery minus, 3 = Q2 gate, 4 = DFPlayer ground, 5 = Q2 source, 6 = battery plus.
- Between columns 16 and 18 (the left pin row's island) strip 1 is VCC, 2 = RX, 3 = TX, 6 = speaker a (SPK_1), 7 = DFPlayer ground, 8 = speaker b (SPK_2). Strips 4 and 5 there are unused pins: leave alone.

| Attach | Where (column, strip) |
|---|---|
| CON4-5 | 14, 0 |
| battery minus | 14, 2 |
| from Pico: GP5 | 7, 3 |
| to Pico: VSYS | 12, 6 |
| CON4-6 | 1, 6 |
| to Pico: GND | 1, 1 |
| battery plus | 0, 6 |
| from Pico: GP0 | 20, 0 |
| to Pico: GP1 (TX) | 18, 3 |
| to Pico: GP2 (BUSY) | 24, 1 |
| speaker a / b | 18, 6 and 18, 8 (SPK_1 and SPK_2, never ground) |

## The six wires joining the boards (numbered; the planner's `#j` page draws them)
Counted as the planner does: columns and rows from 1, board seen from the pale-green side. Board P strip numbers are the planner's rows (strip + 1).

| # | Signal | Board P end | Board D end | Status 2026-11-13 |
|---|---|---|---|---|
| 1 | GP0 to DFPlayer RX (through R5, 1 k) | Pico GP0, pin 1, left edge (strip 3) | row 1, on R5's top leg strip (planner column 21) | soldered both ends, meter-checked |
| 2 | GP1 from DFPlayer TX | Pico GP1, pin 2, left edge (strip 4) | row 4, left pin row island (column 19) | soldered both ends, meter-checked |
| 3 | GP2 from DFPlayer BUSY | Pico GP2, pin 4, left edge (strip 6) | row 2, far right end (column 25) | Board P end attached; **Board D end broke off, to re-solder** |
| 4 | GP5 to the gate of Q2 (the DFPlayer power switch) | Pico GP5, pin 7, left edge (strip 9) | row 4, left MOSFET's top leg strip (column 8) | not made |
| 5 | VSYS from battery plus | Pico VSYS, pin 39, right edge (strip 4) | row 7, battery plus strip (column 13, next to the red link's end toward the capacitor) | not made |
| 6 | GND to the switched ground | Pico GND, pin 28, right edge (strip 15) | row 2, left end (column 2) | not made |

After each wire: the two ends beep to each other, and the Board D end does not beep to the strip next to it. Nothing is powered until all six are in and the rails are checked.

## Before building
- The small board has **9 strips** (confirmed), which is exactly what Board D needs. The **25 holes along** it are confirmed too (counted 2026-11-11).
- Dry-fit the two boards in their zones before any soldering. If a board is too long, cut it (strips ending at a cut are fine).
- Solder the sockets first, then test the Pico and DFPlayer on USB before the power parts go in.

## Build log, Board P (2026-11-11)
- Cut from the large board (11 holes x 25 strips, so one spare strip). 21 track breaks made (strips 2 to 22) from the copper side: they sit in column 4 as the user counted from the
  copper side, i.e. the mirror position (column 6) as seen from the component side. Both are between the socket columns, so it works either way. All strips metered.
- Two 20-way sockets soldered (columns 1 and 8, strips 2 to 21) with the Pico plugged in; all 40 legs checked (beep to the outer hole, no beep to neighbours or across the break).
- R1 and R2 (470 R, both measured 470 ohm) soldered standing between strips 21 and 22 and trimmed.
- **Wheel wires (CON5-1 to CON5-6) soldered into pins 13, 9, 10, 11, 12, 14's outer holes and verified by the letter test** (pin 13 = common; wheel on E: only pin 12 silent; G: only pin 14; C: pins 10, 12, 14; H: pins 11 and 14; pin 9 always beeps). Lesson: the CON5 wire flags had come off; the wheel letters identify the wires (see `lessons-and-gotchas.md`).
- **Mode and volume wires soldered (CON4-3 pin 15, CON4-1 pin 16, VOL-a pin 17, CON4-4 pin 18, VOL-b pin 3) and verified live by the Pico on USB:** mode ABC 01, Animal 11, Music 10; volume low 1, high 0; wheel A 01000, F 00000, I 00100 (the board reads the same codes as the breadboard did).
- **Board P is finished (2026-11-12): all toy wires are soldered, and D1 and D2 both light from the Pico (D2 on GP15, D1 on GP16), each on its own, then together.** Still to do: the six wires to Board D.
- **D2 first did not light (2026-11-11): its grey wire had been soldered to D1's strip (R2) instead of strip 22 on the left (R1).** Moved to the right strip, D2 lit at once. Lesson: after soldering a light wire, beep it back to the right resistor's strip before testing; the two grey wires look identical, so go by the partner colour (D2 purple + grey, D1 beige + grey).
- D1: beige on the right-hand edge hole of pin 23's strip (the row across from CON4-4), grey on strip 22's right edge hole (R2). Test: GP15 alone, GP16 alone, both: the right light each time.

## Build log, Board D (2026-11-12 to 13)
- **Prepared mirrored (2026-11-12):** the small board was cut as if the planner were the copper-side view; the DFPlayer therefore sits at the right end as seen from the pale-green side. Not restarted: the layout was mirrored and re-checked (`tools/make_layouts.py`). One cut column was made first; the second was cut later.
- DFPlayer sockets, MOSFETs (printed side facing left, tab right, top strip = left leg), the three resistors (100 k for Q1's gate, 10 k for Q2's gate, 1 k in series with GP0 to RX; the 10 k read 10 on the 20 k range, the 100 k about 87.5 with fingers on the legs), and the 470 uF capacitor (plus leg on row 7, stripe leg on row 6) soldered.
  The DFPlayer's two pin rows are **7 holes apart**, not 6 as first drawn.
- **The red link wire would not take solder** and the attempt scorched and smeared solder over rows 1 to 3 next to the DFPlayer end. Cleared and cleaned; the three link wires (red VCC to battery plus, blue DFPlayer GND to Q2's drain, green Q2's source to Q1's drain) were then soldered.
- **Meter checks passed (2026-11-13):** red wire beeps from the VCC socket to the capacitor's plus leg and VCC is separate from the rows above and below; blue beeps from the DFPlayer's GND socket to Q2's middle leg; green beeps from the capacitor's minus leg to Q1's middle leg;
  battery plus against switched ground and against battery minus: a capacitor-charging reading (starts low, climbs, no steady low value). Reading negative means the probes are the wrong way round on the capacitor: red on the plus leg.
- DFPlayer plugged in (VCC pin on the second strip from the top of the left pin row, text upright).
- Not done yet: wires 3 to 6, and the toy's own wires (battery plus and minus, CON4-5, CON4-6, speaker a and b).
