/**
 * @file sim_sensors.h
 * @brief Simulated sensors: values set by text commands or by a model of the environment.
 *
 * Test equipment, not part of the product. It implements hal_sensor.h for the host simulation and
 * for QEMU. Command: "<sensor> <value>" and Enter, for example "example 900".
 */
#ifndef SIM_SENSORS_H
#define SIM_SENSORS_H

#include "hal_sensor.h"

typedef enum
{
    SIM_PENDING, /* command not complete yet */
    SIM_OK,      /* command executed */
    SIM_ERROR    /* unknown sensor or invalid value, nothing changed */
} sim_result_t;

/** Set all sensors to 0 and forget an incomplete command. */
void sim_init(void);

/** Set a sensor value directly, for example from a model of the environment. */
void sim_sensor_set(hal_sensor_t sensor, int32_t value);

/** Feed one received character of a command. */
sim_result_t sim_input_char(char c);

/** The command typed so far, or the last complete one after SIM_OK and SIM_ERROR. */
const char *sim_input_line(void);

#endif /* SIM_SENSORS_H */
