import sys
import pytest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "firmware"))

import spinlogic as sl  # noqa: E402

# Stand-in maps. The real ones come from measuring the toy.
WHEEL = {format(i ^ (i >> 1), "05b"): i for i in range(27)}
CODE = {i: c for c, i in WHEEL.items()}
MODES = {"00": sl.OFF, "01": sl.LETTERS, "10": sl.ANIMALS, "11": sl.MUSIC}
VOLUMES = {"0": 12, "1": 24}
SONGS = {sl.LETTERS: (1, 3), sl.ANIMALS: (2, 4), sl.MUSIC: (2, 4)}

INTRO = sl.MODE_INTRO_TRACK
LINE1 = sl.SONG_FIRST_TRACK
TICK = 10  # ms between updates, roughly what main.py does


class Player:
    """Rough DFPlayer: BUSY goes low about 100 ms after play and returns when the clip ends."""

    def __init__(self, clip_ms=2000, start_delay_ms=100):
        self.clip_ms = clip_ms
        self.start_delay_ms = start_delay_ms
        self.start = self.end = None

    def apply(self, now, actions):
        for a in actions:
            if a[0] == "stop":
                self.start = self.end = None
            elif a[0] == "play":
                self.start = now + self.start_delay_ms
                self.end = self.start + self.clip_ms

    def busy(self, now):
        return self.start is not None and self.start <= now < self.end


