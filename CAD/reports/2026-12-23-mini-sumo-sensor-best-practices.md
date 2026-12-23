# Mini sumo opponent sensor layouts: 4 and 5 sensors

Date: 2026-12-23. Branch `rev2.2`. No CAD, PCB or firmware source was changed. Not committed.

Follows [sensor research](2026-12-22-sensor-placement-research.md) and [v22 sensors and ballast](2026-12-22-v22-sensors-ballast.md). Script: [best_practice.py](../cad/solidcraft/_plan_v22/sensor_coverage/best_practice.py) (imports the 2026-12-22 model, does not change it).

Labels: **S** stated by the source, **F** read from the source's design file (measured by us), **I** inferred from a photo or drawing, **A** assumed.

## Summary

- Published 5-sensor layouts agree well: **centre 0 deg, two diagonals at about 35-45 deg outward, two sides at 90 deg**.
- Published 4-sensor layouts do not agree: two sides at 90 deg plus a front pair that is parallel, toed out about 35 deg, or crossed.
- I found **no evidence that any of these patterns wins more**. There are no measured comparisons, and no build log from an All Japan or RobotChallenge top robot with angles.
- Recommendation: **keep the built v22 (front 5 deg out, sides 90, GP9 = servo)**, then measure the sensor's beam. A fifth sensor pays off only if the front pair is also turned out to about 25 deg, and it does not fit today.

## 1. Sources and layouts

Angles are from straight ahead, positive = outward. Almost no source gives mounting height or spacing.

