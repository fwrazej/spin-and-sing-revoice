# How the original toy behaves

Observed on our own unit (2006 Spin & Sing Alphabet Zoo), 2026-10-31. This is the
reference for what our version should do and for the recording script.

## Controls

- **Mode slider:** OFF / ABC / ANIMAL / MUSIC
- **Volume switch:** low / high
- **Wheel:** A–Z plus a spiral. It has detents: it always clicks into a position and never
  stops between two. Good news for us, since every resting point should give a clean reading.

## ABC mode

| When | What it does |
|---|---|
| Switched to ABC | Says "Spin a letter" |
| Wheel stops on a letter | Says the letter, a bit of music, the letter again, then music to close (e.g. "P … P") |
| Wheel stops on the spiral | Laughing |
| Spinning | A short three-line spin song plays, carrying on from where it last got to |

## Animal mode

| When | What it does |
|---|---|
| Switched to ANIMAL | Says "Spin an animal" |
| Wheel stops on a letter | Animal name, animal sound, "Take it away!", animal sound again (e.g. "Whale", whale sound, "Take it away!", whale sound) |
| Wheel stops on the spiral | "Make a sound", then a child laughing |
| Spinning | The animal song plays for as long as the wheel keeps spinning. It stops when the wheel stops and carries on from there on the next spin |

The animal song is the most important part of the project.

## Music mode

| When | What it does |
|---|---|
| Switched to MUSIC | Says "Let's spin the alphabet song" |
| Spinning | Sings the alphabet song while the wheel turns, continuing as long as it keeps spinning |
| Wheel stops | Song stops; plays just that letter's animal sound (e.g. frog: "ribbit") |
| Next spin | Song carries on from where it was, not from the start |

## General behaviour

- Spinning while it's talking cuts the speech off and starts again.
- Volume switch gives two levels; reviewers call high "very loud".
- The spin song in every mode is cut off when the wheel lands on a letter. **Our toy sings it again from the top on the next spin** (changed 2026-11-09 at the user's request; the original resumed where it left off).
- **Our version makes no sounds by itself when left alone** (our choice).

## Animals

| Letter | Animal | | Letter | Animal |
|---|---|---|---|---|
| A | Alligator | | N | Needlefish |
| B | Bee (bumblebee) | | O | Owl |
| C | Cat | | P | Pig |
| D | Dog | | Q | Quail |
| E | Elephant | | R | Rabbit |
| F | Frog | | S | Seal |
| G | Goat | | T | Turtle |
| H | Horse | | U | Umbrella bird |
| I | Iguana | | V | Vulture |
| J | Jellyfish | | W | Whale |
| K | Kangaroo | | X | X-ray fish |
| L | Lion | | Y | Yak |
| M | Monkey | | Z | Zebra |

## Our animal song

Our own lyrics, to be sung by the two of us. Plays while spinning in animal mode (and music mode):

1. The animals have something to say
2. They hoot and holler and chirp away
3. The animals have something to say
4. They push and play and sing all day

## Changes we want in our version

- **Music mode:** instead of the alphabet song, play the whole animal song.

## How our firmware does it

The DFPlayer can't resume a file halfway through, so each spin song is stored one line per
file. While spinning, lines play one after another (looping at the end). When the wheel
stops mid-line, the next spin restarts that line. Music mode reuses the animal-mode song files.

## Open questions

- Music mode, spiral: what does it play when it stops there? (Assumed: laughing.)
