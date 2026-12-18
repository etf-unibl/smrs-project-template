/* Host simulation: runs the application for a few simulated seconds. */
#include "heartbeat.h"

#include <stdint.h>

int main(void)
{
    uint32_t ms;
    hb_init();
    for (ms = 0U; ms < 3000U; ms++)
    {
        hb_tick_1ms();
    }
    return 0;
}
