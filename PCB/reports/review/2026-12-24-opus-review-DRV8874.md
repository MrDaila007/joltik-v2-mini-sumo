# Rev 2.2 DRV8874 board: independent layout and track review (Opus, 2026-12-24)

Board: `PCB/boards/DRV8874/MiniSumo_DRV8874.kicad_pcb` at HEAD `cef244a` (branch `rev2.2`; last board change `48ca5bc`). Read-only review: the board, schematic and project md5 were the same before and after. Scratch, scripts and raw reports are in `PCB/.work/opus-review-DRV8874/` (`dump.py` pcbnew dump, `cuts.py` copper cross-sections, `prox.py` coupling, `routes.py` route length, `drc.json`, `erc.json`).

Labels: **measured** = taken from the board file through the pcbnew API (zones refilled), **calculated** = arithmetic on measured or datasheet values, **estimate** = an assumption or rule of thumb. No hardware was measured.

Load case used in this review (**calculated**): VREF = 3.3 V x 10k / 22k = 1.50 V. ITRIP = 1.52 A (DRV8874, 2.2k) or 1.50 A (DRV8876, 1.0k). Both motors stalled = 3.0 A, plus 0.3 to 0.5 A logic and buck, so the battery path carries about **3.3 to 3.5 A** continuous. If ITRIP is ever raised (DRV8874 allows 6 A), the battery path sees up to about 6.5 A. The motors (about 3 A stall) never reach their stall current on this board while ITRIP is 1.5 A.

## Verdict

**No blockers.** The board works electrically for the 1.5 A ITRIP setting as drawn. DRC is 0 errors and ERC is 0. DRC passing does not show that the circuit works.

Before the order, fix the seven should-fix items. They are all cheap copper edits or assembly instructions. The most important are:

1. The whole battery current passes through one **0.90 mm neck** of B.Cu between SW1 pins 1 and 2 (S1).
2. A GND via sits in the BAT_IN corridor and cuts it to **0.58 mm** on B.Cu and F.Cu (S2).
3. Screw-head and boss clearance at the north-east hole: the XT30 body, C40, and hole footprints that have no courtyard (S3).

The DRV8876 stand-in needs a thermal decision (S4).

| Severity | Count |
| --- | ---: |
| Blocker | 0 |
| Should-fix | 7 |
| Improvement | 9 |
| Note | 10 |

Pictures: `img/2026-12-24-opus-DRV8874-power-entry-BCu.png`, `-power-entry-FCu.png`, `-hole-NE-top.png`, `-hole-NE-bottom.png`, `-drivers-FCu.png`, `-drivers-BCu.png`, `-long-routes.png`.

## Checks run

| Check | Result |
| --- | --- |
| `kicad-cli pcb drc --severity-all --schematic-parity --all-track-errors --refill-zones` (copy in scratch) | 0 errors, 0 unconnected, 0 parity. 22 warnings: 9 `lib_footprint_mismatch`, 10 `silk_over_copper`, 3 `silk_overlap`. Every silk warning is at SW1 / XT30U / Q2 (XT30 silk crosses SW1 pads at y 112.6) |
| `kicad-cli sch erc --severity-all` | 0 |
| DRC exclusions | none. Ignored rule types: `missing_courtyard`, `footprint_type_mismatch`, `footprint_filters_mismatch`, `track_not_centered_on_via`, `tuning_profile_track_geometries` |
| Footprints with no courtyard (**measured**) | the four mounting holes `Hole_gge830x` only (see S3) |
| Stack | 4 layers, 1.6 mm; In1 = solid GND (1 piece, 2393 mm2), In2 = BAT_SYS (887 mm2) + BAT_IN (89 mm2) + GND, B.Cu has no GND pour |
| Vias | 0.7/0.3 and 0.8/0.4; tented on both sides |

---

## Should-fix

### S1. BAT_RAW: all battery current through one 0.90 mm neck between SW1 pins

