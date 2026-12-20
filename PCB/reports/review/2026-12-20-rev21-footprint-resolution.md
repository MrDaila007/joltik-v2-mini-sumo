# Rev 2.1 footprint resolution (JOLTIK-44 step 1)

Date: 2026-12-20. Scope: footprints and notes only. No `.kicad_pcb` or `.kicad_sch` was edited.

## Library wiring

New footprints are in `PCB/MiniSumo_Motor.pretty/`. Both `PCB/boards/TA6586/fp-lib-table` and `PCB/boards/DRV8874/fp-lib-table` already map `MiniSumo_Motor` to `${KIPRJMOD}/../../MiniSumo_Motor.pretty` (relative path). No lib-table change is needed. The library name is now broader than "motor"; renaming is deferred.

Verification run: `kicad-cli fp export svg` and `kicad-cli fp upgrade --force --output <dir>` (KiCad 10.0.9) loaded all six files without errors. Each new footprint has a 4-segment `F.CrtYd` and an `F.Fab` outline. Pad counts after upgrade: 2, 2, 3, 2, 10 as expected. Not done: visual review in the editor, 3D models (none assigned), DRC on a board.

## Per part

| Part | Footprint (`MiniSumo_Motor:`) | Source | Verified | Unverified |
| --- | --- | --- | --- | --- |
| KEY1, KEY3 | `SW_SMD_Hanxia_HX-3x4x2-2P_4.0x3.0mm_H2.0mm` | Maker drawing [Hanxia-HX-3x4x2-2P-1.6N-C49234124.pdf](../../docs/datasheets/Hanxia-HX-3x4x2-2P-1.6N-C49234124.pdf) (1 page, fetched through pcbparts `datasheet_pdf`); pcbparts live record C49234124 | Body 4.0 x 3.0 mm, tab span 4.9 mm, tab width 1.3 mm, height 2.0 +-0.1 mm, SPST, 2 pins. Mounting reference on drawing: 3.4 inner gap, 5.5 outer span, 2.0 pad height. Pads 1.05 x 2.0 at x = +-2.225. Rating on drawing: 50 mA, 12 V DC. Stock 247,092 at LCSC snapshot 2026-12-20, 0.0253 USD at 1 pc, extended part | Pad x-position and width were derived from the drawing's gap and span, not a labelled land table. The EasyEDA footprint (uuid `3f72f3e17f03477596dc5475f4bf5f54`) was not downloaded and compared. Pin 1/2 to left/right is a choice: the switch is symmetric, so it does not matter. Chassis access is not checked |
| L1 | `L_APV_PNR4020` | APV PNR series datasheet, revised 2026-06-06 [APV-PNR4020-4R7M-C54620127.pdf](../../docs/datasheets/APV-PNR4020-4R7M-C54620127.pdf), p. 2 | Body 4.0 +-0.2 x 4.0 +-0.2 mm, height 2.00 max. Land: a = 1.80 (gap), b = 1.20 (pad width), c = 3.50 (pad height), so pads 1.2 x 3.5 at x = +-1.5. Electrical row for 4R7M: DCR 0.108 ohm max, Irms 2.85 A max / 3.30 A typ, Isat 4.00 A max / 4.90 A typ (p. 3) | Reading of "a" as the gap between pads follows the land drawing (b | a | b) and is consistent with the 4012 row. Mechanical fit against the stock `L_APV_ANR4020` (1.1 x 3.7 at +-1.5) differs by about 0.1 mm per pad: both would solder, the new one is the PNR datasheet |
| U19 INA237 | `VSSOP-10_3x3mm_P0.5mm_TI_DGS0010A` | TI INA237 datasheet [TI-INA237-datasheet.pdf](../../docs/datasheets/TI-INA237-datasheet.pdf), pp. 42-44 (DGS0010A package outline, board layout, stencil) | Package is DGS0010A, VSSOP-10, body 3.0 x 3.0, height 1.1 max, pitch 0.5. TI land example: 10 pads 1.45 x 0.3, 4.4 mm centre-to-centre (checked on the p. 43 drawing), stencil equals pads. Pin 1-5 left, 6-10 right, as the drawing | TI says IPC-7351 may give alternate designs. Pin-to-signal mapping was not rechecked here |
| JP1 | `SolderJumper-3_0805_Open_HandSolder` | Own geometry, no datasheet | Three pads 0.7 x 1.4, pitch 1.0, gap 0.3 mm, overall about 2.7 mm wide (0805 scale). No paste layer | Pad size and gap are a design choice. Whether 0.3 mm gap bridges cleanly by hand is not tested. Fabricator mask-web minimum not checked |
| JP2 | `SolderJumper-2_0805_Open_HandSolder` | Pads copied from the KiCad stock `R_0805` land (1.025 x 1.4, pitch 1.825) | Two pads, gap 0.8 mm. No paste layer | Same as JP1 |
| R1, R3 | no new footprint | `PCB/docs/review/rev21-schematic-delta-bom.md` lines 95-96 | BOM: R1 `0603WAF3902T5E` (C23153) and R3 `0603WAF1002T5E` (C25804), both 0603. Working TA6586 schematic: `Resistor_SMD:R_0603_1608Metric`. Saved `MiniSumo_TA6586.kicad_pcb`: `R_1206_3216Metric` | The saved DRV8874 board was not checked. The PCB must be updated to 0603 during placement |

## Finding on the BOM

The delta BOM lists L1 as "Isat 4.9 A, Irms 3.3 A". In the APV datasheet those are the typical values. The guaranteed values are Isat 4.00 A max column and Irms 2.85 A max column (the table labels them "Max." and "Typ."; whether "Max." means minimum guaranteed is not defined on the page, so treat it as unverified). Use 4.0 / 2.85 for any margin check on the 5 V converter.

## U19 decision detail

The existing `Package_SO:TSSOP-10_3x3mm_P0.5mm` (stock KiCad) cites TI DGS0010A in its tags and has the right package size (3 x 3, 0.5 pitch, 10 pins, same body as MO-187 MSOP/VSSOP). Its pads are 1.45 x 0.3 at x = +-2.15 (4.3 mm centre spacing). TI shows 4.4 mm. Difference is 0.1 mm centre spacing (0.05 mm per side). The stock footprint is electrically usable; the project footprint follows the TI drawing exactly. Recommendation: use the project footprint for U19.

## Needs the owner

1. Chassis check of the 2.0 mm KEY1/KEY3 actuator height and access (open from the SMD-button decision).
2. Confirm hand-bridge gap for JP1 (0.3 mm) and JP2 (0.8 mm). Change pad geometry if the first prototype is hard to bridge.
3. Approve the footprint library placement (new parts in `MiniSumo_Motor.pretty`) and let Circuit Design assign the footprints in the schematics: KEY1/KEY3, L1, U19, JP1, JP2.
4. Layout to update R1/R3 from 1206 to 0603 on the saved boards.
5. Optional: compare against the EasyEDA footprint for C49234124 and assign 3D models.
