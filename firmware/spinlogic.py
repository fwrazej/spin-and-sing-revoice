# Spin/stop/mode logic for the toy. Pure Python with no hardware imports,
# so the same file runs on the Pico and in the desktop tests.
#
# main.py feeds it the raw input codes every few milliseconds; it returns a
# list of actions for main.py to carry out:
#   ("stop",)                  stop whatever is playing
#   ("play", folder, track)    play microSD file <folder>/<track>.mp3
#   ("volume", level)          set player volume (0-30)
#   ("lights", pattern)        "spin", "stopped" or "off"
#   ("sleep",)                 nothing has happened for a while

OFF = "off"
LETTERS = "letters"
ANIMALS = "animals"
MUSIC = "music"

# One microSD folder per mode. Tracks 1-27 are the stop responses for
# positions A-Z and the spiral; track 100 is the mode intro; the spin song
# is stored one line per file from track 101 up.
MODE_FOLDERS = {LETTERS: 1, ANIMALS: 2, MUSIC: 3}
MODE_INTRO_TRACK = 100
SONG_FIRST_TRACK = 101

POSITION_NAMES = "ABCDEFGHIJKLMNOPQRSTUVWXYZ@"


def _plain_diff(a, b):
    return a - b


class Debounced:
    """Reports a new value only after it has held steady for hold_ms."""

    def __init__(self, hold_ms, diff=_plain_diff):
        self.hold_ms = hold_ms
        self.diff = diff
        self.value = None
        self._candidate = None
        self._since = 0

    def update(self, now, raw):
        """Returns True when the stable value changes."""
        if raw != self._candidate:
            self._candidate = raw
            self._since = now
            return False
        if raw != self.value and self.diff(now, self._since) >= self.hold_ms:
            self.value = raw
            return True
        return False


