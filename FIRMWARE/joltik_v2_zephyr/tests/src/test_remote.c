/* Start module protocol, start/stop delivery and countdown policy. */
#include <zephyr/ztest.h>
#include <zephyr/drivers/gpio/gpio_emul.h>
#include "motors.h"
#include "remote.h"
#include "settings.h"
#include "rc5.h"

#define COMP RC5_ADDR_COMP
#define PROG RC5_ADDR_PROG

static enum remote_action press(uint8_t address, uint8_t command)
{
	struct rc5_message msg = {.address = address, .command = command};

	return remote_decode(&msg);
}

static void remote_before(void *fixture)
{
	ARG_UNUSED(fixture);
	remote_reset();
	motors_stop_clear();
	rc5_test_reset();
}

/* Receiver edges for one NEC frame */
static void send_nec(uint8_t address, uint8_t command)
{
	uint32_t bits = address | (uint32_t)(uint8_t)~address << 8 |
			(uint32_t)command << 16 |
			(uint32_t)(uint8_t)~command << 24;

	rc5_test_edge(true, 40000);
	rc5_test_edge(false, 9000);
	rc5_test_edge(true, 4500);
	for (int i = 0; i < 32; i++) {
		rc5_test_edge(false, 560);
		rc5_test_edge(true, bits & BIT(i) ? 1690 : 560);
	}
	rc5_test_edge(false, 560);
}

/* Receiver edges for one RC5 frame: a 1 is space then mark */
static void send_rc5(uint8_t toggle, uint8_t address, uint8_t command)
{
	uint16_t frame = 0x3000 | toggle << 11 | address << 6 | command;
	bool level[28];
	int last = 1;

	for (int i = 0; i < 14; i++) {
		bool one = frame & BIT(13 - i);

		level[2 * i] = !one;
		level[2 * i + 1] = one;
	}
	rc5_test_edge(true, 90000);
	for (int i = 2; i < 28; i++) {
		if (level[i] != level[i - 1]) {
			rc5_test_edge(level[i], (i - last) * 889);
			last = i;
		}
	}
	if (level[27]) {
		rc5_test_edge(false, (28 - last) * 889);
	}
}

/* Exactly one frame must be queued */
static struct rc5_message received(void)
{
	struct rc5_message msg, extra;

	zassert_true(rc5_get_message(&msg, 0), "no frame");
	zassert_false(rc5_get_message(&extra, 0), "second frame");
	return msg;
}

ZTEST_SUITE(remote, NULL, NULL, remote_before, NULL, NULL);

ZTEST(remote, test_default_stop_command)
{
	zassert_equal(remote_stop_cmd(), 0x04);
	zassert_equal(press(COMP, 0x05), REMOTE_START);
	zassert_equal(press(COMP, 0x04), REMOTE_STOP);

	remote_set_stop_cmd(0xFF); /* erased storage */
	zassert_equal(remote_stop_cmd(), 0x04);
	remote_set_stop_cmd(0x11); /* odd: never programmed */
	zassert_equal(remote_stop_cmd(), 0x04);
	remote_set_stop_cmd(0x20);
	zassert_equal(remote_stop_cmd(), 0x20);
}

ZTEST(remote, test_programming)
{
	zassert_false(remote_take_programmed());
	zassert_equal(press(PROG, 0x2B), REMOTE_PROGRAM);
	zassert_equal(remote_stop_cmd(), 0x2A);
	zassert_true(remote_take_programmed());
	zassert_false(remote_take_programmed());
	zassert_equal(press(COMP, 0x05), REMOTE_IGNORE, "old start");
	zassert_equal(press(COMP, 0x2B), REMOTE_START, "start = stop + 1");
	zassert_equal(press(COMP, 0x2A), REMOTE_STOP);
}

ZTEST(remote, test_other_addresses_and_commands_ignored)
{
	for (uint8_t address = 0; address < 32; address++) {
		if (address == COMP || address == PROG) {
			continue;
		}
		zassert_equal(press(address, 0x05), REMOTE_IGNORE);
		zassert_equal(press(address, 0x04), REMOTE_IGNORE);
	}
	zassert_equal(press(COMP, 0x06), REMOTE_IGNORE);
	zassert_false(remote_stopped());
}

ZTEST(remote, test_start_accepted_once_until_programmed)
{
	remote_apply(press(COMP, 0x05));
	start_events_drop(); /* dropped, not accepted: a new press still works */
	remote_apply(press(COMP, 0x05));
	zassert_equal(start_events_take(), EVENT_START);
	/* stopped by the button: a held or repeated START does not re-arm */
	zassert_equal(press(COMP, 0x05), REMOTE_IGNORE);
	remote_apply(press(PROG, 0x04));
	zassert_equal(press(COMP, 0x05), REMOTE_START);
}

ZTEST(remote, test_stop_is_final_until_reset)
{
	remote_apply(press(COMP, 0x04));
	zassert_true(remote_stopped());
	zassert_true(motors_stop_requested());
	zassert_equal(press(COMP, 0x05), REMOTE_IGNORE);
	zassert_equal(press(PROG, 0x20), REMOTE_IGNORE);
	zassert_equal(remote_stop_cmd(), 0x04);
	remote_reset(); /* power cycle */
	zassert_equal(press(COMP, 0x05), REMOTE_START);
}

