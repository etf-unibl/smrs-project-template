/**
 * @file limit_monitor.c
 * @brief Limit monitor implementation.
 */
#include "limit_monitor.h"

#include "hal_gpio.h"
#include "hal_sensor.h"

static bool s_warning_on = false;
static uint16_t s_since_read_ms = 0U;

static void set_warning(bool warning_on)
{
    s_warning_on = warning_on;
    hal_gpio_write(HAL_PIN_WARNING_LED, s_warning_on);
}

/* Implements: SWR-LM-001 */
void lm_init(void)
{
    s_since_read_ms = 0U;
    set_warning(false);
}

/* Implements: SWR-LM-002, SWR-LM-003, SWR-LM-004 */
void lm_tick_1ms(void)
{
    s_since_read_ms++;
    if (s_since_read_ms >= LM_PERIOD_MS)
    {
        const bool above_limit = (hal_sensor_read(HAL_SENSOR_EXAMPLE) > LM_LIMIT_MV);

        s_since_read_ms = 0U;
        if (above_limit != s_warning_on)
        {
            set_warning(above_limit);
        }
    }
}

bool lm_warning_is_on(void)
{
    return s_warning_on;
}
