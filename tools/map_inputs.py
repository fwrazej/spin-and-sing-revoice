"""Records what the wheel, mode slider and volume switch look like to the
Pico, one position at a time, and writes firmware/maps.py.

    .venv/bin/python tools/map_inputs.py              # everything
    .venv/bin/python tools/map_inputs.py wheel        # just the wheel
    .venv/bin/python tools/map_inputs.py --watch      # just show live readings
"""

import argparse
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIRMWARE = ROOT / "firmware"
MAPS_FILE = FIRMWARE / "maps.py"
MPREMOTE = str(ROOT / ".venv" / "bin" / "mpremote")

POSITIONS = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ") + ["@"]
SECTIONS = {
    "wheel": ("W", "WHEEL_MAP", POSITIONS),
    "mode": ("M", "MODE_MAP", ["off", "letters", "animals", "music"]),
    "volume": ("V", "VOLUME_MAP", ["low", "high"]),
}
PROMPTS = {
    "wheel": "Turn the wheel to {}",
    "mode": "Move the mode slider to {}",
    "volume": "Move the volume switch to {}",
}


class Scanner:
    """Runs tools/scan.py on the Pico and keeps its latest reading."""

    def __init__(self):
        # Retry for a few seconds in case the Pico is still restarting.
        for _ in range(10):
            copied = subprocess.run(
                [MPREMOTE, "fs", "cp", str(FIRMWARE / "config.py"), ":config.py"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if copied.returncode == 0:
                break
            time.sleep(0.5)
        else:
            sys.exit("Can't reach the Pico. Is it plugged in with MicroPython installed?")
        self.proc = subprocess.Popen(
            [MPREMOTE, "run", str(ROOT / "tools" / "scan.py")],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
            start_new_session=True,  # Ctrl-C reaches only this script
            env=dict(os.environ, PYTHONUNBUFFERED="1"))
        self.latest = None
        self.lock = threading.Lock()
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        for line in self.proc.stdout:
            parts = dict(p.split(":", 1) for p in line.split() if ":" in p)
            if set(parts) == {"W", "M", "V"}:
                with self.lock:
                    self.latest = parts

    def reading(self):
        with self.lock:
            return self.latest

    def steady(self, key, samples=5, gap=0.06):
        """Returns the reading for key if it holds still, else None."""
        values = set()
        for _ in range(samples):
            r = self.reading()
            values.add(r[key] if r else None)
            time.sleep(gap)
        return values.pop() if len(values) == 1 else None

    def close(self):
        self.proc.terminate()
        self.proc.wait()
        # Restart the Pico so it goes back to running main.py.
        subprocess.run([MPREMOTE, "reset"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def load_maps():
    found = {}
    if MAPS_FILE.exists():
        exec(MAPS_FILE.read_text(), {}, found)
    return {name: found.get(name, {}) for _, name, _ in SECTIONS.values()}


def write_maps(maps):
    lines = [
        "# What each input reading means. Rewritten by tools/map_inputs.py from",
        "# measurements, so edit by re-running the tool rather than by hand.",
        "",
        "WHEEL_MAP = {",
    ]
    for code, index in sorted(maps["WHEEL_MAP"].items(), key=lambda kv: kv[1]):
        lines.append(f'    "{code}": {index},  # {POSITIONS[index]}')
    lines.append("}")
    for name in ("MODE_MAP", "VOLUME_MAP"):
        lines += ["", name + " = {"]
        lines += [f'    "{code}": "{value}",' for code, value in maps[name].items()]
        lines.append("}")
    MAPS_FILE.write_text("\n".join(lines) + "\n")


def record(scanner, section):
    key, map_name, labels = SECTIONS[section]
    results = {}  # label -> code
    print(f"\n== {section} ==  (Enter = record, s = skip, q = stop this section)")
    for label in labels:
        while True:
            answer = input(PROMPTS[section].format(label) + ", then press Enter: ").strip().lower()
            if answer in ("s", "q"):
                break
            code = scanner.steady(key)
            if code is None:
                print("   Reading kept changing. Hold it still and try again.")
                continue
            clash = [other for other, c in results.items() if c == code]
            if clash:
                print(f"   {code} is the same as {clash[0]}. Check the position and try "
                      "again, or press s to skip.")
                continue
            results[label] = code
            print(f"   {label} = {code}")
            break
        if answer == "q":
            break

    if section == "wheel":
        report_wheel(results)
        return {code: POSITIONS.index(label) for label, code in results.items()}
    return {code: label for label, code in results.items()}


def report_wheel(results):
    missing = [p for p in POSITIONS if p not in results]
    if missing:
        print("Not recorded: " + " ".join(missing))
    codes = [results.get(p) for p in POSITIONS]
    jumps = []
    for i in range(len(POSITIONS)):
        a, b = codes[i], codes[(i + 1) % len(POSITIONS)]
        if a and b:
            changed = sum(x != y for x, y in zip(a, b))
            if changed != 1:
                jumps.append(f"{POSITIONS[i]}->{POSITIONS[(i + 1) % len(POSITIONS)]} ({changed} wires)")
    if jumps:
        print("Neighbours that differ by more than one wire (unusual for Gray code, "
              "worth re-checking): " + ", ".join(jumps))
    elif len(results) == len(POSITIONS):
        print("Every neighbouring position differs by exactly one wire: looks like clean Gray code.")


def watch(scanner):
    print("Live readings (Ctrl-C to stop). W = wheel, M = mode, V = volume")
    last = None
    try:
        while True:
            r = scanner.reading()
            if r and r != last:
                print(f"  W:{r['W']}  M:{r['M']}  V:{r['V']}")
                last = r
            time.sleep(0.02)
    except KeyboardInterrupt:
        pass


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("sections", nargs="*", choices=list(SECTIONS))
    parser.add_argument("--watch", action="store_true", help="only show live readings")
    args = parser.parse_args()

    scanner = Scanner()
    try:
        deadline = time.time() + 5
        while scanner.reading() is None:
            if time.time() > deadline:
                sys.exit("No readings from the Pico. Is it plugged in with MicroPython installed?")
            time.sleep(0.1)

        if args.watch:
            watch(scanner)
            return

        maps = load_maps()
        for section in args.sections or list(SECTIONS):
            _, map_name, _ = SECTIONS[section]
            maps[map_name] = record(scanner, section)
        write_maps(maps)
        print(f"\nSaved {MAPS_FILE.relative_to(ROOT)}. Copy it to the Pico with tools/deploy.sh.")
    finally:
        scanner.close()


if __name__ == "__main__":
    main()
