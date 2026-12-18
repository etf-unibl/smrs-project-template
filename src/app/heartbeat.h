/**
 * @file heartbeat.h
 * @brief Heartbeat: blinks the status LED to show that the application is alive.
 *
 * Example module of the project template - replace or extend it with your project.
 */
#ifndef HEARTBEAT_H
#define HEARTBEAT_H

#include <stdbool.h>
#include <stdint.h>

#define HB_HALF_PERIOD_MS (500U)

/** Start the heartbeat with the LED on (SWR-HB-001). */
void hb_init(void);

/** 1 ms periodic tick (SWR-HB-002). */
void hb_tick_1ms(void);

/** Logical LED state. */
bool hb_led_is_on(void);

#endif /* HEARTBEAT_H */
