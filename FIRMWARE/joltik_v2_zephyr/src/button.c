#include <zephyr/kernel.h>
#include <zephyr/input/input.h>
#include <zephyr/logging/log.h>

#include "button.h"

LOG_MODULE_REGISTER(button, LOG_LEVEL_INF);

static atomic_t press_edge;
static volatile bool held;
static volatile uint32_t press_time;
static bool armed; /* a press was seen and has not been reported */

static void button_input_cb(struct input_event *evt, void *user_data)
{
	ARG_UNUSED(user_data);

	if (evt->type != INPUT_EV_KEY) {
		return;
	}
	held = evt->value;
	if (evt->value) {
		press_time = k_uptime_get_32();
		atomic_set(&press_edge, 1);
	}
}

INPUT_CALLBACK_DEFINE(NULL, button_input_cb, NULL);

int button_init(void)
{
	held = false;
	button_reset();
	LOG_INF("Button initialized");
	return 0;
}

void button_reset(void)
{
	atomic_clear(&press_edge);
	armed = false;
}

bool button_pressed(void)
{
	return atomic_cas(&press_edge, 1, 0);
}

enum button_event button_poll(void)
{
	if (button_pressed()) {
		armed = true;
	}
	if (!armed) {
		return BTN_NONE;
	}
	if (!held) {
		armed = false;
		return BTN_SHORT;
	}
	if (k_uptime_get_32() - press_time >= BUTTON_LONG_MS) {
		armed = false;
		/* Holding starts the robot only in a bench build */
		return IS_ENABLED(CONFIG_JOLTIK_BENCH) ? BTN_LONG : BTN_NONE;
	}
	return BTN_NONE;
}