| Robot or source | n | Sensor | Layout | Basis | Reasoning given |
| --- | --- | --- | --- | --- | --- |
| [WapolBot](https://github.com/OPRobots/WapolBot) (OPRobots) | 3 | Sharp GP2Y0A41, analog | 0, +-41 | F: pocket walls in `WapolBot Base Sensores.stl`; 3 | none |
| [Miras](https://github.com/Dominik-Workshop/miras) | 6 | VL53L0X | +-12.5, +-37.5, +-62 | F: Eagle part rotation in `main_board.brd`, assuming rotation 0 looks forward | "great detection range" (about the sensor) |
| [InvisiblePower V1](https://blog.jsumo.com/invisiblepower-minisumo-robot-v1-1-team-robotikajjg/) | 4 | JS40F | front +-35 "not crossed over", sides 90 | S | none; V1.5 added a centre VL53L0X, I2C reads lagged the loop |
| [Kivi thesis, fig. 1.7](https://jakubkivi.github.io/assets/portfolio/calk/Minisumo%20robot%20with%20an%20opponent-lifting%20system.pdf) (Polish) | 5 | - | 0, about +-40, sides 90 | S as one of two layouts seen at competitions; angle I from the drawing | "slightly wider field of view" |
| same | 4 | - | sides 90 plus **crossed** front pair, about 35-45 inward | S, angle I | "slightly better distance information" |
| [ShadowSumo V1](https://blog.jsumo.com/shadow-sumo-ktu-robotics/) | front 2 | JS40F, Sharp 340 | tried 25, 30, 35; thinks it competed with 25 | S | not settled; alternating left/right detections made it oscillate, fixed with a time window or a straight/crossed front sensor |
| [JSumo Black Magic](https://www.jsumo.com/blackmagic-mini-sumo-robot-kit-full-kit), [XMotion build](https://blog.jsumo.com/how-to-make-mini-sumo-robot-with-xmotion/) | 5 | JS40F | left, left diagonal, middle, right diagonal, right | S names; 3 front openings + sides I from photos, angles not given | none |
| [AsimUFF](https://github.com/AsimUFF-Robotica/Mini-Sumo) | 5 | JS40F | front, front L/R, side L/R | S (pin names), angles not given | none |
| [mihai2500](https://github.com/mihai2500/Minisumo-Codebase) | 5 | digital | centre, R, L, R90, L90 | S (pin names) | none |
| [UltiBot](https://github.com/OPRobots/UltiBot) | 6 | Sharp GP2Y0E03 | about 180 deg arc in front | S, angles not given | position from a weighted centroid; 75 samples debounce |
| [Forbot, RoDAP](https://forbot.pl/forum/topic/16575-rodap-robot-minisumo/) | 4 | TSSP77038 | not given | S | sensors saw the floor and their own chassis until shrouded |
| [UPS thesis](https://dspace.ups.edu.ec/handle/123456789/34764) (Ecuador) | 3 | JS40F | front and both sides | S | weighted position for PID |
| [victorcuriel1](https://github.com/victorcuriel1/500g-sumo-robot) | 4 | - | 2 front, 2 side | S, angles not given | attack on both front |
| [Pololu Covert Ops](https://www.pololu.com/blog/540/patricks-mini-sumo-robot-covert-ops) | 4 | short-range proximity | front, rear, two sides | S | range was too short |
| [511-Minisumo](https://github.com/erico-san/511-Minisumo) | 2 | E3ZC laser photoelectric | height and angle still open | S | 60 cm range |

Supporting evidence, not layouts:

- [IJMERR 2021](https://www.ijmerr.com/uploadfile/2021/0709/20210709022040522.pdf) (nano sumo, VL53L0X / VL6180X): a parallel pair locks on the centre, a diverging pair sees wider but leaves a dead zone ahead that grows with distance; adding a centre sensor closes it. Measured half-angles are roughly 5-23 deg and shrink with distance.
- [IJMERR 2020](https://www.ijmerr.com/uploadfile/2020/0720/20200720015441936.pdf): black targets tilted more than about 15-30 deg are often not seen at all. Range on a wedge robot is much lower than on a flat sheet.
- [JSumo JS60F](https://www.jsumo.com/js60f-infrared-sensor-60cm-range-with-background-suspension): +-10 deg, 15.7 x 12.9 x 11.7 mm (S). [JS40F](https://www.jsumo.com/js40f-digital-distance-sensor-min-40-cm-range): no beam angle published.

Searched in English, Japanese, Turkish, Spanish, Portuguese and Polish. Japanese and Turkish searches gave no layout with angles. Several Wroclaw university reports and GitHub code search were not accessible.

## 2. Patterns and trade-offs

| Pattern | Good | Bad |
| --- | --- | --- |
| Parallel or 0-5 deg pair + sides | wide, simple "ahead" signal | large holes between front and side |
| Pair toed out 25-35 deg + sides, no centre | wide front arc | hole dead ahead; both rarely on; oscillation |
| Crossed pair + sides | strong overlap close in | same hole far away at our spacing |
| Centre + diagonals + sides | centre gives "ahead", diagonals fill the holes; no need for "both on" | fifth input, a front opening, more space |
| Front pair + sides + rear | no large rear gap | costs the servo; front unchanged |

Other factors (not modelled):

- **Spacing.** With a narrow beam, two parallel beams only both see a 100 mm target if the lens pairs are closer than the target width. Our 34 mm is fine.
- **Height.** Too high misses low wedges and flags pass under or over; too low sees the ring and white line. One builder reports mounting level is fine because nearly every robot is over 10 mm tall; another regretted mounting too high. Keep 17 mm, level.
- **Interference.** Keep emitters from reflecting inside our own shell (RoDAP). Mirror or foil fronts used by others (Miras, StealthMamut) defeat IR sensors, but our rules copy forbids coatings that reduce detectability and "blinding" sources; see the 2026-12-22 note.

## 3. Model

Same 2D model and limits as 2026-12-22: 100 mm disc opponent, cone half-angle 3 / 8 / 15 deg (A), range 400 / 800 mm (A). **Only the headings come from the sources.** Every layout uses our positions (front pair +-17 mm, sides at +-48.5). Window clipping, floor, tilt and reaction time are not modelled, so crossed and toed-out layouts from other robots are not reproduced exactly.

"Front holes": share of the +-60 deg, 130-450 mm sector seen by nothing. "Ahead": centre sensor on, or both front sensors without a centre.

Half-angle 8 deg, range 400 mm:

| Layout | Seen now % | Front holes % | Ahead any / both % | "Ahead" width at 250 mm, deg | Start facing, at 800 mm: seen at once % |
| --- | ---: | ---: | --- | ---: | ---: |
| 4a **built v22**, 5 out | 30 | 59 | 100 / 100 | 20 | 64 |
| 4b parallel | 28 | 66 | 100 / 100 | 30 | 50 |
| 4c crossed 35 | 35 | 42 | 14 / 14 | 0 | 32 |
| 4d 35 out | 35 | 44 | 0 / 0 | 0 | 26 |
| 4e 15 out | 34 | 46 | 54 / 54 | 4 | 69 |
| 4f old v21, 30 out | 35 | 44 | 0 / 0 | 0 | 37 |
| 5a built + GP9 centre | 30 | 59 | 100 / 100 | 36 | 64 |
| 5b centre + diag 25 | 39 | 30 | 100 / 6 | 36 | 93 |
| 5c centre + diag 40 | 42 | 18 | 100 / 0 | 36 | 62 |
| 5d centre + diag 15 | 34 | 44 | 100 / 54 | 36 | 86 |
| 5e built + rear | 39 | 59 | 100 / 100 | 20 | 64 |

Sensitivity to half-angle, range 400 mm (front holes % / ahead both %; for centre layouts read "any" = 100):

| Layout | 3 deg | 8 deg | 15 deg |
| --- | --- | --- | --- |
| 4a built v22 | 66 / 100 | 59 / 100 | 48 / 100 |
| 4e 15 out | 59 / 20 | 46 / 54 | 34 / 100 |
| 4d 35 out | 58 / 0 | 44 / 0 | 24 / 1 |
| 5b centre + diag 25 | 42 / 0 | 30 / 6 | 19 / 29 |
| 5c centre + diag 40 | 38 / 0 | 18 / 0 | 0 / 0 |

At 400 mm no layout sees anything from the start position; at 800 mm the facing-centre figure in the first table applies. Range matters more at the start than the layout does. A rear sensor cuts the largest gap at 250 mm from 148 to 56 deg (8 deg).

![maps](2026-12-23-sensor-best-practice-maps.png)
![metrics](2026-12-23-sensor-best-practice-metrics.png)

## 4. What fits Joltik (from the 2026-12-22 geometry)

- Front pair heading is one constant (`HEADING` in `chassis_v22/chassis_features.py`). 30 deg fitted the old windows; 5 deg is checked. 15 and 25 need a beam-clipping check, 40 more so.
- **A centre sensor does not fit v22 as built.** The gap between the two front casings is about 16 mm (casing 18.06 mm at +-17). The modelled sensor class is 18 mm wide. The steel web between the front windows is 17 mm and has no centre opening. `ballast_block` (13.3 g steel) sits in that space.
- A small sensor such as JS60F (15.7 mm) is at the limit, with about 0.1 mm per side. A smaller bare module would fit better. The GP9 input is level-shifted and supply is selectable (JP1), firmware support exists in Arduino and Zephyr.

## 5. Recommendations, ranked

| # | Action | Why | Cost | Confidence |
| --- | --- | --- | --- | --- |
| 1 | Print and use v22 as built: 5 deg, sides 90, GP9 = servo | only option with a solid "ahead" signal for any beam width | none | medium |
| 2 | Bench test the real sensor: half-angle and range on a matte black target and a wedge | decides items 3 and 4 | an hour or two (A) | - |
| 3 | If half-angle is 12 deg or more: reprint the chassis with 15 deg | front holes 48 -> 34 %, "ahead" kept, better start (at 15 deg beam) | one print + clipping check | low-medium |
| 4 | 5 sensors, only as a package: small centre sensor on GP9, front pair at 25 deg, front window in steel, move the centre ballast | front holes 59 -> 30 %, "ahead" from one sensor (8 deg beam) | plate change, reprint, lose the servo | medium on the model, low on fit |
| 5 | Do not: add only a centre sensor to 5 deg (5a: no coverage gain); put GP9 on one diagonal (asymmetric); copy 35 deg or crossed pairs without a centre | | | medium |
| 6 | Rear sensor instead of the servo | removes the rear gap; charger port is in the way, no mount designed | | low priority |

Recommended layouts:

- **4 sensors:** front pair 5 deg out (15 deg if the beam is wide), sides 90.
- **5 sensors:** centre 0, front pair 25 deg out, sides 90. Published robots use about 40; the model likes 40 even more for coverage, but it leaves gaps next to the centre with a narrow beam and is unchecked against our windows.

## 6. Firmware implications

- Layout 1 (now): no change required. Worth adding (ShadowSumo): if the other front sensor fires within a short window after the first, drive straight; this stops left/right oscillation.
- Keep debounce short and set from the measured sensor response. UltiBot's 75 ms is for analog Sharp sensors and too slow to copy.
- 5-sensor package: centre = full push; centre + one diagonal = slight steer; **one diagonal alone = hard arc or pivot**, because it now means about 25 deg off, not 5. Sides unchanged. Both diagonals without centre should still count as ahead (already so in `statusFront()`).
- The comment in `JoltikV2_sumo_firmware.ino` says the front lenses are 24 mm apart; v22 as built is 34 mm (+-17).
