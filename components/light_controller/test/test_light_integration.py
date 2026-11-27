import ctypes

import test_integrations_light_binding
from test_integrations_light_binding import PowerState, RGBColor


def light_value(lib) -> tuple[int, int, int]:  # type: ignore[no-untyped-def]
    value = RGBColor()
    lib.RteGetLightValue(ctypes.byref(value))
    return (value.red, value.green, value.blue)


def test_a_press_event_switches_the_light_on_and_the_next_one_off() -> None:
    """
    .. itest:: {{ pytest.test }}
       :id: IT_LIGHT-001
       :tests: ARCH_RTE_POWER_STATE, ARCH_RTE_LIGHT_VALUE

       `power_signal_processing` and `light_controller` built together with the RTE: a press event gives a
       light value that is not off, and the next press event gives the off value.
    """
    lib = test_integrations_light_binding.load()
    lib.RteSetPowerState(PowerState.POWER_STATE_OFF)
    lib.RteSetPowerKeyPressedEvent(False)
    lib.RteSetBrightnessValue(128)
    lib.powerSignalProcessing()
    lib.lightController()
    assert light_value(lib) == (0, 0, 0)

    lib.RteSetPowerKeyPressedEvent(True)
    lib.powerSignalProcessing()
    lib.lightController()
    switched_on = light_value(lib)
    lib.powerSignalProcessing()
    lib.lightController()
    switched_off = light_value(lib)

    assert switched_on != (0, 0, 0)
    assert switched_off == (0, 0, 0)
    assert lib.mocks.unexpected_calls == []
