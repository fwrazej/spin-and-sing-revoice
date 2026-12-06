# Desk-test wiring (Pico + DFPlayer Mini + speaker)

> **History (2026-11-07).** Early breadboard rehearsal with a pretend wheel. Settings noted here (volume 20, SETTLE_MS) were changed later; the current ones are in `firmware/config.py`. The DFPlayer's GND now goes through the second MOSFET (`sleep-circuit-build.md`).

Pin map source: DFRobot's DFR0299 wiki (pin-map image, checked against our own photo
`photos/IMG_6097.JPG`: same face, "DFPlayer Mini" text at the top, card slot below).

## DFPlayer pins, top view (text at the top, card slot at the bottom)

| | Left column, top to bottom | Right column, top to bottom |
|---|---|---|
| 1 | VCC | BUSY |
| 2 | RX | USB- |
| 3 | TX | USB+ |
| 4 | DAC_R | ADKEY_2 |
| 5 | DAC_L | ADKEY_1 |
| 6 | SPK_1 | IO_2 |
| 7 | GND | GND |
| 8 | SPK_2 | IO_1 |

## Pico pins used (USB socket at the top, Pico H)

Left column: pin 1 = GP0, 2 = GP1, 3 = GND, 4 = GP2. Right column from the top: 40 = VBUS,
**39 = VSYS**, 38 = GND.

## Connections

| # | From | To | Why |
|---|---|---|---|
| 1 | Pico pin 39 (VSYS) | DFPlayer VCC | Power. VSYS is 4.7 V on USB: inside the DFPlayer's 3.2–5 V range |
| 2 | Pico pin 3 (GND) | DFPlayer GND (left column) | Common ground |
| 3 | Pico pin 1 (GP0, UART TX) | **1 kΩ resistor** then DFPlayer RX | Commands to the player |
| 4 | Pico pin 2 (GP1, UART RX) | DFPlayer TX | Replies from the player |
| 5 | Pico pin 4 (GP2) | DFPlayer BUSY | Tells the firmware a clip is playing |
| 6 | Speaker wire | DFPlayer SPK_1 | Speaker |
| 7 | Speaker wire | DFPlayer SPK_2 | Speaker (no polarity). **Never** connect a speaker wire to GND |

These pin numbers match `firmware/config.py` (PLAYER_TX=0, PLAYER_RX=1, PLAYER_BUSY=2).

## Before powering up

1. USB unplugged and no microSD card in the DFPlayer while wiring.
2. Multimeter on beep: the two DFPlayer GND pins (left and right column, 7th from the top)
   should beep together.
3. Nothing else touches the DFPlayer's other pins.

## Dress rehearsal: pretend wheel, mode slider and volume switch

Six jumper wires stand in for the toy's controls. Each has one end in a Pico pin's outer hole
and a free end. **Plugging the free end into the breadboard's − (blue) rail grounds that
input** (reads 0); unplugged reads 1. Link the − rail to a Pico GND pin with one more jumper.

| Input | Pico pin | GPIO | Plug into − rail means |
|---|---|---|---|
| Wheel wire 1 | 9 | GP6 | bit 1 = 0 |
| Wheel wire 2 | 10 | GP7 | bit 2 = 0 |
| Wheel wire 3 | 11 | GP8 | bit 3 = 0 |
| Mode wire 1 | 15 | GP11 | mode bit 1 = 0 |
| Mode wire 2 | 16 | GP12 | mode bit 2 = 0 |
| Volume wire | 17 | GP13 | high volume (the real switch is closed on high) |

Pretend wheel positions: A = nothing plugged in, B = wire 1, C = wire 2, D = wire 3, E = wires 1+2.
Pretend mode slider: OFF = both plugged, ABC = neither, ANIMAL = mode wire 1, MUSIC = mode wire 2.
The pins outside this table (GP9, GP10) stay unconnected and read 1.

## Result (2026-11-07)

Dress rehearsal passed with the real firmware and a pretend wheel: spin song while tapping,
stop clip on the landed position, letter and animal modes, mode-wire switching, volume wire.

Notes from the day:
- `firmware/maps.py` currently holds the **pretend** wheel/mode/volume tables (A-E only).
  Re-run `tools/map_inputs.py` on the real toy before relying on it.
- `SETTLE_MS` is 800 for hand-tapping; the real wheel probably wants about 300. Tune on the toy.
- Volume levels now low 20 / high 26 (config.py); retune with the toy's own speaker.
- A Pico pin that isn't pushed fully into the breadboard looks like a dead DFPlayer. Check
  seating first. A quick power check: pull GP1/GP2 low (PULL_DOWN) and see if the player
  holds them high.
- Test card is a fake-capacity card with a 64 MB FAT32 partition; replace before the gift.
