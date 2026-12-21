# Quote request data sheet, Joltik V2 Rev 2.1 (preliminary estimate only)

Not an order. Fabricator acceptance of the items marked [Q] is not confirmed. Files in this folder are copies from `fab/` at git commit of 2026-12-21 evening; full text of questions: `../fab-inquiry.md`.

## 1. PCB (upload `MiniSumo_panel_gerber_drill.zip`)
- 1 panel = 2 different designs (TA6586 + DRV8874 variants), panel size **80.02 x 88.10 mm**, 2 tabs with 28 mouse-bite holes (0.5 mm, 1.0 mm pitch) [Q], top/bottom 5 mm rails (remove by hand). Not "same design x2": choose "different design in panel" (PCBWay) or ask support (JLCPCB/Elecrow).
- Layers 4 (Inner1 = 2nd layer, Inner2 = 3rd layer), thickness 1.6 mm, FR-4.
- Copper: outer 1 oz, inner 0.5 oz.
- Min track/space 0.2 mm design (0.15 absolute), min via 0.7/0.3 mm (power vias 0.8/0.4), min PTH 0.3 mm, 16 vias in exposed pads of the DRV8874 variant (plugging/filling requested, ask price) [Q].
- Solder mask **white**, silkscreen **black**, mask openings down to 0.24 mm on 0.5 mm pitch ICs [Q].
- Surface finish **HASL lead-free** (ENIG alternative, ask delta price).
- Quantity: **5 panels** (also quote 10). Gives 5 TA6586 + 5 DRV8874 boards.
- Gerber: RS-274X, drill Excellon PTH + NPTH (28 x 0.5 mm, 4 x 2.0 mm tooling, 8 x 3.0 mm mounting), PTH 1.3 mm wire holes x8.

## 2. Assembly (SMD only, one-side or both-sides: **both**, 51 top + 53 bottom parts)
- Factory SMD set per panel: **104 parts**, 28 BOM lines (files `panel_<fab>_BOM_SMD.csv`, `panel_<fab>_CPL_SMD.csv`). Designators are unique across the panel (second variant +100 or `_2`).
- DNP (not placed): C14, C114, R9, R10, R109, R110.
- Not placed by the factory, owner hand-solders (`panel_handsolder_THT.csv`, 24 parts): modules (RP2040-Zero x2, HC-06 x2, OLED sockets), headers, XT30U, motor wire pads M1/M2/M101/M102, DIP-8 drivers, and **DRV8874PWPR U106/U107 (out of stock everywhere)**.
- Ask: do they accept SMD-only assembly with unpopulated through-hole parts [Q]; minimum quantity; setup, stencil and extended-part/feeder fees.
- CPL rotations: JLCPCB file has third-party rotation corrections (unverified); PCBWay/Elecrow files are raw KiCad values. Expect to confirm placement in the fabricator preview.

## 3. Part sourcing facts for the estimate
- All 28 BOM lines have an LCSC number. Basic/Extended status is known only for 12 lines (see `../assembly/lcsc_picks.csv`); the others were not checked, **do not assume Basic**. Known Extended: 470uF cap C3445246, 22nF C107147, MMBT3904 C81464, SN74LVC1G17 UMW clone C7394021.
- Parts whose MPN column differs from the LCSC part: SN74LVC1G17 (BOM MPN is TI, LCSC is the UMW clone C7394021); 470uF (C3445246).
- Component cost is NOT totalled (no price lookup was done).

## 4. Shipping
- Destination: owner to fill in (country / postcode) in the fabricator cart.
