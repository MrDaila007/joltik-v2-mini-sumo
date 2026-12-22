#ifndef JOLTIK_COMBAT_H
#define JOLTIK_COMBAT_H

#include <stdint.h>

#define DIR_LEFT  0
#define DIR_RIGHT 1

void attack(void);
void backoff(uint8_t dir);
void search(void);

/* Wait until 200 ms after `since` for a front sensor; an edge preempts */
void wait_for_front(int64_t since);

/* Speed ramping counter for front attack */
void combat_reset_count(void);

#endif
