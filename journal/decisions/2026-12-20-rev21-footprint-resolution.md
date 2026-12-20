---
date: 2026-12-20
type: decision
area: pcb
status: accepted
tags:
  - decision
---

# Rev 2.1 missing footprints

## Context

The schematic check listed open footprint items before placement: KEY1/KEY3 empty, L1 provisional, U19 unconfirmed, JP1/JP2 geometry pending, R1/R3 0603 versus 1206. Task `JOLTIK-44`, step 1.

## Decision

Add six footprints to `PCB/MiniSumo_Motor.pretty`, which both boards already reference by a relative path:

- `SW_SMD_Hanxia_HX-3x4x2-2P_4.0x3.0mm_H2.0mm` for KEY1/KEY3 (C49234124), from the maker drawing. Actuator height 2.0 mm.
- `L_APV_PNR4020` for L1, from the APV PNR datasheet land pattern.
- `VSSOP-10_3x3mm_P0.5mm_TI_DGS0010A` for U19, from the TI DGS0010A land example (4.4 mm centre spacing). The stock TSSOP-10 footprint is 4.3 mm and is a usable fallback.
- `SolderJumper-3_0805_Open_HandSolder` for JP1 and `SolderJumper-2_0805_Open_HandSolder` for JP2. Own geometry, not from a datasheet.
- R1/R3 stay 0603 per the BOM. The saved boards still carry 1206.

No schematic or board file was changed. Footprint assignment is a separate step.

## Consequences

Schematic footprint fields still point to the old footprints until Circuit Design updates them. Jumper geometry and button chassis fit are unverified. Details: [report](../../PCB/reports/review/2026-12-20-rev21-footprint-resolution.md).

## Alternatives considered

- Stock `Jumper:SolderJumper-*_P1.3mm_Open_Pad1.0x1.5mm`: not 0805 scale and different from the owner's decision.
- Stock `TSSOP-10_3x3mm_P0.5mm` for U19: kept as fallback.
- Stock `L_APV_ANR4020` for L1: different series, not the selected part.

## Links

- Daily: [[daily/2026-12-20]]
- [SMD buttons](2026-12-20-rev21-smd-buttons.md)
- [Solder jumpers](2026-12-20-rev21-solder-jumpers.md)
