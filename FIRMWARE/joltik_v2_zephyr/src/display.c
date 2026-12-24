#include <zephyr/kernel.h>
#include <zephyr/device.h>
#include <zephyr/display/cfb.h>
#include <zephyr/logging/log.h>
#include <stdio.h>

#include "display.h"

LOG_MODULE_REGISTER(display, LOG_LEVEL_INF);

static const struct device *disp_dev;
static uint8_t shown_tactic;
static const char *shown_state;

/* 128x32 with the 10x16 font: two lines of 12 characters */
static void display_work_handler(struct k_work *work)
{
	char line[13];

	cfb_framebuffer_clear(disp_dev, false);
	snprintf(line, sizeof(line), "TACTIC %u", shown_tactic + 1);
	cfb_print(disp_dev, line, 0, 0);
	cfb_print(disp_dev, shown_state, 0, 16);
	cfb_framebuffer_finalize(disp_dev);
}

static K_WORK_DEFINE(display_work, display_work_handler);

int display_init(void)
{
	disp_dev = DEVICE_DT_GET_OR_NULL(DT_NODELABEL(ssd1306));
	if (!disp_dev || !device_is_ready(disp_dev)) {
		LOG_WRN("Display not available");
		disp_dev = NULL;
		return -ENODEV;
	}

	if (cfb_framebuffer_init(disp_dev)) {
		LOG_ERR("CFB init failed");
		disp_dev = NULL;
		return -EIO;
	}

	display_blanking_off(disp_dev);
	LOG_INF("Display initialized");
	return 0;
}

void display_show(uint8_t tactic, const char *state)
{
	/* Submit only on change: the caller polls every 20 ms */
	if (!disp_dev || (tactic == shown_tactic && state == shown_state)) {
		return;
	}
	shown_tactic = tactic;
	shown_state = state;
	k_work_submit(&display_work);
}
