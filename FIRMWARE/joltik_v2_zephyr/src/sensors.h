#ifndef JOLTIK_SENSORS_H
#define JOLTIK_SENSORS_H

#include <stdbool.h>
#include <stdint.h>

int sensors_init(void);

/* Opponent sensors (active-low: true = opponent detected) */
bool sensor_fl(void);
bool sensor_fr(void);
bool sensor_l(void);
bool sensor_r(void);
bool sensor_c(void); /* false in GP9 servo mode */
bool sensor_front(void);
bool opponent_detected(void);

/*
 * GP4 start input (KEY3), bench builds only: edge only, a level already active
 * at start_arm() is ignored
 */
void start_arm(void);
bool start_triggered(void);

/* Level changes this soon after boot are the module powering up, not a start */
#define START_BOOT_SETTLE_MS 500

/*
 * Level-driven start module (CONFIG_JOLTIK_START_MODULE_LEVEL), debounced.
 * Poll with the uptime in ms: 1 = went active, -1 = went inactive, else 0.
 */
int start_module_poll(int64_t now);
bool start_module_active(void);

/* Line sensors (12-bit ADC) */
int line_read_left(void);
int line_read_right(void);
bool line_on_ring_left(void);
bool line_on_ring_right(void);

/* Get/set line threshold */
uint16_t line_get_threshold(void);
void line_set_threshold(uint16_t threshold);

#endif
