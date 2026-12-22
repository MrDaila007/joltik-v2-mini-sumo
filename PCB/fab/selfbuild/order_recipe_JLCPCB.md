> **Rev 2.2 note (2026-12-22):** only `assembly_*.pdf` and `checklist_*.md` here are updated for Rev 2.2 (JLCPCB places the top SMD; see `../README.md`). The order recipe, `ORDER_NOW.md`, `purchase_LCSC.csv` and `purchase_summary.md` are **Rev 2.1** (bare boards, all parts by hand, white mask): do not buy or order from them.

# JLCPCB: bare boards + paste stencil, self-assembly (Rev 2.1)

DRAFT. The Gerbers have no independent review and were not opened in a fabricator viewer, so this is not a production release. Check the JLCPCB Gerber preview before paying. Nothing was ordered.
Prices are USD, "quoted 2026-12-22" from `fab/quote/PRICE_COMPARISON_2026-12-22.md` (Poland, DHL), or "unknown". Stencil form fields come from general knowledge and were **not verified** on the site.

## Board form fields (all options)

| Field | Value |
|---|---|
| Base material / layers | FR-4 / 4 |
| Thickness | 1.6 mm, TG135 (default) |
| Mask / silk | white / black |
| Surface finish | LeadFree HASL |
| Copper | outer 1 oz, inner 0.5 oz |
| Via covering | Plugged |
| Min via hole | 0.3 mm |
| Mark on PCB | Remove Mark |
| Confirm Production file | No |
| PCB Assembly | off |
| PCB qty | 5 |

## Options

| | (a) one panel, both boards | (b) two boards, one cart | (c) TA6586 only now |
|---|---|---|---|
| Upload | `fab/quote/MiniSumo_panel_gerber_drill.zip` | both `fab/quote_split/<B>/MiniSumo_<B>_gerber_drill.zip` | `fab/quote_split/TA6586/MiniSumo_TA6586_gerber_drill.zip` |
| Delivery Format | Panel by Customer, Column 1 x Row 2 | Single PCB | Single PCB |
| Different Design | **2** | 1 in each order | 1 |
| Size (check auto-detect) | 80.02 x 88.1 mm | 80.02 x 38.05 mm each | 80.02 x 38.05 mm |
| Boards received | 5 panels = 5 of each | 5 of each | 5 |
| Bare PCB (quoted 2026-12-22) | **56.14** | 18.10 + 18.10 = **36.20** | **18.10** |
| Stencils | 1 (price unknown) | 2 (price unknown) | 1 (price unknown) |
| Shipping | 22.23 estimate (DHL, 0.24 kg, boards only); with stencil unknown | unknown for both together (0.18 kg each alone) | unknown (0.18 kg, board only) |

- (a) The price is 56.14, not 39.60. The 39.60 quote used "Different Design 1", but the panel holds two different designs, so expect JLCPCB to reprice it.
- Do **not** upload the panel file as "Single PCB" (18.20): it contains two designs and JLCPCB charges for multiple designs.
- (b) is 19.94 cheaper than (a) on boards. It needs a second stencil; (a) wins only if that stencil plus any extra weight costs more than 19.94.
- (c) suits the current situation: DRV8874 drivers are not available until about Feb 2027.

## Stencil form (add "Stencil" from the same Gerber; labels unverified)

| Field | Suggestion |
|---|---|
| Type | frameless (hand printing) |
| Side | top + bottom on one foil if offered; otherwise two foils |
| Size | smallest custom size that fits, see below |
| Thickness | 0.12 mm (typical for 0.5 mm pitch, not verified for this board) |
| Fiducials | none |

Paste bounding box (measured from the zips by `stencil_check.py`):

| Design | Top (mm) | openings | Bottom (mm) | openings |
|---|---|---|---|---|
| Panel | 65.8 x 71.4 | 163 | 71.5 x 70.9 | 164 |
| TA6586 | 64.5 x 30.8 | 65 | 68.3 x 23.4 | 86 |
| DRV8874 | 65.8 x 31.3 | 98 | 70.9 x 30.9 | 78 |

Allow at least 15 mm of bare foil around each side for taping (rule of thumb): about 100 x 140 mm for one board with both sides on one foil, about 210 x 110 mm for the panel.

## Cheaper options (owner decides; nothing is changed)

| Change | Fee line in the quote (2026-12-22) | Note |
|---|---|---|
| Green mask instead of white | Color fee 5.00 per order | Price with green not quoted; saving is at most 5.00 per order |
| Leaded HASL instead of lead-free | Surface finish 5.20 (panel), 5.10 (single board) | Price with leaded not quoted; saving is at most that fee. Not RoHS |

## Soldering at home

A hot plate heats from below, so only the side facing up can be reflowed, and only while the underside is bare.

| Board | Top side ICs | Bottom side ICs |
|---|---|---|
| TA6586 | U19 VSSOP-10 0.5 mm, U18 TSOT-23-6, U24 SOT-23-5 (U6/U7 are DIP-8, through-hole) | U17 TSSOP-14 0.65 mm, U16/U20-U23 SOT-23-5, Q1 SOT-23 |
| DRV8874 | U6/U7 HTSSOP-16 0.65 mm with exposed pad, U19 VSSOP-10 0.5 mm, U18 TSOT-23-6 | U16/U20-U24 SOT-23-5 (D1 SMB diode is also here) |

**Plate-reflow the TOP side first, on both boards.** It has the 0.5 mm VSSOP, the DRV8874 exposed pads (hard to heat with air alone), the 2512 shunt and the inductor. The bottom is mostly 0603/0805 and SOT-23, which hot air handles well.

1. Print top paste, place top SMD parts, reflow on the plate. Leave C11/C13 off.
2. Turn the board over onto spacers so that no top part carries the weight. Print bottom paste with offcut boards of the same 1.6 mm as supports, or dispense by syringe.
3. Reflow the bottom with hot air. Do not put the board back on the plate. Avoid long heating in one spot: joints underneath can remelt and L1 or R4 can move if bumped.
4. Solder C11/C13 with the iron, then through-hole parts, modules and connectors.

Tall top parts, fit late or keep clear of the air nozzle: **C11, C13 (470 uF, 10 x 10.5 mm)** and **L1 (inductor)**.

DNP: C14 (470 uF, bottom), R9, R10. The bottom stencil has openings for them; tape them over or leave the solder.

Drawings: `assembly_<board>_top.pdf` and `_bottom.pdf` (A4, 3:1, bottom already mirrored). Filled pad = pin 1 / cathode / plus on SMD parts; a cross = DNP. Through-hole orientation is not drawn: follow the silk on the board itself (DIP-8 notch, XT30 + and -, pin names).

## Stencil and paste notes (report only, nothing changed)

- DRV8874 U6/U7: the exposed-pad paste is **one 2.46 x 3.55 mm opening (100 % of the mask opening), not windowed**, over 6 open vias (0.3 mm drill). Risk: the chip floats or solder wicks through the vias. Without a board change, put 2 strips of thin tape across that opening from the underside of the stencil (window pane, roughly 50-70 % paste), and check the far side of the vias for solder.
- Other large openings: 470 uF cans 2.5 x 4.4 mm, D1 2.5 x 2.3 mm, R4 (2512) 1.23 x 3.35 mm, L1 1.2 x 3.5 mm.
- Narrowest openings: 0.30 mm (VSSOP-10), 0.40 mm (TSSOP-14).
