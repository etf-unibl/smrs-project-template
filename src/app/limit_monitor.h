/**
 * @file limit_monitor.h
 * @brief Limit monitor: switches a warning LED on while a sensor value is above a limit.
 *
 * Example module of the project template: it shows how an application reads a (simulated) sensor.
 * Replace it with your own modules.
 */
#ifndef LIMIT_MONITOR_H
#define LIMIT_MONITOR_H

#include <stdbool.h>
#include <stdint.h>

#define LM_PERIOD_MS (100U)
#define LM_LIMIT_MV (800)

/** Start with the warning LED off (SWR-LM-001). */
void lm_init(void);

/** 1 ms periodic tick: reads the sensor every LM_PERIOD_MS (SWR-LM-002 to SWR-LM-004). */
void lm_tick_1ms(void);

/** Logical warning state. */
bool lm_warning_is_on(void);

#endif /* LIMIT_MONITOR_H */
