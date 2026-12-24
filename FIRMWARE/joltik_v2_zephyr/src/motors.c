#include <zephyr/kernel.h>
#include <zephyr/drivers/pwm.h>
#include <zephyr/drivers/gpio.h>
#include <zephyr/logging/log.h>

#include "motors.h"

LOG_MODULE_REGISTER(motors, LOG_LEVEL_INF);

#define ZEPHYR_USER_NODE DT_PATH(zephyr_user)

static const struct pwm_dt_spec motor_left_pwm =
	PWM_DT_SPEC_GET(DT_NODELABEL(motor_l));
static const struct pwm_dt_spec motor_right_pwm =
	PWM_DT_SPEC_GET(DT_NODELABEL(motor_r));

static const struct gpio_dt_spec motor_left_dir =
	GPIO_DT_SPEC_GET(ZEPHYR_USER_NODE, motor_left_dir_gpios);
static const struct gpio_dt_spec motor_right_dir =
	GPIO_DT_SPEC_GET(ZEPHYR_USER_NODE, motor_right_dir_gpios);
/* High = drivers enabled (TA6586 buffer / DRV8874 nSLEEP) */
static const struct gpio_dt_spec motor_en =
	GPIO_DT_SPEC_GET(ZEPHYR_USER_NODE, motor_en_gpios);
static bool ready;
static atomic_t stop_latch;
static K_SEM_DEFINE(stop_sem, 0, 1);
/* Latch and semaphore change together: a stop during a clear is not lost */
static struct k_spinlock stop_lock;

int motors_init(void)
{
	int ret;

	/* First of all: keep the drivers disabled */
	if (!gpio_is_ready_dt(&motor_en)) {
		LOG_ERR("Motor enable GPIO not ready");
		return -ENODEV;
	}
	ret = gpio_pin_configure_dt(&motor_en, GPIO_OUTPUT_INACTIVE);
	if (ret < 0) {
		return ret;
	}
	ready = false;
	motors_stop_clear();

	if (!pwm_is_ready_dt(&motor_left_pwm) ||
	    !pwm_is_ready_dt(&motor_right_pwm)) {
		LOG_ERR("PWM devices not ready");
		return -ENODEV;
	}

	if (!gpio_is_ready_dt(&motor_left_dir) ||
	    !gpio_is_ready_dt(&motor_right_dir)) {
		LOG_ERR("Motor direction GPIO not ready");
		return -ENODEV;
	}

	ret = gpio_pin_configure_dt(&motor_left_dir, GPIO_OUTPUT_INACTIVE);
	if (ret < 0) {
		return ret;
	}

	ret = gpio_pin_configure_dt(&motor_right_dir, GPIO_OUTPUT_INACTIVE);
	if (ret < 0) {
		return ret;
	}

	motors_stop();
	ready = true;
	LOG_INF("Motors initialized");
	return 0;
}

/*
 * With dir=1 the other H-bridge input is high: PWM high = brake, low = reverse,
 * so the duty is inverted. 64-bit: period_ns * 255 overflows 32 bits.
 */
static uint32_t motor_pulse(const struct pwm_dt_spec *pwm, int speed)
{
	uint32_t duty = speed < 0 ? 255 + speed : speed;

	return (uint64_t)pwm->period * duty / 255;
}

void drive(int left, int right)
{
	left = CLAMP(left, -255, 255);
	right = CLAMP(right, -255, 255);

	/* Left motor: direction + PWM duty */
	gpio_pin_set_dt(&motor_left_dir, left < 0 ? 1 : 0);
	pwm_set_pulse_dt(&motor_left_pwm, motor_pulse(&motor_left_pwm, left));

	/* Right motor: direction + PWM duty */
	gpio_pin_set_dt(&motor_right_dir, right < 0 ? 1 : 0);
	pwm_set_pulse_dt(&motor_right_pwm, motor_pulse(&motor_right_pwm, right));
}

void motors_enable(bool on)
{
	if (!on) {
		gpio_pin_set_dt(&motor_en, 0);
		motors_stop();
	} else if (ready && !motors_stop_requested()) {
		motors_stop();
		gpio_pin_set_dt(&motor_en, 1);
		motors_sleep(2); /* DRV8874 nSLEEP wake-up (1 ms) */
	}
}

void motors_stop_request(void)
{
	K_SPINLOCK(&stop_lock) {
		atomic_set(&stop_latch, 1);
		k_sem_give(&stop_sem);
	}
}

void motors_stop_clear(void)
{
	K_SPINLOCK(&stop_lock) {
		atomic_set(&stop_latch, 0);
		k_sem_reset(&stop_sem);
	}
}

bool motors_stop_requested(void)
{
	return atomic_get(&stop_latch);
}

void motors_sleep(int32_t ms)
{
	k_timepoint_t end = sys_timepoint_calc(K_MSEC(ms));

	/* The full time is slept either way: a stop only cuts the drivers */
	if (k_sem_take(&stop_sem, K_MSEC(ms)) == 0) {
		motors_enable(false);
		k_sleep(sys_timepoint_timeout(end));
	}
}

void motors_stop(void)
{
	drive(0, 0);
}
