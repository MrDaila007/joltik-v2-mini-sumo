/*
 * Sensor unit tests.
 * Uses gpio_emul to simulate opponent sensor states
 * and adc_emul to simulate line sensor readings.
 */
#include <zephyr/ztest.h>
#include <zephyr/drivers/gpio.h>
#include <zephyr/drivers/gpio/gpio_emul.h>
#include <zephyr/drivers/adc.h>
#include <zephyr/drivers/adc/adc_emul.h>
#include "sensors.h"

#define ZEPHYR_USER_NODE DT_PATH(zephyr_user)

static const struct gpio_dt_spec sen_fl =
	GPIO_DT_SPEC_GET(ZEPHYR_USER_NODE, sensor_fl_gpios);
static const struct gpio_dt_spec sen_fr =
	GPIO_DT_SPEC_GET(ZEPHYR_USER_NODE, sensor_fr_gpios);
static const struct gpio_dt_spec sen_l =
	GPIO_DT_SPEC_GET(ZEPHYR_USER_NODE, sensor_l_gpios);
static const struct gpio_dt_spec sen_r =
	GPIO_DT_SPEC_GET(ZEPHYR_USER_NODE, sensor_r_gpios);

#ifdef CONFIG_JOLTIK_GP9_CENTRE_SENSOR
static const struct gpio_dt_spec sen_c =
	GPIO_DT_SPEC_GET(ZEPHYR_USER_NODE, sensor_c_gpios);
#endif

static const struct device *adc_dev = DEVICE_DT_GET(DT_NODELABEL(adc0));

/* Helper: set opponent sensor (active-low: 0 = detected, 1 = no opponent) */
static void set_opponent(const struct gpio_dt_spec *spec, bool detected)
{
	/* DT has GPIO_ACTIVE_LOW, so gpio_pin_get_dt inverts.
	 * To make gpio_pin_get_dt return 1 (detected), set raw pin to 0. */
	gpio_emul_input_set(spec->port, spec->pin, detected ? 0 : 1);
}

static void clear_all_sensors(void)
{
	set_opponent(&sen_fl, false);
	set_opponent(&sen_fr, false);
	set_opponent(&sen_l, false);
	set_opponent(&sen_r, false);
}

static void *sensors_suite_setup(void)
{
	/* sensors_init may return error if ADC channels differ between
	 * native_sim and real hardware, but GPIO sensors still work */
	sensors_init();
	clear_all_sensors();
	return NULL;
}

static void sensors_before_each(void *fixture)
{
	ARG_UNUSED(fixture);
	clear_all_sensors();
	line_set_threshold(2000);
	adc_emul_const_value_set(adc_dev, 0, 0);
	adc_emul_const_value_set(adc_dev, 1, 0);
}

ZTEST_SUITE(sensors, NULL, sensors_suite_setup, sensors_before_each, NULL, NULL);

/* --- Opponent sensor tests --- */

ZTEST(sensors, test_no_opponent)
{
	zassert_false(opponent_detected(), "No opponent should be detected");
	zassert_false(sensor_front(), "Front should not detect");
}

ZTEST(sensors, test_fl_detected)
{
	set_opponent(&sen_fl, true);
	zassert_true(sensor_fl(), "FL should detect");
	zassert_true(opponent_detected(), "Opponent should be detected");
	zassert_false(sensor_front(), "Front needs both FL and FR");
}

ZTEST(sensors, test_fr_detected)
{
	set_opponent(&sen_fr, true);
	zassert_true(sensor_fr(), "FR should detect");
	zassert_true(opponent_detected(), "Opponent should be detected");
}

ZTEST(sensors, test_front_both)
{
	set_opponent(&sen_fl, true);
	set_opponent(&sen_fr, true);
	zassert_true(sensor_front(), "Both front sensors should = front detected");
}

