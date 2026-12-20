# led_3v3 smoke-board calculation

This is an environment check, not a production calculation.

## Inputs

- Smoke-test supply is taken as 3.3 V. This is a test requirement, not a measurement.
- R1 = 330 ohm, KiCad series, tolerance not specified.
- JLCPCB catalog for C2286 KT-0603R, pcbparts snapshot 2026-12-19: Vf 1.8…2.4 V at 20 mA. This is a catalog record, not the manufacturer datasheet.
- C2286 polarity from EasyEDA: pin 1 = A, pin 2 = K. KiCad footprint `LED_0603_1608Metric` has different polarity. A match is not confirmed.

## Current estimate

If Vf is taken from the catalog:

- at 1.8 V: I = (3.3 − 1.8) / 330 ≈ 4.5 mA
- at 2.4 V: I = (3.3 − 2.4) / 330 ≈ 2.7 mA

Resistor power at 4.5 mA: about 6.7 mW. For 0603 this is below a typical 100 mW limit, but the resistor limit itself was not checked against a datasheet.

These numbers must not be used as a measurement or as a basis for buying C2286.
