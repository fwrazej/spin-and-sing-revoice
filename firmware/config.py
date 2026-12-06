# Settings you might tweak. Pin numbers are the GPxx labels on the Pico.

# DFPlayer wiring
PLAYER_TX = 0        # Pico GP0 -> 1 kOhm resistor -> DFPlayer RX
PLAYER_RX = 1        # Pico GP1 <- DFPlayer TX
PLAYER_BUSY = 2      # Pico GP2 <- DFPlayer BUSY
PLAYER_STARTUP_MS = 1500   # time the player needs to read the microSD card

# Toy inputs. Provisional until we've counted the wires inside the toy.
# Each pin uses the Pico's built-in pull-up: "1" when open, "0" when
# connected to ground.
WHEEL_PINS = [6, 7, 8, 9, 10]   # bits in wheel-code order CON5-2..CON5-6 (GP6..GP10). On 2026-11-24 the order was briefly [6,7,8,10,9] to test a suspected CON5-5/CON5-6 swap; the meter later showed pin 14 stuck closed (bridged to the common), so it is back to normal. After fixing the bridge, run tools/deploy.sh so the Pico has this file.
MODE_PINS = [11, 12]   # GP11 = CON4-3 (ABC), GP12 = CON4-1 (Music); CON4-4 goes to ground. CON4-5 and CON4-6 now drive the power switch (the Pico is unpowered in Off).
VOLUME_PINS = [13]

# The toy's lights. Each pin drives one LED through a 470 ohm resistor (the other LED wire goes to ground).
# D2 (grey = +, purple = -) is on GP15. D1 will join it on another pin once it is wired.
LIGHT_PINS = [15, 16]   # D2 on GP15, D1 on GP16 (both blink together for now)
LIGHT_BLINK_MS = 200   # while spinning: on this long, off this long

# Sleep. After IDLE_MS with nothing happening the toy stops sounds and (once the sleep circuit is built)
# cuts the DFPlayer's power, then sleeps in short naps, checking the wheel and switches each time.
# PLAYER_POWER is the Pico pin that drives the second MOSFET's gate (HIGH = DFPlayer powered).
# Leave it None until that circuit exists: with None the toy never sleeps.
PLAYER_POWER = 5   # GP5 (pin 7) drives the second MOSFET (stage 3 built 2026-11-11)
SLEEP_NAP_MS = 50
AWAKE_LED = False   # True = the Pico's own green LED is on while awake and off while asleep (for testing only: it costs current)

# Player volume (0-30) for the toy's low/high switch.
VOLUME_LEVELS = {"low": 16, "high": 26}

# When a sound is cut off (the wheel moves, the mode changes), the volume steps down through
# these fractions of the current level first. Each step takes about 30 ms. An empty list = no fade.
FADE_STEPS = []  # fade switched off 2026-11-09 while testing whether it made spins miss

# Timing, in milliseconds
POLL_MS = 5             # how often inputs are read
SETTLE_MS = 400         # wheel unchanged this long = it has stopped (real wheel: first guess 400, tune by feel)
SWITCH_HOLD_MS = 50     # mode/volume switch must hold this long to count
IDLE_MS = 60000         # sleep after this long with nothing happening

# When the spin song starts. A single click (a short burst of contact chatter)
# just announces the new position.
SPIN_LETTERS = 6          # the spin song starts once the wheel has travelled this many letters...
SPIN_WINDOW_MS = 400      # ...within this long (rolling by hand is about 5-10 letters a second; a flick is 20+)
WHEEL_HOLD_MS = 15        # a wheel reading must hold this long to count: the contacts chatter at every click

# Each mode's spin song: (microSD folder, number of lines). Lines are files
# 101, 102, ... in that folder. Music mode sings the animal song.
SPIN_SONGS = {
    "letters": (1, 3),
    "animals": (2, 4),
    "music": (2, 4),
}
