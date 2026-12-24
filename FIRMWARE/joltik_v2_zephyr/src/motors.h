#ifndef JOLTIK_MOTORS_H
#define JOLTIK_MOTORS_H

#include <stdbool.h>

int motors_init(void);
void drive(int left, int right);
void motors_stop(void);
/* GP27 MOTOR_EN; motors_init() leaves it low */
void motors_enable(bool on);

#endif
