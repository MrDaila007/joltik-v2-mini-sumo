/* RC5 address filter, start/stop mapping and countdown policy. */
#include <zephyr/ztest.h>
#include "remote.h"

#define START CONFIG_JOLTIK_RC5_CMD_START
#define STOP  CONFIG_JOLTIK_RC5_CMD_STOP

static enum remote_action decode(uint8_t address, uint8_t command)
{
	struct rc5_message msg = {.address = address, .command = command};

	return remote_decode(&msg);
}

static void remote_before(void *fixture)
{
	ARG_UNUSED(fixture);
	remote_reset();
}

ZTEST_SUITE(remote, NULL, NULL, remote_before, NULL, NULL);

ZTEST(remote, test_address_filter)
{
	/* learn mode latches the first address; a fixed one is used as set */
	int own = CONFIG_JOLTIK_RC5_ADDRESS < 0 ? 7 : CONFIG_JOLTIK_RC5_ADDRESS;
	int other = (own + 1) % 32;

	zassert_equal(decode(own, START), REMOTE_START);
	zassert_equal(decode(other, START), REMOTE_IGNORE);
	zassert_equal(decode(other, STOP), REMOTE_IGNORE);
	zassert_equal(decode(own, STOP), REMOTE_STOP);
}

ZTEST(remote, test_first_frame_fixes_address)
{
	if (CONFIG_JOLTIK_RC5_ADDRESS < 0) {
		zassert_equal(decode(3, 40), REMOTE_IGNORE); /* any command latches */
		zassert_equal(decode(0, STOP), REMOTE_IGNORE);
		zassert_equal(decode(3, STOP), REMOTE_STOP);
	} else {
		zassert_equal(decode((CONFIG_JOLTIK_RC5_ADDRESS + 1) % 32, STOP),
			      REMOTE_IGNORE);
	}
}

ZTEST(remote, test_start_and_stop_are_separate)
{
	int own = CONFIG_JOLTIK_RC5_ADDRESS < 0 ? 0 : CONFIG_JOLTIK_RC5_ADDRESS;

	/* no toggle: a repeated command keeps its meaning */
	for (int i = 0; i < 3; i++) {
		zassert_equal(decode(own, START), REMOTE_START);
	}
	for (int i = 0; i < 3; i++) {
		zassert_equal(decode(own, STOP), REMOTE_STOP);
	}
	zassert_equal(decode(own, RC5_CMD_TACTIC_1), REMOTE_TACTIC);
	zassert_equal(decode(own, RC5_CMD_TACTIC_4), REMOTE_TACTIC);
	zassert_equal(decode(own, 0), REMOTE_IGNORE);
}

ZTEST(remote, test_countdown_policy)
{
	zassert_equal(start_countdown_s(EVENT_START), 0, "IR start moves at once");
	zassert_equal(start_countdown_s(EVENT_MODULE), 0);
	zassert_equal(start_countdown_s(0), 5, "button / KEY3 counts down");
}
