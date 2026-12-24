/* KEY1: short press, long press, and a press that must be forgotten. */
#include <zephyr/ztest.h>
#include <zephyr/input/input.h>
#include "button.h"

static void key(int value)
{
	input_report_key(NULL, INPUT_KEY_ENTER, value, true, K_FOREVER);
	k_msleep(10);
}

static void button_before(void *fixture)
{
	ARG_UNUSED(fixture);
	key(0);
	button_reset();
}

ZTEST_SUITE(button, NULL, NULL, button_before, NULL, NULL);

ZTEST(button, test_short_press)
{
	key(1);
	zassert_equal(button_poll(), BTN_NONE);
	key(0);
	zassert_equal(button_poll(), BTN_SHORT);
	zassert_equal(button_poll(), BTN_NONE);
}

ZTEST(button, test_long_press_reports_once)
{
	key(1);
	zassert_equal(button_poll(), BTN_NONE);
	k_msleep(BUTTON_LONG_MS);
	/* the bench start exists only in bench builds */
	zassert_equal(button_poll(), IS_ENABLED(CONFIG_JOLTIK_BENCH) ?
		      BTN_LONG : BTN_NONE);
	key(0);
	zassert_equal(button_poll(), BTN_NONE);
}

ZTEST(button, test_stopping_press_is_forgotten)
{
	key(1);
	zassert_true(button_pressed(), "stop acts on the press");
	button_reset();
	k_msleep(BUTTON_LONG_MS);
	zassert_equal(button_poll(), BTN_NONE, "still held");
	key(0);
	zassert_equal(button_poll(), BTN_NONE);
}
