/* Minimal Cortex-M3 startup for QEMU mps2-an385 (vector table, .data/.bss init). */
#include <stdint.h>

extern uint32_t _sidata, _sdata, _edata, _sbss, _ebss, _estack;
extern int main(void);
void Reset_Handler(void);
void Default_Handler(void);
void SysTick_Handler(void);

void NMI_Handler(void) __attribute__((weak, alias("Default_Handler")));
void HardFault_Handler(void) __attribute__((weak));

__attribute__((section(".isr_vector"), used)) static void (*const vector_table[16])(void) = {
    (void (*)(void))(&_estack), /* initial stack pointer */
    Reset_Handler,              /* reset */
    NMI_Handler,                /* NMI */
    HardFault_Handler,          /* HardFault */
    Default_Handler,
    Default_Handler,
    Default_Handler,
    0,
    0,
    0,
    0,
    Default_Handler, /* SVCall */
    Default_Handler,
    0,
    Default_Handler, /* PendSV */
    SysTick_Handler, /* SysTick */
};

void Reset_Handler(void)
{
    uint32_t *src = &_sidata;
    uint32_t *dst = &_sdata;
    while (dst < &_edata)
    {
        *dst++ = *src++;
    }
    for (dst = &_sbss; dst < &_ebss; dst++)
    {
        *dst = 0U;
    }
    (void)main();
    for (;;)
    {
    }
}

/* Reports the fault via semihosting, so that tools/check.sh (QEMU smoke test) fails.
 * Weak: replace it with your own fault handling (safe state, fault record). */
void HardFault_Handler(void)
{
    register uint32_t r0 __asm__("r0") = 0x04U; /* SYS_WRITE0 */
    register const char *r1 __asm__("r1") = "HardFault\n";
    __asm__ volatile("bkpt 0xAB" : "+r"(r0) : "r"(r1) : "memory");
    for (;;)
    {
    }
}

void Default_Handler(void)
{
    for (;;)
    {
    }
}
