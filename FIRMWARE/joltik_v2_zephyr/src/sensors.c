#include <zephyr/kernel.h>
#include <zephyr/drivers/gpio.h>
#include <zephyr/drivers/adc.h>
#include <zephyr/logging/log.h>

#include "sensors.h"

LOG_MODULE_REGISTER(sensors, LOG_LEVEL_INF);

#define ZEPHYR_USER_NODE DT_PATH(zephyr_user)

/* Opponent sensors (active-low handled by DT flags) */
static const struct gpio_dt_spec sen_fl =
	GPIO_DT_SPEC_GET(ZEPHYR_USER_NODE, sensor_fl_gpios);
static const struct gpio_dt_spec sen_fr =
	GPIO_DT_SPEC_GET(ZEPHYR_USER_NODE, sensor_fr_gpios);
static const struct gpio_dt_spec sen_l =
	GPIO_DT_SPEC_GET(ZEPHYR_USER_NODE, sensor_l_gpios);
static const struct gpio_dt_spec sen_r =
	GPIO_DT_SPEC_GET(ZEPHYR_USER_NODE, sensor_r_gpios);

/* GP4 START net: KEY3 / start module */
static const struct gpio_dt_spec start_in =
	GPIO_DT_SPEC_GET(ZEPHYR_USER_NODE, start_gpios);
static bool start_was_active;
#define START_DEBOUNCE_MS 20
static bool module_level; /* debounced */
static int64_t module_since; /* last poll that agreed with module_level */
static bool start_active(void);

BUILD_ASSERT(!IS_ENABLED(CONFIG_JOLTIK_START_POLARITY_UNSET),
	     "Level start module: set CONFIG_JOLTIK_START_ACTIVE_LOW=y (preferred) "
	     "or CONFIG_JOLTIK_START_ACTIVE_HIGH=y");

/* GP9 front-centre sensor; devicetree and Kconfig must agree */
BUILD_ASSERT(DT_NODE_HAS_PROP(ZEPHYR_USER_NODE, sensor_c_gpios) ==
	     IS_ENABLED(CONFIG_JOLTIK_GP9_CENTRE_SENSOR) &&
	     DT_NODE_EXISTS(DT_NODELABEL(servo_ch)) ==
	     IS_ENABLED(CONFIG_JOLTIK_GP9_SERVO),
	     "GP9: pass gp9_centre_sensor.overlay and .conf together");
#ifdef CONFIG_JOLTIK_GP9_CENTRE_SENSOR
static const struct gpio_dt_spec sen_c =
	GPIO_DT_SPEC_GET(ZEPHYR_USER_NODE, sensor_c_gpios);
#endif

/* Line sensors (ADC) */
static const struct adc_dt_spec line_right_adc =
	ADC_DT_SPEC_GET_BY_IDX(ZEPHYR_USER_NODE, 0);
static const struct adc_dt_spec line_left_adc =
	ADC_DT_SPEC_GET_BY_IDX(ZEPHYR_USER_NODE, 1);

/* ADC buffers */
static int16_t adc_buf;
static struct adc_sequence adc_seq = {
	.buffer = &adc_buf,
	.buffer_size = sizeof(adc_buf),
};

/* Line threshold: Arduino 500/1024 ≈ Zephyr 2000/4096 */
static uint16_t line_threshold = 2000;

int sensors_init(void)
{
	int ret;
	const struct gpio_dt_spec *opponent_pins[] = {
		&sen_fl, &sen_fr, &sen_l, &sen_r
	};

	for (int i = 0; i < 4; i++) {
		if (!gpio_is_ready_dt(opponent_pins[i])) {
			LOG_ERR("Opponent sensor GPIO %d not ready", i);
			return -ENODEV;
		}
		ret = gpio_pin_configure_dt(opponent_pins[i], GPIO_INPUT);
		if (ret < 0) {
			return ret;
		}
	}

#ifdef CONFIG_JOLTIK_GP9_CENTRE_SENSOR
	if (!gpio_is_ready_dt(&sen_c)) {
		LOG_ERR("Centre sensor GPIO not ready");
		return -ENODEV;
	}
	ret = gpio_pin_configure_dt(&sen_c, GPIO_INPUT);
	if (ret < 0) {
		return ret;
	}
#endif

	if (!gpio_is_ready_dt(&start_in)) {
		LOG_ERR("Start GPIO not ready");
		return -ENODEV;
	}
	ret = gpio_pin_configure_dt(&start_in, GPIO_INPUT |
		(IS_ENABLED(CONFIG_JOLTIK_START_ACTIVE_LOW) ? GPIO_PULL_UP :
							      GPIO_PULL_DOWN));
	if (ret < 0) {
		return ret;
	}
	/* A level already active at boot is not a start */
	module_level = start_active();

	/* ADC setup */
	if (!adc_is_ready_dt(&line_right_adc) ||
	    !adc_is_ready_dt(&line_left_adc)) {
		LOG_ERR("ADC not ready");
		return -ENODEV;
	}

	ret = adc_channel_setup_dt(&line_right_adc);
	if (ret < 0) {
		LOG_ERR("ADC ch right setup failed: %d", ret);
		return ret;
	}

	ret = adc_channel_setup_dt(&line_left_adc);
	if (ret < 0) {
		LOG_ERR("ADC ch left setup failed: %d", ret);
		return ret;
	}

	LOG_INF("Sensors initialized (threshold=%u)", line_threshold);
	return 0;
}