- **Where:** B.Cu, between SW1.1 `SW_ON` pad (174.9, 113.8) and SW1.2 `PWR_G` pad (177.9, 113.8), x 175.95 to 176.85, y 112.6 to 115.0. Picture: `power-entry-BCu.png`.
- **Evidence (measured):**
  - `BAT_RAW` copper exists on B.Cu only: a 38.4 mm2 pour. It has no F.Cu or In2 copper and no via.
  - A cut at y 113.75 gives two strips: 172.90-173.85 and 175.95-176.85.
  - The left strip (0.95 mm) is a dead end. The BAT_IN via at (173.55, 115.5) and the Q2 drain pour cut it off from the Q2 source pads.
  - So everything from XT30+ to Q2 pins 1-3 flows through the right strip: **0.90 mm wide, about 2.4 mm long**.
- **Numbers:**
  - About 1.3 mOhm and 14 mW at 3.3 A (**calculated**, 35 um copper).
  - Current density 3.7 A/mm (**calculated**).
  - IPC-2221 external, read as if the neck were a long trace: 3.0 A at a 20 K rise, about 25 K at 3.3 A, about 115 K at 6.5 A (**calculated**). The real rise is lower because the neck is short and sits between large pours and the XT30 pin (**estimate**: below 10 K at 3.3 A).
- **Why it matters:** this is the only bottleneck in series with the whole robot. At 1.5 A ITRIP it has no margin, and if ITRIP is raised it becomes a fuse. The rev22 decision note asked for "2.6 mm or wider". That is not met.
- **Fix (one or more):**
  - (a) Put `BAT_RAW` copper on F.Cu too, through the same SW1 pin gap. Today that F.Cu area is GND pour. Add a `BAT_RAW` F.Cu pour from the XT30+ pad to the Q2 source area, and 2-3 vias 0.8/0.4 at about (176.4, 115.6 / 116.4 / 117.2) into the B.Cu `BAT_RAW` pour. This doubles the neck.
  - (b) Free the left strip: move the BAT_IN via (173.55, 115.5) down by about 0.8 mm, or delete it (three others remain), and let the `BAT_RAW` pour pass at y 114.8-115.1 into the source pad row. Check the clearance to the BAT_IN pour.
  - (c) If ITRIP ever goes above about 2 A per motor, (a) is mandatory.

### S2. BAT_IN corridor: a GND via cuts it to 0.58 mm, and the F.Cu strip has no via at the Q2 end

- **Where:** GND via at (169.76, 114.62), in the BAT_IN corridor between Q2 drain (B.Cu, pins 5-8 at x 171.82) and the via cluster at TP10 / R4.1 (172.4-174.45, 106.0-107.55).
- **Evidence (measured, cross-section at y 114.5):**
  - B.Cu BAT_IN: 0.33 + 0.25 = **0.58 mm**. Elsewhere the corridor is 1.4-2.7 mm wide.
  - F.Cu BAT_IN: the same 0.58 mm.
  - In2 BAT_IN (0.5 oz): 2.03 mm. The via at (167.3, 114.4) also cuts In2.
  - The F.Cu BAT_IN strip (168.9-171.5, y 104.3-119.65, 25.3 mm2) joins the rest of the net only at its top, through the 2.0 mm track to R4.1. It has **no via at the Q2 end**, so it carries no current.
  - Q2 drain reaches In2 through 4 vias 0.8/0.4 at x 173.55. In2 reaches F.Cu at R4 through 4 vias 0.8/0.4. That is adequate.
- **Numbers (calculated):**
  - Effective neck: B.Cu 0.58 mm plus In2 2.03 mm at half thickness gives about 1.6 mm of 1 oz equivalent, about 2.1 A/mm at 3.3 A.
  - It is under 1 mm long. Drop and loss are negligible: corridor about 0.8 mOhm, about 10 mW at 3.3 A.
- **Fix:**
  - Delete or move the GND via at (169.76, 114.62). GND is solid on In1, and the nearby via (169.4, 111.0) can also go.
  - Add 3-4 vias 0.8/0.4 at x 170.0, y 116.0-119.0 inside the F.Cu strip and the B.Cu Q2 drain pour, so that the strip works as a parallel conductor.

### S3. North-east mounting hole: screw head against the XT30 body, C40 against the boss, and no keep-out on any hole

