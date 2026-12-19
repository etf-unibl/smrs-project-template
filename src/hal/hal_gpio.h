/**
 * @file hal_gpio.h
 * @brief GPIO hardware abstraction (interface only).
 *
 * Implemented per platform in platform/<host|target>/. Unit tests replace it with
 * an FFF fake at link time (link seam, Session 5).
 */
#ifndef HAL_GPIO_H
#define HAL_GPIO_H

#include <stdbool.h>

typedef enum
{
    HAL_PIN_STATUS_LED = 0,
    HAL_PIN_WARNING_LED,
    HAL_PIN_COUNT
} hal_pin_t;

void hal_gpio_write(hal_pin_t pin, bool level);

#endif /* HAL_GPIO_H */
