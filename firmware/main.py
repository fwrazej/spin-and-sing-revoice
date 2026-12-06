# Runs automatically when the Pico powers up.
import time
from machine import Pin, UART, lightsleep

import config
import maps
import spinlogic
from dfplayer import DFPlayer


def input_pins(numbers):
    return [Pin(n, Pin.IN, Pin.PULL_UP) for n in numbers]


def read(pins):
    return "".join("1" if p.value() else "0" for p in pins)


led = Pin("LED", Pin.OUT)
lights = [Pin(n, Pin.OUT, value=0) for n in config.LIGHT_PINS]


def set_lights(on):
    for light in lights:
        light.value(1 if on else 0)


# The lights blink while the wheel is spinning (song time), stay solid while the clip for the
# letter or animal it landed on is playing, and are otherwise off.
light_mode = "off"
light_since = 0
light_seen_busy = False


def lights_now(now, busy):
    global light_mode, light_seen_busy
    if light_mode == "blink":
        return (time.ticks_diff(now, light_since) // config.LIGHT_BLINK_MS) % 2 == 0
    if light_mode == "solid":
        if time.ticks_diff(now, light_since) < 400:
            return True  # BUSY still shows the song (or the gap before the new clip): ignore it
        if busy:
            light_seen_busy = True
        elif light_seen_busy or time.ticks_diff(now, light_since) > 1500:
            light_mode = "off"
            return False
        return True
    return False
wheel = input_pins(config.WHEEL_PINS)
mode = input_pins(config.MODE_PINS)
volume = input_pins(config.VOLUME_PINS)

# The second MOSFET that powers the DFPlayer (its gate pin, HIGH = on). None = not built yet.
player_power = Pin(config.PLAYER_POWER, Pin.OUT, value=1) if config.PLAYER_POWER is not None else None

uart = UART(0, baudrate=9600, tx=Pin(config.PLAYER_TX), rx=Pin(config.PLAYER_RX))
player = DFPlayer(uart, Pin(config.PLAYER_BUSY, Pin.IN, Pin.PULL_UP))

volume_map = {code: config.VOLUME_LEVELS[name] for code, name in maps.VOLUME_MAP.items()}
toy = spinlogic.Toy(
    maps.WHEEL_MAP, maps.MODE_MAP, volume_map, config.SPIN_SONGS,
    settle_ms=config.SETTLE_MS,
    switch_hold_ms=config.SWITCH_HOLD_MS,
    idle_ms=config.IDLE_MS,
    spin_letters=config.SPIN_LETTERS,
    spin_window_ms=config.SPIN_WINDOW_MS,
    wheel_hold_ms=config.WHEEL_HOLD_MS,
    diff=time.ticks_diff,
)

if not maps.WHEEL_MAP:
    print("No wheel map yet: run tools/map_inputs.py")

led.on()
time.sleep_ms(config.PLAYER_STARTUP_MS)
led.value(1 if config.AWAKE_LED else 0)
print("Ready")

level = None  # the volume the toy is currently set to


def stop_with_fade():
    """Stops the sound. If something is playing, the volume is stepped down first so it
    fades out in a moment instead of cutting off."""
    if level is not None and config.FADE_STEPS and player.is_busy():
        for fraction in config.FADE_STEPS:
            player.volume(int(level * fraction))
        player.stop()
        player.volume(level)
    else:
        player.stop()


def sleep_until_touched():
    """Cuts the DFPlayer's power, then naps until the wheel or a switch moves. Comes back once the
    DFPlayer is powered up again and ready. Does nothing if the sleep circuit isn't built."""
    global uart, player
    if player_power is None:
        return
    set_lights(False)
    player.stop()
    time.sleep_ms(100)
    uart.deinit()
    for n in (config.PLAYER_TX, config.PLAYER_RX, config.PLAYER_BUSY):
        Pin(n, Pin.IN)  # plain inputs, no pull-ups: nothing can leak into the unpowered player
    player_power.value(0)
    led.off()
    before = read(wheel) + read(mode) + read(volume)
    while read(wheel) + read(mode) + read(volume) == before:
        lightsleep(config.SLEEP_NAP_MS)
    player_power.value(1)
    uart = UART(0, baudrate=9600, tx=Pin(config.PLAYER_TX), rx=Pin(config.PLAYER_RX))
    player = DFPlayer(uart, Pin(config.PLAYER_BUSY, Pin.IN, Pin.PULL_UP))
    time.sleep_ms(config.PLAYER_STARTUP_MS)  # the player needs this long to read the card
    if level is not None:
        player.volume(level)
    if config.AWAKE_LED:
        led.on()


while True:
    now = time.ticks_ms()
    actions = toy.update(now, read(wheel), read(mode), read(volume), player.is_busy())
    for action in actions:
        print(action)  # visible when the Pico is plugged into a computer
        kind = action[0]
        if kind == "play":
            player.play(action[1], action[2])
        elif kind == "stop":
            stop_with_fade()
        elif kind == "volume":
            level = action[1]
            player.volume(level)
        elif kind == "lights":
            light_mode = {"spin": "blink", "stopped": "solid"}.get(action[1], "off")
            light_since = now
            light_seen_busy = False
        elif kind == "sleep":
            sleep_until_touched()
            toy.wake(time.ticks_ms())
    set_lights(lights_now(now, player.is_busy()))
    time.sleep_ms(config.POLL_MS)