- **Where:** hole (183.61, 109.75), 3.0 mm NPTH. Pictures: `hole-NE-top.png`, `hole-NE-bottom.png`.
- **Evidence:**
  - **Top, measured:** the XT30U silk body outline ends at x 181.45 (nose, y 109.4-110.6). That is **2.16 mm** from the screw axis. An M2.5 socket or cheese head of 4.5 mm has r = 2.25, which overlaps by 0.09 mm. A 5.0 mm pan head overlaps by 0.34 mm. The silk is used as a stand-in for the real housing (**estimate**: the XT30U datasheet in the repo gives only mated-pair dimensions).
  - **Bottom, measured:** the chassis PCB boss is 5.0 mm in diameter (`CAD/cad/solidcraft/top_cover_v22/build_v22.py`, `pcb_boss_*`). C40 pad 2 (`BAT_IN`, 0603, hand-soldered) has its nearest corner at 2.65 mm, only **0.15 mm** outside the boss rim. The board outline tolerance is ±0.2 mm and print tolerance comes on top, so the boss can land on the C40 solder fillet. D1 (bounding box 2.27 mm) already has a `d1_relief` cut in the chassis. C40 does not.
  - The four `Hole_gge830x` footprints have **no courtyard**, and the project ignores `missing_courtyard`. DRC therefore cannot see any head or boss collision on any hole. The earlier review's 0.2 mm screw-head margin at J_SERVO2 has the same root cause.
- **Fix:**
  - Add F.CrtYd and B.CrtYd circles of 5.2 mm diameter (head or boss plus 0.1 mm) to the hole footprints. Re-run DRC.
  - Move C40 about 0.6 mm further from the hole, for example to (182.43, 114.15) or rotated to the west.
  - Dry-fit the XT30 with the chosen screw. If it touches, use a 4.0 mm low-head screw or a nylon washer-less socket head, or shift the XT30 0.3 mm west. Moving the XT30 affects the BAT_RAW pour and SW1 spacing, so it is less attractive.

### S4. DRV8876 stand-in: about 1.6-2.3 W per driver at the 1.5 A limit, and no B.Cu heat spreading under the drivers

- **Evidence:**
  - P = ITRIP^2 x RDS(on,HS+LS). At 0.7 Ohm typical that is 1.57 W. At about 1.0 Ohm hot (**estimate**, x1.4) it is 2.25 W (**calculated**).
  - The DRV8874 datasheet gives RthJA = 35-36 C/W for TI's 4-layer model, and that model has a bottom-layer pad under the device.
  - On this board (**measured**): pad 17 is 3.4 x 5.0 mm on F.Cu with 8 vias 0.7/0.3 into In1. B.Cu under U6/U7 has **no GND copper**, only signal tracks (BAT_IN 0.3 mm at y 102.94-103.11 and SERVO_SIG near U7). Much of the F.Cu around the pad is taken by the motor-output pours.
  - Rise: about 57-101 K at 36-45 C/W (**calculated** from an estimated RthJA). In a closed robot at 30 C that is 87-131 C junction, at the edge of thermal shutdown for a long stall (**estimate**). DRV8874: 0.45-0.63 W, 16-28 K, no concern.
  - The factory BOM and schematic still carry 2.2k on R18/R19 and the DRV8874 part number. With a DRV8876 and 2.2k, ITRIP is 0.68 A (**calculated**). This repeats earlier S3; it is still open.
- **Fix:**
  - Add a B.Cu GND pour about 6 x 8 mm under each driver, connected to the 8 thermal vias, and reroute the BAT_IN 0.3 mm feed away (see S6).
  - Widen the F.Cu GND copper at the pad's north side (pins 15/16 side).
  - If you build with DRV8876, decide between 1.0k (1.5 A) and 1.2k (1.25 A) on the bench. Mark the choice on the hand-solder list and in the BOM before ordering.

### S5. Driver thermal pad: needs hot air or a hot plate, and the assembly order matters

- **Evidence (measured):**
  - The pad has F.Cu copper only. Its mask and paste opening is 2.46 x 3.55 mm. All 8 thermal vias are at least partly inside the mask opening, so they are open on top and tented on the bottom.
  - C9 (U6 VM bypass) and C10 (U7) sit directly under the drivers on B.Cu, at (152.2, 106.1) and (165.5, 105.0).
  - A soldering iron cannot reach the exposed pad. If the pad is not soldered, the part runs much hotter. PGND (pin 9) is a separate pin, so the driver still works electrically.
