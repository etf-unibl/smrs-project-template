/* Target GPIO HAL for QEMU mps2-an385: drives the FPGA IO LED register and
 * reports the change via ARM semihosting (run QEMU with -semihosting). */
#include "hal_gpio.h"

#include <stdint.h>

#define FPGAIO_LED (*(volatile uint32_t *)0x40028000UL)

static void semihost_write0(const char *s)
{
    register uint32_t r0 __asm__("r0") = 0x04U; /* SYS_WRITE0 */
    register const char *r1 __asm__("r1") = s;
    __asm__ volatile("bkpt 0xAB" : "+r"(r0) : "r"(r1) : "memory");
}

void hal_gpio_write(hal_pin_t pin, bool level)
{
    const uint32_t mask = 1UL << (uint32_t)pin;
    if (level)
    {
        FPGAIO_LED |= mask;
        semihost_write0("LED on\n");
    }
    else
    {
        FPGAIO_LED &= ~mask;
        semihost_write0("LED off\n");
    }
}
