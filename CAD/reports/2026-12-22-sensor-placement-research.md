# Opponent sensor placement research

Date: 2026-12-22. Branch `rev2.2`. No CAD or PCB source was edited. Nothing was committed.

Script: [sensor_coverage.py](../cad/solidcraft/_plan_v22/sensor_coverage/sensor_coverage.py). Related: [CAD review](2026-12-22-cad-review.md), [packaging plan](2026-12-22-packaging-plan.md), [rules](../../docs/rules/mini-sumo-10x10.md).

Labels: **M** measured from models, **D** datasheet or vendor page, **A** assumed. All coverage numbers come from a 2D model with assumed beam width and range. Use them to compare layouts, not as predictions.

## Summary

- **The current front pair has a hole straight ahead.** The two front sensors look 30 deg outward from points 36 mm apart. With a cone half-angle of 8 deg, a 100 mm opponent dead ahead is seen by neither sensor beyond about 130 mm. Even at 15 deg it is mostly missed.
- The V2 firmware then behaves badly: "front" means both front sensors, which almost never happens, and after a side detection it spins for the full 200 ms without reading the line sensors.
- Turning the front pair to about 5 deg toe-out fixes this. It needs a new printed chassis only; the steel front plate windows appear wide enough (A: check in CAD).

## 1. Current layout (M)

Measured on the sensor bodies in `orig.step` (assembly frame of the CAD review: +X width, +Y rear, Z 0 = base plate underside, ground Z -4.5).

| Sensor | Position of lens pair, mm | Heading | Height above ground |
| --- | --- | --- | --- |
| Front, two | X 31 / 66, Y about 11 (18 mm either side of centre) | 30 deg **outward** (diverging) | 17 mm |
| Side, two | X 0 / 98, Y about 35 | 90 deg | 17.5 mm |
| Line, two | front corners, X 2..10 and 88..96 | down | - |

The wheel axle (spin centre) is at Y 72, so the front sensors are 61 mm and the side sensors 37 mm ahead of it. The modelled body (about 13 x 18 x 14.6 mm) matches the Cytron MAKER-OBJECT size (13.7 x 18.6 x 12.6, D); the real sensor is not confirmed.

## 2. Sensor survey