ZTEST(remote, test_stop_command_is_stored)
{
	zassert_ok(app_settings_init());
	g_settings.stop_cmd = 0x2A;
	zassert_ok(app_settings_save_stop_cmd());
	g_settings.stop_cmd = 0;
	zassert_ok(app_settings_init());
	zassert_equal(g_settings.stop_cmd, 0x2A);
	g_settings.stop_cmd = DEFAULT_STOP_CMD;
	zassert_ok(app_settings_save_stop_cmd());
}

ZTEST(remote, test_stop_during_start_acceptance_stays_latched)
{
	const struct device *gpio = DEVICE_DT_GET(DT_NODELABEL(gpio0));

	zassert_ok(motors_init());

	/* IR start accepted, then STOP */
	remote_apply(REMOTE_START);
	zassert_equal(start_events_take(), EVENT_START);
	remote_apply(REMOTE_STOP);
	motors_enable(true);
	zassert_true(motors_stop_requested());
	zassert_equal(gpio_emul_output_get(gpio, 27), 0);

	/* STOP before the start is sampled: nothing left to accept */
	motors_stop_clear();
	remote_apply(REMOTE_START);
	remote_apply(REMOTE_STOP);
	zassert_equal(start_events_take(), 0);

	/* wired start accepted, then the module drops */
	motors_stop_clear();
	start_module_edge(1);
	zassert_equal(start_events_take(), EVENT_MODULE);
	start_module_edge(-1);
	motors_enable(true);
	zassert_equal(gpio_emul_output_get(gpio, 27), 0);
}

ZTEST(remote, test_stop_cuts_enable_during_sleep)
{
	const struct device *gpio = DEVICE_DT_GET(DT_NODELABEL(gpio0));

	zassert_ok(motors_init());
	motors_enable(true);
	zassert_equal(gpio_emul_output_get(gpio, 27), 1);
	remote_apply(REMOTE_STOP);
	motors_sleep(1);
	zassert_equal(gpio_emul_output_get(gpio, 27), 0);
}

ZTEST(remote, test_countdown_policy)
{
	zassert_equal(start_countdown_s(EVENT_START), 0, "IR start moves at once");
	zassert_equal(start_countdown_s(EVENT_MODULE), 0);
	zassert_equal(start_countdown_s(0), 5, "button / KEY3 counts down");
}

ZTEST(remote, test_rc5_and_nec_are_told_apart)
{
	struct rc5_message msg;

	send_rc5(1, COMP, 0x05);
	msg = received();
	zassert_false(msg.nec);
	zassert_equal(msg.address, COMP);
	zassert_equal(msg.command, 0x05);
	zassert_equal(msg.toggle, 1);

	send_nec(0x00, 0x45);
	msg = received();
	zassert_true(msg.nec);
	zassert_equal(msg.address, 0x00);
	zassert_equal(msg.command, 0x45);

	/* NEC bytes that look like a start / stop never come out as RC5 */
	for (int command = 0; command < 256; command++) {
		send_nec(COMP, command);
		msg = received();
		zassert_true(msg.nec);
	}
	send_rc5(0, COMP, 0x04);
	zassert_false(received().nec, "RC5 again right after NEC");
}

ZTEST(remote, test_nec_without_leader_gives_no_rc5_frame)
{
	struct rc5_message msg;

	for (int i = 0; i < 64; i++) {
		rc5_test_edge(false, 560);
		rc5_test_edge(true, i % 3 ? 1690 : 560);
	}
	zassert_false(rc5_get_message(&msg, 0));
}

ZTEST(remote, test_nec_repeat_ignored)
{
	struct rc5_message msg;

	rc5_test_edge(true, 40000);
	rc5_test_edge(false, 9000);
	rc5_test_edge(true, 2250);
	rc5_test_edge(false, 560);
	zassert_false(rc5_get_message(&msg, 0));
}

ZTEST(remote, test_nec_selects_tactic_only_while_waiting)
{
	static const uint8_t keys[] = {0x45, 0x46, 0x47, 0x44};
	struct rc5_message msg = {.nec = true, .command = 0x45};

	zassert_equal(remote_decode(&msg), REMOTE_IGNORE, "not waiting");

	remote_set_waiting(true);
	for (int i = 0; i < 4; i++) {
		send_nec(0x00, keys[i]);
		msg = received();
		zassert_equal(remote_decode(&msg), REMOTE_TACTIC);
		remote_apply(REMOTE_TACTIC);
		zassert_equal(remote_take_tactic(), i);
		zassert_equal(remote_take_tactic(), -1);
	}
	/* never a start or a stop, whatever the code */
	for (int command = 0; command < 256; command++) {
		msg.command = command;
		remote_apply(remote_decode(&msg));
	}
	zassert_equal(start_events_take(), 0);
	zassert_false(motors_stop_requested());
	zassert_false(remote_stopped());

	/* IR start accepted: ignored until reprogrammed or power cycled */
	remote_apply(press(COMP, 0x05));
	zassert_equal(start_events_take(), EVENT_START);
	msg.command = 0x45;
	zassert_equal(remote_decode(&msg), REMOTE_IGNORE);

	remote_reset();
	remote_set_waiting(true);
	remote_apply(press(COMP, 0x04));
	zassert_equal(remote_decode(&msg), REMOTE_IGNORE, "stopped");
}
