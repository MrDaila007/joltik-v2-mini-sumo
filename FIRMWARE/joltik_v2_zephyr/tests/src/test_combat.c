/*
 * Combat logic unit tests.
 * Tests attack priority, backoff direction, and search behavior.
 * Uses gpio_emul + adc_emul to set sensor state, then verifies
 * motor direction pins after combat functions execute.
 */
#include <zephyr/ztest.h>
#include <zephyr/drivers/gpio.h>
#include <zephyr/drivers/gpio/gpio_emul.h>
#include <zephyr/drivers/adc/adc_emul.h>
#include "combat.h"
#include "motors.h"
#include "sensors.h"
#include "settings.h"
#include "motor_readback.h"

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
static const struct gpio_dt_spec motor_left_dir =
	GPIO_DT_SPEC_GET(ZEPHYR_USER_NODE, motor_left_dir_gpios);
static const struct gpio_dt_spec motor_right_dir =
	GPIO_DT_SPEC_GET(ZEPHYR_USER_NODE, motor_right_dir_gpios);

static const struct device *adc_dev = DEVICE_DT_GET(DT_NODELABEL(adc0));

static void set_opponent(const struct gpio_dt_spec *spec, bool detected)
{
	gpio_emul_input_set(spec->port, spec->pin, detected ? 0 : 1);
}

static void set_all_on_ring(void)
{
	adc_emul_const_value_set(adc_dev, 0, 3000);
	adc_emul_const_value_set(adc_dev, 1, 3000);
}

static void clear_all(void)
{
	set_opponent(&sen_fl, false);
	set_opponent(&sen_fr, false);
	set_opponent(&sen_l, false);
	set_opponent(&sen_r, false);
	set_all_on_ring();
#ifdef CONFIG_JOLTIK_GP9_CENTRE_SENSOR
	set_opponent(&sen_c, false);
#endif
}

static void *combat_suite_setup(void)
{
	motors_init();
	sensors_init();
	return NULL;
}

static void combat_before_each(void *fixture)
{
	ARG_UNUSED(fixture);
	clear_all();
	combat_reset_count();
	line_set_threshold(2000);
	/* Ensure default speed settings */
	g_settings.max_speed = 200;
	g_settings.attack_speed = 125;
	g_settings.search_speed = 100;
	g_settings.rotate_speed = 125;
	g_settings.breakout_speed = 160;
	g_settings.straight_speed = 125;
}

ZTEST_SUITE(combat, NULL, combat_suite_setup, combat_before_each, NULL, NULL);

/* --- Search tests --- */

ZTEST(combat, test_search_runs)
{
	/* search() should not crash and should drive motors */
	search();
	/* Verify motors are running (at least one direction pin is set) */
	int left_dir = gpio_emul_output_get(motor_left_dir.port, motor_left_dir.pin);
	int right_dir = gpio_emul_output_get(motor_right_dir.port, motor_right_dir.pin);
	/* In search, one motor goes forward and one reverse (tank turn) */
	zassert_true(left_dir != right_dir || left_dir == 1,
		     "Search should spin (different directions)");
}

/* --- Attack decision table --- */

struct attack_case {
	bool fl, fr, l, r;
	int left, right;
};

ZTEST(combat, test_attack_decision_table)
{
	static const struct attack_case cases[] = {
		{ 1, 1, 0, 0,  200,  200 }, /* both front: full push */
		{ 1, 1, 1, 1,  200,  200 },
		{ 1, 1, 1, 0,  200,  200 },
		{ 1, 0, 0, 0,   95,  135 }, /* FL: steer left */
		{ 1, 0, 0, 1,   95,  135 }, /* front beats side */
		{ 0, 1, 0, 0,  135,   95 }, /* FR: steer right */
		{ 0, 1, 1, 0,  135,   95 },
		{ 0, 0, 1, 0, -125,  125 }, /* side: spin toward */
		{ 0, 0, 0, 1,  125, -125 },
	};

	for (size_t i = 0; i < ARRAY_SIZE(cases); i++) {
		const struct attack_case *tc = &cases[i];

		set_opponent(&sen_fl, tc->fl);
		set_opponent(&sen_fr, tc->fr);
		set_opponent(&sen_l, tc->l);
		set_opponent(&sen_r, tc->r);
		combat_reset_count();
		RESET_FAKE(fake_pwm_set_cycles);

		attack();

		zassert_equal(motor_speed(MOTOR_L_CHANNEL, 6), tc->left,
			      "case %zu left %d", i, motor_speed(MOTOR_L_CHANNEL, 6));
		zassert_equal(motor_speed(MOTOR_R_CHANNEL, 7), tc->right,
			      "case %zu right %d", i, motor_speed(MOTOR_R_CHANNEL, 7));
	}
}

