#include <zephyr/kernel.h>

#include "remote.h"
#include "motors.h"
#include "tactics.h"

/*
 * Generic 17-key NEC remote (HX1838 "car MP3"), ASSUMED codes: check them
 * against the "IR:" log. Address 0x00.
 * 1=45 2=46 3=47 4=44 5=40 6=43 7=07 8=15 9=09 0=19 *=16 #=0D
 * up=18 down=52 left=08 right=5A OK=1C
 */
#define NEC_ADDRESS 0x00
/* Digit keys 1..TACTIC_COUNT */
static const uint8_t nec_tactic_keys[TACTIC_COUNT] = {0x45, 0x46, 0x47, 0x44};

static K_EVENT_DEFINE(start_event);
static atomic_t waiting;
static atomic_t picked_tactic = ATOMIC_INIT(-1);
static uint8_t stop_cmd = DEFAULT_STOP_CMD;
static atomic_t stopped;    /* referee STOP, final */
static atomic_t started;    /* an IR start was accepted */
static atomic_t programmed; /* stop_cmd waits to be stored */
/* Last programming frame: it takes two equal ones */
static int prog_cmd = -1;
static int64_t prog_at;

void remote_reset(void)
{
	stop_cmd = DEFAULT_STOP_CMD;
	prog_cmd = -1;
	atomic_clear(&stopped);
	atomic_clear(&started);
	atomic_clear(&programmed);
	remote_set_waiting(false);
	start_events_drop();
}

void remote_set_stop_cmd(uint8_t cmd)
{
	stop_cmd = (cmd & 1) || cmd > 0x7E ? DEFAULT_STOP_CMD : cmd;
}

uint8_t remote_stop_cmd(void)
{
	return stop_cmd;
}

bool remote_stopped(void)
{
	return atomic_get(&stopped);
}

bool remote_take_programmed(void)
{
	return atomic_cas(&programmed, 1, 0);
}

void remote_set_waiting(bool on)
{
	atomic_set(&waiting, on);
	if (!on) {
		atomic_set(&picked_tactic, -1);
	}
}

int remote_take_tactic(void)
{
	return atomic_set(&picked_tactic, -1);
}

/* Never starts or stops; the rules forbid remote control during a match */
static enum remote_action decode_nec(const struct rc5_message *msg)
{
	if (!atomic_get(&waiting) || atomic_get(&started) || remote_stopped() ||
	    msg->address != NEC_ADDRESS) {
		return REMOTE_IGNORE;
	}
	for (int i = 0; i < TACTIC_COUNT; i++) {
		if (msg->command == nec_tactic_keys[i]) {
			atomic_set(&picked_tactic, i);
			return REMOTE_TACTIC;
		}
	}
	return REMOTE_IGNORE;
}

enum remote_action remote_decode(const struct rc5_message *msg)
{
	if (msg->nec) {
		return decode_nec(msg);
	}
	if (remote_stopped()) {
		return REMOTE_IGNORE;
	}
	/* The module is the only start authority; the onboard receiver stops */
	if (IS_ENABLED(CONFIG_JOLTIK_START_MODULE_LEVEL) &&
	    (msg->address != RC5_ADDR_COMP || msg->command != stop_cmd)) {
		return REMOTE_IGNORE;
	}
	if (msg->address == RC5_ADDR_PROG) {
		/* One corrupted or noise frame must not change stop_cmd */
		int64_t now = k_uptime_get();
		bool repeat = msg->command == prog_cmd &&
			      now - prog_at <= PROG_REPEAT_MS;

		prog_cmd = msg->command;
		prog_at = now;
		if (!repeat) {
			return REMOTE_IGNORE;
		}
		stop_cmd = msg->command & 0xFE;
		atomic_clear(&started);
		atomic_set(&programmed, 1);
		return REMOTE_PROGRAM;
	}
	if (msg->address != RC5_ADDR_COMP) {
		return REMOTE_IGNORE;
	}
	if (msg->command == stop_cmd) {
		atomic_set(&stopped, 1);
		return REMOTE_STOP;
	}
	if (msg->command == stop_cmd + 1 && !atomic_get(&started)) {
		return REMOTE_START;
	}
	return REMOTE_IGNORE;
}

void remote_apply(enum remote_action action)
{
	if (action == REMOTE_START) {
		/* Ignored while running: the waiting loop drops it */
		k_event_post(&start_event, EVENT_START);
	} else if (action == REMOTE_STOP || action == REMOTE_PROGRAM) {
		k_event_clear(&start_event, EVENT_START);
		motors_stop_request();
	}
}

void start_module_edge(int edge)
{
	if (edge > 0) {
		k_event_post(&start_event, EVENT_MODULE);
	} else if (edge < 0) {
		k_event_clear(&start_event, EVENT_MODULE);
		motors_stop_request();
	}
}

void start_events_drop(void)
{
	k_event_clear(&start_event, EVENT_START | EVENT_MODULE);
}

uint32_t start_events_take(void)
{
	uint32_t events = k_event_wait(&start_event, EVENT_START | EVENT_MODULE,
				       false, K_NO_WAIT);

	k_event_clear(&start_event, events);
	if (events & EVENT_START) {
		atomic_set(&started, 1);
	}
	return events;
}

int start_countdown_s(uint32_t events)
{
	return events & (EVENT_START | EVENT_MODULE) ? 0 : BENCH_COUNTDOWN_S;
}
