/* Target main: 1 ms SysTick drives the application (QEMU mps2-an385, 25 MHz). */
#include "heartbeat.h"

#include <stdint.h>

#define SYST_CSR (*(volatile uint32_t *)0xE000E010UL)
#define SYST_RVR (*(volatile uint32_t *)0xE000E014UL)
#define SYST_CVR (*(volatile uint32_t *)0xE000E018UL)
#define CPU_HZ (25000000UL)

static volatile uint32_t s_ticks = 0U;

void SysTick_Handler(void)
{
    s_ticks++;
}

int main(void)
{
    uint32_t handled = 0U;

    SYST_RVR = (CPU_HZ / 1000UL) - 1UL;
    SYST_CVR = 0U;
    SYST_CSR = 0x7U; /* processor clock, interrupt enable, counter enable */

    hb_init();
    for (;;)
    {
        while (handled != s_ticks)
        {
            handled++;
            hb_tick_1ms();
        }
        __asm__ volatile("wfi");
    }
}
