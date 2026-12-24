# DRV8874 Rev 2.2 (DRAFT)

JLCPCB Economic, top side only, green mask. Factory places 30 parts, owner solders 45, DNP C14, R9, R10. R18/R19 are placed as 2.2k (for DRV8874). If DRV8876 is used instead, rework R18/R19 to 1.2k (C22765). See `../README.md` and `../../README.md`.

**GP9 fit rule (never both):** SERVO build (default firmware): fit R34, J_SERVO1, J_SERVO2, leave R16 open. CENTRE SENSOR build: fit R16, leave R34, J_SERVO1, J_SERVO2 open, and build the firmware with `#define GP9_CENTRE_SENSOR` (Arduino) or `make GP9=sensor` (Zephyr).
