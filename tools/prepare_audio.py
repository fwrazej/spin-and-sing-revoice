"""Turns the raw recordings into the finished clips for the microSD card.

    .venv/bin/python tools/prepare_audio.py                 # writes build/sdcard-final/
    .venv/bin/python tools/prepare_audio.py --card /Volumes/DFCARD

For every clip it: trims silence from the start and end (leaving a little breathing room),
removes low rumble, evens out the loudness so no clip is much louder than another, and saves
a mono MP3 named <folder>/<track>.mp3. A clip you haven't recorded yet falls back to the
computer-voice placeholder (build/sdcard) so the card is always complete. The music-mode
spiral (03/027) reuses the ABC-mode laugh.
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recording_script  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
AUDIO_EXT = ("webm", "mp4", "ogg", "wav", "m4a")
TARGET_LUFS = -16.0

# Trim leading silence, then trailing silence (by reversing), keeping a little air at each end.
TRIM = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.06,"
        "areverse,"
        "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.15,"
        "areverse")


# Gentle compression evens out spiky sounds (an "oink") so they can be raised to match speech.
COMPRESS = "acompressor=threshold=0.1:ratio=3:attack=5:release=80:makeup=1"


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def find_raw(rec_dir, clip_id):
    for ext in AUDIO_EXT:
        f = rec_dir / f"{clip_id}.{ext}"
        if f.is_file():
            return f
    return None


def measure(src):
    """First loudness pass: returns ffmpeg's measured values for the trimmed, filtered clip."""
    flt = f"highpass=f=80,{TRIM},{COMPRESS},loudnorm=I={TARGET_LUFS}:TP=-1.5:LRA=11:print_format=json"
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(src), "-af", flt, "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    if not m:
        raise RuntimeError("could not measure loudness: " + r.stderr[-300:])
    return json.loads(m.group(0))


def peak_db(src):
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(src), "-af", "volumedetect", "-f", "null", "-"])
    m = re.search(r"max_volume:\s*(-?[\d.]+|-inf) dB", r.stderr)
    return float(m.group(1)) if m and m.group(1) != "-inf" else -99.0


def convert(src, dest):
    peak = peak_db(src)
    if peak < -38:
        raise RuntimeError(f"recorded far too quietly (loudest moment {peak:.0f} dB): "
                           "re-record it closer to the microphone")
    stats = measure(src)
    if stats["input_i"] in ("-inf", "inf"):
        raise RuntimeError("nothing audible after trimming silence: re-record it")
    # Raise or lower the clip to the target loudness, then let a gentle limiter shave any sharp
    # peaks. (Plain loudness normalisation can't lift short, spiky sounds like an "oink".)
    gain = max(-20.0, min(20.0, TARGET_LUFS - float(stats["input_i"])))
    flt = (f"highpass=f=80,{TRIM},{COMPRESS},volume={gain:.2f}dB,"
           "alimiter=limit=0.84:attack=1:release=40:level=disabled,afade=t=in:d=0.01")
    dest.parent.mkdir(parents=True, exist_ok=True)
    r = run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(src), "-af", flt,
             "-ac", "1", "-ar", "44100", "-b:a", "96k", str(dest)])
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-300:])


def duration(f):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)])
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--recordings", default=str(ROOT / "recordings"))
    ap.add_argument("--out", default=str(ROOT / "build" / "sdcard-final"))
    ap.add_argument("--placeholders", default=str(ROOT / "build" / "sdcard"))
    ap.add_argument("--card", help="also copy the finished clips onto this mounted card")
    args = ap.parse_args()

    rec_dir, out, placeholders = Path(args.recordings), Path(args.out), Path(args.placeholders)
    if out.exists():
        shutil.rmtree(out)

    done, fallback, problems, long_clips = [], [], [], []
    clips = recording_script.build()
    for c in clips:
        dest = out / f"{c['folder']:02d}" / f"{c['track']:03d}.mp3"
        raw = find_raw(rec_dir, c["id"])
        if raw:
            try:
                convert(raw, dest)
                secs = duration(dest)
                done.append(c["id"])
                if secs < 0.3:
                    problems.append(f"{c['id']} {c['title']}: only {secs:.2f} s long, check it")
                if secs > 12:
                    long_clips.append(f"{c['id']} {c['title']}: {secs:.1f} s")
            except RuntimeError as e:
                problems.append(f"{c['id']} {c['title']}: {e}")
                raw = None
        if not raw:
            ph = placeholders / f"{c['folder']:02d}" / f"{c['track']:03d}.mp3"
            if ph.is_file():
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(ph, dest)
                fallback.append(c)

    # Music-mode spiral reuses the ABC-mode laugh once it's recorded.
    laugh = out / "01" / "027.mp3"
    if "01-027" in done and laugh.is_file():
        shutil.copy(laugh, out / "03" / "027.mp3")

    total = len(clips)
    print(f"Recorded and processed: {len(done)} of {total}")
    if fallback:
        print(f"Still using the computer-voice placeholder for {len(fallback)} clips:")
        for c in fallback:
            print(f"   {c['id']}  {c['title']}")
    for line in problems:
        print("PROBLEM:", line)
    for line in long_clips:
        print("Long clip (fine if intended):", line)
    size = sum(f.stat().st_size for f in out.rglob("*.mp3")) / 1e6
    print(f"Wrote {sum(1 for _ in out.rglob('*.mp3'))} clips ({size:.1f} MB) to {out}")

    if args.card:
        card = Path(args.card)
        if not card.is_dir():
            sys.exit(f"{card} isn't a mounted folder")
        for f in out.rglob("*.mp3"):
            target = card / f.relative_to(out)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(f, target)
        print(f"Copied to {card}. Eject the card in Finder before taking it out.")


if __name__ == "__main__":
    main()
