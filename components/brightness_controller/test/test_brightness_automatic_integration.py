import ctypes

import test_integrations_brightness_automatic_binding
from test_integrations_brightness_automatic_binding import PowerState, RGBColor

# Two brightness adjustment periods in task cycles: more than any period the feature model allows at 10 ms per cycle
# would need, cut down to what this variant selects (10 s).
TWO_PERIODS = 2000


def light_values(lib) -> list[tuple[int, int, int]]:  # type: ignore[no-untyped-def]
    lib.RteSetPowerState(PowerState.POWER_STATE_ON)
    values = []
    for _ in range(TWO_PERIODS):
        lib.brightnessController()
        lib.lightController()
        value = RGBColor()
        lib.RteGetLightValue(ctypes.byref(value))
        values.append((value.red, value.green, value.blue))
    return values


def test_the_light_follows_the_brightness_cycle() -> None:
    """
    .. itest:: {{ pytest.test }}
       :id: IT_BRIGHT-002
       :tests: ARCH_RTE_BRIGHTNESS

       `brightness_controller` and `light_controller` built together with the RTE: over two periods the
       brightness of the light stays between 50 and 200 and reaches both ends.
    """
    lib = test_integrations_brightness_automatic_binding.load()

    brightness = [max(value) for value in light_values(lib)]

    assert min(brightness) == 50
    assert 195 <= max(brightness) <= 200
    assert lib.mocks.unexpected_calls == []


def test_the_colour_changes_when_the_brightness_cycle_starts_again() -> None:
    """
    .. itest:: {{ pytest.test }}
       :id: IT_COLOR-001
       :tests: ARCH_RTE_BRIGHTNESS_COUNTER

       The light changes its colour only in a task cycle in which the position in the brightness cycle is
       back at zero, and it does so in each of the two periods.
    """
    lib = test_integrations_brightness_automatic_binding.load()
    lib.RteSetPowerState(PowerState.POWER_STATE_ON)

    changes = []
    previous = None
    for _ in range(TWO_PERIODS):
        lib.brightnessController()
        lib.lightController()
        value = RGBColor()
        lib.RteGetLightValue(ctypes.byref(value))
        colour = tuple(channel > 0 for channel in (value.red, value.green, value.blue))
        counter = ctypes.c_uint()
        lib.RteGetBrightnessAdjustmentCounter(ctypes.byref(counter))
        if previous is not None and colour != previous:
            changes.append(counter.value)
        previous = colour

    assert len(changes) >= 2
    assert set(changes) == {0}
    assert lib.mocks.unexpected_calls == []
