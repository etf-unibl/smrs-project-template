/**
 * @file heartbeat.c
 * @brief Heartbeat implementation.
 */
#include "heartbeat.h"

#include "hal_gpio.h"

static bool s_led_on = false;
static uint16_t s_elapsed_ms = 0U;

/* Implements: SWR-HB-001 */
void hb_init(void)
{
    s_elapsed_ms = 0U;
    s_led_on = true;
    hal_gpio_write(HAL_PIN_STATUS_LED, s_led_on);
}

/* Implements: SWR-HB-002 */
void hb_tick_1ms(void)
{
    s_elapsed_ms++;
    if (s_elapsed_ms >= HB_HALF_PERIOD_MS)
    {
        s_elapsed_ms = 0U;
        s_led_on = !s_led_on;
        hal_gpio_write(HAL_PIN_STATUS_LED, s_led_on);
    }
}

bool hb_led_is_on(void)
{
    return s_led_on;
}
