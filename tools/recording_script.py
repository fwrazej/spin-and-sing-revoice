"""The single list of everything to record.

Used by the recording site (tools/record_server.py) and the audio prep script
(tools/prepare_audio.py). Each clip becomes one file on the microSD card:
<folder>/<track>.mp3, e.g. folder 2, track 8 -> 02/008.mp3.

Clip ids look like "02-008" (folder-track).
"""

LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

# (name, a sound to make: suggestions only, do whatever is fun)
ANIMALS = [
    ("Alligator", "a low growly hiss, then a big SNAP"),
    ("Bee", "buzzzzz"),
    ("Cat", "meow"),
    ("Dog", "woof woof"),
    ("Elephant", "a trumpeting toot"),
    ("Frog", "ribbit ribbit"),
    ("Goat", "maaaaa"),
    ("Horse", "neeeigh"),
    ("Iguana", "a little hiss, tsss tsss"),
    ("Jellyfish", "a squishy bloop bloop"),
    ("Kangaroo", "boing boing boing"),
    ("Lion", "ROAR"),
    ("Monkey", "ooh ooh aah aah"),
    ("Needlefish", "zip zip splash"),
    ("Owl", "hoo hoo"),
    ("Pig", "oink oink"),
    ("Quail", "bob-WHITE"),
    ("Rabbit", "a squeaky thump thump"),
    ("Seal", "arf arf arf"),
    ("Turtle", "a slow, sleepy hmmmm"),
    ("Umbrella bird", "a deep wooooop"),
    ("Vulture", "a raspy squawk"),
    ("Whale", "wooooo-ooo, a whale song"),
    ("X-ray fish", "bloop bloop bloop"),
    ("Yak", "a grunty grrrunt"),
    ("Zebra", "a whinny, hee-haw"),
]

from lyrics import ABC_SONG, ANIMAL_SONG, SINGER_A, SINGER_B  # noqa: E402


def seg(kind, text):
    """One piece of what to perform. kind: say, sing, sound, laugh."""
    return {"kind": kind, "text": text}


def build():
    clips = []

    def add(section, folder, track, title, segments, how="", who="Both"):
        clips.append({
            "id": f"{folder:02d}-{track:03d}",
            "folder": folder,
            "track": track,
            "section": section,
            "title": title,
            "segments": segments,
            "how": how,
            "who": who,
        })

    s1 = "1. The animal song"
    for n, line in enumerate(ANIMAL_SONG):
        add(s1, 2, 101 + n, f"Song line {n + 1} of 4", [seg("sing", line)],
            "Sing it, don't say it. Use the same tune and speed for all four lines, as if "
            "they were one song. Each line is its own recording, so stop after the last word.",
            "Both")

    s2 = "2. Mode intros"
    add(s2, 1, 100, "ABC mode intro", [seg("say", "Spin a letter!")],
        "Bright and welcoming, like greeting a toddler.", SINGER_B)
    add(s2, 2, 100, "Animal mode intro", [seg("say", "Spin an animal!")],
        "Same energy as the last one.", SINGER_A)
    add(s2, 3, 100, "Music mode intro", [seg("say", "Let's spin the animal song!")],
        "Excited. This one leads into the song.", "Both")

    s3 = "3. ABC spin song"
    who = [SINGER_A, SINGER_B, "Both"]
    for n, line in enumerate(ABC_SONG):
        add(s3, 1, 101 + n, f"ABC line {n + 1} of 3", [seg("sing", line)],
            "Sing it playfully. This plays while the wheel spins in ABC mode.", who[n])

    s4 = "4. Letters A-Z"
    for i, letter in enumerate(LETTERS):
        add(s4, 1, i + 1, f"Letter {letter}",
            [seg("say", f"{letter}!"), seg("sing", "la-la!"), seg("say", f"{letter}!"),
             seg("sing", "la-la-laaa!")],
            "Say the letter, sing a tiny jingle, say the letter again, then a short jingle "
            "to finish. Keep the whole thing under about 4 seconds.",
            SINGER_B if i % 2 == 0 else SINGER_A)
    add(s4, 1, 27, "The spiral (ABC mode)", [seg("laugh", "Ha ha ha ha ha!")],
        "A big happy laugh, together if you can.", "Both")

    s5 = "5. Animals (each one has two clips)"
    for i, (animal, sound) in enumerate(ANIMALS):
        who = SINGER_A if i % 2 == 0 else SINGER_B
        add(s5, 2, i + 1, f"{animal}: animal mode",
            [seg("say", f"{animal}!"), seg("sound", sound), seg("say", "Take it away!"),
             seg("sound", f"{sound} (again)")],
            "Say the name, make the sound, shout 'Take it away!', make the sound again.", who)
        add(s5, 3, i + 1, f"{animal}: music mode (sound only)",
            [seg("sound", sound)],
            "Just the sound, nothing else. Make it the same as the one you just did.", who)
    add(s5, 2, 27, "The spiral (animal mode)",
        [seg("say", "Make a sound!"), seg("laugh", "Ha ha ha!")],
        "Say it, then laugh like a happy kid.", "Both")

    return clips


SECTION_NOTES = {
    "1. The animal song": "The most important part of the whole project. Take your time here. "
        "Sing the whole song through together once or twice first, to settle on the tune and "
        "speed. Then record it one line at a time.",
    "2. Mode intros": "What the toy says when you slide the switch to each mode.",
    "3. ABC spin song": "Three short lines that play while the wheel spins in ABC mode.",
    "4. Letters A-Z": "26 letters, then the spiral. Each is: letter, jingle, letter, jingle.",
    "5. Animals (each one has two clips)": "For each animal you record two clips back to back: "
        "the full animal-mode clip, then just the sound for music mode.",
}


if __name__ == "__main__":
    items = build()
    print(len(items), "clips")
