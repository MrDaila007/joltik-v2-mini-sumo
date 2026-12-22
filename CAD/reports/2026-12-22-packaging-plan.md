# Joltik V2 packaging plan: Rev 2.2 board in the case

Date: 2026-12-22. Branch `rev2.2`. Planning only: no CAD model or PCB file was edited. Nothing was committed.

Owner decisions applied: change the case, not the board; RP2040-Zero on 2.54 mm pin headers; HC-06 is removable and for debugging only; battery and motor masses unknown.

Labels: **M** = measured from models or tool output. **A** = assumed. Board geometry: `HEAD`, exported with `kicad-cli pcb export step` to `PCB/.work/cadplan/`. TSOP, keys, headers and HC-06 have no 3D model in the export, so they are boxes (A).

## 0. The plan in short

| # | Change | Part |
| --- | --- | --- |
| 1 | Board on 2.0 mm integral bosses; cavity 80.0 -> 80.6 | chassis |
| 2 | Cable notch in the front cross wall | chassis, logo backing, top plate |
| 3 | One large opening over the board, new full-width rear crossbar | top plate |
| 4 | New PETG cover: low rear deck, high front hump | new part `electronics_cover` |
| 5 | Trim the two arm tips | charger port |
| 6 | Break the lower front edge | front plate |

## 1. Coordinates and zones

Base plate bbox minimum at (0,0,0). +X across the width, +Y from front to rear, +Z up, mm. Ground is Z -4.5 (tyre bottom). **The front is -Y, so +X is the robot's left.** "Left/right" below is the robot's own.

Board orientation (only one fits): component side up, sensor headers to the front, XT30 / switch / motor pads to the rear. Robot X = 195.11 - KiCad x; robot Y = KiCad y - 61.97.

![top, lower layer](2026-12-22-plan-top-lower.png)
![top, board and top plate](2026-12-22-plan-top-upper.png)
![side](2026-12-22-plan-side.png)

The sketches are projections; the cover is drawn as an outline only.

### Zone map

| Item | X | Y | Z | Source |
| --- | --- | --- | --- | --- |
| Base plate / chassis | 0..98 / 1..97 | 0..87 / 1..56 | 0..3 / 3..27 | M |
| Line sensors | 2..10 and 88..96 | 3..15 | 1..4 | M, identified by shape (A) |
| Front opponent sensors | 23..45 and 52..74 | 6..27 | 5..19 | M (A) |
| Side opponent sensors | -0.8..13 and 85..99 | 25..45 | 5..20 | M (A) |
| Battery | 24.5..73.5 | 27.4..55.8 | 4.9..23.0 | M model; real pack unknown |
| Weight boosts | 10..23.5 and 74.5..88 | 20..55 | 5..15 | M |
| Motors + brackets | 8..47 and 51..90 | 57..87 | 3..18.5 | M |
| Wheels | 1.5..20.5 and 77.5..96.5 | 58.5..85.5 | -4.5..22.5 | M |
| Charger port | 20.5..77.5 | 56.3..88.5 | 18..27 | M |
| Servo mount | 25..74 | 62..87 | 28..46 | M |
| **Board** | 9.0..89.0 | 20.3..58.4 | **25.0..26.6** (2.0 boss) | M + plan |
| RP2040-Zero PCB | 64..87.5 | 26.6..44.6 | 29.1..30.1 | stack A |
| USB-C receptacle (faces +X) | 82.7..90.1 | 31..40 | 30.1..33.3 | stack A |
| OLED 0.91" | 20.7..56 | 26.3..38.6 | 37.6..40.5 | underside 11 above board, owner |
| C11 / C13 | 26..51 | 24..37 | to 37.2 | M |
| Front headers (start, sensors, lines) | 16.7..81.7 | 21.5..24 | 26.6..35.1 | footprint M, height A |
| KEY3 / KEY1 (centres 53.6 / 63.2, 53.3) | 51..66 | 51..56 | to 28.1 | position M, 1.5 height A |
| TSOP | 70..77 | 53..56 | to 33.6 | A |
| XT30 + mating plug | 14..23 | 45.5..50.5 | 38.6 / 48.6 | A |
| SW1 body / knob | 10.7..23.7 / 14.7..20.7 | 51..57.7 / 57.7..61.7 | to 32.3 / 27.9..30.9 | datasheet via PCB doc, not a sample |
| Motor pads M1 (right) / M2 (left) | 30..35 / 44..49 | 53.6 | 26.6 | M |
| HC-06 header | 79..88 | 53..55.4 | 26.6 up | footprint M |