class Sim:
    def __init__(self, mode="01", position=0, **kwargs):
        self.toy = sl.Toy(WHEEL, MODES, VOLUMES, SONGS, **kwargs)
        self.now = 0
        self.wheel = CODE[position]
        self.mode = mode
        self.volume = "0"
        self.busy = False
        self.player = None  # set to a Player to model the DFPlayer's BUSY wire
        self.log = []
        self.run(200)

    def run(self, ms):
        for _ in range(ms // TICK):
            self.now += TICK
            if self.player:
                self.busy = self.player.busy(self.now)
            acts = self.toy.update(self.now, self.wheel, self.mode, self.volume, self.busy)
            self.log.extend(acts)
            if self.player:
                self.player.apply(self.now, acts)

    def turn_to(self, position, ms_per_step=40):
        current = self.toy.position
        step = 1 if position > current else -1
        while current != position:
            current += step
            self.wheel = CODE[current]
            self.run(ms_per_step)

    def plays(self):
        return [a[1:] for a in self.log if a[0] == "play"]

    def clear(self):
        self.log = []


def test_startup_sets_volume_and_plays_mode_intro():
    s = Sim()
    assert ("volume", 12) in s.log
    assert s.plays() == [(1, INTRO)]


def test_spin_plays_song_then_selected_letter():
    s = Sim()
    s.clear()
    s.turn_to(12)                    # about half a second of continuous spinning
    assert s.plays() == [(1, LINE1)]
    s.run(500)
    assert s.plays() == [(1, LINE1), (1, 13)]  # M is track 13


def test_slow_coast_is_not_announced_early():
    s = Sim(settle_ms=400)
    s.clear()
    s.turn_to(3, ms_per_step=250)  # slower than a fast spin, but under settle_ms
    assert s.plays() == []          # nothing yet: still moving, and too slow for the song
    s.run(500)
    assert s.plays() == [(1, 4)]    # just the letter once it stops


def test_stepping_letter_by_letter_never_sings():
    s = Sim(settle_ms=400)
    s.clear()
    for target in (1, 2, 3, 4):
        s.turn_to(target)
        s.run(800)                  # pause on each letter
    assert s.plays() == [(1, 2), (1, 3), (1, 4), (1, 5)]


def test_wheel_moving_cuts_the_previous_response():
    s = Sim()
    s.turn_to(1)
    s.run(800)                      # B has been announced
    s.clear()
    s.turn_to(2)                    # the wheel starts moving again
    assert s.log[0] == ("stop",)


def test_song_needs_about_a_third_of_a_second_of_continuous_movement():
    s = Sim(settle_ms=400)
    s.clear()
    s.turn_to(5, ms_per_step=40)    # 0.2 s of movement: not enough yet
    assert s.plays() == []
    s.turn_to(10, ms_per_step=40)   # it carries on: now it sings
    assert s.plays() == [(1, LINE1)]


def test_a_pause_between_bursts_starts_a_new_run():
    s = Sim(settle_ms=600)
    s.clear()
    s.turn_to(4, ms_per_step=40)    # a short burst of movement
    s.run(250)                      # a pause: longer than the quiet gap, shorter than a stop
    s.turn_to(8, ms_per_step=40)    # another short burst
    assert s.plays() == []          # neither burst was long enough on its own


def test_single_nudge_announces_without_song():
    s = Sim()
    s.clear()
    s.turn_to(1)
    s.run(500)
    assert s.plays() == [(1, 2)]


def test_glitch_codes_are_ignored():
    s = Sim(position=5)
    s.clear()
    s.wheel = "10000"  # not in the map: contacts mid-transition
    s.run(1000)
    s.wheel = CODE[5]
    s.run(1000)
    assert s.plays() == []


def test_respin_during_response_cuts_it_and_sings():
    s = Sim()
    s.turn_to(4)
    s.run(500)
    s.busy = True  # response is playing
    s.clear()
    s.turn_to(14)
    assert s.log[0] == ("stop",)
    assert s.plays() == [(1, LINE1)]


def test_long_spin_sings_line_after_line():
    s = Sim(mode="10")
    s.clear()
    s.busy = True
    for target in (20, 2, 20, 2):  # keep the wheel going back and forth
        s.turn_to(target, ms_per_step=60)
        s.busy = False  # current line ends...
        s.run(10)
        s.busy = True   # ...and the next one starts
    lines = [t for f, t in s.plays() if t >= LINE1]
    assert lines[:5] == [LINE1, LINE1 + 1, LINE1 + 2, LINE1 + 3, LINE1]  # loops after 4


def test_song_starts_again_from_the_top_after_landing_on_a_letter():
    s = Sim(mode="10")
    s.player = Player(clip_ms=500)   # short lines, so line 1 ends mid-spin
    s.clear()
    s.turn_to(12, ms_per_step=80)    # about a second of spinning: line 1, then line 2 starts
    s.run(1200)                      # stops during line 2
    assert s.plays() == [(2, LINE1), (2, LINE1 + 1), (2, 13)]
    s.clear()
    s.turn_to(20, ms_per_step=80)    # the next spin sings the whole song again from line 1
    assert s.plays()[0] == (2, LINE1)


def test_song_carries_on_through_a_pause_without_landing():
    # A short pause mid-spin (shorter than the settle time) is not a landing: no restart.
    s = Sim(mode="10")
    s.player = Player(clip_ms=500)
    s.clear()
    s.turn_to(12, ms_per_step=80)    # line 1 then line 2 starts
    s.run(200)                       # a brief pause, wheel not settled yet
    s.turn_to(20, ms_per_step=80)    # spinning on
    lines = [t for f, t in s.plays() if t >= LINE1]
    assert lines[:3] == [LINE1, LINE1 + 1, LINE1 + 2]


def test_without_player_lines_advance_after_grace():
    s = Sim(mode="10", start_grace_ms=200)
    s.clear()
    s.turn_to(26, ms_per_step=40)  # about a second of spinning, busy never set
    lines = [t for f, t in s.plays() if t >= LINE1]
    assert len(lines) >= 3


def test_music_mode_sings_animal_song_and_answers_from_own_folder():
    s = Sim(mode="11")
    s.clear()
    s.turn_to(12)
    s.run(500)
    assert s.plays() == [(2, LINE1), (3, 13)]  # M: that animal's sound from the music folder


def test_each_mode_keeps_its_own_song_position():
    s = Sim(mode="01")
    s.clear()
    s.busy = True
    s.turn_to(10)
    s.busy = False
    s.run(10)
    s.run(500)
    s.mode = "10"
    s.run(200)
    s.clear()
    s.turn_to(22)
    assert s.plays()[0] == (2, LINE1)


def test_mode_change_stops_and_plays_new_intro():
    s = Sim()
    s.clear()
    s.mode = "11"
    s.run(200)
    assert s.log[0] == ("stop",)
    assert s.plays() == [(3, INTRO)]


def test_mode_switch_bounce_is_ignored():
    s = Sim()
    s.clear()
    s.mode = "10"
    s.run(20)
    s.mode = "01"
    s.run(500)
    assert s.log == []


def test_off_is_silent_and_turning_on_is_not_a_spin():
    s = Sim()
    s.mode = "00"
    s.run(200)
    s.clear()
    s.turn_to(9)
    s.run(500)
    assert s.plays() == []
    s.mode = "01"
    s.run(500)
    assert s.plays() == [(1, INTRO)]


def test_volume_switch():
    s = Sim()
    s.clear()
    s.volume = "1"
    s.run(200)
    assert s.log == [("volume", 24)]


def test_sleeps_after_idle_and_wakes_on_spin():
    s = Sim(idle_ms=5000)
    s.clear()
    s.run(6000)
    assert ("sleep",) in s.log
    s.clear()
    s.turn_to(10)
    assert s.plays() == [(1, LINE1)]


def test_after_waking_it_sleeps_again_only_after_another_idle_period():
    s = Sim(idle_ms=5000)
    s.clear()
    s.run(6000)
    assert ("sleep",) in s.log             # first sleep after the idle time
    s.toy.wake(s.now)                      # main.py woke up (something moved)
    s.clear()
    s.run(3000)
    assert ("sleep",) not in s.log         # not asleep again straight away
    s.run(3000)
    assert ("sleep",) in s.log             # but after another idle period it is


def test_never_plays_anything_by_itself_when_idle():
    s = Sim(idle_ms=5000)
    s.clear()
    s.run(120000)
    assert s.plays() == []


def test_not_asleep_while_playing():
    s = Sim(idle_ms=5000)
    s.busy = True
    s.clear()
    s.run(6000)
    assert ("sleep",) not in s.log


def test_every_position_maps_to_its_own_track():
    for target in range(1, 27):
        s = Sim()
        s.clear()
        s.turn_to(target, ms_per_step=15)
        s.run(500)
        assert s.plays()[-1] == (1, target + 1)


def test_spinning_during_a_response_does_not_skip_the_first_song_line():
    s = Sim(mode="10")
    s.player = Player(clip_ms=2000)
    s.turn_to(4)
    s.run(1000)            # landed; the response clip is still playing
    s.clear()
    s.turn_to(16)          # spin again while it talks
    s.run(300)
    lines = [t for f, t in s.plays() if t >= LINE1]
    assert lines == [LINE1]   # line 1 only; line 2 must wait for line 1 to finish


def test_contact_chatter_at_a_click_is_not_a_fast_spin():
    # The real wheel flickers between neighbouring codes (and unmapped ones) for a few
    # milliseconds at every click. One click, J to K, must not look like a fast spin.
    toy = sl.Toy(WHEEL, MODES, VOLUMES, SONGS, settle_ms=400)
    log = []
    now = 0

    def step(code, ms=1):
        nonlocal now
        for _ in range(ms):
            now += 1
            log.extend(toy.update(now, code, "01", "0", False))

    step(CODE[9], 500)                      # resting on J
    log.clear()
    for _ in range(25):                     # about 50 ms of chatter around the click
        step(CODE[10], 1)
        step(CODE[9], 1)
        step("11111", 1)
        step(CODE[11], 1)
    step(CODE[10], 1000)                    # settles on K
    plays = [a[1:] for a in log if a[0] == "play"]
    assert plays == [(1, 11)]               # only K's clip (track 11), no song


def test_a_real_fast_spin_still_sings_through_the_debounce():
    toy = sl.Toy(WHEEL, MODES, VOLUMES, SONGS, settle_ms=400)
    log = []
    now = 0

    def step(code, ms=1):
        nonlocal now
        for _ in range(ms):
            now += 1
            log.extend(toy.update(now, code, "01", "0", False))

    step(CODE[0], 500)
    log.clear()
    for letter in range(1, 9):              # one letter every 40 ms, with chatter between
        step(CODE[letter - 1], 3)
        step(CODE[letter], 40)
    plays = [a[1:] for a in log if a[0] == "play"]
    assert (1, LINE1) in plays


def test_rolling_quickly_from_letter_to_letter_never_sings():
    # Quick by hand: a letter every 100 ms is 10 letters a second, still not a spin.
    s = Sim(settle_ms=400)
    s.clear()
    s.turn_to(15, ms_per_step=100)
    s.run(800)
    assert s.plays() == [(1, 16)]       # just the letter it landed on, no song


def test_a_proper_flick_sings_within_half_a_second():
    s = Sim(settle_ms=400)
    s.clear()
    s.turn_to(9, ms_per_step=30)        # about 30 letters a second
    assert s.plays() == [(1, LINE1)]
    assert s.now < 200 + 9 * 30 + 50    # and it started during the spin, not after it


def test_going_back_and_forth_is_not_a_spin():
    s = Sim(settle_ms=400, position=9)  # resting on J
    s.clear()
    for _ in range(6):                  # J, K, J, K ... with no net travel
        s.turn_to(10, ms_per_step=30)
        s.turn_to(9, ms_per_step=30)
    assert [p for p in s.plays() if p[1] >= LINE1] == []


# The "don't interrupt between letters" behaviour must be the same in all three modes.
ALL_MODES = ["01", "10", "11"]   # letters, animals, music in these tests


@pytest.mark.parametrize("mode", ALL_MODES)
def test_every_mode_letter_by_letter_never_sings(mode):
    s = Sim(mode=mode, settle_ms=400)
    s.clear()
    for target in (1, 2, 3, 4):
        s.turn_to(target)
        s.run(800)
    assert [t for f, t in s.plays() if t >= LINE1] == []


@pytest.mark.parametrize("mode", ALL_MODES)
def test_every_mode_rolling_quickly_never_sings(mode):
    s = Sim(mode=mode, settle_ms=400)
    s.clear()
    s.turn_to(15, ms_per_step=100)
    s.run(800)
    assert [t for f, t in s.plays() if t >= LINE1] == []


@pytest.mark.parametrize("mode", ALL_MODES)
def test_every_mode_proper_spin_sings_and_letters_never_cut_in(mode):
    # Spinning at a proper speed: song lines only, no letter clip until the wheel stops.
    s = Sim(mode=mode, settle_ms=400)
    s.player = Player(clip_ms=600)
    s.clear()
    s.turn_to(26, ms_per_step=50)
    played = [t for f, t in s.plays()]
    assert played and all(t >= LINE1 for t in played)       # only song lines while spinning
    s.run(800)
    assert s.plays()[-1][1] == 27                           # then the landed letter (track 27)


@pytest.mark.parametrize("mode", ALL_MODES)
def test_every_mode_contact_chatter_is_not_a_spin(mode):
    toy = sl.Toy(WHEEL, MODES, VOLUMES, SONGS, settle_ms=400)
    log, now = [], 0

    def step(code, ms=1):
        nonlocal now
        for _ in range(ms):
            now += 1
            log.extend(toy.update(now, code, mode, "0", False))

    step(CODE[9], 500)
    log.clear()
    for _ in range(25):
        step(CODE[10], 1)
        step(CODE[9], 1)
        step("11111", 1)
        step(CODE[11], 1)
    step(CODE[10], 1000)
    assert [a[2] for a in log if a[0] == "play"] == [11]    # just K, no song
