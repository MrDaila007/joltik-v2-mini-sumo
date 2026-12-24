/*
 * Joltik V2 Mini Sumo Competition Firmware - Zephyr RTOS
 *
 * State machine: WAITING -> countdown -> tactics -> combat loop
 * IR remote handled in dedicated thread via k_msgq.
 *
 * The main thread alone drives the motors and MOTOR_EN; the IR thread and the
 * start-module timer only latch stop requests and post events.
 */

#include <zephyr/kernel.h>
#include <zephyr/logging/log.h>
#include <zephyr/sys/atomic.h>

#include "motors.h"
#include "sensors.h"
#include "led.h"
#include "servo.h"
#include "combat.h"
#include "tactics.h"
#include "button.h"
#include "rc5.h"
#include "remote.h"
#include "settings.h"

LOG_MODULE_REGISTER(main, LOG_LEVEL_INF);

/* Shared state between main thread, IR thread, and button */
static atomic_t current_tactic = ATOMIC_INIT(0);
static atomic_t tactic_ack = ATOMIC_INIT(0);
static K_EVENT_DEFINE(start_event);

/* EVENT_* that started the current run; 0 = button / KEY3 */
static uint32_t start_events;

/* Level-driven start module, polled from the system timer ISR */
static void start_module_tick(struct k_timer *timer)
{
	ARG_UNUSED(timer);

	int edge = start_module_poll(k_uptime_get());

	if (edge > 0) {
		k_event_post(&start_event, EVENT_MODULE);
	} else if (edge < 0) {
		k_event_clear(&start_event, EVENT_MODULE);
		motors_stop_request();
	}
}

static K_TIMER_DEFINE(start_timer, start_module_tick, NULL);

/* IR or start-input start request; consumes it */
static bool start_requested(void)
{
	/* In level mode the input is handled by start_module_tick() */
	bool edge = !IS_ENABLED(CONFIG_JOLTIK_START_MODULE_LEVEL) &&
		    start_triggered();
	uint32_t events = k_event_wait(&start_event, EVENT_START | EVENT_MODULE,
				       false, K_NO_WAIT);

	k_event_clear(&start_event, events);
	start_events = events;
	return edge || events;
}

static void enter_running(void)
{
	motors_stop_clear();
	/* The module may have dropped before the latch was cleared */
	if ((start_events & EVENT_MODULE) && !start_module_active()) {
		motors_stop_request();
	}
}

/* ==================== IR Thread ==================== */
#define IR_STACK_SIZE 1024
/* Above main: the combat loop must not starve the stop command */
#define IR_PRIORITY   -2

static void ir_thread_entry(void *p1, void *p2, void *p3)
{
	ARG_UNUSED(p1);
	ARG_UNUSED(p2);
	ARG_UNUSED(p3);

	struct rc5_message msg;

	LOG_INF("IR thread started");

	while (1) {
		if (!rc5_get_message(&msg, -1)) {
			continue;
		}

		LOG_INF("IR: addr=%u cmd=%u toggle=%u",
			msg.address, msg.command, msg.toggle);

		switch (remote_decode(&msg)) {
		case REMOTE_TACTIC:
			atomic_set(&current_tactic, msg.command - 1);
			atomic_set(&tactic_ack, 1);
			break;
		case REMOTE_START:
			/* Ignored while running: stop_robot() drops it */
			k_event_post(&start_event, EVENT_START);
			break;
		case REMOTE_STOP:
			k_event_clear(&start_event, EVENT_START);
			motors_stop_request();
			break;
		case REMOTE_IGNORE:
			break;
		}
	}
}

K_THREAD_DEFINE(ir_tid, IR_STACK_SIZE, ir_thread_entry,
		NULL, NULL, NULL, IR_PRIORITY, 0, 0);

/* Tactic chosen on the remote: flash it from the main thread */
static void show_remote_tactic(void)
{
	if (atomic_cas(&tactic_ack, 1, 0)) {
		led_set_state(STATE_TACTIC_SELECT);
		k_msleep(100);
		led_set_state(STATE_WAITING);
	}
}

/* ==================== Stop & Tactic Select ==================== */
static void stop_robot(void)
{
	motors_enable(false);
	combat_reset_count();
	LOG_INF("STOPPED");

	/* Drop requests from before the stop */
	start_events = 0;
	k_event_clear(&start_event, EVENT_START | EVENT_MODULE);
	start_arm();

	/* Blink white, wait for restart */
	while (1) {
		enum button_event evt = button_poll();

		if (evt == BTN_SINGLE) {
			break;
		}
		if (evt == BTN_DOUBLE) {
			uint8_t t = (atomic_get(&current_tactic) + 1) % TACTIC_COUNT;
			atomic_set(&current_tactic, t);
			g_settings.current_tactic = t;
			LOG_INF("Tactic: %u", t);

			for (uint8_t i = 0; i <= t; i++) {
				led_set_state(STATE_TACTIC_SELECT);
				k_msleep(150);
				led_off();
				k_msleep(150);
			}
			continue;
		}

		/* Check for IR or start-input start */
		if (start_requested()) {
			break;
		}

		show_remote_tactic();

		/* Non-blocking blink: the start input needs frequent polling */
		if ((k_uptime_get() / 500) % 2) {
			led_off();
		} else {
			led_set_state(STATE_WAITING);
		}
		k_msleep(20);
	}

	enter_running();
}

