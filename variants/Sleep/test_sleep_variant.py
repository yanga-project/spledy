import ctypes
from unittest.mock import Mock

import Sleep_binding
from Sleep_binding import KeyCodes, PowerState, RGBColor

# POWER_BUTTON_PRESS_DEBOUNCE and POWER_BUTTON_RELEASE_DEBOUNCE, from components/power_button/src/power_button.h.
DEBOUNCE = 10


def load():  # type: ignore[no-untyped-def]
    """The variant with the light off, no key pressed and the knob in the middle."""
    lib = Sleep_binding.load()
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


def test_the_brightness_follows_the_main_knob() -> None:
    lib = load()
    run(lib, DEBOUNCE, KeyCodes.POWER_BUTTON_KEY)

    # The knob moves by 2 % in each task cycle: 25 cycles up to 100 %, then 50 cycles down to 0 %.
    brightest = run(lib, 30, KeyCodes.POWER_BUTTON_KEY, KeyCodes.KEY_UP)[-1]
    darkest = run(lib, 55, KeyCodes.POWER_BUTTON_KEY, KeyCodes.KEY_DOWN)[-1]

    assert max(brightest) == 255
    assert max(darkest) == 0
    assert lib.mocks.unexpected_calls == []


def test_the_light_is_purple() -> None:
    lib = load()

    red, green, blue = run(lib, DEBOUNCE, KeyCodes.POWER_BUTTON_KEY)[-1]

    # Purple is full blue with half red.
    assert (red, green) == (blue // 2, 0)
    assert blue > 0
    assert lib.mocks.unexpected_calls == []
