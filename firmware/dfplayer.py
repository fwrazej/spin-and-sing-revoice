# Minimal DFPlayer Mini driver over UART (9600 baud, 10-byte packets).
import time

PLAY_FOLDER_TRACK = 0x0F
STOP = 0x16
SET_VOLUME = 0x06

# The player can drop a command that arrives too soon after the previous one.
COMMAND_GAP_MS = 30


def packet(cmd, param=0):
    body = bytes([0xFF, 0x06, cmd, 0x00, (param >> 8) & 0xFF, param & 0xFF])
    checksum = -sum(body) & 0xFFFF
    return b"\x7e" + body + bytes([checksum >> 8, checksum & 0xFF]) + b"\xef"


class DFPlayer:
    def __init__(self, uart, busy_pin=None):
        self.uart = uart
        self.busy_pin = busy_pin
        self._last_send = time.ticks_ms()

    def _send(self, cmd, param=0):
        wait = COMMAND_GAP_MS - time.ticks_diff(time.ticks_ms(), self._last_send)
        if wait > 0:
            time.sleep_ms(wait)
        self.uart.write(packet(cmd, param))
        self._last_send = time.ticks_ms()

    def play(self, folder, track):
        """Plays /<folder>/<track>.mp3, e.g. play(2, 7) -> /02/007.mp3."""
        self._send(PLAY_FOLDER_TRACK, (folder << 8) | track)

    def stop(self):
        self._send(STOP)

    def volume(self, level):
        self._send(SET_VOLUME, max(0, min(30, level)))

    def is_busy(self):
        # BUSY pin is pulled low while a track plays.
        return self.busy_pin is not None and self.busy_pin.value() == 0
