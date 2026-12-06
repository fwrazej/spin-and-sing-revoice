# Recording script

**The master list lives in [tools/recording_script.py](../tools/recording_script.py)** and is shown
one clip at a time by the recording site (run `python3 tools/record_server.py`, open
http://localhost:8765). This page is the overview.

**90 recordings**, each saved as one raw take in `recordings/<folder>-<track>.<ext>` and later turned
into `<folder>/<track>.mp3` on the card by `tools/prepare_audio.py`.

| Section | Clips | What |
|---|---|---|
| 1. The animal song | 4 | The four song lines, sung one per recording (`02/101` to `02/104`). Also used in music mode |
| 2. Mode intros | 3 | "Spin a letter!", "Spin an animal!", "Let's spin the animal song!" |
| 3. ABC spin song | 3 | three short lines of your own spin song (the original toy's words are not included) |
| 4. Letters A-Z | 27 | Letter, jingle, letter, jingle (26), plus the spiral laugh |
| 5. Animals | 53 | Per animal: the animal-mode clip (name, sound, "Take it away!", sound) **and** a sound-only clip for music mode. Plus the spiral ("Make a sound!" and a laugh) |

Notes
- Each clip is recorded as the **finished clip**, so no stitching is needed.
- The music-mode spiral (`03/027`) reuses the ABC-mode laugh automatically.
- Re-recording replaces a take; the old one is kept in `recordings/_old/`.
- `recordings/` is **not** in git (your voices stay on this Mac). Copy the folder somewhere safe.
