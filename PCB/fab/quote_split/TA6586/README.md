# TA6586 Rev 2.2 (DRAFT)

JLCPCB Economic, top side only, green mask. Factory places 29 parts, owner solders 44, DNP C14, R9, R10. See `../README.md` and `../../README.md`.

**GP9 fit rule (never both):** SERVO build (default firmware): fit R34, J_SERVO1, J_SERVO2, leave R16 open. CENTRE SENSOR build: fit R16, leave R34, J_SERVO1, J_SERVO2 open, and build the firmware with `#define GP9_CENTRE_SENSOR` (Arduino) or `make GP9=sensor` (Zephyr).