RP2040 stack (A): header plastic 2.5 + module PCB 1.0 + USB-C shell 3.2 = **6.7 mm above the board**. Low-profile or longer headers change the USB slot height. Header pin tips stick about 1.5 mm above the module.

Height under the board with 2.0 bosses: gap to battery 2.0. Bottom SMD 1.34 leaves 0.66; THT and DIP leads (1.71) must be trimmed to 1.5 or less, leaving 0.5. Put 0.2 mm Kapton on the battery. **C14 stays unfitted** (10.6 mm tall, bottom side).

## 2. Conflicts and the case change for each

### 2.1 No gap board to battery -> bosses 2.0 (main chassis)

- Four bosses Ø5.0 x 2.0 on the existing ledges, holes (11.5, 22.76), (86.5, 22.76), (11.5, 47.78), (86.5, 47.78). Ø5, not Ø6, to stay clear of D1 (courtyard edge about 2.3 mm from the hole centre).
- Screws M2.5 x 10 with nuts under the ledges (A, check ledge access). M2.5 also clears the SW1 frame leg.
- Integral bosses instead of loose spacers: nothing to lose during a swap.

### 2.2 Board 80.02 in an 80.0 cavity -> 80.6 (main chassis)

Widen to X 8.7..89.3 at ledge and board level. 0.3 per side. The wall there is several mm thick.

### 2.3 Cables have no way up (new finding, replaces "route through the front gap")

The chassis front cross wall ends at Y 19.7 and fills Z 21..27; the board starts at Y 20.33 (M). The 0.6 mm gap passes nothing.

- Chassis: notch X 36..60, Y 14..20, Z 12..27 (keeps at least 4 mm of wall, Y 10..14).
- Logo backing: same notch, X 36..60 (the part becomes two pieces or keeps a thin front skin).
- Top plate: notch X 36..60 from the big opening forward to Y 16.2 (1.5 mm web left at the front edge).
- Check in section before cutting: front sensor chambers are close at X 38 and 60.

### 2.4 KEY1/KEY3, USB, switch, motor wires under the top plate -> one opening (top plate)

The plate underside is Z 27, the board top Z 26.6: 0.4 mm. Small windows do not work; the steel must not be over the parts at all.

- Opening X 9..89, Y 20..60.5.
- Knob notch X 10..20.9, Y 60.5..63.
- **The opening alone cuts the plate in two** (M). Add a full-width crossbar X 1..97, Y 60.5..68, and extend the outer rails to meet it. With it the plate is one piece (checked by boolean). It is above the tyres by 4.5 mm.
- Width stays 97, length unchanged. Volume 3411 -> about 2916 mm3 (-3.9 g).
- The 10 holes stay. The two half-holes at (22.5, 59.3) and (75.5, 59.3) disappear (see 2.5).
- Strength: 8 mm side rails on the side panels and 4 screws, 7.5 mm crossbar; the cover screwed on top stiffens it. 1 mm steel rails can still bend in a hit on the rear: check on the first build.
- Cut file: no DXF for this plate exists in `CAD/CUT/`; a new one is needed.

### 2.5 Board overlaps the charger port by 2.1 mm -> trim arm tips (charger port)

- Remove both arm tips for Y < 58.9 (local Y < 2.6), round R1.5. This also gives 0.5 mm to the board edge and keeps clear of Q2 underneath.
- The ear holes at Y 59.3 go away. The port stays held by its four rear M3 screws with hex nuts. **Confirm nothing else screws into the ears.**
- A notch instead of a trim leaves under 1 mm of arm, so it is not proposed.

### 2.6 Buttons, switch and protection -> new `electronics_cover` (PETG)

Outline X 2..96 (flanges), walls about X 8..92, Y 20.5..61.5, 1.5 mm walls. Screwed with M3 through the existing plate holes (5, 50.3) and (93, 50.3), plus two new holes (5, 24) and (93, 24) in plate and chassis (the existing front holes are under the logo backing; check the chassis below the new ones).

| Zone | Size | Purpose |
| --- | --- | --- |
| Front hump, Y 20.5..45 | inner top Z 42, outer 43.5 | OLED (40.5), caps (37.2), header cables, USB |
| OLED window | X 22..55, Y 27..38, 1 mm polycarbonate | read the display, protected |
| Front wall notch | X 36..60, bottom up to Z 38 | cables from the plate notch |
| Low deck, Y 45..61.5 | inner top Z 33, outer 34.5 | keys reachable |
| KEY1 / KEY3 | Ø10 holes, chamfered | top access (rule); caps are 5 mm below the deck |
| Switch pocket | open top, X 12..23.5, Y 50..63.5, rim Z 33, closed wall behind the knob | side travel by fingertip or tool from above; knob is recessed. Mark ON toward the centre (+X), OFF outward: **verify with a meter** |
| XT30 chimney | opening X 11..27, Y 43..53, wall to Z 46 | plug from above; 2.6 mm of plug still shows |
| USB slot | +X wall, Y 29..43, Z 28..36 | plug comes in above the top plate; no notch in plate or side panel |
| TSOP | Ø8 hole at about (73.7, 54), guard rim to Z 36; TSOP legs bent, lens up | line of sight (rule) |

