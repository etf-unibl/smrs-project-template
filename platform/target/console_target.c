/* Console on the CMSDK UART0 of QEMU mps2-an385 (polling, no interrupt). */
#include "console.h"

#define UART0_DATA (*(volatile uint32_t *)0x40004000UL)
#define UART0_STATE (*(volatile uint32_t *)0x40004004UL)
#define UART0_CTRL (*(volatile uint32_t *)0x40004008UL)
#define UART0_BAUDDIV (*(volatile uint32_t *)0x40004010UL)
#define STATE_TX_FULL (1UL)
#define STATE_RX_FULL (2UL)
#define CTRL_TX_RX_ENABLE (3UL)
#define CLEAR_LINE "\r\x1b[K" /* ANSI: start of the line, clear it */

static const char *s_input = "";

void console_init(void)
{
    UART0_BAUDDIV = 217U; /* 25 MHz / 115200 baud */
    UART0_CTRL = CTRL_TX_RX_ENABLE;
}

bool console_read(char *c)
{
    const bool received = ((UART0_STATE & STATE_RX_FULL) != 0U);
    if (received)
    {
        *c = (char)(UART0_DATA & 0xFFU);
    }
    return received;
}

void console_write(const char *text)
{
    for (; *text != '\0'; text++)
    {
        while ((UART0_STATE & STATE_TX_FULL) != 0U)
        {
        }
        UART0_DATA = (uint32_t)(unsigned char)*text;
    }
}

static void write_number(uint32_t number)
{
    char digits[11];
    uint32_t i = sizeof(digits) - 1U;
    digits[i] = '\0';
    do
    {
        i--;
        digits[i] = (char)('0' + (number % 10U));
        number /= 10U;
    } while (number > 0U);
    console_write(&digits[i]);
}

void console_show_input(const char *input)
{
    if ((s_input[0] != '\0') || (input[0] != '\0'))
    {
        console_write(CLEAR_LINE);
        console_write(input);
    }
    s_input = input;
}

void console_log(const char *text)
{
    const char *const input = s_input;
    console_show_input("");
    console_write("[");
    write_number(time_ms());
    console_write(" ms] ");
    console_write(text);
    console_write("\n");
    console_show_input(input);
}
