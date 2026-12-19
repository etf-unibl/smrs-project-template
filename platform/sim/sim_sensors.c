/* Simulated sensors, used by the host simulation and by the firmware in QEMU (see sim_sensors.h). */
#include "sim_sensors.h"

#include <stdbool.h>
#include <stddef.h>
#include <string.h>

#define LINE_SIZE (32U)
#define MAX_VALUE (1000000)

static const char *const s_names[HAL_SENSOR_COUNT] = {
    [HAL_SENSOR_EXAMPLE] = "example",
};

static int32_t s_values[HAL_SENSOR_COUNT];
static char s_line[LINE_SIZE];
static size_t s_length = 0U;
static bool s_complete = false;
static bool s_too_long = false;

void sim_init(void)
{
    (void)memset(s_values, 0, sizeof(s_values));
    s_line[0] = '\0';
    s_length = 0U;
    s_complete = false;
    s_too_long = false;
}

int32_t hal_sensor_read(hal_sensor_t sensor)
{
    return s_values[sensor];
}

void sim_sensor_set(hal_sensor_t sensor, int32_t value)
{
    s_values[sensor] = value;
}

/* Whole number between -MAX_VALUE and MAX_VALUE, nothing after it */
static bool parse_value(const char *text, int32_t *value)
{
    const bool negative = (*text == '-');
    const char *p = negative ? (text + 1) : text;
    int32_t number = 0;

    if (*p == '\0')
    {
        return false;
    }
    for (; *p != '\0'; p++)
    {
        if ((*p < '0') || (*p > '9'))
        {
            return false;
        }
        number = (number * 10) + (*p - '0');
        if (number > MAX_VALUE)
        {
            return false;
        }
    }
    *value = negative ? -number : number;
    return true;
}

static sim_result_t execute(void)
{
    size_t i;
    for (i = 0U; i < (size_t)HAL_SENSOR_COUNT; i++)
    {
        const size_t n = strlen(s_names[i]);
        int32_t value;
        if ((strncmp(s_line, s_names[i], n) == 0) && (s_line[n] == ' ') &&
            parse_value(&s_line[n + 1U], &value))
        {
            s_values[i] = value;
            return SIM_OK;
        }
    }
    /* Add your own commands here, for example to inject a fault ("stuck") or to start a fast sequence. */
    return SIM_ERROR;
}

sim_result_t sim_input_char(char c)
{
    sim_result_t result = SIM_PENDING;

    if (s_complete)
    {
        s_complete = false;
        s_too_long = false;
        s_length = 0U;
        s_line[0] = '\0';
    }
    if ((c == '\r') || (c == '\n'))
    {
        if (s_length > 0U)
        {
            s_complete = true;
            result = s_too_long ? SIM_ERROR : execute();
        }
    }
    else if ((c == '\b') || (c == '\x7f'))
    {
        if (s_length > 0U)
        {
            s_length--;
            s_line[s_length] = '\0';
        }
    }
    else if (s_length < (LINE_SIZE - 1U))
    {
        s_line[s_length] = c;
        s_length++;
        s_line[s_length] = '\0';
    }
    else
    {
        s_too_long = true;
    }
    return result;
}

const char *sim_input_line(void)
{
    return s_line;
}
