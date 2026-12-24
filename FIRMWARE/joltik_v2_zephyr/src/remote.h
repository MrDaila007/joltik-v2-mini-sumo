#ifndef JOLTIK_REMOTE_H
#define JOLTIK_REMOTE_H

#include <stdint.h>
#include <zephyr/sys/util.h>

#include "rc5.h"

/* Start requests that move at once; a button / KEY3 start has none set */
#define EVENT_START  BIT(0) /* IR */
#define EVENT_MODULE BIT(1) /* level-driven start module */

#define BENCH_COUNTDOWN_S 5

enum remote_action {
	REMOTE_IGNORE,
	REMOTE_START,
	REMOTE_STOP,
	REMOTE_TACTIC,
};

/* Forget a learned address */
void remote_reset(void);
/* Address filter (CONFIG_JOLTIK_RC5_ADDRESS) and command mapping */
enum remote_action remote_decode(const struct rc5_message *msg);
int start_countdown_s(uint32_t events);

#endif
