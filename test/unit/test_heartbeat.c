/* Unit tests for the heartbeat module. The GPIO HAL is replaced by an FFF fake. */
#include "fff.h"
#include "hal_gpio.h"
#include "heartbeat.h"
#include "unity.h"

DEFINE_FFF_GLOBALS
FAKE_VOID_FUNC(hal_gpio_write, hal_pin_t, bool)

static void tick(uint32_t ms)
{
    uint32_t i;
    for (i = 0U; i < ms; i++)
    {
        hb_tick_1ms();
    }
}

void setUp(void)
{
    RESET_FAKE(hal_gpio_write);
    FFF_RESET_HISTORY();
    hb_init();
}

void tearDown(void)
{
}

// Verifies: SWR-HB-001
void test_heartbeat_init_switches_led_on(void)
{
    TEST_ASSERT_EQUAL(1, hal_gpio_write_fake.call_count);
    TEST_ASSERT_EQUAL(HAL_PIN_STATUS_LED, hal_gpio_write_fake.arg0_val);
    TEST_ASSERT_TRUE(hal_gpio_write_fake.arg1_val);
}

// Verifies: SWR-HB-002
void test_heartbeat_no_toggle_before_half_period(void)
{
    tick(HB_HALF_PERIOD_MS - 1U);
    TEST_ASSERT_EQUAL(1, hal_gpio_write_fake.call_count);
    TEST_ASSERT_TRUE(hb_led_is_on());
}

// Verifies: SWR-HB-002
void test_heartbeat_toggles_off_at_half_period(void)
{
    tick(HB_HALF_PERIOD_MS);
    TEST_ASSERT_EQUAL(2, hal_gpio_write_fake.call_count);
    TEST_ASSERT_FALSE(hal_gpio_write_fake.arg1_val);
}

// Verifies: SWR-HB-002
void test_heartbeat_toggles_back_on_after_full_period(void)
{
    tick(2U * HB_HALF_PERIOD_MS);
    TEST_ASSERT_EQUAL(3, hal_gpio_write_fake.call_count);
    TEST_ASSERT_TRUE(hal_gpio_write_fake.arg1_val);
}
