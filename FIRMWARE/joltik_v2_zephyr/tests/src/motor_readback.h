/*
 * Read back the signed speed the H-bridge sees from the last drive() call:
 * dir=0 -> PWM high drives forward; dir=1 -> PWM low drives reverse.
 */
#include <zephyr/drivers/gpio.h>
#include <zephyr/drivers/gpio/gpio_emul.h>
#include <zephyr/drivers/pwm.h>
#include <zephyr/drivers/pwm/pwm_fake.h>

#define MOTOR_L_CHANNEL 5
#define MOTOR_R_CHANNEL 8

static inline int motor_speed(uint32_t channel, int dir_pin)
{
	const struct device *gpio = DEVICE_DT_GET(DT_NODELABEL(gpio0));
	int i = MIN(fake_pwm_set_cycles_fake.call_count, FFF_ARG_HISTORY_LEN);

	while (i-- > 0) {
		if (fake_pwm_set_cycles_fake.arg1_history[i] != channel) {
			continue;
		}
		uint64_t period = fake_pwm_set_cycles_fake.arg2_history[i];
		uint64_t pulse = fake_pwm_set_cycles_fake.arg3_history[i];
		int duty = (pulse * 255 + period / 2) / period;

		return gpio_emul_output_get(gpio, dir_pin) ? duty - 255 : duty;
	}
	return 1000; /* never driven */
}

#define assert_speeds(l, r)                                                    \
	do {                                                                   \
		zassert_equal(motor_speed(MOTOR_L_CHANNEL, 6), (l), "left %d", \
			      motor_speed(MOTOR_L_CHANNEL, 6));                \
		zassert_equal(motor_speed(MOTOR_R_CHANNEL, 7), (r), "right %d",\
			      motor_speed(MOTOR_R_CHANNEL, 7));                \
	} while (0)
