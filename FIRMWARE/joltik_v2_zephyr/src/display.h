#ifndef JOLTIK_DISPLAY_H
#define JOLTIK_DISPLAY_H

#include <stdint.h>

#ifdef CONFIG_JOLTIK_DISPLAY
int display_init(void);
/* Waiting state only; state must be a string literal */
void display_show(uint8_t tactic, const char *state);
#else
static inline int display_init(void) { return 0; }
static inline void display_show(uint8_t tactic, const char *state) {}
#endif

#endif
