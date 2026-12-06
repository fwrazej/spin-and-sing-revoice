"""Replays a wheel recording (from tools/capture_wheel.py) through the toy logic on this computer.

    .venv/bin/python tools/replay_wheel.py capture.txt

Prints what the toy would have done (stop / song line / letter) and when, using the settings in
firmware/config.py and the wheel map in firmware/maps.py. Handy for tuning without spinning the wheel.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "firmware"))
import config  # noqa: E402
import maps  # noqa: E402
import spinlogic as sl  # noqa: E402


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    rows = []
    for line in Path(sys.argv[1]).read_text().splitlines():
        m = re.match(r"^(\d+) ([01]{5}) (\S+)", line)
        if m:
            rows.append((int(m.group(1)), m.group(2)))
    if not rows:
        sys.exit("no readings found in that file")

    toy = sl.Toy(maps.WHEEL_MAP, {"11": "letters"}, {"1": 12}, config.SPIN_SONGS,
                 settle_ms=config.SETTLE_MS, spin_letters=config.SPIN_LETTERS,
                 spin_window_ms=config.SPIN_WINDOW_MS, wheel_hold_ms=config.WHEEL_HOLD_MS)
    code, t = rows[0][1], 0
    for _ in range(300):                    # rest on the first reading for 300 ms
        t += 1
        toy.update(t, code, "11", "1", False)
    base, idx = t, 0
    print("time(ms)  action")
    while t - base < rows[-1][0] + 3000:
        t += 1
        while idx < len(rows) and rows[idx][0] <= t - base:
            code = rows[idx][1]
            idx += 1
        for a in toy.update(t, code, "11", "1", False):
            if a[0] == "stop":
                what = "stop"
            elif a[0] == "play":
                what = ("song line %d" % (a[2] - sl.SONG_FIRST_TRACK + 1) if a[2] >= sl.SONG_FIRST_TRACK
                        else "letter " + sl.POSITION_NAMES[a[2] - 1])
            else:
                continue
            print("%7d  %s" % (t - base, what))


if __name__ == "__main__":
    main()
