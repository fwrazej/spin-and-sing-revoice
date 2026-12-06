# What each input reading means. Rewritten by tools/map_inputs.py from
# measurements, so edit by re-running the tool rather than by hand.

WHEEL_MAP = {
    "01000": 0,  # A
    "01010": 1,  # B
    "01011": 2,  # C
    "00011": 3,  # D
    "00010": 4,  # E
    "00000": 5,  # F
    "00001": 6,  # G
    "00101": 7,  # H
    "00100": 8,  # I
    "00110": 9,  # J
    "00111": 10,  # K
    "10111": 11,  # L
    "10110": 12,  # M
    "10100": 13,  # N
    "10101": 14,  # O
    "10001": 15,  # P
    "10000": 16,  # Q
    "10010": 17,  # R
    "10011": 18,  # S
    "11011": 19,  # T
    "11010": 20,  # U
    "11000": 21,  # V
    "11001": 22,  # W
    "11101": 23,  # X
    "01101": 24,  # Y
    "01001": 25,  # Z
    "01100": 26,  # @
}

MODE_MAP = {
    "01": "letters",
    "11": "animals",
    "10": "music",
}

VOLUME_MAP = {
    "1": "low",
    "0": "high",
}
