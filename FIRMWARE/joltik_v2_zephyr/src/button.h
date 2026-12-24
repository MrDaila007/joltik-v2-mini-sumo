#ifndef JOLTIK_BUTTON_H
#define JOLTIK_BUTTON_H

#include <stdbool.h>

#define BUTTON_LONG_MS 1000

enum button_event {
	BTN_NONE,
	BTN_SHORT, /* released before BUTTON_LONG_MS */
	BTN_LONG,  /* held for BUTTON_LONG_MS, bench builds only */
};

int button_init(void);
/* Forget the current press: its release or hold gives no event */
void button_reset(void);
/* Waiting state */
enum button_event button_poll(void);
/* Running state: true once per press, at once */
bool button_pressed(void);

#endif
