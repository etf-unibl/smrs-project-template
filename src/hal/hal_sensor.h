/**
 * @file hal_sensor.h
 * @brief Sensor hardware abstraction (interface only).
 *
 * The application reads every sensor through this function and does not know where the value comes
 * from: an FFF fake in the unit tests, the simulated sensors in platform/sim/, or real hardware.
 */
#ifndef HAL_SENSOR_H
#define HAL_SENSOR_H

#include <stdint.h>

/* Add your sensors here, and their names to the table in platform/sim/sim_sensors.c. */
typedef enum
{
    HAL_SENSOR_EXAMPLE = 0, /* example sensor, value in mV */
    HAL_SENSOR_COUNT
} hal_sensor_t;

/** Latest value of the sensor, in the unit given above. */
int32_t hal_sensor_read(hal_sensor_t sensor);

#endif /* HAL_SENSOR_H */