/* --- Spin wait --- */

static void front_left_appears(struct k_work *work)
{
	set_opponent(&sen_fl, true);
}

static void left_edge_appears(struct k_work *work)
{
	adc_emul_const_value_set(adc_dev, 1, 500);
}

static K_WORK_DELAYABLE_DEFINE(front_work, front_left_appears);
static K_WORK_DELAYABLE_DEFINE(edge_work, left_edge_appears);

ZTEST(combat, test_spin_ends_on_one_front_sensor)
{
	set_opponent(&sen_l, true);
	k_work_schedule(&front_work, K_MSEC(20));

	int64_t start = k_uptime_get();

	attack();
	zassert_true(k_uptime_get() - start < 150, "waited for timeout");
}

ZTEST(combat, test_spin_edge_triggers_backoff)
{
	set_opponent(&sen_l, true);
	k_work_schedule(&edge_work, K_MSEC(20));

	attack();
	/* backoff() sees the side target while rotating and stops */
	assert_speeds(0, 0);
}

#ifdef CONFIG_JOLTIK_GP9_CENTRE_SENSOR
ZTEST(combat, test_attack_centre_sensor_is_dead_ahead)
{
	set_opponent(&sen_c, true);
	set_opponent(&sen_l, true);
	attack();
	assert_speeds(200, 200);
}
#endif

/* --- Edge detection in attack --- */

ZTEST(combat, test_attack_left_edge_triggers_backoff)
{
	/* Left edge detected -> backoff should engage (motors reverse) */
	set_opponent(&sen_fl, true);
	set_opponent(&sen_fr, true);
	adc_emul_const_value_set(adc_dev, 1, 500); /* left line sensor = edge */

	attack();

	/* After backoff, motors should have been driven (reverse then forward) */
	/* Just verify it doesn't crash and motors are in some state */
	int left_dir = gpio_emul_output_get(motor_left_dir.port, motor_left_dir.pin);
	/* backoff ends with forward drive */
	zassert_equal(left_dir, 0, "After backoff: should end moving forward");
}

ZTEST(combat, test_attack_right_edge_triggers_backoff)
{
	set_opponent(&sen_fl, true);
	adc_emul_const_value_set(adc_dev, 0, 500); /* right line sensor = edge */

	attack();
	/* Should not crash */
}

ZTEST(combat, test_attack_both_edges)
{
	adc_emul_const_value_set(adc_dev, 0, 500);
	adc_emul_const_value_set(adc_dev, 1, 500);

	attack();
	/* Both edges: backoff right, should not crash */
}

/* --- Backoff tests --- */

ZTEST(combat, test_backoff_left)
{
	backoff(DIR_LEFT);
	/* Should complete without crashing */
	/* Final state: motors driving forward */
	int left_dir = gpio_emul_output_get(motor_left_dir.port, motor_left_dir.pin);
	zassert_equal(left_dir, 0, "Backoff left should end forward");
}

ZTEST(combat, test_backoff_right)
{
	backoff(DIR_RIGHT);
	int left_dir = gpio_emul_output_get(motor_left_dir.port, motor_left_dir.pin);
	zassert_equal(left_dir, 0, "Backoff right should end forward");
}

/* --- Count reset --- */

ZTEST(combat, test_count_reset)
{
	/* Attack with all sensors multiple times to increment count */
	set_opponent(&sen_fl, true);
	set_opponent(&sen_fr, true);
	set_opponent(&sen_l, true);
	set_opponent(&sen_r, true);

	attack();
	attack();
	attack();

	/* Reset count */
	combat_reset_count();

	/* Next attack should use base max_speed (not max_speed + count) */
	attack();
	/* Should not crash */
}
