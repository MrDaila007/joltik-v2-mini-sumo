#include <zephyr/kernel.h>

#include "remote.h"

BUILD_ASSERT(CONFIG_JOLTIK_RC5_CMD_START != CONFIG_JOLTIK_RC5_CMD_STOP &&
	     !IN_RANGE(CONFIG_JOLTIK_RC5_CMD_START, RC5_CMD_TACTIC_1, RC5_CMD_TACTIC_4) &&
	     !IN_RANGE(CONFIG_JOLTIK_RC5_CMD_STOP, RC5_CMD_TACTIC_1, RC5_CMD_TACTIC_4),
	     "RC5 command codes collide");

static int own_address = CONFIG_JOLTIK_RC5_ADDRESS;

void remote_reset(void)
{
	own_address = CONFIG_JOLTIK_RC5_ADDRESS;
}

enum remote_action remote_decode(const struct rc5_message *msg)
{
	if (own_address < 0) {
		own_address = msg->address; /* learn once */
	}
	if (msg->address != own_address) {
		return REMOTE_IGNORE;
	}

	if (msg->command == CONFIG_JOLTIK_RC5_CMD_STOP) {
		return REMOTE_STOP;
	}
	if (msg->command == CONFIG_JOLTIK_RC5_CMD_START) {
		return REMOTE_START;
	}
	if (IN_RANGE(msg->command, RC5_CMD_TACTIC_1, RC5_CMD_TACTIC_4)) {
		return REMOTE_TACTIC;
	}
	return REMOTE_IGNORE;
}

int start_countdown_s(uint32_t events)
{
	return events & (EVENT_START | EVENT_MODULE) ? 0 : BENCH_COUNTDOWN_S;
}
