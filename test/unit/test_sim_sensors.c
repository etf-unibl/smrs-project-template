/* Unit tests for the simulated sensors (test equipment, so there are no requirement tags). */
#include "sim_sensors.h"
#include "unity.h"

static sim_result_t type(const char *text)
{
    sim_result_t result = SIM_PENDING;
    for (; *text != '\0'; text++)
    {
        result = sim_input_char(*text);
    }
    return result;
}

void setUp(void)
{
    sim_init();
}

void tearDown(void)
{
}

void test_sim_command_sets_the_value_on_enter(void)
{
    TEST_ASSERT_EQUAL(SIM_PENDING, type("example 900"));
    TEST_ASSERT_EQUAL(0, hal_sensor_read(HAL_SENSOR_EXAMPLE));
    TEST_ASSERT_EQUAL(SIM_OK, type("\n"));
    TEST_ASSERT_EQUAL(900, hal_sensor_read(HAL_SENSOR_EXAMPLE));
    TEST_ASSERT_EQUAL_STRING("example 900", sim_input_line());
}

void test_sim_accepts_negative_values_and_backspace(void)
{
    TEST_ASSERT_EQUAL(SIM_OK, type("example -129\b\b5\r"));
    TEST_ASSERT_EQUAL(-15, hal_sensor_read(HAL_SENSOR_EXAMPLE));
}

void test_sim_rejects_wrong_commands_and_keeps_the_value(void)
{
    const char *const wrong[] = {"example\n",     "example \n",   "example -\n",           "example 9x\n",
                                 "example 1 2\n", "examples 5\n", "example 99999999999\n", "other 5\n"};
    size_t i;
    sim_sensor_set(HAL_SENSOR_EXAMPLE, 7);
    for (i = 0U; i < (sizeof(wrong) / sizeof(wrong[0])); i++)
    {
        TEST_ASSERT_EQUAL_MESSAGE(SIM_ERROR, type(wrong[i]), wrong[i]);
        TEST_ASSERT_EQUAL(7, hal_sensor_read(HAL_SENSOR_EXAMPLE));
    }
}

void test_sim_rejects_a_long_line_and_accepts_the_next_command(void)
{
    TEST_ASSERT_EQUAL(SIM_ERROR, type("example 1                                        \n"));
    TEST_ASSERT_EQUAL(SIM_PENDING, type("\n\n"));
    TEST_ASSERT_EQUAL(SIM_OK, type("example 2\n"));
    TEST_ASSERT_EQUAL(2, hal_sensor_read(HAL_SENSOR_EXAMPLE));
}
