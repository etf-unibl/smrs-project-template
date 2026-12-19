/* Host simulation: runs the application for a few simulated seconds with a fixed scenario. */
#include "heartbeat.h"
#include "limit_monitor.h"
#include "sim_sensors.h"

#include <stdint.h>

int main(void)
{
    uint32_t ms;
    sim_init();
    hb_init();
    lm_init();
    for (ms = 0U; ms < 3000U; ms++)
    {
        if (ms == 1000U)
        {
            sim_sensor_set(HAL_SENSOR_EXAMPLE, 900);
        }
        if (ms == 2000U)
        {
            sim_sensor_set(HAL_SENSOR_EXAMPLE, 500);
        }
        hb_tick_1ms();
        lm_tick_1ms();
    }
    return 0;
}
