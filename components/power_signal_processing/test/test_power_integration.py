from unittest.mock import Mock

import test_integrations_power_binding
from test_integrations_power_binding import PowerState

# POWER_BUTTON_PRESS_DEBOUNCE, from components/power_button/src/power_button.h.
PRESS_DEBOUNCE = 10


def test_a_debounced_press_switches_the_power_state_on() -> None:
    """
    .. itest:: {{ pytest.test }}
       :id: IT_POWER-001
       :tests: ARCH_RTE_POWER_KEY

       `power_button` and `power_signal_processing` built together with the RTE: the power state changes in
       the task cycle in which the press is debounced, not before.
    """
    lib = test_integrations_power_binding.load()
    lib.powerButtonInit()
    lib.RteSetPowerState(PowerState.POWER_STATE_OFF)
    lib.mocks.ButtonInterfaceIsButtonPressed = Mock(return_value=True)

    states = []
    for _ in range(PRESS_DEBOUNCE):
        lib.powerButton()
        lib.powerSignalProcessing()
        states.append(lib.RteGetPowerState())

    assert states == [PowerState.POWER_STATE_OFF] * (PRESS_DEBOUNCE - 1) + [PowerState.POWER_STATE_ON]
    assert lib.mocks.unexpected_calls == []
