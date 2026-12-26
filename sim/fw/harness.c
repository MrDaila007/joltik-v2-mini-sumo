/*
 * Runs the real combat.c, tactics.c and the main.c combat loop on a PC.
 * The firmware blocks inside its functions, so it lives in its own context:
 * every sleep and every loop pass returns to the simulator once the time slice
 * is used up. settings.inc and main_loop.inc are cut out of settings.c / main.c
 * by sumo/firmware.py, so there is no copy to keep in step.
 */
#include <ucontext.h>
#include "combat.c"
#include "tactics.c"

#define DEFAULT_STOP_CMD 4
#include "settings.inc"

static ucontext_t host, fw;
static char stack[256 * 1024];
static int64_t now_us, slice_end;
static int loop_us, tactic, sensors, state;
static int out[2];

enum { S_FL = 1, S_FR = 2, S_C = 4, S_L = 8, S_R = 16, S_LINE_L = 32, S_LINE_R = 64 };

static void spend(int64_t us)
{
	now_us += us;
	while (now_us >= slice_end) {
		swapcontext(&fw, &host);
	}
}

int64_t k_uptime_get(void) { return now_us / 1000; }
void motors_sleep(int32_t ms) { spend((int64_t)ms * 1000); }
void drive(int left, int right) { out[0] = left; out[1] = right; }
void motors_stop(void) { drive(0, 0); }
void led_set_state(enum robot_state s) { state = s; }

bool sensor_fl(void) { return sensors & S_FL; }
bool sensor_fr(void) { return sensors & S_FR; }
bool sensor_c(void) { return sensors & S_C; }
bool sensor_l(void) { return sensors & S_L; }
bool sensor_r(void) { return sensors & S_R; }
bool sensor_front(void) { return (sensor_fl() && sensor_fr()) || sensor_c(); }
bool opponent_detected(void) { return sensors & (S_FL | S_FR | S_C | S_L | S_R); }
/* true = black = on the ring */
bool line_on_ring_left(void) { return sensors & S_LINE_L; }
bool line_on_ring_right(void) { return sensors & S_LINE_R; }

static void firmware(void)
{
	tactics_execute(tactic);
	while (1) {
		spend(loop_us);
#include "main_loop.inc"
	}
}

void fw_reset(int tactic_id, int loop_period_us)
{
	count = 0;
	search_dir = DIR_LEFT;
	now_us = slice_end = 0;
	tactic = tactic_id;
	loop_us = loop_period_us;
	drive(0, 0);
	getcontext(&fw);
	fw.uc_stack.ss_sp = stack;
	fw.uc_stack.ss_size = sizeof(stack);
	fw.uc_link = &host;
	makecontext(&fw, firmware, 0);
}

/* Run for `us` with these sensor readings; motors[0..1] = last drive() call */
int fw_run(int us, int sensor_bits, int *motors)
{
	sensors = sensor_bits;
	slice_end += us;
	if (now_us < slice_end) {
		swapcontext(&host, &fw);
	}
	motors[0] = out[0];
	motors[1] = out[1];
	return state;
}
