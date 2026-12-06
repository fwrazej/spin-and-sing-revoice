"""Temporary power test: how little current does the Pico draw in timed light sleep?

This is copied onto the Pico AS main.py for the test (it replaces the toy firmware there; the real
firmware stays safe in firmware/). Restore it afterwards with:  sh tools/deploy.sh

What it does: 10 seconds awake with the LED on (the window in which the computer can still talk to
the Pico), then LED off and a loop that sleeps 50 ms, glances at the toy's input pins, and sleeps
again. That is the pattern the real firmware would use while idle. Nothing is played or printed.
"""

import time
from machine import Pin, lightsleep

INPUTS = (6, 7, 8, 9, 10, 11, 12, 13)  # the wheel, mode and volume pins from config.py

led = Pin("LED", Pin.OUT)
pins = [Pin(n, Pin.IN, Pin.PULL_UP) for n in INPUTS]

led.on()
time.sleep(10)
led.off()

while True:
    lightsleep(50)
    for p in pins:
        p.value()
