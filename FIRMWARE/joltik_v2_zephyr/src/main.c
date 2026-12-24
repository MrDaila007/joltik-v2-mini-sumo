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
#include "display.h"

LOG_MODULE_REGISTER(main, LOG_LEVEL_INF);

/* Shared state between main thread, IR thread, and button */
static atomic_t current_tactic = ATOMIC_INIT(0);

/* EVENT_* that started the current run; 0 = button / KEY3 */
static uint32_t start_events;

/* Level-driven start module, polled from the system timer ISR */
static void start_module_tick(struct k_timer *timer)
{
	ARG_UNUSED(timer);

	start_module_edge(start_module_poll(k_uptime_get()));
}

static K_TIMER_DEFINE(start_timer, start_module_tick, NULL);

/* IR, module or (bench) KEY3 start request; consumes it */
static bool start_requested(void)
{
	/* In level mode the input is handled by start_module_tick() */
	bool edge = !IS_ENABLED(CONFIG_JOLTIK_START_MODULE_LEVEL) &&
		    start_triggered();

	start_events = start_events_take();
	return edge || start_events;
}

/* ==================== IR Thread ==================== */
#ifdef CONFIG_JOLTIK_IR_REMOTE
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

		LOG_INF("IR: %s addr=0x%02x cmd=0x%02x", msg.nec ? "NEC" : "RC5",
			msg.address, msg.command);

		remote_apply(remote_decode(&msg));
	}
}

K_THREAD_DEFINE(ir_tid, IR_STACK_SIZE, ir_thread_entry,
		NULL, NULL, NULL, IR_PRIORITY, 0, 0);
#endif /* CONFIG_JOLTIK_IR_REMOTE */

/* ==================== Stop & Tactic Select ==================== */
/* LED feedback: period_ms pulses, off_ms dark at the end of each */
struct flash {
	int64_t until;
	uint16_t period_ms, off_ms;
	uint8_t r, g, b;
};

static void flash_start(struct flash *f, int total_ms, int period_ms,
			int off_ms, uint8_t r, uint8_t g, uint8_t b)
{
	*f = (struct flash){k_uptime_get() + total_ms, period_ms, off_ms, r, g, b};
}

/* Tactic number: id + 1 short yellow flashes */
static void select_tactic(uint8_t t, struct flash *f)
{
	atomic_set(&current_tactic, t);
	g_settings.current_tactic = t;
	LOG_INF("Tactic %u", t + 1);
	flash_start(f, (t + 1) * 300, 300, 150, 255, 255, 0);
}

/*
 * First start and every restart. LED feedback runs on deadlines so it never
 * holds up a start or a stop.
 */
static void wait_for_start(bool stopped)
{
	struct flash flash = {0};

	/* Drop requests from before the wait */
	start_events_drop();
	start_events = 0;
	start_arm();
	button_reset();
	remote_set_waiting(true);

	while (1) {
		/* Before sampling: a stop from here on stays latched */
		motors_stop_clear();

		/* The referee STOP is final: blink red until power cycle */
		if (remote_stopped()) {
			display_show(atomic_get(&current_tactic), "REF STOP");
			if ((k_uptime_get() / 250) % 2) {
				led_off();
			} else {
				led_set_state(STATE_BACKOFF);
			}
			k_msleep(20);
			continue;
		}

		/*
		 * Stored here, motors off. Two long cyan flashes confirm it,
		 * fast magenta blinking means the flash write failed.
		 */
		if (remote_take_programmed()) {
			g_settings.stop_cmd = remote_stop_cmd();
			if (app_settings_save_stop_cmd() == 0) {
				flash_start(&flash, 1400, 700, 200, 0, 255, 255);
			} else {
				flash_start(&flash, 2000, 200, 100, 255, 0, 255);
			}
		}

		int picked = remote_take_tactic();

		if (picked >= 0) {
			select_tactic(picked, &flash);
		}

		enum button_event evt = button_poll();

		if (evt == BTN_LONG) {
			break; /* bench start */
		}
		if (evt == BTN_SHORT) {
			select_tactic((atomic_get(&current_tactic) + 1) %
				      TACTIC_COUNT, &flash);
		} else if (start_requested()) {
			break;
		}

		int64_t now = k_uptime_get();

		display_show(atomic_get(&current_tactic),
			     stopped ? "STOPPED" : "WAITING");

		if (now < flash.until) {
			if ((flash.until - now) % flash.period_ms >= flash.off_ms) {
				led_set_color(flash.r, flash.g, flash.b);
			} else {
				led_off();
			}
		} else if (stopped && (now / 500) % 2) {
			led_off();
		} else {
			led_set_state(STATE_WAITING);
		}
		k_msleep(20);
	}
	remote_set_waiting(false);
}

static void stop_robot(void)
{
	motors_enable(false);
	combat_reset_count();
	LOG_INF("STOPPED");
	wait_for_start(true);
}

/*
 * 5 s countdown for button / KEY3 starts only (IR and start module move at
 * once), then enable the drivers. False: a stop aborted the start.
 */
static bool countdown(void)
{
	for (int i = start_countdown_s(start_events);
	     i > 0 && !motors_stop_requested(); i--) {
		LOG_INF("Countdown: %d", i);
		if (i % 2) {
			led_set_state(STATE_COUNTDOWN);
		} else {
			led_off();
		}
		for (int ms = 0; ms < 1000 && !motors_stop_requested(); ms += 10) {
			motors_sleep(10);
			if (button_pressed()) {
				motors_stop_request();
			}
		}
	}
	/* Refused while a stop is latched */
	motors_enable(true);
	return !motors_stop_requested();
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

	/* Optional: a missing OLED only logs a warning */
	(void)display_init();

	ret = button_init();
	if (ret) {
		LOG_ERR("Button init failed: %d", ret);
	}

	ret = app_settings_init();
	if (ret) {
		LOG_ERR("Settings init failed: %d", ret);
	}

	/* Apply loaded settings */
	atomic_set(&current_tactic, g_settings.current_tactic);
	remote_set_stop_cmd(g_settings.stop_cmd);

	/* Receive only now, so loading cannot overwrite a programming frame */
	if (IS_ENABLED(CONFIG_JOLTIK_IR_REMOTE)) {
		ret = rc5_init();
		if (ret) {
			LOG_ERR("RC5 init failed: %d", ret);
		}
	}

	led_set_state(STATE_WAITING);

	if (IS_ENABLED(CONFIG_JOLTIK_START_MODULE_LEVEL)) {
		k_timer_start(&start_timer, K_NO_WAIT, K_MSEC(2));
	}

	LOG_INF("Waiting for start...");

	/* ---- Wait for start (button, IR or start input) ---- */
	wait_for_start(false);

	/* ---- Countdown, then the selected tactic ---- */
	if (countdown()) {
		led_set_state(STATE_SEARCHING);
		tactics_execute(atomic_get(&current_tactic));
	}

	/* ---- Main combat loop ---- */
	LOG_INF("Combat loop started");

	while (1) {
		/* Button press or a latched stop (IR, module) */
		if (button_pressed() || motors_stop_requested()) {
			stop_robot();
			/* Restart with tactics */
			if (countdown()) {
				tactics_execute(atomic_get(&current_tactic));
			}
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
