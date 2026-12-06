"""Guided whole-toy test. Run it on the computer with the Pico plugged in:

    .venv/bin/python tools/guided_test.py [--port /dev/cu.usbmodem1101]

The computer speaks each instruction ("Slide to ABC", "Spin it hard"...), you operate the toy, and
the toy's own program runs the whole time. Everything it decides to do is logged, and at the end the
log is checked against what each step should have produced. Takes about two minutes.
"""

import argparse
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MPREMOTE = str(ROOT / ".venv" / "bin" / "mpremote")

MODES = [("ABC", 1), ("Animal", 2), ("Music", 3)]
STEPS = []
for name, folder in MODES:
    STEPS += [
        (f"Slide to {name}", 6, ("mode", folder)),
        ("Turn the wheel slowly, one letter at a time, and pause on each. Do three letters", 14, None),
        ("Now spin it hard", 4, None),
        ("Stop the wheel and let it land", 6, None),
        ("Spin it hard again", 4, None),
        ("Stop the wheel and let it land", 6, None),
    ]
# (Off is no longer tested here: on battery power the slider cuts the power, and on USB it reads as Animal.)
STEPS.append(("That is the end of the test. Thank you", 1, None))

ACTION = re.compile(r"^\((.*)\)\s*$")


def say(text):
    print(f"\n>>> {text}", flush=True)
    subprocess.run(["say", text])


def parse(lines):
    """Turns the toy's printed actions into [(seconds, action tuple)]."""
    out = []
    for t, line in lines:
        m = ACTION.match(line)
        if not m:
            continue
        try:
            out.append((t, eval("(" + m.group(1) + ")", {"__builtins__": {}}, {})))
        except Exception:
            pass
    return out


def tokens(actions):
    """One token per sound: ('I', folder), ('L', folder, track), ('S', folder, line) or ('stop',)."""
    toks = []
    for t, a in actions:
        if a[0] == "play":
            folder, track = a[1], a[2]
            if track == 100:
                toks.append(("I", folder, track))
            elif track >= 101:
                toks.append(("S", folder, track - 100))
            else:
                toks.append(("L", folder, track))
        elif a[0] == "stop":
            toks.append(("stop",))
    return toks


def check(actions):
    toks = [t for t in tokens(actions) if t[0] != "stop"]
    problems, report, notes = [], [], []
    # Split into one segment per mode, starting at each intro.
    segs, cur = [], None
    for t in toks:
        if t[0] == "I":
            cur = [t]
            segs.append(cur)
        elif cur is not None:
            cur.append(t)
    # The toy announces whatever mode the slider was already in when it started: ignore that.
    # Use the last ABC, Animal, Music run: anything before it is the startup mode and the opening slides.
    want = [f for _, f in MODES]
    for i in range(len(segs) - len(want), -1, -1):
        if [s[0][1] for s in segs[i:i + len(want)]] == want:
            segs = segs[i:i + len(want)]
            break
    expected_modes = [f for _, f in MODES]
    got = [s[0][1] for s in segs]
    if got != expected_modes:
        problems.append(f"Mode intros played for folders {got}, expected {expected_modes}")
    for seg in segs:
        folder = seg[0][1]
        name = {1: "ABC", 2: "Animal", 3: "Music"}.get(folder, str(folder))
        body = seg[1:]
        letters_before_song = 0
        for t in body:
            if t[0] == "S":
                break
            letters_before_song += 1
        songs = [i for i, t in enumerate(body) if t[0] == "S"]
        text = " ".join(("L%d" % t[2]) if t[0] == "L" else ("S%d" % t[2]) for t in body)
        report.append(f"{name}: intro, then {text}")
        if letters_before_song < 1:
            problems.append(f"{name}: no letter clip came from the slow clicks before the first song")
        elif letters_before_song < 3:
            notes.append(f"{name}: {letters_before_song} slow-click letters before the first song (the script asks for 3, so you may have done fewer)")
        if not songs:
            problems.append(f"{name}: the song never started")
            continue
        wrong = [t for t in body if t[1] != folder and t[0] == "L"]
        if wrong:
            problems.append(f"{name}: a letter clip came from the wrong folder {wrong[0][1]}")
        # Runs of song lines separated by letters.
        runs, run = [], []
        for t in body[songs[0]:]:
            if t[0] == "S":
                run.append(t[2])
            else:
                if run:
                    runs.append(run)
                run = []
                runs.append(("L", t[2]))
        if run:
            runs.append(run)
        song_runs = [r for r in runs if isinstance(r, list)]
        landings = [r for r in runs if isinstance(r, tuple)]
        if len(landings) > 2:
            notes.append(f"{name}: {len(landings)} landings instead of 2. Each is a real stop of the wheel (0.4 s still), "
                         "so this usually means the spin was paused or stopped short and spun again.")
        for i, r in enumerate(song_runs):
            if r[0] != 1:
                problems.append(f"{name}: spin number {i + 1} started at song line {r[0]}, not line 1")
        for r in song_runs:
            for a, b in zip(r, r[1:]):
                if b != a + 1 and b != 1:   # a song loops back to line 1 after its last line
                    problems.append(f"{name}: song lines out of order {r}")
                    break
    return problems, report, notes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", default="/dev/cu.usbmodem1101")
    args = ap.parse_args()

    p = subprocess.Popen([MPREMOTE, "connect", args.port, "run", str(ROOT / "firmware" / "main.py")],
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    lines = []
    t0 = time.time()

    def reader():
        for l in p.stdout:
            lines.append((time.time() - t0, l.rstrip()))

    threading.Thread(target=reader, daemon=True).start()
    time.sleep(4)  # let the program start and the startup sound finish
    say("Starting the toy test. Put the wheel on any letter and the volume on high. First, slide to Animal")
    time.sleep(5)
    for text, secs, _ in STEPS:
        say(text)
        time.sleep(secs)
    p.terminate()
    time.sleep(1)
    subprocess.run([MPREMOTE, "connect", args.port, "reset"], capture_output=True)

    actions = parse(lines)
    (ROOT / "build").mkdir(exist_ok=True)
    (ROOT / "build" / "guided_test_log.txt").write_text("\n".join(f"{t:7.2f} {l}" for t, l in lines))
    problems, report, notes = check(actions)
    print("\n=== What the toy did ===")
    for r in report:
        print("  " + r)
    print("\n=== Result ===")
    if problems:
        for pr in problems:
            print("  PROBLEM:", pr)
    else:
        print("  All checks passed.")
    for n in notes:
        print("  Note:", n)
    print("\n(Full log: build/guided_test_log.txt)")


if __name__ == "__main__":
    main()
