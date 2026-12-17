import pytest
import variant_features
from test_power_button import DEBOUNCE
from variant_binding import KeyCodes

# The light value of each colour at a brightness; purple is full blue with half red.
COLOURS = {
    "GREEN": lambda brightness: (0, brightness, 0),
    "BLUE": lambda brightness: (0, 0, brightness),
    "RED": lambda brightness: (brightness, 0, 0),
    "PURPLE": lambda brightness: (brightness // 2, 0, brightness),
}
COLOUR = next(name for name in COLOURS if getattr(variant_features, f"COLOR_{name}", False))
SECOND_COLOUR = next((name for name in COLOURS if getattr(variant_features, f"COLOR_1_{name}", False)), None)
AUTOMATIC = getattr(variant_features, "BRIGHTNESS_ADJUSTMENT_AUTOMATIC", False)


def colour_of(value: tuple[int, int, int]) -> str | None:
    """The colour of a light value; None for a light that is off or of no known colour."""
    return next((name for name, colour in COLOURS.items() if max(value) and colour(max(value)) == value), None)


def test_the_light_has_the_selected_colour(lib, run) -> None:
    switched_on = run(DEBOUNCE, KeyCodes.POWER_BUTTON_KEY)[-1]

    assert switched_on != (0, 0, 0)
    assert colour_of(switched_on) == COLOUR
    assert lib.mocks.unexpected_calls == []


@pytest.mark.skipif(not (getattr(variant_features, "COLOR_1_IS_ENABLED", False) and AUTOMATIC), reason="no second colour that takes turns")
def test_the_two_colours_take_turns(lib, run) -> None:
    # One brightness adjustment period in task cycles.
    period = variant_features.BRIGHTNESS_ADJUSTMENT_PERIOD * 1000 // variant_features.OS_TASK_PERIOD
    run(DEBOUNCE, KeyCodes.POWER_BUTTON_KEY)

    colours = [colour_of(value) for value in run(2 * period, KeyCodes.POWER_BUTTON_KEY)]
    changes = sum(before != after for before, after in zip(colours, colours[1:]))

    assert set(colours) == {COLOUR, SECOND_COLOUR}
    assert changes == 2
    assert lib.mocks.unexpected_calls == []
