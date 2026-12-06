# Spin & Sing re-voice

Replace the electronics inside a **2006 LeapFrog Spin & Sing Alphabet Zoo (item 10242)** with a
**Raspberry Pi Pico** and a **DFPlayer Mini** MP3 module, so the toy plays **your own recordings**
(your voice, your family's voices, another language) instead of the original sounds.

You keep the case, the letter wheel, the mode slider (ABC / Animal / Music / Off), the volume switch and the
original speaker. The original chip is sealed in epoxy and cannot be reprogrammed, so the project replaces the
board behind it. This repository has everything the original build used: the firmware, the recording tools,
the stripboard layouts, the wiring and a day-by-day log of what went wrong.

**Status:** built and working (the toy runs on three AA batteries, sleeps when idle and wakes when the wheel is
touched). Built by a complete beginner in roughly 50 to 80 hours, including a lot of learning.

## What it does

- Reads the 27-position wheel, the mode slider and the volume switch directly (no changes to the toy's switches).
- Plays one clip when the wheel lands on a letter, and a spin song while it spins; the lights blink while spinning.
- A MOSFET master switch driven by the slider gives a true Off with zero drain; a second MOSFET lets the Pico cut
  the DFPlayer's power after a minute idle (asleep about 1 to 2 mA).

## What you need

| Part | Notes |
|---|---|
| A Spin & Sing Alphabet Zoo, item **10242** | Other Spin & Sing generations may differ. Check the number under the toy. |
| Raspberry Pi **Pico** (with headers) | MicroPython |
| **DFPlayer Mini** (DFR0299) | Buy from a proper shop; clones vary. |
| **Genuine** microSD card, 8 to 32 GB | Fake-capacity cards are common on marketplaces: test with F3 first. |
| 2 x **IRLZ44N** logic-level N-channel MOSFETs | Genuine parts |
| 470 uF 25 V capacitor, resistors 470 R (2), 1 k, 10 k, 100 k | Check values with a meter |
| Stripboard (one large, one small), 20-way and 8-way sockets | Layouts in `docs/stripboard-layouts.md` |
| Copper hook-up wire, flux, solder | **Use solid or stranded copper wire.** Cheap jumper wire is often copper-clad aluminium and will not take solder. |
| Multimeter, soldering iron, heat shrink, hot glue | |

Parts list with caveats: [docs/final-parts-order.md](docs/final-parts-order.md) (a UK shop; prices from late 2026).

## How to build it

Read these in order:
1. [docs/teardown-notes.md](docs/teardown-notes.md): opening the toy and mapping every wire with a meter.
2. [docs/original-behaviour.md](docs/original-behaviour.md): what the original toy does.
3. [docs/stripboard-layouts.md](docs/stripboard-layouts.md) and `tools/stripboard-planner.html`: the two boards and the six wires joining them.
4. [docs/power-research.md](docs/power-research.md) and [docs/sleep-circuit-build.md](docs/sleep-circuit-build.md): the power switch and sleep circuit.
5. [docs/lessons-and-gotchas.md](docs/lessons-and-gotchas.md): the mistakes that cost time. Read this before debugging.
6. [docs/build-log.md](docs/build-log.md): the full build diary.

## Safety

- **Alkaline AA batteries only.** Three fresh lithium AAs exceed the DFPlayer's 5 V limit.
- **Never connect USB and batteries at the same time.** Take the batteries out before plugging in USB.
- Before the first power-up, **measure resistance between battery plus and minus**: it must not read near zero.
- Soldering and batteries can hurt you or damage the toy. You build this at your own risk (see the license).

## Your own recordings and songs

The original toy's sounds and songs are **not** included and must not be added to a public copy: they belong to
their owners. Record your own with the recording site (`tools/record_server.py`). `tools/lyrics.py` holds the
author's own animal song (change it as you like) and **placeholders** for the ABC spin song: write your own, or put
your words and names in a git-ignored `tools/private_lyrics.py`.

## Not affiliated

This is an independent hobby project. It is **not made, endorsed or supported by LeapFrog**. LeapFrog, Spin & Sing and
Alphabet Zoo are trademarks of their owners and are used only to identify the toy.

## License

Code: [MIT](LICENSE). Documentation (everything under `docs/`): [CC BY 4.0](LICENSE-DOCS.md).

## Layout

| Path | What it is |
|---|---|
| `firmware/` | Everything that gets copied onto the Pico |
| `firmware/main.py` | Runs at power-up: reads inputs, drives the player |
| `firmware/spinlogic.py` | Spin / stop / mode decisions (no hardware code, tested on the Mac) |
| `firmware/dfplayer.py` | DFPlayer Mini driver |
| `firmware/config.py` | Pin numbers, volumes, timings |
| `firmware/maps.py` | Measured meaning of each wheel/switch reading (written by the mapping tool) |
| `tools/map_inputs.py` | Walks you through recording every wheel and switch position (`--watch` shows live readings) |
| `tools/scan.py` | Runs on the Pico for the mapping tool: prints the raw input states |
| `tools/deploy.sh` | Copies the firmware to the Pico and restarts it |
| `tools/play.py` | Plays one clip: `play.py FOLDER TRACK [VOLUME]` |
| `tools/wiring_test.py` | Checks the Pico-to-DFPlayer wiring (no card needed) |
| `tools/make_test_sounds.py` | Makes the 91 placeholder clips with the Mac's voice (`build/sdcard/`) |
| `tools/record_server.py` + `tools/record_site/` | The recording website (`python3 tools/record_server.py`, then http://localhost:8765) |
| `tools/recording_script.py` | The master list of all 90 clips to record |
| `tools/prepare_audio.py` | Trims, evens out and converts the raw takes into the card's MP3s |
| `tools/clip_test.py` | Runs on the Pico: plays all 91 clips silently and checks each starts and finishes |
| `tools/guided_test.py` | Whole-toy test: the Mac speaks instructions, you operate the toy, the log is checked |
| `tools/wiggle_test.py` | Runs on the Pico: lights the LED whenever an input changes (find a flaky joint) |
| `tools/capture_wheel.py`, `tools/replay_wheel.py` | Record the wheel with timestamps, replay it through the logic |
| `tools/sleep_test.py` | Power test: Pico light sleep |
| `tools/stripboard-planner.html` | The stripboard layout planner page (open it in a browser; Board P `#p`, Board D `#d`, "How they join" `#j`) |
| `tools/make_layouts.py` | Builds the two stripboard layouts, checks their connections, writes `docs/layouts/*.json` |
| `tests/` | Desktop tests: `.venv/bin/pytest` (45 tests) |
| `docs/` | Build log, stripboard layouts, pin map, lessons and gotchas, teardown notes, original behaviour, recording script, wiring |

## microSD layout

One folder per mode, files named by number (the DFPlayer plays by number, not by name).
Full clip list: [docs/recording-script.md](docs/recording-script.md).

| Folder | Mode | `001`–`026` (when the wheel stops) | `027` | `100` | `101`+ |
|---|---|---|---|---|---|
| `01/` | ABC | letter A–Z | spiral | mode intro | ABC spin song, one line per file |
| `02/` | Animals | animal name + sound for A–Z | spiral | mode intro | animal song, one line per file |
| `03/` | Music | animal sound only for A–Z | spiral | mode intro | (uses the animal song in `02/`) |

e.g. the animal for H is `02/008.mp3`. How the toy should behave: [docs/original-behaviour.md](docs/original-behaviour.md).

## Setting up the Pico (one time)

1. Hold the white **BOOTSEL** button on the Pico, plug it into the Mac by USB, then let go.
   A drive called **RPI-RP2** (or **RP2350** on a Pico 2) appears.
2. Copy the MicroPython `.uf2` file for your board onto that drive. The Pico restarts by itself
   and the drive disappears; that's expected.
3. Copy the firmware over: `tools/deploy.sh`

## Day-to-day commands

Run these from the project folder.

```bash
tools/deploy.sh
```
Copies the firmware to the Pico and restarts it.

```bash
.venv/bin/pytest
```
Runs the desktop tests.

```bash
.venv/bin/python tools/map_inputs.py --watch
```
Shows the live state of every input (Ctrl-C to stop).

```bash
.venv/bin/python tools/map_inputs.py
```
Records the wheel, mode slider and volume tables into `firmware/maps.py`. Run `... wheel`, `... mode` or `... volume` for one part only.

```bash
.venv/bin/python tools/play.py 2 8 20
```
Plays folder 2, track 8 at volume 20 (cap 26).

```bash
.venv/bin/mpremote run tools/wiring_test.py
```
Checks the Pico-to-DFPlayer wiring.

```bash
.venv/bin/mpremote run firmware/main.py
```
Runs the toy and prints every decision it makes (`('play', 2, 8)` and so on). Ctrl-C stops it.

```bash
python3 tools/record_server.py
```
Starts the recording site at http://localhost:8765 (open it in Chrome or Safari).

```bash
.venv/bin/python tools/prepare_audio.py
```
Turns `recordings/` into finished clips in `build/sdcard-final/` (missing clips fall back to the computer voice). Add `--card /Volumes/NAME` to copy them onto a mounted card.

## Things to know

- `firmware/maps.py` holds the **real** wheel, mode and volume readings (2026-11-09). Re-run the mapping tool only if the wiring changes.
- Pin assignments: [docs/pin-map.md](docs/pin-map.md). Things that cost time once: [docs/lessons-and-gotchas.md](docs/lessons-and-gotchas.md).
- Alkaline AA batteries only (never lithium: 3 fresh cells exceed the DFPlayer's 5 V limit).
- `.venv/`, `build/` and caches are generated and can be recreated; everything else is the project.
