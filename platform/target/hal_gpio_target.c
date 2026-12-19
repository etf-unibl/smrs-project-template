/* Target GPIO HAL for QEMU mps2-an385: drives the FPGA IO LED register and
 * reports every change on the console. */
#include "hal_gpio.h"

#include "console.h"

#include <stdint.h>

#define FPGAIO_LED (*(volatile uint32_t *)0x40028000UL)

static const char *const s_text[HAL_PIN_COUNT][2] = {
    [HAL_PIN_STATUS_LED] = {"LED off", "LED on"},
    [HAL_PIN_WARNING_LED] = {"Warning LED off", "Warning LED on"},
};

void hal_gpio_write(hal_pin_t pin, bool level)
{
    const uint32_t mask = 1UL << (uint32_t)pin;
    if (level)
    {
        FPGAIO_LED |= mask;
    }
    else
    {
        FPGAIO_LED &= ~mask;
    }
    console_log(s_text[pin][level ? 1 : 0]);
}