- **Fix, assembly:**
  - Fit U6/U7 first, with paste or tinned pads on the exposed pad, by hot air or hot plate.
  - Fit the bottom parts afterwards. A hot plate cannot be used once C9/C10, Q2 and the other B.Cu parts are fitted.
  - Write this order into `fab/selfbuild` checklists.
- **Fix, layout (improvement):** make the centre two vias into one plated hole of about 1.0 mm drill. Give it a 2.0 mm B.Cu pad with the bottom mask open, and keep the BAT_IN feed out of that spot (S6). The owner can then solder the pad from the back with an iron. This needs an F.Paste window cut around the hole.

### S6. BAT_IN divider feed: 80 mm of 0.3 mm unfused battery copper across the board

- **Evidence (measured):**
  - The VBAT divider top resistor R1 (39k) sits at (116.6, 102.7) on the far west. Its supply is BAT_IN, routed on B.Cu at 0.3 mm from (173.0, 107.7) along y 102.94-103.11 under both drivers, then to (138.2, 105.0) and on to R1. BAT_IN copper totals F 20.4 + B 81.2 mm.
  - The rest of this route is at full battery potential with no current limit. A short anywhere along it (screwdriver, chip, crushed board) can blow the 0.3 mm trace: about 1.0 A at a 10 K rise (**calculated**, IPC-2221).
- **Fix:** move R1 next to the BAT_IN source, for example beside TP10 or U19. Then route the 39k-limited `VBAT_RAW` node across the board. C31 (100 nF at the ADC) already filters the high-impedance node. This also clears B.Cu under the drivers for S4.

### S7. SERVO_SIG: a 150 mm loop round the whole board, 0.25 mm from motor pours

- **Evidence (measured):**
  - The route is 150.4 mm long (F.Cu 29.6, B.Cu 120.8) with 4 vias. The shortest connection between its pads is 32.3 mm, a ratio of 4.7.
  - From R34 (130.7, 90.9) it goes north to y 83, east to x 171, south past U7 between the M_L_2 and M_R_1 pours, then west along the south edge at y 119.2 back to J_SERVO1 (114.0, 118.6).
  - On B.Cu, 24.6 mm of it is within 1 mm of motor output copper (min gap **0.25 mm**). It crosses the In2 GND / BAT_SYS split, which is its reference plane.
  - The loop encloses both motor drivers. It ends at an external cable.
- **Risk (estimate):** servo pulse jitter while motors PWM; ESD from the servo cable reaches GP9 only through R34 330R. The pulse is 50 Hz with about 1-2 ms high time, so a few spikes are tolerable. The loop is still the worst-routed net on the board.
- **Fix:** reroute SERVO_SIG directly. From R34 (130.7, 90.9), go south along x 128-130 on B.Cu over In2 GND (x < 143.5), then to J_SERVO1.3 (114.0, 118.6). The path is about 35-45 mm, it stays away from the drivers, and it needs no via or one. Delete the old route, including the run along y 119.2.

## Improvements

**I1. BIN_R detour.**
- 114.5 mm with 8 vias. The shortest connection between its pads is 35.9 mm.
- It runs around the west and south of the board to U7.2 (159.7, 103.88). It has a 0 degree fold-back at (126.67, 89.67), and one segment is duplicated.
- It keeps more than 2 mm from motor and charge-pump copper (**measured**), so it is not a functional risk.
- Fix: reroute through In-layer-free corridors on F.Cu (y 98-101), or reorder the GP pin assignment in firmware so that AIN_R/BIN_R sit next to each other.

**I2. Charge-pump VCP capacitors are far from pin 12.**
- VCP_L is 9.3 mm of 0.2 mm track: from pin 12 (152.2, 105.83) east to x 157.0, then back to C19 (155.7, 108.88). VCP_R does the same to C21. The loop is about 15 mm2 (**estimate**). TI asks for these as close as possible.
- Fix: rotate C19/C21 and place them north-east of pin 12, or route pin 12 straight down to the capacitor pad. The BAT_SYS 0.4 mm track and via from pin 11 must then move 0.5 mm.

**I3. IPROPI filtering.**
- I_MOTOR_R runs 0.25 mm from M_R_1 for 4.1 mm on F.Cu and 0.6 mm for 3.9 mm on B.Cu (**measured**). I_MOTOR_L is at 0.98 mm.
- tBLK 1.1 us + tDEG 0.6 us cover most edges. The datasheet (section 7.3.3.2) suggests 10 nF on IPROPI where transients are longer.
- Fix: add a DNP 0603 pad pair from IPROPI to GND at R18/R19, and pull I_MOTOR_R 0.5 mm away from the M_R_1 pour.

