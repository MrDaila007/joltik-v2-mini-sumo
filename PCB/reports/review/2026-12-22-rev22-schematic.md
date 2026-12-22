# Rev 2.2 schematic and BOM update (both variants)

22 December 2026. **Not production ready:** KEY1/KEY3 are not routed, ICs are not yet moved, no independent review.

Decision source: `docs/design-decisions/rev22-bom-consolidation.md`, "Owner decisions", plus a later scope change relayed by the coordinator: only ICs move to the top later; all passives, Q1 (TA6586) and D1 (DRV8874) stay on the bottom, and the owner hand-solders the whole bottom side. This replaces the decision-file line "all other SMD go to the top".

## How

- `scripts/gen_rev22_schematic.py` (new) patches both `.kicad_sch` in place and keeps symbol UUIDs, so PCB links survive. `gen_rev21_schematic.py` was not reused: its baseline `.work/rev21-joltik-41-baseline/` is missing. Do not rerun it, it would drop these changes.
- Both `.kicad_pcb`: footprints swapped with position, side and rotation kept, new UUIDs for the new items. No routing, no part moved.
- Title and rev in the schematics set to 2.2. Netlist `nets` section is identical before and after. `nets.json` unchanged.

## Changes

LCSC codes, values and packages were read on 2026-12-22 from the LCSC product API and the JLCPCB parts API.

| Board | Refs | Old -> new | LCSC | Evidence |
| --- | --- | --- | --- | --- |
| TA | C31 | 100nF 0805 -> 100nF 50V 0603 | C14663 | YAGEO CC0603KRX7R9BB104, X7R 50 V, Basic |
| DRV | C19, C21 | 100nF 0805 -> 100nF 50V 0603 | C14663 | same |
| both | R2, R8 | 10k 0805 -> 10k 0603 | C25804 | UNI-ROYAL 0603WAF1002T5E, 1 %, 100 mW, Basic |
| both | C32 | C89632 (BOM override C5449000) -> Samsung CL31A106KBHNNNE | C13585 | 10 uF 50 V **X5R** 1206, Basic |
| DRV | C18, C20 | unassigned (picks: C107147) -> CL21B223KBANNNC | C1729 | 22 nF 50 V X7R 0805, Basic |
| DRV | D1 | C188412 -> SMBJ15A (listing brand R+O, datasheet by Hongjiacheng) | C19077569 | 15 V stand-off, 18.5 V breakdown, 24.4 V clamp, 600 W, unidirectional, SMB; Preferred Extended |
| TA | Q1 | onsemi MMBT3904LT1G -> JSCJ MMBT3904 | C20526 | Datasheet p.1: SOT-23 1 B, 2 E, 3 C (matches symbol), 40 V, 200 mA, hFE 100-300, Basic |
| both | KEY1, KEY3 | Hanxia C49234124 -> XKB TS-1187A-B-A-B | C318884 | below |
| both | C11, C13 | field `Assembly=HAND` | unchanged | owner hand-solders |
| DRV | U6, U7 | field `Assembly=HAND` | unchanged | owner hand-solders |

D1 and Q1 are now hand-soldered bottom parts, so their new codes save no JLCPCB fee. They were applied as decided and can be reverted freely.

### KEY footprint

- Part: SMD-4P, 5.1 x 5.1 mm body, height 1.5 mm, 160 gf, 12 V 50 mA, Basic.
- KiCad stock `Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A`. No custom footprint needed.
- Datasheet TS-1187A-X-X-X land pattern: 7.0 / 5.0 mm outer/inner in X, 4.5 / 3.0 mm in Y. So pads are 1.0 x 0.75 mm at (+-3.0, +-1.875). The stock footprint has exactly this.
- Datasheet circuit: A-B joined, C-D joined, switch between the pairs. Footprint pad 1 = A, B; pad 2 = C, D. Matches the 2-pin symbol.
- Height changes from 2.0 mm (old footprint name) to 1.5 mm. Check finger access.

### Skipped 0805 -> 0603 (bottom only, hand-soldered, stay 0805)

- TA: C9, C10, C15, C16, C17, C18, C26, C27, C28, C29
- DRV: C9, C10, C15, C16, C17, C22, C26, C27, C28, C29, C31

## Assembly scripts

`fab/make_assembly.py` and `fab/make_assembly_split.py`: a SMD part goes to the hand list when it is on the bottom side or has `Assembly=HAND`. The `C32 -> C5449000` override (it would have overwritten C13585) and the `HOLD` reference list were removed. TA C9/C10 need no mark.

**Until the ICs are moved, bottom ICs (U16, U20-U23, TA U17, DRV U24) also drop out of the JLCPCB BOM.** Do not order from a BOM generated before the move.

Checked: split script run on copies of both new boards (`.work/rev22/fabtest`): TA 23 top SMD in 15 lines, DRV 24 in 15 lines; hand parts absent. Panel script: compile check only. Committed CSV files in `fab/` were not regenerated.

## ERC

`reports/erc/MiniSumo_TA6586_rev22.erc.json`, `..._DRV8874_rev22.erc.json`: 0 errors, 0 warnings on both. Rev 2.1: 0 violations on both.

## DRC (`--severity-all --schematic-parity --refill-zones`, run in the board folder)

"Before" = Rev 2.1 board against the new schematic, before the swap.

| Type | TA before | TA after | DRV before | DRV after |
| --- | --- | --- | --- | --- |
| shorting_items (error) | 0 | 12 | 0 | 8 |
| clearance (error) | 0 | 5 | 0 | 5 |
| hole_clearance (error) | 0 | 3 | 0 | 1 |
| solder_mask_bridge (error) | 0 | 10 | 0 | 8 |
| unconnected_items (error) | 0 | 6 | 0 | 5 |
| track_dangling (warning) | 0 | 1 | 0 | 1 |
| silk_over_copper (warning) | 0 | 3 | 0 | 0 |
| silk_overlap (warning) | 0 | 0 | 0 | 6 |
| lib_footprint_mismatch (warning) | 9 | 9 | 9 | 9 |
| schematic parity | 15 | **0** | 22 | **0** |

Every error that names a reference names KEY1 or KEY3: old tracks and vias run under the larger pads. The 0603 swaps add no unconnected items. The 9 mismatch warnings existed before (U13, U15, DP0, R4, TSOP, XT30U, sensor and start headers).

## Open issues for layout

1. KEY1/KEY3 need rerouting. The old 2-pad switch joined pad 1 and 2 across one axis; turning the new footprint 90 degrees may fit the old tracks better (not tried, rotation was kept as instructed).
2. Move the ICs to the top, reroute, rerun DRC and independent review.
3. `panel/` board not updated; rebuild the panel after layout.
4. `boards/*/MiniSumo_*.json` (EasyEDA export) still holds Rev 2.1 data.
5. Green mask change in `docs/fabrication-rules.md` not done here.

## Not checked

Datasheets of C13585, C1729, C14663, C25804 (parameters taken from the distributor listings); only page 1 of the D1 and Q1 datasheets; MLCC DC bias; live JLCPCB quote; 3D / enclosure fit of the new switch.
