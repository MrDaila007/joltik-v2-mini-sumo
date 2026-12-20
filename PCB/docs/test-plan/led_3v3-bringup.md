# Bring-up of the led_3v3 smoke board

This is a plan, not measurements. The board is not declared production-ready.

1. Do not apply power until J1 and LED polarity are checked against the datasheet of the chosen part.
2. Use a 3.3 V source with a 20 mA current limit.
3. Check resistance between `+3V3` and `GND` before fitting the LED: there must be no short.
4. After power-up, measure voltage at J1 and source current.
5. Check that the LED lights.
6. Stop the test if current exceeds 20 mA, if parts heat, or if the LED does not light.

Expected current from the catalog estimate is a few milliamps. Record actual values only after measurement.