**I4. Courtyards on the mounting holes.**
- Fix: add 5.2 mm courtyards to the hole footprints (see S3). Then stop ignoring `missing_courtyard`, so that the next board catches this kind of collision.

**I5. Clean up the scripted tracks.**
- 6 exactly duplicated segments: PWR_G 5, BIN_R 1.
- 223 segments shorter than 0.2 mm (GND 45, 3.3V 27, BAT_IN 19, LINE_L 17, PWR_G 12, ...).
- 0 degree fold-backs at PWR_G (177.9, 113.8 / 114.2; 178.4, 117.8; 179.0, 115.3 / 117.2), SERVO_SIG at R34 (130.7, 90.9), and the two GND B.Cu points (150.85, 99.4) and (176.1, 101.9).
- 53 junctions with an inside angle below 89 degrees (**measured**). Most are 45 degree T-joins.
- These are harmless to the fab, but they make edits error-prone and hide stubs. Fix: run KiCad "Cleanup Tracks & Vias" (merge collinear, remove duplicates) on a copy and DRC it.

**I6. Vias in or touching SMD pads.**
- C36.2 GND has a via at (183.5, 87.5) on the pad edge. C36 is placed by JLCPCB, so the open via can steal solder.
- Vias overlap the pad ring at D1.1 (178.3, 104.6 and 106.0), TP10 (172.4, 106.0), R33.1 (182.3, 118.7) and C38.2 (184.2, 98.1). C13.2 (hand-fitted) also has one.
- Fix: move each via 0.3-0.5 mm off the pad.

**I7. Buck feedback and input capacitor return.**
- FB (U18.1 = +5V) gets its voltage through a 0.8 mm loop of about 17 mm. The loop goes round C32, from C35 (180.4, 96.4) through (175, 96.4) and (170.3, 92.5) to (174.36, 90.55).
- The GND pad of C32 (10 uF) is at 169.03, 7.6 mm from U18.4 GND, so its return goes through In1. The high-frequency loop through C33 is short (2 mm), so this is not a problem.
- Fix: feed FB from C36 (180.5, 88.4) across the top, and turn C32 so that its GND pad faces U18.4.

**I8. Motor wire pads are FULL-connected to F.Cu and B.Cu pours.**
- M1/M2: 2.4 mm pads with 1.3 mm holes, pours of 38-65 mm2 each side, plus 6-8 stitching vias.
- Hard to wet with a small iron. Fix: use thermal spokes of 4 x 1.0 mm for the THT pads only (zone setting THT_THERMAL), or plan on a 60-80 W iron.

**I9. ESD at external connectors.**
- D1 is the only TVS (on BAT_SYS).
- Opponent and line sensors pass through SN74LVC1G17 buffers, which is good. START_MODULE, SERVO_SIG, the HC-06 header and the OLED / I2C lines go straight to the RP2040, with at most a series resistor (R34 330R on servo).
- Fix: footprints for 0402 ESD diodes (for example a 5 V unidirectional array) on START and SERVO_SIG, which are the two lines with cables that leave the board in a match.

## Notes

**N1. Q2 gate network at 3S is within limits.**
- VGS = Vbat x 470k / 517k: 11.45 V at 12.6 V, 11.86 V at 13.05 V (LiHV 3S), 7.64 V at 8.4 V, 5.45 V at a 6.0 V sag (**calculated**). All are below the ±20 V rating given in `rev22-power-switch.md`. The AO4447A datasheet is not in `docs/datasheets/`, so I did not re-read the rating.
- C41 4.7 uF (gate-source) holds VGS near 0 at plug-in. R33 1k gives about 5 ms turn-off.
- Q2 loss at 3.3 A is about 0.1 W (**calculated**, about 8-9 mOhm hot). Copper: drain 60 mm2 B.Cu + 89 mm2 In2; source 38 mm2. No thermal concern.
- There is no reverse-polarity protection; XT30 is keyed.

