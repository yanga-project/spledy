import ctypes
from unittest.mock import Mock

import test_integrations_brightness_manual_binding
from test_integrations_brightness_manual_binding import KeyCodes, PowerState, RGBColor


def test_the_knob_value_sets_the_brightness_of_the_light() -> None:
    """
    .. itest:: {{ pytest.test }}
       :id: IT_BRIGHT-001
       :tests: ARCH_RTE_MAIN_KNOB, ARCH_RTE_BRIGHTNESS

       `main_control_knob`, `brightness_controller` and `light_controller` built together with the RTE:
       holding the up key raises the knob value to 100 %, and the light reaches the full brightness of 255.
    """
    lib = test_integrations_brightness_manual_binding.load()
    lib.RteSetMainKnobValue(50)
    lib.RteSetPowerState(PowerState.POWER_STATE_ON)
    lib.mocks.ButtonInterfaceIsButtonPressed = Mock(side_effect=lambda key: key == KeyCodes.KEY_UP)

    # The knob rises by 2 % in each task cycle, so 25 cycles take it from 50 % to 100 %.
    for _ in range(30):
        lib.mainControlKnob()
        lib.brightnessController()
        lib.lightController()

    value = RGBColor()
    lib.RteGetLightValue(ctypes.byref(value))
    assert lib.RteGetMainKnobValue() == 100
    assert lib.RteGetBrightnessValue() == 255
    assert max(value.red, value.green, value.blue) == 255
    assert lib.mocks.unexpected_calls == []
