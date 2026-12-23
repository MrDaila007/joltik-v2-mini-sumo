> **Rev 2.2 note (2026-12-22):** only `assembly_*.pdf` and `checklist_*.md` here are updated for Rev 2.2 (JLCPCB places the top SMD; see `../README.md`). The order recipe, `ORDER_NOW.md`, `purchase_LCSC.csv` and `purchase_summary.md` are **Rev 2.1** (bare boards, all parts by hand, white mask): do not buy or order from them.

# Self-build package (no factory assembly), 2026-12-22

Owner decision: order bare PCBs + paste stencil, solder everything at home (hot plate + hot air). Draft, no independent review of this package.

| File | What |
|---|---|
| `order_recipe_JLCPCB.md` | Bare-board + stencil order fields, options (a) panel 56.14 / (b) two Single PCB 2 x 18.10 / (c) TA6586 only 18.10, cheaper owner options, hot-plate order |
| `purchase_LCSC.csv`, `purchase_summary.md` | Parts purchase: 2 TA6586 + 2 DRV8874 = 51.97 USD, 2 TA6586 = 31.97 USD (LCSC merchandise, seen 2026-12-22, shipping unknown) |
| `assembly_<board>_top/bottom.pdf` | Placement drawings (bottom mirrored; filled pad = pin 1 / cathode / plus; cross = DNP) - `make_assembly_drawings.py` |
| `checklist_<board>.md` | Per-side placement checklists - `make_checklists.py` (run from `PCB/fab`) |
| `stencil_check.py` | Paste aperture counts and bounding boxes |

Not available at LCSC (0 stock 2026-12-22): TA6586 driver C128851, DRV8874PWPR C1855818. Proposed but not approved substitutions: 100nF 0805 C49678 -> C282732, TSOP34838 -> IRM-3638T C42421366 (different body).
Gerbers to upload: `../quote_split/<board>/MiniSumo_<board>_gerber_drill.zip` (single boards) or `../quote/MiniSumo_panel_gerber_drill.zip` (panel, declare Different Design 2).

**GP9 fit rule (never both):** SERVO build (default firmware): fit R34, J_SERVO1, J_SERVO2, leave R16 open. CENTRE SENSOR build: fit R16, leave R34, J_SERVO1, J_SERVO2 open, and build the firmware with `#define GP9_CENTRE_SENSOR` (Arduino) or `make GP9=sensor` (Zephyr).
