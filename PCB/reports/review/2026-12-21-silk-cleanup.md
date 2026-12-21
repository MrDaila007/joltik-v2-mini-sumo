# Silk cleanup and TSOP labels, 21 December 2026

Layout role, silkscreen only. Remark 3 of `2026-12-21-owner-remarks-opus-review.md`. Backups of both boards and projects: `PCB/.work/silk/backup/`. Scripts and DRC output: `PCB/.work/silk/` (git-ignored). Not committed.

Strict check = DRC with text 1.0 / 0.15 mm, silk clearance 0.15, silk rules set to error, run on scratch copies (`strict.sh` per board, `panel.sh` on the panel rebuilt with `scripts/panelize.py`).

## Counts (strict)

| Check | Before | After |
| --- | --- | --- |
| TA6586 board | 11 (8 `silk_edge_clearance`, 3 `silk_overlap`) | 0 |
| DRV8874 board | 13 (8 edge, 5 overlap) | 0 |
| Panel (stale panel file, both boards) | 33 (13 edge, 9 overlap, 11 over copper) | 0 (rebuilt panel) |

Board-level strict DRC does not show L1, R5, R6 and the bite-hole findings; the panel check does. Both were cleared.

## Changes (silk only)

- Reference fields moved: DRV8874 U24, TP10; TA6586 JP2, TP10. DRV8874 L1 moved onto its own body (centre, rotated 90).
- Reference fields hidden: DRV8874 R3, R5, R6, R9, R10 (no clear spot near the part in the dense area; same approach as R5/R6/C38 on TA6586). They stay in the BOM and the CPL.
- U15 (RP2040-Zero) outline: instance silk lines narrowed 0.254 to 0.2 mm so they clear the board edge by 0.15 mm. Pin text "14" moved 1.45 mm right and 0.5 mm up to clear the outline and PTH pad 14.
- Header labels on the top edge (bottom silk): all labels left of x 167 moved 0.2 mm inward (bbox top y 82.7) to clear the mouse-bite NPTH holes (0.15 mm gap); NC, ST, G, 3V3 (x 168 to 179) moved 0.12 mm in to clear the edge. Bottom of the labels is 0.19 mm above the header pads.
- TSOP footprint: the dome arc (x 120.06 to 122.31, y 117.85 to 119.11) was removed from the board instance so the GND label fits. The body outline box stays.

## TSOP pin labels (both boards, F.SilkS)

Pad nets and pad positions checked in both `.kicad_pcb` files, the symbol in `MiniSumo_TA6586.kicad_sch` (1 OUT, 2 GND, 3 VS), and the Vishay TSOP348xx datasheet. Pad 1 `IR` (118.90, 116.32), pad 2 `GND` (121.43, 116.30), pad 3 `TSOP_VS` (124.00, 116.28).

| Label | Pad | bbox x | bbox y |
| --- | --- | --- | --- |
| IR | 1 (OUT) | 118.22 to 119.58 | 118.24 to 119.36 |
| GND | 2 | 120.05 to 122.81 | 118.24 to 119.36 |
| VS | 3 (TSOP_VS, filtered 5 V) | 123.13 to 124.87 | 118.24 to 119.36 |

Height 1.0 mm, thickness 0.15 mm, font a_Simpler, top silk, centred under each pad. Board outline bottom is y 120.36, so the margin is 1.0 mm (pcbnew bbox 1.12 to the edge bbox). Strict DRC reports no overlap with pads, mask openings or the TSOP box. "IR" is used instead of "OUT": three 3-letter labels do not fit the 2.55 mm pad pitch at 1.0 mm height. Pin 3 reads "VS" (net `TSOP_VS`); change it to "+5V" if you prefer.

## Verification

- Final DRC in place, `--severity-all --schematic-parity --all-track-errors --refill-zones`: both boards 0 errors, 0 unconnected, 0 parity, 9 `lib_footprint_mismatch` warnings (same 9 as in `2026-12-21-final-verification.md`).
- Structural diff of each `.kicad_pcb` against the backup (render caches ignored): only `gr_text` (header labels moved, 3 labels added), footprint `property` (reference fields) and, in U15 and TSOP, `fp_line` / `fp_text` / `fp_arc`. No segment, via, zone, pad, net or footprint position changes. Edge.Cuts untouched.
- `git diff` of the `.kicad_pro` and `.kicad_sch` files is empty.

## What remains and why

- Silk outside the board outline: the USB-side U15 outline line at x about 105 (1 mm outside the edge) is not touched. Board DRC does not flag it and the fab trims it. 
- Hidden refs R3, R5, R6, R9, R10 on DRV8874: no readable spot. Documentation is in the BOM and the assembly drawing.
- The panel project is looser than the strict rules; real fab acceptance of silk over exposed pads is unverified.

## Follow-ups

- Rebuild the panel, Gerbers, CPL and fab hashes (the boards changed); `panel/` was rebuilt here only for the check.
- The silk edits on U15 and TSOP are in the board instances, not the library. A footprint update from the library would undo them.