Rules check: keys from top, switch from top, knob inside the body outline, sensors and controls covered, no sharp edge added (R1 on all outer edges), lower plane unchanged, footprint unchanged. Without the cover the keys and USB are fully open for bench work.

USB plug check (A): overmold 12 x 7 centred at Z 31.7 spans 28.2..35.2, above the plate top 27.99. Receptacle face X 90.1, so the wall slot must be larger than the overmold.

TSOP: on straight legs it looks forward into the RP2040 and the hump, and rearward at the servo mount. Lens-up is a board-assembly change only, not a layout change. Test with the real remote before finalising.

### 2.7 Front plate edge

0.3..0.5 mm radius on the lower edge and corners (file by hand, note on the drawing). The feeler test is unaffected.

### 2.8 Cheaper on the PCB, excluded by the owner decision

| Case change | PCB alternative |
| --- | --- |
| Trim port arms | 2.5 mm corner notches or a 2.5 mm shorter rear edge |
| Widen cavity | 0.3 mm off each side edge |
| Switch pocket and knob notch | switch moved inboard |
| Bosses (partly) | no bottom-side switch circuit or THT near the battery |

### 2.9 Not solved here

- Overall width over the side sensors is **99.7 mm** (-0.84..98.84, M): 0.3 mm margin. Measure the real sensors mounted.
- Battery removal needs the cover (4 screws), then plate and board. Allowed between rounds, but slow. The top plate stays screwed only if the board can be lifted through the opening: opening 80 x 40.5, board 80.02 x 38.05, so **widen the opening to X 8.8..89.2** (rails 7.8). Add a notch to X 90.5 at Y 30..41 for the USB receptacle, which overhangs the board; the knob notch already covers the switch. Confirm on the model.

## 3. Cable list

Lengths are cut lengths with slack, estimated from the model (A). All sensor cables go: sensor, forward inside the chassis, up through the X 36..60 notch, into the cover, into the front header. Use **right-angle** header plugs (wire leaves at about Z 37); straight DuPont housings reach Z 49 and hit the hump.

| Cable | From | To (header pin X) | Length | Connector | Route |
| --- | --- | --- | --- | --- | --- |
| Front opponent L | left front sensor | SEN_FL, 5V_SEN (57.8) | 80 | 3-pin 2.54 | direct to notch |
| Front opponent R | right front sensor | SEN_FR (50.2) | 80 | 3-pin | direct to notch |
| Side opponent L | +X side sensor | SEN_L (73.0) | 130 | 3-pin | forward along +X side cavity |
| Side opponent R | -X side sensor | SEN_R (65.4) | 130 | 3-pin | forward along -X side cavity |
| Line L | +X front corner | LINE_L, 3.3V_SEN (42.4) | 120 | 3-pin | through the chassis front pockets |
| Line R | -X front corner | LINE_R (34.8) | 110 | 3-pin | same |
| Battery | pack | XT30 (18.7, 48) | 130 min. | XT30, 16-18 AWG | front of pack, notch, back along -X inside the cover, plug down |
| Motor R | -X motor | M1 (30..35, 53.6) | 70 | soldered | over the board rear edge, down through the U of the charger port |
| Motor L | +X motor | M2 (44..49, 53.6) | 70 | soldered | same |
| Balance lead | pack | charger port (rear) | unknown | pack connector | over the battery (1.7 mm high at most) or front route: open |
| HC-06 | module | U13 header (79..88, 54) | none | 4-pin | plugs in with the cover off; never fitted in a match |
| Start IR | on board | - | - | - | START header (22.9) stays free for an external start module |
| Servo | servo | **no connector on Rev 2.2** | - | - | see open question 3 |

Check the sensor type against the header: FC_VSEL / SEN_FC (front centre) is unused because the chassis has no centre sensor. Check HC-06 pin order against U13 (1 TX, 2 RX, 3 GND, 4 3.3V) before plugging.

Routes need tie points: leave a 3 x 2 mm tie slot beside the chassis notch, and keep motor wires away from the wheels and the crossbar edge (sleeve them).

## 4. Mass budget (limit 500 g)

Volumes M, densities A (steel 7.85, aluminium 2.70, silicone 1.15, PETG 1.27 at 100 %).