/*
 * 5 s countdown for button / KEY3 starts only (IR and start module move at
 * once), then enable the drivers unless stopped meanwhile.
 */
static void countdown(void)
{
	for (int i = start_countdown_s(start_events);
	     i > 0 && !motors_stop_requested(); i--) {
		LOG_INF("Countdown: %d", i);
		if (i % 2) {
			led_set_state(STATE_COUNTDOWN);
		} else {
			led_off();
		}
		motors_sleep(1000);
	}
	/* Refused while a stop is latched */
	motors_enable(true);
}

/* ==================== Main ==================== */
int main(void)
{
	int ret;

	LOG_INF("Joltik V2 Mini Sumo - Zephyr RTOS");

	/* Initialize all subsystems */
	ret = motors_init();
	if (ret) {
		LOG_ERR("Motors init failed: %d", ret);
	}

	ret = sensors_init();
	if (ret) {
		LOG_ERR("Sensors init failed: %d", ret);
	}

	ret = led_init();
	if (ret) {
		LOG_ERR("LED init failed: %d", ret);
	}

	/* Servo motion before the start is bench-only */
#if defined(CONFIG_JOLTIK_GP9_SERVO) && defined(CONFIG_JOLTIK_BENCH)
	ret = servo_init();
	if (ret) {
		LOG_ERR("Servo init failed: %d", ret);
	}
#endif

	ret = button_init();
	if (ret) {
		LOG_ERR("Button init failed: %d", ret);
	}

	ret = rc5_init();
	if (ret) {
		LOG_ERR("RC5 init failed: %d", ret);
	}

	ret = app_settings_init();
	if (ret) {
		LOG_ERR("Settings init failed: %d", ret);
	}

	/* Apply loaded settings */
	atomic_set(&current_tactic, g_settings.current_tactic);

	led_set_state(STATE_WAITING);

	if (IS_ENABLED(CONFIG_JOLTIK_START_MODULE_LEVEL)) {
		k_timer_start(&start_timer, K_NO_WAIT, K_MSEC(2));
	}

	LOG_INF("Waiting for start...");

	/* ---- Wait for start (button, IR or start input) ---- */
	start_arm();
	bool started = false;
	while (!started) {
		enum button_event evt = button_poll();

		if (evt == BTN_SINGLE) {
			started = true;
			break;
		}
		if (evt == BTN_DOUBLE) {
			uint8_t t = (atomic_get(&current_tactic) + 1) % TACTIC_COUNT;
			atomic_set(&current_tactic, t);
			g_settings.current_tactic = t;
			LOG_INF("Tactic selected: %u", t);

			for (uint8_t i = 0; i <= t; i++) {
				led_set_state(STATE_TACTIC_SELECT);
				k_msleep(150);
				led_off();
				k_msleep(150);
			}
			led_set_state(STATE_WAITING);
			continue;
		}

		/* Check for IR or start-input start */
		if (start_requested()) {
			started = true;
			break;
		}

		show_remote_tactic();
		k_msleep(50);
	}

	/* ---- Countdown ---- */
	enter_running();
	countdown();
	led_set_state(STATE_SEARCHING);

	/* Execute selected tactic start routine */
	uint8_t tactic = atomic_get(&current_tactic);
	tactics_execute(tactic);

	/* ---- Main combat loop ---- */
	LOG_INF("Combat loop started");

	while (1) {
		/* Button press or a latched stop (IR, module) */
		enum button_event evt = button_poll();
		if (evt == BTN_SINGLE || motors_stop_requested()) {
			stop_robot();
			/* Restart with tactics */
			tactic = atomic_get(&current_tactic);
			countdown();
			tactics_execute(tactic);
			continue;
		}

		/* Check line sensors (always active) */
		bool line_l = line_on_ring_left();
		bool line_r = line_on_ring_right();

		if (!line_l && !line_r) {
			backoff(DIR_RIGHT);
			continue;
		}
		if (!line_l) {
			backoff(DIR_RIGHT);
			continue;
		}
		if (!line_r) {
			backoff(DIR_LEFT);
			continue;
		}

		/* No opponent - search; opponent - attack */
		if (!opponent_detected()) {
			search();
			combat_reset_count();
			LOG_DBG("Searching");
		} else {
			attack();
			LOG_DBG("Attacking");
		}
	}

	return 0;
}
