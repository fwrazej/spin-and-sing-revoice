# Runs on the Pico (via tools/map_inputs.py). Prints the raw state of every
# toy input whenever it changes, and every 200 ms regardless.
import time
from machine import Pin

import config


def pins(numbers):
    return [Pin(n, Pin.IN, Pin.PULL_UP) for n in numbers]


def read(group):
    return "".join("1" if p.value() else "0" for p in group)


groups = (("W", pins(config.WHEEL_PINS)),
          ("M", pins(config.MODE_PINS)),
          ("V", pins(config.VOLUME_PINS)))
last = None
last_print = time.ticks_ms()
while True:
    line = " ".join(name + ":" + read(g) for name, g in groups)
    now = time.ticks_ms()
    if line != last or time.ticks_diff(now, last_print) >= 200:
        print(line)
        last = line
        last_print = now
    time.sleep_ms(5)