**N2. Power vias.**
- BAT_IN: 4 vias 0.8/0.4 at the Q2 drain, 4 at R4.1. BAT_SYS: 3 vias 0.8/0.4 at R4.2 into In2.
- That is about 1.1 A per via at 3.3 A (**calculated**); fine. At 6.5 A, add 2-3 vias at R4.2.
- BAT_SYS reaches each VM pin through 2 vias 0.7/0.3 and a 0.4 mm F.Cu track of 1.35 mm.

**N3. PGND.** U6.9 and U7.9 reach the exposed pad through a 0.4 mm track of 1.6 mm; IMODE (pin 7) and GND (pin 15) do the same. That is fine at 1.5 A. At a 6 A ITRIP, widen to 0.8 mm or pour.

**N4. VM decoupling.**
- C9 and C10 (100 nF) sit directly under the VM pins on B.Cu, reached through 2 vias. Bulk is C11/C13, 470 uF 25 V, about 9 mm away through the In2 BAT_SYS plane.
- This meets the datasheet intent. A 0.1 uF on F.Cu next to pin 11 would be a better choice than one on the bottom, but there is no room.

**N5. AP63205 layout is good.**
- VIN-GND hot loop through C33 (0603, about 2 mm from the pins). SW node is about 3 mm at 0.6-0.8 mm wide. BST capacitor C34 is beside the pins.
- In1 GND is solid under the buck and In2 is BAT_SYS. No signal on F.Cu or B.Cu comes within 1 mm of SW_BUCK (**measured**).
- Inductor ripple at 12.6 V is about 0.58 A (**calculated**, 4.7 uH, 1.1 MHz).

**N6. INA237.**
- Kelvin taps: INP leaves R4.1 at its north edge (173.5, 104.85) and INN leaves R4.2 at its north edge. The load current enters and leaves near the pad centres, so the taps are close to true Kelvin.
- R5/R6 10R with C38 100 nF give an 80 kHz differential filter (**calculated**). A0 = A1 = GND gives I2C address 0x40, with no clash with SSD1306 at 0x3C.
- Shunt drop is 6.6 mV at 3.3 A. VBUS = BAT_IN.

**N7. Ground.**
- In1 GND is one piece over the whole board, with no slots. The XT30 GND pin is FULL-connected to it.
- The F.Cu GND pour is in 37 pieces, each stitched by vias. B.Cu signals reference In2, which is split into GND (west), BAT_SYS and BAT_IN. Every net that crosses the split is slow (PWM 20 kHz, I2C, servo), so this is acceptable.

**N8. Fab rules.**
- Min track 0.15 mm (U19 BAT_IN branch; U17 note in the earlier review). Clearance is 0.15 mm by rule, 0.2 mm by default.
- Vias are 0.7/0.3 (0.2 annular) and 0.8/0.4. Mask web at the HTSSOP is 0.26 mm (pad 0.45, margin -0.03).
- All inside JLCPCB's 4-layer standard process. No blind or buried vias.

**N9. Mechanical.**
- SW1 knob reaches about 3.2 mm past the south edge (accepted earlier; the cover has a pocket). The SW1 right frame leg is 2.55 mm from the NE hole axis, which is fine with a 4.5 mm head.
- The SW1 frame legs are unconnected metal. Copper-to-edge is 0.7 mm or more (DRC).
- Hole spacing is 75.00 x 25.02 mm on the board against 75.0 x 25.01 mm on the chassis (**measured** in both files).

**N10. Earlier claims re-checked.**
- "No layout blocker" (2026-12-22, 2026-12-23): agreed.
- "BAT_IN keep 2.6 mm or wider" (decision note): **not met** (S2).
- "D1 2.3 mm from hole": D1 bounding box is 2.27 mm (**measured**), and the chassis relief exists.
- "SERVO_SIG 0.3-0.6 mm from motor pours": measured min 0.25 mm.
- "I_MOTOR_R 0.25 mm from M_R_1": confirmed.
- DRC/ERC counts match the earlier reviews (same 22 warnings).

## Not checked

- I did not view Gerbers or exported fab files; this review read the board file only.
- No current-flow solve: the project tool `pcb-current-check` needs PyMuPDF, which is missing in the KiCad Python, and it models two layers only.
- I did not re-read the AO4447A, KLS7 switch or XT30U body drawings.
- No 3D fit, no thermal simulation, no hardware measurement.
