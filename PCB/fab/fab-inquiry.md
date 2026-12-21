# Fabricator inquiry (draft, not sent)

Send to Elecrow, JLCPCB and PCBWay. Attach `MiniSumo_panel_gerber_drill.zip` (and, for assembly questions, `assembly/` BOM and CPL). Replace nothing with guessed values: ask, do not assume.

Subject: Quote and DFM questions: 4-layer panel with two different boards, partial SMD assembly

Hello,

We plan to order a small prototype run of a 4-layer panel with two different mini-sumo robot controller boards (two designs in one panel). Please quote it and answer the questions below. Gerbers and drill files are attached.

**Panel and stackup**
- Panel size 80.02 x 88.10 mm, two different designs, joined by 2 tabs with mouse bites (28 NPTH holes, 0.5 mm, 1.0 mm pitch), top and bottom rails.
- 4 layers, 1.6 mm, outer copper 1 oz, inner copper 0.5 oz. Inner layers are named Inner1 and Inner2 (2nd and 3rd layer).
- White solder mask, black silkscreen, HASL lead-free.
- Quantity: 5 panels (please also quote 10).

**Questions**
1. Do you accept two different designs in one panel? Any extra fee?
2. Mask openings are narrowed to about 0.24 mm on 0.5 mm pitch ICs (smallest mask web we calculated is 0.26 mm). Is that acceptable with white mask? What is your minimum mask web for white mask?
3. Are 0.5 mm NPTH mouse-bite holes at 1.0 mm pitch accepted? What is your minimum NPTH drill and hole spacing?
4. Each DRV8874 driver has 8 vias (0.7 mm pad, 0.3 mm drill) inside its exposed pad (HTSSOP-16). Can you fill or plug them on a 4-layer board? Price and lead time? If not, what do you recommend?
5. Is silkscreen text 1.0 mm high with 0.15 mm stroke acceptable? Can you confirm black silkscreen on white mask?
6. Assembly: do you accept SMD-only assembly, leaving through-hole parts and modules unpopulated (we solder them by hand)? Minimum quantity, setup fee, stencil fee, per-part fees, feeder or extended-part fees? Do you need your own BOM template? Our BOM and CPL are attached; some parts have no supplier part number yet, please tell us what you need.
7. CPL: positions and rotations are raw KiCad values and 58 of the 107 parts are on the bottom side. Do you check rotations before assembly and send a preview?
8. Total price, shipping to our country and any VAT or duty, and lead time.

Thank you.
