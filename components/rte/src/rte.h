/**
 * @file rte.h
 * @brief Runtime environment (RTE) interface for power and light functionalities.
 */

#ifndef RTE_H
#define RTE_H

#include "autoconf.h"
#include "rte_types.h"

/** @brief Configure the brightness adjustment task period use to calculate transition times. */
#define BRIGHTNESS_TASK_PERIOD CONFIG_OS_TASK_PERIOD

/**
 * @trace Power state
 * type: impl
 * id: SWIMPL_RTE-002
 * implements: SWDD_RTE-002
 */
/**
 * @brief Set the current power state.
 *
 * @param state The desired power state.
 */
void RteSetPowerState(PowerState state);

/**
 * @brief Retrieve the current power state.
 *
 * @return The current power state.
 */
PowerState RteGetPowerState(void);

/**
 * @trace Power key pressed event
 * type: impl
 * id: SWIMPL_RTE-001
 * implements: SWDD_RTE-001
 */
/**
 * @brief Get the state of the power key being pressed.
 *
 * @return TRUE if the power key was pressed, FALSE otherwise.
 */
boolean RteGetPowerKeyPressedEvent(void);

/**
 * @brief Set the state of the power key being pressed.
 *
 * @param value The state to set for the power key press.
 */
void RteSetPowerKeyPressedEvent(boolean value);

/**
 * @trace Light value
 * type: impl
 * id: SWIMPL_RTE-003
 * implements: SWDD_RTE-003
 */
/**
 * @brief Sets the value of the RGB light.
 *
 * This function sets the value of the RGB light to the specified color.
 *
 * @param value The RGB color to set the light to.
 */
void RteSetLightValue(RGBColor value);

/**
 * @brief Gets the current value of the RGB light.
 *
 * This function retrieves the current value of the RGB light and stores it in the provided RGBColor pointer.
 *
 * @param value A pointer to an RGBColor struct to store the current light value in.
 */
void RteGetLightValue(RGBColor *value);

/**
 * @brief Check if the given key is currently pressed.
 *
 * This function checks the most significant bit of the return value from GetAsyncKeyState
 * to determine if the key is currently pressed or not.
 *
 * @param key The virtual-key code of the key to be checked.
 * @return TRUE if the key is pressed, FALSE otherwise.
 */
boolean RteIsKeyPressed(KeyCodes key);

#if CONFIG_BLINKING || CONFIG_BRIGHTNESS_ADJUSTMENT_MANUAL
/**
 * @trace Main knob value
 * type: impl
 * id: SWIMPL_RTE-004
 * implements: SWDD_RTE-004
 */
#endif

/**
 * @brief Sets the value of the main knob.
 *
 * This function sets the value of the main knob. The value should
 * represent a percentage and thus must be between 0 and 100 (inclusive).
 *
 * @param[in] value Percentage value to set. Must be between 0 and 100.
 *
 * @note Values greater than 100 will be clamped to 100.
 */
void RteSetMainKnobValue(percentage_t value);

/**
 * @brief Gets the value of the main knob.
 *
 * This function retrieves the current percentage value of the main knob.
 *
 * @return The percentage value of the main knob, between 0 and 100 (inclusive).
 */
percentage_t RteGetMainKnobValue(void);

#ifdef CONFIG_BRIGHTNESS_ADJUSTMENT_ENABLED
/**
 * @trace Brightness value
 * type: impl
 * id: SWIMPL_RTE-005
 * implements: SWDD_RTE-005
 */
#endif

/**
 * @brief Sets the value of the brightness.
 *
 * This function sets the value of the brightness. The value is based on
 * the main knob value (percentage) and must be between 0 and 255 (inclusive).
 *
 * @param[in] value value to set. Must be between 0 and 255.
 *
 * @note Values greater than 255 will be clamped to 255.
 */
void RteSetBrightnessValue(brightness_t value);

/**
 * @brief Gets the value of the brightness.
 *
 * This function retrieves the current brightness value of the light.
 *
 * @return The percentage value of the brightness, between 0 and 255 (inclusive).
 */
brightness_t RteGetBrightnessValue(void);

#ifdef CONFIG_BRIGHTNESS_ADJUSTMENT_PERIOD
#if CONFIG_COLOR_1_IS_ENABLED
/**
 * @trace Brightness adjustment counter
 * type: impl
 * id: SWIMPL_RTE-006
 * implements: SWDD_RTE-006
 */
#endif

/**
 * @brief Sets the brightness adjustment counter.
 *
 * This function sets the brightness adjustment counter to the specified value.
 *
 * @param[in] counter The value to set for the brightness adjustment counter.
 */
void RteSetBrightnessAdjustmentCounter(unsigned int counter);

/**
 * @brief Gets the brightness adjustment counter.
 *
 * This function retrieves the current value of the brightness adjustment counter.
 *
 * @param[out] counter A pointer to an integer where the current brightness adjustment counter will be stored.
 */
void RteGetBrightnessAdjustmentCounter(unsigned int *counter);
#endif // CONFIG_BRIGHTNESS_ADJUSTMENT_PERIOD

/**
 * @brief Retrieves whether the system is off course.
 *
 * @return TRUE if off course, FALSE otherwise.
 */
void RteGetOffCourse(boolean *value);

/**
 * @brief Retrieves whether an abort has been commanded.
 *
 * @return TRUE if abort is commanded, FALSE otherwise.
 */
boolean RteGetAbortCommanded(void);

/**
 * @brief Retrieves whether the abort command is valid.
 *
 * @return TRUE if abort command is valid, FALSE otherwise.
 */
boolean RteGetValidAbortCommand(void);

/**
 * @brief Sets the SelfDestruct state.
 *
 * @param state TRUE to trigger SelfDestruct, FALSE otherwise.
 */
void RteSetSelfDestructState(boolean state);

// These tasks must be implemented by the application
void Task_Init(void); // Called once at startup
void Task_10ms(void);
void Task_100ms(void);

#endif // RTE_H
