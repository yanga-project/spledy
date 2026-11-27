import ctypes
from unittest.mock import Mock

import test_integrations_spled_binding
from test_integrations_spled_binding import KeyCodes, PowerState, RGBColor


def test_holding_the_power_button_turns_the_light_green() -> None:
    """
    .. test:: {{ pytest.test }}
       :id: TS_SPLED-001
       :tests: SWDD_PB-101, SWDD_PSP-001, SWDD_PSP-002, SWDD_LC-100, SWDD_LC-103
    """
    lib = test_integrations_spled_binding.load()
    lib.mocks.ButtonInterfaceIsButtonPressed = Mock(return_value=True)
    lib.mocks.ledInterface = Mock()

    for _ in range(10):
        lib.spled()

    assert lib.RteGetPowerState() == PowerState.POWER_STATE_ON
    assert lib.mocks.ledInterface.call_count == 10
    light_value = RGBColor()
    lib.RteGetLightValue(ctypes.byref(light_value))
    assert light_value.green == 128
    assert lib.mocks.unexpected_calls == []


def light_changes(lib, knob_value: int) -> int:  # type: ignore[no-untyped-def]
    """How often the light value changes in two seconds of 10 ms task cycles, with the knob at this value."""
    lib.RteSetMainKnobValue(knob_value)
    values = []
    for _ in range(200):
        lib.spled()
        value = RGBColor()
        lib.RteGetLightValue(ctypes.byref(value))
        values.append((value.red, value.green, value.blue))
    return sum(before != after for before, after in zip(values, values[1:]))


def test_a_higher_knob_value_makes_the_light_blink_faster() -> None:
    """
    .. itest:: {{ pytest.test }}
       :id: IT_BLINK-001
       :tests: ARCH_RTE_MAIN_KNOB

       The whole application built together with the RTE: `light_controller` reads the knob value that
       `main_control_knob` holds, and the light changes more often at 100 % than at 0 %.
    """
    lib = test_integrations_spled_binding.load()
    lib.mocks.ButtonInterfaceIsButtonPressed = Mock(side_effect=lambda key: key == KeyCodes.POWER_BUTTON_KEY)
    lib.mocks.ledInterface = Mock()
    for _ in range(20):
        lib.spled()
    assert lib.RteGetPowerState() == PowerState.POWER_STATE_ON

    slow = light_changes(lib, 0)
    fast = light_changes(lib, 100)

    assert 0 < slow < fast
    assert lib.mocks.unexpected_calls == []
