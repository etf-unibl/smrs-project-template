/* Host implementation of the GPIO HAL: prints pin changes (simulation build). */
#include "hal_gpio.h"

#include <stdio.h>

void hal_gpio_write(hal_pin_t pin, bool level)
{
    (void)printf("GPIO pin %d -> %s\n", (int)pin, level ? "HIGH" : "LOW");
}
