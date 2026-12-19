/* Unit tests for the limit monitor. An FFF fake replaces the sensor: each test sets the value. */
#include "fff.h"
#include "hal_gpio.h"
#include "hal_sensor.h"
#include "limit_monitor.h"
#include "unity.h"

DEFINE_FFF_GLOBALS
FAKE_VOID_FUNC(hal_gpio_write, hal_pin_t, bool)
FAKE_VALUE_FUNC(int32_t, hal_sensor_read, hal_sensor_t)

static void tick(uint32_t ms)
{
    uint32_t i;
    for (i = 0U; i < ms; i++)
    {
        lm_tick_1ms();
    }
}

void setUp(void)
{
    RESET_FAKE(hal_gpio_write);
    RESET_FAKE(hal_sensor_read);
    FFF_RESET_HISTORY();
    lm_init();
}

void tearDown(void)
{
}

// Verifies: SWR-LM-001
void test_limit_monitor_init_switches_warning_off(void)
{
    TEST_ASSERT_EQUAL(1, hal_gpio_write_fake.call_count);
    TEST_ASSERT_EQUAL(HAL_PIN_WARNING_LED, hal_gpio_write_fake.arg0_val);
    TEST_ASSERT_FALSE(hal_gpio_write_fake.arg1_val);
}

// Verifies: SWR-LM-002
void test_limit_monitor_reads_the_sensor_every_period(void)
{
    tick(LM_PERIOD_MS - 1U);
    TEST_ASSERT_EQUAL(0, hal_sensor_read_fake.call_count);
    tick(1U);
    TEST_ASSERT_EQUAL(1, hal_sensor_read_fake.call_count);
    TEST_ASSERT_EQUAL(HAL_SENSOR_EXAMPLE, hal_sensor_read_fake.arg0_val);
    tick(LM_PERIOD_MS - 1U);
    TEST_ASSERT_EQUAL(1, hal_sensor_read_fake.call_count);
    tick(1U);
    TEST_ASSERT_EQUAL(2, hal_sensor_read_fake.call_count);
}

// Verifies: SWR-LM-003
void test_limit_monitor_warns_above_the_limit(void)
{
    hal_sensor_read_fake.return_val = LM_LIMIT_MV + 1;
    tick(LM_PERIOD_MS);
    TEST_ASSERT_TRUE(lm_warning_is_on());
    TEST_ASSERT_EQUAL(HAL_PIN_WARNING_LED, hal_gpio_write_fake.arg0_val);
    TEST_ASSERT_TRUE(hal_gpio_write_fake.arg1_val);
}

// Verifies: SWR-LM-004
void test_limit_monitor_is_off_at_the_limit(void)
{
    hal_sensor_read_fake.return_val = LM_LIMIT_MV;
    tick(LM_PERIOD_MS);
    TEST_ASSERT_FALSE(lm_warning_is_on());
}

// A fake can also return a sequence: one value for each call.
// Verifies: SWR-LM-003, SWR-LM-004
void test_limit_monitor_follows_a_sequence_of_values(void)
{
    int32_t values[] = {LM_LIMIT_MV + 100, LM_LIMIT_MV + 200, LM_LIMIT_MV - 100};
    SET_RETURN_SEQ(hal_sensor_read, values, 3);

    tick(2U * LM_PERIOD_MS);
    TEST_ASSERT_TRUE(lm_warning_is_on());
    TEST_ASSERT_EQUAL(2, hal_gpio_write_fake.call_count); /* init, on - written only on a change */
    tick(LM_PERIOD_MS);
    TEST_ASSERT_FALSE(lm_warning_is_on());
    TEST_ASSERT_FALSE(hal_gpio_write_fake.arg1_val);
}
