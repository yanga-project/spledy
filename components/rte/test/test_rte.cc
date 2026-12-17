/**
 * @file
 */

#include <gtest/gtest.h>
using namespace testing;

extern "C"
{
#include "rte.h"
}

#include "mockup_rte.h"

/*!
 * @trace {{ gtest.test }}
 * type: test
 * id: TS_RTE-001
 * tests: SWDD_RTE-001
 */
TEST(rte, the_power_key_pressed_event_reads_back)
{
    RteSetPowerKeyPressedEvent(TRUE);
    EXPECT_EQ(TRUE, RteGetPowerKeyPressedEvent());

    RteSetPowerKeyPressedEvent(FALSE);
    EXPECT_EQ(FALSE, RteGetPowerKeyPressedEvent());
}

/*!
 * @trace {{ gtest.test }}
 * type: test
 * id: TS_RTE-002
 * tests: SWDD_RTE-002
 */
TEST(rte, the_power_state_reads_back)
{
    RteSetPowerState(POWER_STATE_ON);
    EXPECT_EQ(POWER_STATE_ON, RteGetPowerState());

    RteSetPowerState(POWER_STATE_OFF);
    EXPECT_EQ(POWER_STATE_OFF, RteGetPowerState());
}

/*!
 * @trace {{ gtest.test }}
 * type: test
 * id: TS_RTE-003
 * tests: SWDD_RTE-003
 */
TEST(rte, the_light_value_reads_back)
{
    RGBColor value = {0, 0, 0};

    RteSetLightValue({10, 20, 30});
    RteGetLightValue(&value);

    EXPECT_EQ(10, value.red);
    EXPECT_EQ(20, value.green);
    EXPECT_EQ(30, value.blue);
}

#if CONFIG_BLINKING || CONFIG_BRIGHTNESS_ADJUSTMENT_MANUAL
/*!
 * @trace {{ gtest.test }}
 * type: test
 * id: TS_RTE-004
 * tests: SWDD_RTE-004
 */
TEST(rte, the_main_knob_value_reads_back_clamped_to_100)
{
    RteSetMainKnobValue(42);
    EXPECT_EQ(42, RteGetMainKnobValue());

    RteSetMainKnobValue(150);
    EXPECT_EQ(100, RteGetMainKnobValue());
}
#endif

#ifdef CONFIG_BRIGHTNESS_ADJUSTMENT_ENABLED
/*!
 * @trace {{ gtest.test }}
 * type: test
 * id: TS_RTE-005
 * tests: SWDD_RTE-005
 */
TEST(rte, the_brightness_value_reads_back)
{
    RteSetBrightnessValue(200);
    EXPECT_EQ(200u, RteGetBrightnessValue());
}
#endif

#if CONFIG_COLOR_1_IS_ENABLED && defined(CONFIG_BRIGHTNESS_ADJUSTMENT_PERIOD)
/*!
 * @trace {{ gtest.test }}
 * type: test
 * id: TS_RTE-006
 * tests: SWDD_RTE-006
 */
TEST(rte, the_brightness_adjustment_counter_reads_back)
{
    unsigned int counter = 0;

    RteSetBrightnessAdjustmentCounter(7);
    RteGetBrightnessAdjustmentCounter(&counter);

    EXPECT_EQ(7u, counter);
}
#endif
