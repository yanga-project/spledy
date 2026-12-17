import ctypes
from collections.abc import Callable
from unittest.mock import Mock

import pytest
import variant_binding
from variant_binding import PowerState, RGBColor


@pytest.fixture
def lib():
    """The variant with the light off, no key pressed and the knob in the middle."""
    lib = variant_binding.load()
    lib.mocks.ledInterface = Mock()
    lib.powerButtonInit()
    lib.RteSetPowerState(PowerState.POWER_STATE_OFF)
    lib.RteSetMainKnobValue(50)
    return lib


@pytest.fixture
def run(lib) -> Callable[..., list[tuple[int, int, int]]]:
    """Run task cycles with these keys held, and return the light value after each."""

    def run(cycles: int, *keys: int) -> list[tuple[int, int, int]]:
        lib.mocks.ButtonInterfaceIsButtonPressed = Mock(side_effect=lambda key: key in keys)
        values = []
        for _ in range(cycles):
            lib.spled()
            value = RGBColor()
            lib.RteGetLightValue(ctypes.byref(value))
            values.append((value.red, value.green, value.blue))
        return values

    run(1)
    return run
