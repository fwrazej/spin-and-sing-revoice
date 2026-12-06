"""Checks the Pico <-> DFPlayer wiring. Works without a microSD card.

    .venv/bin/mpremote run tools/wiring_test.py

The DFPlayer answers every command, even with no card, so any reply proves that power,
ground, TX and RX are all connected correctly.
"""

import time
from machine import Pin, UART

import config
from dfplayer import packet

RESET = 0x0C
GET_STATUS = 0x42

uart = UART(0, baudrate=9600, tx=Pin(config.PLAYER_TX), rx=Pin(config.PLAYER_RX))
busy = Pin(config.PLAYER_BUSY, Pin.IN, Pin.PULL_UP)


def listen(seconds):
    got = b""
    end = time.ticks_add(time.ticks_ms(), int(seconds * 1000))
    while time.ticks_diff(end, time.ticks_ms()) > 0:
        if uart.any():
            got += uart.read()
        time.sleep_ms(10)
    return got


def show(label, data):
    print(label, data.hex(" ") if data else "(nothing)")


while uart.any():
    uart.read()

print("Sending reset, then listening for the player's start-up message...")
uart.write(packet(RESET))
reply = listen(4)
show("After reset:", reply)

print("Asking for status...")
uart.write(packet(GET_STATUS))
status = listen(1)
show("Status reply:", status)

print("BUSY pin reads", busy.value(), "(1 = idle, 0 = playing)")

if reply or status:
    print("PASS: the DFPlayer answered, so VCC, GND, TX and RX are wired correctly.")
else:
    print("FAIL: no answer. Check VCC, GND, the 1k resistor on RX and the TX wire.")
if busy.value() == 0 and not (reply or status):
    print("BUSY reads low with no reply: that wire may be on the wrong pin.")
