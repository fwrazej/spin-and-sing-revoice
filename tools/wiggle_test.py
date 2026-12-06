# Joint wiggle test. Runs ON the Pico:
#
#     .venv/bin/mpremote connect /dev/cu.usbmodem1101 run tools/wiggle_test.py
#
# Put the toy in a state where every wire conducts (wheel on F, mode slider on ABC or Music,
# volume on high), start this, then gently flex each soldered joint and jumper one at a time.
# The Pico's own LED lights for half a second whenever ANY input reading changes. A steady
# joint never changes anything, so a light means that joint (or its jumper pin) is not solid.
# At the end it prints which inputs changed and how often.

import time
from machine import Pin

DURATION_S = 90
NAMES = [
    ("GP6", 6, "CON5-2"), ("GP7", 7, "CON5-3"), ("GP8", 8, "CON5-4"), ("GP9", 9, "CON5-5"),
    ("GP10", 10, "CON5-6"), ("GP11", 11, "CON4-3"), ("GP12", 12, "CON4-1"),
    ("GP14", 14, "CON4-5"), ("GP13", 13, "volume"),
]
pins = [Pin(n, Pin.IN, Pin.PULL_UP) for _, n, _ in NAMES]
led = Pin("LED", Pin.OUT)


def read():
    return [p.value() for p in pins]


time.sleep_ms(300)
base = read()
print("Baseline (0 = connected to ground):")
for (gp, _, wire), v in zip(NAMES, base):
    print("  %-5s %-7s %d" % (gp, wire, v))
print("Wiggle the joints now. %d seconds. Watch the LED." % DURATION_S)

counts = [0] * len(pins)
events = []
t0 = time.ticks_ms()
led_off_at = 0
last = base
while time.ticks_diff(time.ticks_ms(), t0) < DURATION_S * 1000:
    now = time.ticks_ms()
    r = read()
    if r != last:
        for i in range(len(r)):
            if r[i] != last[i]:
                counts[i] += 1
                if len(events) < 40:
                    events.append((time.ticks_diff(now, t0), NAMES[i][0], NAMES[i][2], r[i]))
        led.on()
        led_off_at = time.ticks_add(now, 500)
        last = r
    if led_off_at and time.ticks_diff(now, led_off_at) >= 0:
        led.off()
        led_off_at = 0
    time.sleep_ms(1)
led.off()

print("Changes per input:")
quiet = True
for (gp, _, wire), c in zip(NAMES, counts):
    if c:
        quiet = False
        print("  %-5s %-7s %d changes" % (gp, wire, c))
if quiet:
    print("  none: every joint held steady")
print("First events (ms, pin, wire, new value):")
for e in events[:25]:
    print("  ", e)