ZTEST(sensors, test_side_left)
{
	set_opponent(&sen_l, true);
	zassert_true(sensor_l(), "Side left should detect");
	zassert_true(opponent_detected(), "Opponent should be detected");
}

ZTEST(sensors, test_side_right)
{
	set_opponent(&sen_r, true);
	zassert_true(sensor_r(), "Side right should detect");
	zassert_true(opponent_detected(), "Opponent should be detected");
}

ZTEST(sensors, test_all_sensors)
{
	set_opponent(&sen_fl, true);
	set_opponent(&sen_fr, true);
	set_opponent(&sen_l, true);
	set_opponent(&sen_r, true);

	zassert_true(sensor_front(), "Front should detect");
	zassert_true(sensor_l(), "Left should detect");
	zassert_true(sensor_r(), "Right should detect");
	zassert_true(opponent_detected(), "Opponent detected");
}

/* --- GP9 --- */

ZTEST(sensors, test_gp9)
{
#ifdef CONFIG_JOLTIK_GP9_CENTRE_SENSOR
	gpio_emul_input_set(sen_c.port, sen_c.pin, 0);
	zassert_true(sensor_c());
	zassert_true(sensor_front(), "Centre alone is dead ahead");
	zassert_true(opponent_detected());
	gpio_emul_input_set(sen_c.port, sen_c.pin, 1);
	zassert_false(sensor_c());
#else
	/* Servo mode: GP9 level must be ignored */
	gpio_emul_input_set(DEVICE_DT_GET(DT_NODELABEL(gpio0)), 9, 0);
	zassert_false(sensor_c());
	zassert_false(opponent_detected());
#endif
}

/* --- Line sensor tests --- */

ZTEST(sensors, test_line_threshold_default)
{
	zassert_equal(line_get_threshold(), 2000, "Default threshold should be 2000");
}

ZTEST(sensors, test_line_set_threshold)
{
	line_set_threshold(1500);
	zassert_equal(line_get_threshold(), 1500, "Threshold should update");
	line_set_threshold(2000);
}

ZTEST(sensors, test_line_on_ring)
{
	/* Set ADC emulator constant values for both channels */
	adc_emul_const_value_set(adc_dev, 0, 3000);
	adc_emul_const_value_set(adc_dev, 1, 3000);

	zassert_true(line_on_ring_left(), "Left should be on ring (3000 > 2000)");
	zassert_true(line_on_ring_right(), "Right should be on ring (3000 > 2000)");
}

ZTEST(sensors, test_line_edge_detected)
{
	/* Set ADC to read below threshold (white/edge) */
	/* When ADC returns 0 (default), it's below threshold = edge */
	zassert_false(line_on_ring_left(), "Default ADC=0 should be off ring");
	zassert_false(line_on_ring_right(), "Default ADC=0 should be off ring");
}

ZTEST(sensors, test_line_one_edge)
{
	adc_emul_const_value_set(adc_dev, 1, 3000);
	adc_emul_const_value_set(adc_dev, 0, 0);

	zassert_true(line_on_ring_left(), "Left on ring");
	zassert_false(line_on_ring_right(), "Right at edge");
}

ZTEST(sensors, test_line_read_values)
{
	adc_emul_const_value_set(adc_dev, 0, 1234);
	adc_emul_const_value_set(adc_dev, 1, 4000);

	int right = line_read_right();
	int left = line_read_left();
	zassert_equal(right, 1234, "Right ADC should read 1234, got %d", right);
	zassert_equal(left, 4000, "Left ADC should read 4000, got %d", left);
}

/* Board nets: GP10 = FR, GP11 = FL, GP12 = R, GP13 = L */
ZTEST(sensors, test_pin_mapping)
{
	const struct device *gpio = DEVICE_DT_GET(DT_NODELABEL(gpio0));
	bool (*const read[])(void) = {sensor_fr, sensor_fl, sensor_r, sensor_l};

	for (int i = 0; i < 4; i++) {
		gpio_emul_input_set(gpio, 10 + i, 0);
		for (int j = 0; j < 4; j++) {
			zassert_equal(read[j](), i == j, "GP%d, sensor %d", 10 + i, j);
		}
		gpio_emul_input_set(gpio, 10 + i, 1);
	}
}

