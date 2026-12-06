"""Makes placeholder clips with the Mac's built-in voice, named the way the DFPlayer
expects, so the whole toy can be tested before any real recordings exist.

    .venv/bin/python tools/make_test_sounds.py            # writes build/sdcard/
    .venv/bin/python tools/make_test_sounds.py /Volumes/X # writes straight onto a card
"""

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "build" / "sdcard"
VOICE = "Samantha"

LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ANIMALS = ["Alligator", "Bee", "Cat", "Dog", "Elephant", "Frog", "Goat", "Horse", "Iguana",
           "Jellyfish", "Kangaroo", "Lion", "Monkey", "Needlefish", "Owl", "Pig", "Quail",
           "Rabbit", "Seal", "Turtle", "Umbrella bird", "Vulture", "Whale", "X-ray fish",
           "Yak", "Zebra"]
from lyrics import ABC_SONG, ANIMAL_SONG  # noqa: E402

CLIPS = {}
for i, (letter, animal) in enumerate(zip(LETTERS, ANIMALS), start=1):
    CLIPS[(1, i)] = f"Letter {letter}. {letter}."
    CLIPS[(2, i)] = f"{animal}. {animal} sound. Take it away. {animal} sound."
    CLIPS[(3, i)] = f"{animal} sound only"
CLIPS[(1, 27)] = CLIPS[(3, 27)] = "Ha ha ha ha"
CLIPS[(2, 27)] = "Make a sound. Ha ha ha."
CLIPS[(1, 100)] = "Spin a letter"
CLIPS[(2, 100)] = "Spin an animal"
CLIPS[(3, 100)] = "Let's spin the animal song"
for n, line in enumerate(ABC_SONG):
    CLIPS[(1, 101 + n)] = line
for n, line in enumerate(ANIMAL_SONG):
    CLIPS[(2, 101 + n)] = line


def main():
    with tempfile.TemporaryDirectory() as tmp:
        for (folder, track), text in sorted(CLIPS.items()):
            dest = OUT / f"{folder:02d}" / f"{track:03d}.mp3"
            dest.parent.mkdir(parents=True, exist_ok=True)
            aiff = Path(tmp) / "clip.aiff"
            subprocess.run(["say", "-v", VOICE, "-o", str(aiff), text], check=True)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(aiff),
                            "-ar", "44100", "-ac", "1", "-b:a", "96k", str(dest)], check=True)
    print(f"Wrote {len(CLIPS)} clips to {OUT}")


if __name__ == "__main__":
    main()
