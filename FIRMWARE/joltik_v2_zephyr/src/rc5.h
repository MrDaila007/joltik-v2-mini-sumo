#ifndef JOLTIK_RC5_H
#define JOLTIK_RC5_H

#include <stdint.h>
#include <stdbool.h>

/* A decoded IR frame: RC5, or NEC when nec is set */
struct rc5_message {
	bool nec;
	uint8_t toggle;
	uint8_t address;
	uint8_t command;
};

int rc5_init(void);
bool rc5_get_message(struct rc5_message *msg, int32_t timeout_ms);

/* Exposed for unit testing */
#ifdef CONFIG_ZTEST
void rc5_test_reset(void);
void rc5_test_decode_pulse(uint8_t signal, uint32_t period_us);
/* One receiver edge: burst = carrier now present, us = time since the last */
void rc5_test_edge(bool burst, uint32_t us);
uint8_t rc5_test_get_bits(void);
uint16_t rc5_test_get_command(void);
#endif

#endif