/* GP4: only an idle -> active edge starts; polarity follows Kconfig */
ZTEST(sensors, test_start_input)
{
	const struct device *gpio = DEVICE_DT_GET(DT_NODELABEL(gpio0));
	int active = IS_ENABLED(CONFIG_JOLTIK_START_ACTIVE_LOW) ? 0 : 1;

	gpio_emul_input_set(gpio, 4, active);
	start_arm();
	zassert_false(start_triggered(), "already active at arm must not start");

	gpio_emul_input_set(gpio, 4, !active);
	zassert_false(start_triggered());
	gpio_emul_input_set(gpio, 4, active);
	/* KEY3 starts only in bench builds */
	zassert_equal(start_triggered(), IS_ENABLED(CONFIG_JOLTIK_BENCH));
	zassert_false(start_triggered(), "one start per edge");
}

/* Start module: 20 ms debounce both ways, inactive = stop; edge mode never reports */
ZTEST(sensors, test_start_module_level)
{
	const struct device *gpio = DEVICE_DT_GET(DT_NODELABEL(gpio0));
	int active = IS_ENABLED(CONFIG_JOLTIK_START_ACTIVE_LOW) ? 0 : 1;
	int go = IS_ENABLED(CONFIG_JOLTIK_START_MODULE_LEVEL) ? 1 : 0;
	int stop = -go;

	gpio_emul_input_set(gpio, 4, !active);
	start_module_poll(1000);
	start_module_poll(1100); /* settle to inactive */
	start_module_poll(1200);
	zassert_false(start_module_active());

	gpio_emul_input_set(gpio, 4, active);
	zassert_equal(start_module_poll(1219), 0, "debouncing");
	zassert_equal(start_module_poll(1220), go);
	zassert_equal(start_module_poll(1300), 0, "one report per edge");
	zassert_equal(start_module_active(), go == 1);

	/* 19 ms dropout is noise */
	gpio_emul_input_set(gpio, 4, !active);
	zassert_equal(start_module_poll(1319), 0);
	gpio_emul_input_set(gpio, 4, active);
	zassert_equal(start_module_poll(1321), 0);
	gpio_emul_input_set(gpio, 4, !active);
	zassert_equal(start_module_poll(1340), 0, "debounce restarts after noise");

	zassert_equal(start_module_poll(1341), stop);
	zassert_equal(start_module_poll(1400), 0);
	zassert_false(start_module_active());
}

ZTEST(sensors, test_start_pull)
{
	const struct device *gpio = DEVICE_DT_GET(DT_NODELABEL(gpio0));
	gpio_flags_t flags;

	zassert_ok(gpio_emul_flags_get(gpio, 4, &flags));
	zassert_equal(flags & (GPIO_PULL_UP | GPIO_PULL_DOWN),
		      IS_ENABLED(CONFIG_JOLTIK_START_ACTIVE_LOW) ?
		      GPIO_PULL_UP : GPIO_PULL_DOWN);
}

/* A module that boots later than the robot is "active at boot", not a start */
ZTEST(sensors, test_start_module_boot_settle)
{
	const struct device *gpio = DEVICE_DT_GET(DT_NODELABEL(gpio0));
	int active = IS_ENABLED(CONFIG_JOLTIK_START_ACTIVE_LOW) ? 0 : 1;

	gpio_emul_input_set(gpio, 4, !active);
	start_module_poll(0);
	gpio_emul_input_set(gpio, 4, active);
	for (int ms = 60; ms < START_BOOT_SETTLE_MS + 100; ms += 2) {
		zassert_equal(start_module_poll(ms), 0, "at %d ms", ms);
	}
}
