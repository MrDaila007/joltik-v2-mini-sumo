#ifndef JOLTIK_REMOTE_H
#define JOLTIK_REMOTE_H

#include <stdbool.h>
#include <stdint.h>
#include <zephyr/sys/util.h>

#include "rc5.h"

/*
 * Onboard receiver for the robot-sumo start module remote
 * (startmodule.com, github.com/p1rse/robot-sumo-start-module):
 * address 0x0B programs stop_cmd = command & 0xFE; on address 0x07
 * stop_cmd + 1 starts and stop_cmd stops until power cycle.
 * A second, NEC remote only selects the tactic before the start.
 */
#define RC5_ADDR_COMP    0x07
#define RC5_ADDR_PROG    0x0B
#define DEFAULT_STOP_CMD 0x04
/* Programming needs two equal frames this close (remote repeat: 114 ms) */
#define PROG_REPEAT_MS   250

/* Start requests that move at once; a button / KEY3 start has none set */
#define EVENT_START  BIT(0) /* IR */
#define EVENT_MODULE BIT(1) /* level-driven start module */

#define BENCH_COUNTDOWN_S 5

enum remote_action {
	REMOTE_IGNORE,
	REMOTE_PROGRAM,
	REMOTE_START,
	REMOTE_STOP,
	REMOTE_TACTIC, /* NEC, only while waiting before the start */
};

/* Power-on state: not stopped, default stop_cmd, no pending start */
void remote_reset(void);
/* From storage; an invalid value selects DEFAULT_STOP_CMD */
void remote_set_stop_cmd(uint8_t cmd);
uint8_t remote_stop_cmd(void);
/* The referee STOP was received: no start of any kind until power cycle */
bool remote_stopped(void);
/* True once per programming frame(s): store stop_cmd and flash */
bool remote_take_programmed(void);
/* NEC tactic selection is accepted only while waiting */
void remote_set_waiting(bool on);
/* Tactic picked on the NEC remote since the last call, or -1 */
int remote_take_tactic(void);
enum remote_action remote_decode(const struct rc5_message *msg);
int start_countdown_s(uint32_t events);

/*
 * Start / stop delivery. The waiting loop calls motors_stop_clear() first and
 * then samples the start; nothing clears the latch after a start is accepted.
 */
/* IR thread: post a start, or (stop, programming) cancel it and latch a stop */
void remote_apply(enum remote_action action);
/* Level module edge from start_module_poll(); ISR safe */
void start_module_edge(int edge);
/* Accept pending EVENT_* starts; a further IR START is then ignored */
uint32_t start_events_take(void);
/* Discard requests made before the wait */
void start_events_drop(void);

#endif
