#ifndef JOLTIK_MOTORS_H
#define JOLTIK_MOTORS_H

#include <stdbool.h>

int motors_init(void);
void drive(int left, int right);
void motors_stop(void);
/*
 * GP27 MOTOR_EN; motors_init() leaves it low. Only the owner (main) thread
 * calls drive / enable / sleep. Others latch a stop with motors_stop_request().
 */
void motors_enable(bool on);

/* Any context, ISR included. Blocks enabling until motors_stop_clear() */
void motors_stop_request(void);
void motors_stop_clear(void);
bool motors_stop_requested(void);
/* Owner's k_msleep(): disables the drivers as soon as a stop is requested */
void motors_sleep(int32_t ms);

#endif
