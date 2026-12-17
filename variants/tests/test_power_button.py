from variant_binding import KeyCodes, PowerState

# POWER_BUTTON_PRESS_DEBOUNCE and POWER_BUTTON_RELEASE_DEBOUNCE, from components/power_button/src/power_button.h.
DEBOUNCE = 10


def test_the_power_button_toggles_the_light(lib, run) -> None:
    switched_on = run(DEBOUNCE, KeyCodes.POWER_BUTTON_KEY)[-1]
    run(DEBOUNCE)
    switched_off = run(DEBOUNCE, KeyCodes.POWER_BUTTON_KEY)[-1]

    assert switched_on != (0, 0, 0)
    assert switched_off == (0, 0, 0)
    assert lib.mocks.unexpected_calls == []


def test_a_short_press_does_not_toggle_the_light(lib, run) -> None:
    values = run(DEBOUNCE - 1, KeyCodes.POWER_BUTTON_KEY) + run(DEBOUNCE)

    assert set(values) == {(0, 0, 0)}
    assert lib.RteGetPowerState() == PowerState.POWER_STATE_OFF
    assert lib.mocks.unexpected_calls == []
