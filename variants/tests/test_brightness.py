import pytest
import variant_features
from test_power_button import DEBOUNCE
from variant_binding import KeyCodes


@pytest.mark.skipif(not getattr(variant_features, "BRIGHTNESS_ADJUSTMENT_MANUAL", False), reason="no manual brightness")
def test_the_brightness_follows_the_main_knob(lib, run) -> None:
    run(DEBOUNCE, KeyCodes.POWER_BUTTON_KEY)

    # The knob moves by 2 % in each task cycle: 25 cycles up to 100 %, then 50 cycles down to 0 %.
    brightest = run(30, KeyCodes.POWER_BUTTON_KEY, KeyCodes.KEY_UP)[-1]
    darkest = run(55, KeyCodes.POWER_BUTTON_KEY, KeyCodes.KEY_DOWN)[-1]

    assert max(brightest) == 255
    assert max(darkest) == 0
    assert lib.mocks.unexpected_calls == []


@pytest.mark.skipif(not getattr(variant_features, "BRIGHTNESS_ADJUSTMENT_AUTOMATIC", False), reason="no automatic brightness")
def test_the_brightness_rises_and_falls_within_one_period(lib, run) -> None:
    # One brightness adjustment period in task cycles.
    period = variant_features.BRIGHTNESS_ADJUSTMENT_PERIOD * 1000 // variant_features.OS_TASK_PERIOD
    run(DEBOUNCE, KeyCodes.POWER_BUTTON_KEY)

    brightness = [max(value) for value in run(period, KeyCodes.POWER_BUTTON_KEY)]

    assert min(brightness) == 50
    assert 195 <= max(brightness) <= 200
    assert lib.mocks.unexpected_calls == []