| Sensor | Output | Range (D) | Beam | Response | Dark target / ambient light | Source |
| --- | --- | --- | --- | --- | --- | --- |
| JSumo JS40F | digital, 3.3-5 V, 17.7 x 11.5 x 12.6, about 4 g | 40 cm minimum, up to 80 cm "depending on detecting area" | not published | not published | no rating; users report it sees black well | [JSumo](https://www.jsumo.com/js40f-digital-distance-sensor-min-40-cm-range) |
| Cytron MAKER-OBJECT | digital active low, 4.5-5.5 V, 38 kHz, range trimmer | white A4 40-140 cm; **black A4 15-60 cm** | not published | not published | see range | [datasheet](../../PCB/docs/datasheets/Cytron-MAKER-OBJECT-datasheet.pdf) |
| JSumo MZ80 | digital NPN, 5 V, trimmer | 10-80 cm on white | not published | not published | - | [JSumo](https://www.jsumo.com/mz80-infrared-sensor) |
| Sharp GP2Y0D02 | digital | 80 cm trigger | not checked | 39 ms typical (slow) | triangulation, less reflectivity-dependent | [datasheet](https://media.digikey.com/pdf/Data%20Sheets/Sharp%20PDFs/GP2Y0D02YK.pdf) |
| Sharp GP2Y0D810 / D815 | digital | 10 / 15 cm, too short; D815 discontinued | narrow | a few ms | - | [Pololu](https://www.pololu.com/product/2466) |
| Pololu digital 50 cm (#4067) | digital, small board | about 50 cm, high reflectivity | 15 deg typical | 100 Hz | lower reflectivity and light reduce range | [Pololu](https://pololu.com/product/4067) |
| ST VL53L4CD | I2C distance | 120 cm white, **45 cm on 17 % grey** indoors (40 cm overcast), 33 ms budget | 18 deg | up to 100 Hz | gives distance | [datasheet](https://www.st.com/resource/en/datasheet/vl53l4cd.pdf) |
| ST VL53L1X | I2C distance | up to 4 m (best case) | 27 deg, ROI adjustable to 15 | up to 50 Hz | short mode (1.3 m) resists ambient light better | [ST](https://www.st.com/en/imaging-and-photonics-solutions/vl53l1x), [UM2510](https://www.st.com/resource/en/user_manual/um2510-a-guide-to-using-the-vl53l1x-ultra-lite-driver-stmicroelectronics.pdf) |
| VL53L0X | I2C distance | shorter than L1X | - | slower reads | one builder found I2C reads lagged the control loop | [JSumo blog](https://blog.jsumo.com/invisiblepower-minisumo-robot-v1-1-team-robotikajjg/) |

The ToF parts need I2C. The four SEN inputs and GP9 are used as digital inputs, so ToF is not a drop-in change.

**What others use.** I found no championship build log, so I make no claim about top teams. One documented mini sumo uses four JS40F: two at 90 deg and two at 35 deg, not crossed ([source](https://blog.jsumo.com/invisiblepower-minisumo-robot-v1-1-team-robotikajjg/)). Vendor guides suggest 3 to 5 sensors, with three at the front common ([JSumo](https://blog.jsumo.com/how-to-make-mini-sumo-robot-with-xmotion/), [Cytron](https://www.cytron.io/tutorial/sumo-robot-part-2-sensors)). Note that the 35 deg example has the same centre gap unless it has a third front sensor or a wide beam.

**Rules risk.** The owner's copy forbids "interference sources that blind opponent sensors (e.g. IR LEDs)". Other rule sets word it as jammers *intended* to saturate sensors ([RoboGames](https://robogames.net/rules/all-sumo.php)). Ordinary modulated sensing emitters are common in mini sumo, so I judge the risk low, but the owner's wording is broad: ask the organiser. ToF lasers are also IR emitters.

## 3. Model

2D, robot frame at the axle. Opponent = 100 mm disc. Each sensor = cone with half-angle 8 deg (A; also 3 and 15) and range 400 mm (A; also 600, 770). Metrics: probability of seeing the opponent for random legal poses of both robots; blind share of the 120-450 mm annulus around the body; largest angular gap at 250 mm; share of 130-450 mm dead ahead seen by any / both front sensors; start in opposite quadrants at radius 340 mm (in place: seen at once, and median spin in the better direction). Spin speed is unknown, so spin is in degrees, not seconds.

Self-view: in plan view no proposed beam crosses our own body. Flags, window clipping and the floor are **not** modelled.

![coverage maps](2026-12-22-sensor-coverage-maps.png)
![front heading sweep](2026-12-22-sensor-coverage-front-sweep.png)

The sweep chart uses sensors 24 mm either side of centre.

| Layout | Seen now % | Blind 120-450 % | Max gap deg | Ahead any / both % | Start, facing centre, 600 mm: seen at once % |
| --- | --- | --- | --- | --- | --- |
| A current: front 30 out, sides 90 | 35 | 62 | 148 | **0 / 0** | 37 |
| B front 0, sides 90 | 29 | 69 | 148 | 100 / 100 | 52 |
| C front 5 out, sides 90 | 31 | 67 | 148 | 100 / 100 | 66 |
| D front 0, sides 60 | 29 | 69 | 204 | 100 / 100 | 52 |
| E current + centre on GP9 | 40 | 56 | 148 | 100 / 0 | 82 |
| F front 15 out + centre | 36 | 61 | 148 | 100 / 21 | 87 |
| G front 5 out + rear on GP9 | 40 | 57 | 56 | 100 / 100 | 66 |

Reading:

- A scores higher than B and C on "seen now" (35 against 29-31 %) because B and C overlap the front beams. C gives up some search area to get a reliable lock ahead. That trade is worth it: the robot can only charge what it can hold ahead.
- Both front sensors stay locked dead ahead for half-angle 3 deg up to about 5 deg toe-out, and for 8 deg up to about 10 deg.
- Crossed beams do not help: they lose search area and gain nothing over 0-5 deg.
- Sides at 60 deg open the rear gap to 204 deg and hurt a side-on start. Sides at 75 or 105 deg change random-pose coverage by under 1 point. Keep 90.
- **Range matters at the start.** Starting centres are about 480-680 mm apart: at 400 mm range no layout sees anything from the start position. At 600 mm, C sees the opponent at once in 66 % of facing-centre starts and 45 % of side-on starts.
- Back to centre: every 4-sensor layout needs about 70 deg of spin in the better direction. Only a rear sensor removes it.

## 4. Height and tilt (A, simple geometry)

- Lens height about 17 mm. The ring is >= 25 mm high, so beyond the edge the beam looks over the floor outside; a barrier or a person within range can trigger it.
- With the assumed 8 deg half-angle, the lower edge of the cone meets the ring surface at about 110-120 mm. The white border line may give false detections at long range settings. The robot also rests about 1.1 deg nose-down (CAD review), which drops the axis about 8 mm at 400 mm.
- A 17 mm axis hits the sloped wedge of a low opponent; a slope reflects away from the sensor, so real range on wedge robots may be much lower than on an A4 sheet.
- Recommendation: keep the height, mount level (do not tilt down); if the floor or line triggers, shim the front sensors up by 1-2 deg.

## 5. Recommendations, by gain against cost

| Rank | Change | Cost | Gain |
| --- | --- | --- | --- |
| 1 | Front tunnels: 30 deg -> **5 deg toe-out**, sensors **24 mm** either side of centre (assembly X 25 and 73) | new print of `main_chassis`; no steel change expected | removes the dead-ahead hole; gives left / both / right tracking |
| 2 | Firmware fixes (section 6) | code only | usable even before the reprint |
| 3 | Sensor: keep a 38 kHz or JS40F-class digital sensor with at least 60 cm on a dark target; choose by bench test | price of sensors | start-position detection |
| 4 | GP9: with change 1 a centre sensor adds nothing. Keep the **flag servo** there (owner decision). If a robot cannot get the new chassis, fit the **centre sensor** (layout E) instead | centre sensor needs an opening in the front face: the steel between the windows is 17 mm wide, the sensor 18.6 mm; no mount designed | E: +5 points "seen now", single-sensor lock only |
| 5 | Rear sensor on GP9 (layout G) instead of the servo | mount not designed; the charger port occupies the rear | best rear cover (gap 56 deg), no spin on back-to-centre starts |

Checks for change 1 before printing (CAD):

- Front plate windows are at X 10.7..40.2 and 57.6..87.3 (M); the lens pair would sit inside them. Confirm that no window edge or tunnel wall clips the cone, and add a flare.
- Sensor bodies would span about X 15.7..34.3 and 63.7..82.3, clear of the planned cable notch X 36..60 by 1.7 mm or more. Re-check walls, the two inclined 3 mm sensor screw holes and the sensor connectors.
- Width over the side sensors stays 99.7 mm (0.3 mm margin): measure the mounted sensors.

## 6. Firmware hints (`JoltikV2_sumo_firmware`)

- Now, with 30 deg sensors: when a front sensor loses the target, keep driving or arc for a short time toward that side instead of calling `search()`. A target that leaves FL and does not appear on FR is probably dead ahead.
- The `while (!statusFront())` waits in `attack()` and `startRoutine()` do not read the line sensors. Make them non-blocking, or check the line inside the loop and exit on any front sensor.
- `MAX_SPEED` needs both front **and both sides**, which practically cannot happen. After change 1: both front = full speed; one front = arc toward it; side = spin until a front sensor sees it.
- Require two consecutive active reads (1-2 ms apart is not enough for a 38 kHz module; use its measured response time) before acting on a long-range sensor.
- Remember the last seen side and spin that way in `search()` (already done with `searchDir`).
- Start tactics by placement: facing centre = short advance then sweep; side-on = spin 90 toward the opponent's side; back to centre = spin toward the shorter side. The advance matters when range is under 60 cm.

## 7. Bench validation needed with the real sensor

1. Identify the sensor model.
2. Range and half-angle against a matte black 100 x 50 mm target and a real wedge robot, head-on and at 45 deg. Re-run the script with the values (`HALF`, `RANGE`).
3. Response time on and off (scope on OUT).
4. False triggers on the ring: black surface, white line, barrier, bright light, motors at full PWM.
5. Crosstalk between our two front sensors (parallel 38 kHz beams overlap more than before) and from a second robot's emitters.
6. Window and tunnel clipping in the printed part.
7. Flags deployed: check they do not enter the side cones.
8. Actual spin rate, to turn degrees into time.
