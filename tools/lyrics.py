"""Song lines and singer names used by the recording tools.

The animal song below is the author's own, written for this project: change it freely.
The ABC spin song (the original toy's own song) is NOT included: the placeholders stand in
for it, so write your own.

To use your own words and names, create tools/private_lyrics.py (it is git-ignored, so it
stays on your computer) with the same names:

    ANIMAL_SONG = [...four lines...]
    ABC_SONG = [...three lines...]
    SINGER_A = "Alex"
    SINGER_B = "Sam"

The toy plays the animal song one line per file (4 lines) and the ABC spin song one line
per file (3 lines), so keep those counts.
"""

ANIMAL_SONG = [
    "The animals have something to say",
    "They hoot and holler and chirp away",
    "The animals have something to say",
    "They push and play and sing all day",
]
ABC_SONG = [
    "ABC spin song, line 1 (write your own)",
    "ABC spin song, line 2",
    "ABC spin song, line 3",
]
SINGER_A = "Person A"
SINGER_B = "Person B"

try:
    from private_lyrics import *  # noqa: F401,F403  (your own words, if you made the file)
except ImportError:
    pass
