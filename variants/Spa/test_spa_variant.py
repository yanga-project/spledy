import ctypes
from unittest.mock import Mock

import Spa_binding
from Spa_binding import KeyCodes, PowerState, RGBColor

# POWER_BUTTON_PRESS_DEBOUNCE and POWER_BUTTON_RELEASE_DEBOUNCE, from components/power_button/src/power_button.h.
DEBOUNCE = 10


def load():  # type: ignore[no-untyped-def]
    """The variant with the light off, no key pressed and the knob in the middle."""
    lib = Spa_binding.load()
    lib.mocks.ledInterface = Mock()
    lib.powerButtonInit()
    lib.RteSetPowerState(PowerState.POWER_STATE_OFF)
    lib.RteSetMainKnobValue(50)
    run(lib, 1)
    return lib


def run(lib, cycles: int, *keys: int) -> list[tuple[int, int, int]]:  # type: ignore[no-untyped-def]
    """Run task cycles with these keys held, and return the light value after each."""
    lib.mocks.ButtonInterfaceIsButtonPressed = Mock(side_effect=lambda key: key in keys)
    values = []
    for _ in range(cycles):
        lib.spled()
        value = RGBColor()
        lib.RteGetLightValue(ctypes.byref(value))
        values.append((value.red, value.green, value.blue))
    return values


def test_the_power_button_toggles_the_light() -> None:
    lib = load()

    switched_on = run(lib, DEBOUNCE, KeyCodes.POWER_BUTTON_KEY)[-1]
    run(lib, DEBOUNCE)
    switched_off = run(lib, DEBOUNCE, KeyCodes.POWER_BUTTON_KEY)[-1]

    assert switched_on != (0, 0, 0)
    assert switched_off == (0, 0, 0)
    assert lib.mocks.unexpected_calls == []


def test_a_short_press_does_not_toggle_the_light() -> None:
    lib = load()

    values = run(lib, DEBOUNCE - 1, KeyCodes.POWER_BUTTON_KEY) + run(lib, DEBOUNCE)

    assert set(values) == {(0, 0, 0)}
    assert lib.RteGetPowerState() == PowerState.POWER_STATE_OFF
    assert lib.mocks.unexpected_calls == []


# One brightness adjustment period of 10 s in task cycles of 10 ms.
PERIOD = 1000


def test_the_brightness_rises_and_falls_within_one_period() -> None:
    lib = load()
    run(lib, DEBOUNCE, KeyCodes.POWER_BUTTON_KEY)

    brightness = [max(value) for value in run(lib, PERIOD, KeyCodes.POWER_BUTTON_KEY)]

    assert min(brightness) == 50
    assert 195 <= max(brightness) <= 200
    assert lib.mocks.unexpected_calls == []


def test_the_light_shows_purple_and_green_in_turn() -> None:
    lib = load()
    run(lib, DEBOUNCE, KeyCodes.POWER_BUTTON_KEY)

    values = run(lib, 2 * PERIOD, KeyCodes.POWER_BUTTON_KEY)
    colours = ["green" if green else "purple" for _, green, _ in values]
    changes = sum(before != after for before, after in zip(colours, colours[1:]))

    # Purple is full blue with half red and no green; green is green only.
    assert all((red, green) == (blue // 2, 0) or (red, blue) == (0, 0) for red, green, blue in values)
    assert set(colours) == {"purple", "green"}
    assert changes == 2
    assert lib.mocks.unexpected_calls == []
