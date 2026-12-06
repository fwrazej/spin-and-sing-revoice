# Silent all-clips test. Runs ON the Pico:
#
#     .venv/bin/mpremote connect /dev/cu.usbmodem1101 run tools/clip_test.py
#
# Plays every clip on the microSD card at volume 0 (so it is silent) and uses the DFPlayer's BUSY
# wire to check that each one starts, and that it finishes after roughly the length the finished
# MP3 has on the computer (build/sdcard-final). Takes about 6 minutes. Prints only problems and a total.
# The list below is (folder, track, expected seconds); regenerate it if the clips change.

import time
from machine import Pin, UART

import config
from dfplayer import DFPlayer

CLIPS = [(1, 1, 4.2), (1, 2, 4.3), (1, 3, 4.4), (1, 4, 4.0), (1, 5, 4.5), (1, 6, 4.1), (1, 7, 7.3), (1, 8, 4.2), (1, 9, 4.0), (1, 10, 4.5), (1, 11, 4.0), (1, 12, 4.2), (1, 13, 4.1), (1, 14, 4.4), (1, 15, 4.1), (1, 16, 4.4), (1, 17, 4.1), (1, 18, 4.5), (1, 19, 4.9), (1, 20, 4.9), (1, 21, 4.3), (1, 22, 4.5), (1, 23, 5.2), (1, 24, 4.5), (1, 25, 4.3), (1, 26, 4.6), (1, 27, 1.6), (1, 100, 2.0), (1, 101, 1.8), (1, 102, 1.7), (1, 103, 1.6), (2, 1, 6.9), (2, 2, 4.6), (2, 3, 4.7), (2, 4, 5.4), (2, 5, 5.2), (2, 6, 4.9), (2, 7, 4.7), (2, 8, 5.2), (2, 9, 6.1), (2, 10, 6.6), (2, 11, 5.1), (2, 12, 6.6), (2, 13, 5.6), (2, 14, 6.5), (2, 15, 5.7), (2, 16, 4.5), (2, 17, 6.7), (2, 18, 5.4), (2, 19, 5.6), (2, 20, 4.9), (2, 21, 5.3), (2, 22, 5.0), (2, 23, 7.9), (2, 24, 5.2), (2, 25, 5.0), (2, 26, 5.4), (2, 27, 2.8), (2, 100, 2.2), (2, 101, 2.8), (2, 102, 2.7), (2, 103, 2.7), (2, 104, 3.0), (3, 1, 2.3), (3, 2, 1.0), (3, 3, 1.2), (3, 4, 1.5), (3, 5, 1.5), (3, 6, 1.1), (3, 7, 1.0), (3, 8, 1.1), (3, 9, 2.1), (3, 10, 1.4), (3, 11, 1.1), (3, 12, 1.7), (3, 13, 1.4), (3, 14, 1.9), (3, 15, 1.4), (3, 16, 1.2), (3, 17, 1.4), (3, 18, 1.3), (3, 19, 1.4), (3, 20, 1.1), (3, 21, 0.6), (3, 22, 1.3), (3, 23, 2.2), (3, 24, 1.2), (3, 25, 1.0), (3, 26, 1.6), (3, 27, 1.6), (3, 100, 2.6)]

uart = UART(0, baudrate=9600, tx=Pin(config.PLAYER_TX), rx=Pin(config.PLAYER_RX))
busy = Pin(config.PLAYER_BUSY, Pin.IN, Pin.PULL_UP)
player = DFPlayer(uart, busy)
time.sleep_ms(config.PLAYER_STARTUP_MS)
player.stop()
time.sleep_ms(300)
player.volume(0)
time.sleep_ms(300)

ok = 0
problems = []
for folder, track, expected in CLIPS:
    player.play(folder, track)
    sent = time.ticks_ms()
    started = None
    while time.ticks_diff(time.ticks_ms(), sent) < 2000:
        if busy.value() == 0:
            started = time.ticks_ms()
            break
        time.sleep_ms(2)
    if started is None:
        problems.append("%02d/%03d never started (missing or unplayable)" % (folder, track))
        continue
    high_since = None
    ended = None
    limit = int((expected + 4) * 1000)
    while time.ticks_diff(time.ticks_ms(), started) < limit:
        if busy.value():
            if high_since is None:
                high_since = time.ticks_ms()
            elif time.ticks_diff(time.ticks_ms(), high_since) >= 200:
                ended = high_since
                break
        else:
            high_since = None
        time.sleep_ms(5)
    if ended is None:
        problems.append("%02d/%03d never finished within %.0f s" % (folder, track, expected + 4))
        player.stop()
        time.sleep_ms(300)
        continue
    length = time.ticks_diff(ended, started) / 1000
    if abs(length - expected) > 0.6:
        problems.append("%02d/%03d played %.1f s, expected %.1f s" % (folder, track, length, expected))
    else:
        ok += 1
    time.sleep_ms(150)

print("Clips checked:", len(CLIPS), " fine:", ok)
for line in problems:
    print("PROBLEM:", line)
if not problems:
    print("Every clip started, finished, and had the right length.")
