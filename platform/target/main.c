/* Target main: 1 ms SysTick drives the application (QEMU mps2-an385, 25 MHz). */
#include "console.h"
#include "heartbeat.h"
#include "limit_monitor.h"
#include "sim_sensors.h"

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

uint32_t time_ms(void)
{
    return s_ticks;
}

/* Simulated sensors: passes typed characters on and confirms a complete command. */
static void poll_commands(void)
{
    char c;
    while (console_read(&c))
    {
        const sim_result_t result = sim_input_char(c);
        if (result == SIM_PENDING)
        {
            console_show_input(sim_input_line());
        }
        else
        {
            console_show_input("");
            console_log(sim_input_line());
            if (result == SIM_ERROR)
            {
                console_log("unknown command, use: <sensor> <value>");
            }
        }
    }
}

int main(void)
{
    uint32_t handled = 0U;

    SYST_RVR = (CPU_HZ / 1000UL) - 1UL;
    SYST_CVR = 0U;
    SYST_CSR = 0x7U; /* processor clock, interrupt enable, counter enable */

    console_init();
    sim_init();
    hb_init();
    lm_init();
    for (;;)
    {
        while (handled != s_ticks)
        {
            handled++;
            poll_commands();
            hb_tick_1ms();
            lm_tick_1ms();
        }
        __asm__ volatile("wfi");
    }
}
