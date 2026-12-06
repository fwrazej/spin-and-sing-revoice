"""Plays one clip from the card through the speaker.

    .venv/bin/python tools/play.py FOLDER TRACK [VOLUME]
    .venv/bin/python tools/play.py 2 8 20        # horse, animal mode, volume 20

Volume is 0-30 and defaults to 20. It's capped at 26 because the test speaker is only 0.5 W.
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_VOLUME = 26

if len(sys.argv) < 3:
    sys.exit(__doc__)
folder, track = int(sys.argv[1]), int(sys.argv[2])
volume = min(int(sys.argv[3]) if len(sys.argv) > 3 else 20, MAX_VOLUME)

code = f"""
import time
from machine import Pin, UART
import config
from dfplayer import DFPlayer
p = DFPlayer(UART(0, baudrate=9600, tx=Pin(config.PLAYER_TX), rx=Pin(config.PLAYER_RX)),
             Pin(config.PLAYER_BUSY, Pin.IN, Pin.PULL_UP))
time.sleep_ms(300)
p.volume({volume})
time.sleep_ms(100)
p.play({folder}, {track})
t0 = time.ticks_ms()
started = None
while time.ticks_diff(time.ticks_ms(), t0) < 12000:
    if p.is_busy():
        started = started or time.ticks_ms()
    elif started:
        break
    time.sleep_ms(20)
print('played' if started else 'NOTHING PLAYED', 'folder {folder} track {track} volume {volume}')
"""
subprocess.run([str(ROOT / ".venv" / "bin" / "mpremote"), "exec", code], check=True)