class Toy:
    def __init__(self, wheel_map, mode_map, volume_map, spin_songs,
                 settle_ms=300, switch_hold_ms=50, idle_ms=60000,
                 spin_letters=6, spin_window_ms=400, wheel_hold_ms=15,
                 start_grace_ms=1000, busy_settle_ms=250,
                 diff=_plain_diff):
        # *_map: dict of raw input code (e.g. "10110") -> meaning.
        # wheel_map values are position indexes 0-26.
        # spin_songs: mode -> (folder, number of lines) for its spin song.
        self.wheel_map = wheel_map
        self.mode_map = mode_map
        self.volume_map = volume_map
        self.spin_songs = spin_songs
        self.settle_ms = settle_ms
        self.idle_ms = idle_ms
        # The spin song only starts on a real spin: the wheel must travel spin_letters
        # positions (net, in one direction) within spin_window_ms. Rolling from letter to
        # letter by hand, even quickly, is much slower than that and just announces each
        # letter; a proper flick is several times faster.
        self.spin_letters = spin_letters
        self.spin_window_ms = spin_window_ms
        # The player takes a moment to report busy after a play command, so
        # a line only counts as finished once busy has been seen (or, with no
        # player attached, after this long).
        self.start_grace_ms = start_grace_ms
        # BUSY still shows the previous clip for a moment after a new play command,
        # so it is ignored for this long after a song line starts.
        self.busy_settle_ms = busy_settle_ms
        self.diff = diff

        # The real wheel's contacts chatter for a few milliseconds around every click
        # (thousands of flickers in a short spin), so a wheel reading only counts as a
        # position once it has held steady this long. (At full speed a letter can pass
        # faster than this, so spinning is judged from raw activity, not from positions.)
        self.wheel_switch = Debounced(wheel_hold_ms, diff)
        self.mode_switch = Debounced(switch_hold_ms, diff)
        self.volume_switch = Debounced(switch_hold_ms, diff)

        self.mode = None
        self.position = None      # last valid wheel position seen
        self.spinning = False
        self.moves = 0            # stable position changes during the current run
        self.trail = []           # recent (time, position) pairs, to measure how far the wheel travelled
        self.last_raw = None      # previous raw wheel reading
        self.song_line = {}       # mode -> line the spin song is up to
        self.singing = False      # a spin song line is playing
        self.line_started = 0
        self.line_seen_busy = False
        self.last_change = 0
        self.last_activity = 0
        self.asleep = False

    def update(self, now, wheel_code, mode_code, volume_code, busy):
        actions = []

        if self.volume_switch.update(now, volume_code):
            level = self.volume_map.get(self.volume_switch.value)
            if level is not None:
                actions.append(("volume", level))

        if self.mode_switch.update(now, mode_code):
            new_mode = self.mode_map.get(self.mode_switch.value)
            if new_mode is not None and new_mode != self.mode:
                self._change_mode(now, new_mode, actions)

        # Codes missing from the map are contact glitches between positions:
        # ignore them and keep the last valid position.
        raw_changed = self.last_raw is not None and wheel_code != self.last_raw
        self.last_raw = wheel_code
        self.wheel_switch.update(now, wheel_code)
        stable = self.wheel_switch.value
        position = self.wheel_map.get(stable) if stable is not None else None
        moved = (position is not None and self.position is not None
                 and position != self.position)
        previous = self.position
        if position is not None:
            self.position = position

        # While off, keep tracking the wheel silently so turning it on
        # doesn't count as a spin.
        if self.mode is None or self.mode == OFF:
            return actions

        if raw_changed:
            self._activity(now)
        if moved and self.spinning:
            if self.moves == 0:
                self.trail = [(now, previous)]
                if not self.singing:
                    # The wheel really has moved to a new position: cut off whatever
                    # the last stop was saying.
                    actions.append(("stop",))
            self.moves += 1
            self.trail.append((now, position))
            while self.diff(now, self.trail[0][0]) > self.spin_window_ms:
                self.trail.pop(0)

        # A genuine spin: the wheel has travelled several letters in a short time.
        if (self.spinning and not self.singing and moved
                and abs(self._travel()) >= self.spin_letters):
            self._sing(now, actions)
            actions.append(("lights", "spin"))

        if self.spinning and self.diff(now, self.last_change) >= self.settle_ms:
            self._settled(actions)

        if self.singing:
            since = self.diff(now, self.line_started)
            if since >= self.busy_settle_ms:
                if busy:
                    self.line_seen_busy = True
                elif self.line_seen_busy or since >= self.start_grace_ms:
                    # Line finished while still spinning: on to the next one.
                    folder, lines = self.spin_songs[self.mode]
                    self.song_line[self.mode] = (self.song_line.get(self.mode, 0) + 1) % lines
                    self._sing(now, actions)

        if (not self.asleep and not self.spinning and not self.singing and not busy
                and self.diff(now, self.last_activity) >= self.idle_ms):
            self.asleep = True
            actions.append(("lights", "off"))
            actions.append(("sleep",))

        return actions

    def wake(self, now):
        """main.py calls this after it has slept and woken up again."""
        self._wake(now)

    def _wake(self, now):
        self.last_activity = now
        self.asleep = False

    def _change_mode(self, now, new_mode, actions):
        self.mode = new_mode
        self.spinning = False
        self.singing = False
        self._wake(now)
        actions.append(("stop",))
        if new_mode == OFF:
            actions.append(("lights", "off"))
            actions.append(("sleep",))
            self.asleep = True
        else:
            actions.append(("play", MODE_FOLDERS[new_mode], MODE_INTRO_TRACK))

    def _sing(self, now, actions):
        folder, lines = self.spin_songs[self.mode]
        line = self.song_line.get(self.mode, 0)
        actions.append(("play", folder, SONG_FIRST_TRACK + line))
        self.singing = True
        self.line_started = now
        self.line_seen_busy = False

    def _activity(self, now):
        """The wheel's raw reading changed (a click, chatter or a spin)."""
        self._wake(now)
        if not self.spinning:
            self.spinning = True
            self.moves = 0
            self.trail = []
        self.last_change = now

    def _travel(self):
        """Net letters moved over the recent trail (positive one way, negative the other)."""
        if len(self.trail) < 2:
            return 0
        n = len(POSITION_NAMES)
        diff = (self.trail[-1][1] - self.trail[0][1]) % n
        return diff - n if diff > n // 2 else diff

    def _settled(self, actions):
        # Landing on a letter cuts the song; the next spin sings it again from the top.
        self.spinning = False
        self.singing = False
        if self.moves == 0:
            return  # only contact chatter in place: nothing to announce
        self.song_line[self.mode] = 0
        actions.append(("lights", "stopped"))
        actions.append(("stop",))
        actions.append(("play", MODE_FOLDERS[self.mode], self.position + 1))
