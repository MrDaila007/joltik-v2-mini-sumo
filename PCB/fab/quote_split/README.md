# Joltik V2 Rev 2.2: two boards ordered separately (no panel)

DRAFT export, not a production release. JLCPCB Economic PCBA, top side only, 4 layers, 1.6 mm, 1 oz / 0.5 oz, green mask, white silk, LeadFree HASL, Plugged. Details, counts, hashes: `../README.md`.

| Folder | Content |
| --- | --- |
| `<BOARD>/MiniSumo_<BOARD>_gerber_drill.zip` | 15 files; loose copies and drill map PDFs in `<BOARD>/gerber_drill/`. Outline 80.02 x 38.05 mm |
| `<BOARD>/assembly/*_JLCPCB_BOM_SMD.csv`, `*_CPL_SMD.csv` | factory set: TA6586 29 parts, DRV8874 30 parts, all top |
| `<BOARD>/assembly/*_handsolder_THT.csv` | owner solders: bottom SMD, C11/C13, DRV8874 U6/U7, modules, headers, wires |
| `<BOARD>/assembly/*_DNP.csv` | C14, R9, R10 |

**GP9 fit rule (never both):** SERVO build (default firmware): fit R34, J_SERVO1, J_SERVO2, leave R16 open. CENTRE SENSOR build: fit R16, leave R34, J_SERVO1, J_SERVO2 open, and build the firmware with `#define GP9_CENTRE_SENSOR` (Arduino) or `make GP9=sensor` (Zephyr).