| Item | g | Status |
| --- | ---: | --- |
| Custom parts, current (from the CAD review) | 373 | calculated |
| Top plate change | -4 | calculated |
| Electronics cover (about 12.5 cm3) + OLED window | +17 | estimate |
| Bosses, notches, port trim | 0 | estimate |
| Board with parts: bare 80 x 38 about 10, RP2040 3, OLED 2, caps 3, XT30 2.5, switch, headers, rest about 7 | 28 | estimate |
| **Subtotal** | **414** | |
| **Left for everything below** | **86** | |
| Motors x2 | ? | owner will weigh |
| Battery | ? | owner will weigh |
| Opponent sensors x4, line sensors x2 | ? | weigh |
| Servo + gears + flags | ? | weigh |
| Screws, nuts, pins | ? | weigh |
| Wires, XT30 plug, sensor connectors | ? | weigh |

86 g looks tight for that list. Reserves: two weight boosts 59 g (remove first); servo, gears and servo mount if the flags are dropped (mount about 10 g plus servo); printed parts below 100 % infill. With boosts out the margin is about 145 g. HC-06 is not counted.

## 5. CAD task order

Work on copies under `CAD/cad/solidcraft/_plan_v22/` or new revisions, as the owner prefers. After every step: body valid and single, bbox and volume recorded, screenshot, interference against the board STEP.

| # | Task | Files | Check after |
| --- | --- | --- | --- |
| 0 | Measure hardware: RP2040 stack, XT30 mated height, switch sample, battery, motor terminals, sensor cables | - | update section 1 |
| 1 | Reference bodies: board STEP + boxes for missing models, in an assembly | `_plan_v22/refs` | positions match section 1 |
| 2 | Bosses, cavity 80.6, cable notch, two front holes | `main_chassis/` | 0 mm3 overlap with board; wall >= 1.5; section through the notch vs sensor chambers |
| 3 | Arm tips | `charger_port/` | 0.5 mm to board; one body; nut pockets untouched |
| 4 | Opening, crossbar, notches, new holes; new DXF | `top_plate/`, `exports/dxf/` | one piece; no overlap with board, port, servo mount; width <= 97 |
| 5 | Notch | `logo_backing/` | logo still supported |
| 6 | New cover | `electronics_cover/` | all zones of 2.6; no overlap with front plate, logo, servo mount, XT30 plug; printable without supports in the key deck |
| 7 | Edge break note | `front_plate/` | drawing only |
| 8 | Assembly | `assembly/build_assembly.py` | envelope < 100 x 100; feeler; full interference; mass table with real weights |
| 9 | Print chassis notch + cover as a test fit before cutting steel | - | real board, cables, USB plug, remote test |

## 6. Open questions for the owner

1. Weigh motors, battery, sensors, servo, screws. Is the modelled 49 x 28.35 x 18.11 battery the real one, and is there a balance lead to the charger port?
2. What is the charger port used for, and does anything screw into its two arm tips?
3. The flag servo has **no connection on the Rev 2.2 board** (no SERVO net or header). Drop the flags (saves mass), or power the servo some other way?
4. Which headers for the RP2040-Zero (height), and are right-angle sensor plugs acceptable?
5. May the TSOP be soldered bent with the lens up?
6. Is an 8 mm steel rail with a printed cover acceptable for the top plate, or would you rather have a thicker (1.5 mm) plate?
7. Which opponent sensors are fitted (needed for width and connectors)? Ask the organisers about active IR sensors.

## 7. Owner decisions (2026-12-22, afternoon)

- Change the case, not the PCB. Steel top frame with rear crossbar + printed PETG electronics cover (windows for keys, OLED, USB, TSOP, recessed power-switch pocket).
- RP2040-Zero on 2.54 mm pin headers. HC-06 is debug-only and removable.
- TSOP soldered with bent leads, lens up, seen through a cover window.
- Charger port: option B of `2026-12-22-charger-port-redesign.md` (cut the side arms, keep the rear block on the same 4 screws). It holds the battery XT30 and the balance JST-XH for charging in the case; the battery feeds the board XT30U and the rear port through a Y-lead, so the rear XT30 stays live with the power switch OFF: cap it during matches.
- Flag servo stays: servo header on GP9 (front-centre sensor OR servo per robot, R16 selects), servo powered from a separate supply (see `journal/decisions/2026-12-22-rev22-servo-gp9.md`).
- Coordinator note: a 4-pin JST-XH balance lead means a 3S pack. The TA6586 board is 2S ONLY (PCB rule); a 3S pack is allowed only with the DRV8874 board. A 2S pack has a 3-pin balance lead.
