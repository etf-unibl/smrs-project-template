/* Text console on UART0 of QEMU mps2-an385 (the terminal in which QEMU runs). */
#ifndef CONSOLE_H
#define CONSOLE_H

#include <stdbool.h>
#include <stdint.h>

void console_init(void);

/** Get a received character. Returns false if there is none (does not wait). */
bool console_read(char *c);

void console_write(const char *text);

/** Show the unfinished command in the last line of the terminal ("" = none). */
void console_show_input(const char *input);

/** Print "[<time> ms] <text>" on a line of its own, above the unfinished command. */
void console_log(const char *text);

/** Time since the start in ms (implemented in main.c). */
uint32_t time_ms(void);

#endif /* CONSOLE_H */
