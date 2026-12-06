"""Records every change of the wheel reading, with a millisecond timestamp.

    .venv/bin/mpremote run tools/capture_wheel.py

Waits (up to 2 minutes) for the wheel to move, then logs for 25 seconds: time since the
first change, the 5-bit code, and the letter it maps to ("?" = a code not in the map, i.e.
the contacts mid-transition). Used to see whether one click of the wheel bounces.
This interrupts the toy program on the Pico: restart it afterwards with `mpremote reset`.
"""

import time
from machine import Pin

import config
import maps

NAMES = "ABCDEFGHIJKLMNOPQRSTUVWXYZ@"
pins = [Pin(n, Pin.IN, Pin.PULL_UP) for n in config.WHEEL_PINS]


def read():
    return "".join("1" if p.value() else "0" for p in pins)


def letter(code):
    i = maps.WHEEL_MAP.get(code)
    return NAMES[i] if i is not None else "?"


last = read()
print("waiting for the wheel to move; it reads", last, letter(last))
waited = time.ticks_ms()
while read() == last:
    if time.ticks_diff(time.ticks_ms(), waited) > 120000:
        print("gave up waiting")
        raise SystemExit
    time.sleep_ms(1)

t0 = time.ticks_ms()
print("--- started ---")
print("0", last, letter(last), "(before)")
last = read()
print("0", last, letter(last))
while time.ticks_diff(time.ticks_ms(), t0) < 25000:
    code = read()
    if code != last:
        print(time.ticks_diff(time.ticks_ms(), t0), code, letter(code))
        last = code
print("--- done ---")
