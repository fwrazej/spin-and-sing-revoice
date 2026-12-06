import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "firmware"))

import dfplayer  # noqa: E402


def test_volume_packet_matches_datasheet_example():
    # Datasheet example: set volume to 30.
    assert dfplayer.packet(0x06, 30).hex(" ") == "7e ff 06 06 00 00 1e fe d7 ef"


def test_play_folder_track_packs_folder_and_track():
    p = dfplayer.packet(dfplayer.PLAY_FOLDER_TRACK, (2 << 8) | 7)
    assert p[3] == 0x0F and p[5] == 2 and p[6] == 7
    assert len(p) == 10
