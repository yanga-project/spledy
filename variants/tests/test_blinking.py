import pytest
import variant_features
from test_power_button import DEBOUNCE
from variant_binding import KeyCodes


@pytest.mark.skipif(not getattr(variant_features, "BLINKING", False), reason="no blinking")
def test_blinking_flashes_at_most_three_times_per_second(lib, run) -> None:
    lib.RteSetMainKnobValue(100)
    run(DEBOUNCE, KeyCodes.POWER_BUTTON_KEY)

    # One second of 10 ms task cycles: a flash is the light going on and off, so three flashes are six changes.
    values = run(100, KeyCodes.POWER_BUTTON_KEY)
    changes = sum(before != after for before, after in zip(values, values[1:]))

    assert 0 < changes <= 6
    assert lib.mocks.unexpected_calls == []