/* Opponent sensors: gpio_pin_get_dt returns 1 when active (handles active-low flag) */
bool sensor_fl(void)
{
	return gpio_pin_get_dt(&sen_fl) > 0;
}

bool sensor_fr(void)
{
	return gpio_pin_get_dt(&sen_fr) > 0;
}

bool sensor_l(void)
{
	return gpio_pin_get_dt(&sen_l) > 0;
}

bool sensor_r(void)
{
	return gpio_pin_get_dt(&sen_r) > 0;
}

bool sensor_c(void)
{
#ifdef CONFIG_JOLTIK_GP9_CENTRE_SENSOR
	return gpio_pin_get_dt(&sen_c) > 0;
#else
	return false;
#endif
}

/* Opponent dead ahead: both front sensors, or the centre sensor */
bool sensor_front(void)
{
	return (sensor_fl() && sensor_fr()) || sensor_c();
}

bool opponent_detected(void)
{
	return sensor_fl() || sensor_fr() || sensor_c() || sensor_l() ||
	       sensor_r();
}

static bool start_active(void)
{
	int level = gpio_pin_get_dt(&start_in);

	return level == (IS_ENABLED(CONFIG_JOLTIK_START_ACTIVE_LOW) ? 0 : 1);
}

void start_arm(void)
{
	start_was_active = start_active();
}

bool start_triggered(void)
{
	bool now = start_active();
	bool edge = now && !start_was_active;

	start_was_active = now;
	/* KEY3 is a bench start; a match build ignores it */
	return IS_ENABLED(CONFIG_JOLTIK_BENCH) && edge;
}

int start_module_poll(int64_t now)
{
	if (IS_ENABLED(CONFIG_JOLTIK_START_MODULE_LEVEL) &&
	    now < START_BOOT_SETTLE_MS) {
		module_level = start_active();
	}
	if (!IS_ENABLED(CONFIG_JOLTIK_START_MODULE_LEVEL) ||
	    start_active() == module_level) {
		module_since = now;
		return 0;
	}
	if (now - module_since < START_DEBOUNCE_MS) {
		return 0;
	}
	module_level = !module_level;
	return module_level ? 1 : -1;
}

bool start_module_active(void)
{
	return module_level;
}

/* Line sensors: read ADC value */
static int adc_read_channel(const struct adc_dt_spec *spec)
{
	int ret;

	adc_sequence_init_dt(spec, &adc_seq);
	ret = adc_read_dt(spec, &adc_seq);
	if (ret < 0) {
		LOG_ERR("ADC read failed: %d", ret);
		return 0;
	}

	int32_t val = adc_buf;
	ret = adc_raw_to_millivolts_dt(spec, &val);
	/* Return raw value if millivolt conversion not supported */
	if (ret < 0) {
		return adc_buf;
	}

	return adc_buf;
}

int line_read_left(void)
{
	return adc_read_channel(&line_left_adc);
}

int line_read_right(void)
{
	return adc_read_channel(&line_right_adc);
}

bool line_on_ring_left(void)
{
	return line_read_left() > line_threshold;
}

bool line_on_ring_right(void)
{
	return line_read_right() > line_threshold;
}

uint16_t line_get_threshold(void)
{
	return line_threshold;
}

void line_set_threshold(uint16_t threshold)
{
	line_threshold = threshold;
}
