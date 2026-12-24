# DRV8874 board: do more vias and a bigger pad cool the motor drivers?

24 December 2026. Experiment on copies only (`PCB/.work/thermal/`). `PCB/boards/` was not edited. All temperatures are **calculated** with a model; nothing thermal was measured on hardware.

## Answer

**Not noticeably.** More vias plus a roughly doubled B.Cu GND area under each driver (variant b) lower the steady junction temperature by about **8 °C** for a DRV8876 at 1.25 A (162 → 154 °C) and **2 °C** for a DRV8874 (73 → 71 °C). Even all free B.Cu given to GND (variant c, not buildable as routed) gives only 19 °C and 5 °C.

With DRV8876 and both motors stalled for a long time, the board copper is not the limit. The whole 80 × 38 mm board has to give the heat to air. The changes that matter are the current limit and the driver:

| Change (DRV8876 at 1.5 A is the start: 243 °C steady, that is thermal shutdown) | Steady Tj | Tj after 30 s |
| --- | --- | --- |
| Start: base board, DRV8876, 1.5 A (R18/R19 1.0k) | 243 °C (TSD) | 130 °C |
| Vias + bigger pad (b) | 235 °C (TSD) | 120 °C |
| R18/R19 1.2k (1.25 A), same board | 162 °C | 91 °C |
| DRV8874 at 1.5 A (2.2k), same board | 73 °C | 54 °C |

## Power per driver (calculated)

P = I² · (R_HS + R_LS) · k(Tj) + 2 · 0.5 · VM · I · t_edge · f + VM · IVM

| Number | Value | Source |
| --- | --- | --- |
| R_HS + R_LS at 25 °C, DRV8876 | 700 mΩ typ, 840 mΩ max | datasheet SLVSDS7B |
| R_HS + R_LS at 25 °C, DRV8874 | 200 mΩ typ, 240 mΩ max | datasheet SLVSF66A |
| k(Tj): −40 / 25 / 85 / 125 / 150 °C | 0.75 / 1.0 / 1.25 / 1.48 / 1.62 | read from datasheet Fig. 6/7, about ±5 %; above 150 °C extrapolated |
| t_rise, t_fall; IVM | 150 ns; 3 mA typ | datasheet |
| VM; f | 12.6 V; 25 kHz | assumed |
| ITRIP | 1.50 A (1.0k or 2.2k), 1.25 A (1.2k) | calculated from VREF 1.50 V and typical A_IPROPI |
| RθJC(bot) | 5.0 °C/W DRV8876 PWP, 2.7 °C/W DRV8874 PWP | datasheet |

| Case | P at 25 °C | at 100 °C | at 150 °C |
| --- | --- | --- | --- |
| DRV8876 1.5 A typ / max | 1.68 / 2.00 W | 2.21 / 2.63 W | 2.66 / 3.17 W |
| DRV8876 1.25 A typ / max | 1.19 / 1.41 W | 1.56 / 1.85 W | 1.87 / 2.22 W |
| DRV8874 1.5 A typ / max | 0.56 / 0.65 W | 0.71 / 0.83 W | 0.84 / 0.98 W |

## Board and variants

Stackup: 1.6 mm, 35 µm outer, 17.5 µm inner (project fabrication rules). Dielectric spacing 0.21 / 1.07 / 0.21 mm is **assumed** (typical fab 4-layer); the KiCad file holds the default 3 × 0.49 mm, checked as a sensitivity.

| Variant | B.Cu GND area under U6 / U7 (measured from the file) | Vias in exposed pad | Extra GND vias | Cost in the copy |
| --- | --- | --- | --- | --- |
| base | 41.9 / 34.5 mm² | 8 / 7 | 0 | none |
| v: vias only | 41.9 / 34.5 | 8 / 8 | 10 | none |
| a: bigger pour | 73.5 / 84.2 | 8 / 7 | 0 | B.Cu signal tracks removed: VBAT_RAW 31.6 mm, BIN_L 8.3, MOTOR_FAULT_N 8.0, SCL 7.3, I_MOTOR_R 7.3, MOTOR_EN 2.4, I_MOTOR_L 1.8, 3.3V 1.8, MOTOR_VREF 1.5 |
| b: a + vias | 74.4 / 85.2 | 8 / 8 | 12 | as a. DRC (errors only): 0 violations, 13 unconnected |
| c: extreme | about 760 (one region) | 8 / 8 | 189 | all B.Cu signals and the four motor B.Cu pours removed. DRC: 48 clearance, 53 unconnected. Upper bound only |

The removed tracks were **not** re-routed. A real layout of b needs them moved, and the copper they take would reduce the gain.

![B.Cu base and variant b](img/2026-12-24-drv-thermal-bcu-copper.png)

## Results: steady state, both drivers loaded, Ta 30 °C

Hottest junction in °C (U7 in every case). h = combined convection + radiation on both faces, **assumed**: 12 W/m²K for still air in a closed robot, 25 for some airflow. Values above 175 °C (typical TSD; minimum 160) are not real temperatures: the driver shuts down and restarts.

| h = 12 | 8876 1.5 A typ / max | 8876 1.25 A typ / max | 8874 1.5 A typ / max | RθJA, °C/W (8876 / 8874) |
| --- | --- | --- | --- | --- |
| base | 243 / 284 | 162 / 208 | 73 / 81 | 68.4 / 66.0 |
| v | 240 / 280 | 158 / 204 | 72 / 80 | 67.3 / 64.9 |
| a | 239 / 279 | 157 / 203 | 72 / 80 | 66.9 / 64.5 |
| b | 235 / 274 | 154 / 200 | 71 / 79 | 65.7 / 63.3 |
| c | 224 / 261 | 143 / 182 | 68 / 76 | 62.1 / 59.7 |

| h = 25 | 8876 1.5 A typ / max | 8876 1.25 A typ / max | 8874 1.5 A typ / max | RθJA |
| --- | --- | --- | --- | --- |
| base | 175 / 218 | 113 / 137 | 60 / 66 | 50.3 / 48.3 |
| v | 170 / 214 | 110 / 134 | 59 / 65 | 49.2 / 47.2 |
| a | 169 / 213 | 109 / 133 | 59 / 65 | 49.0 / 46.9 |
| b | 163 / 209 | 107 / 129 | 58 / 64 | 47.8 / 45.7 |
| c | 149 / 194 | 100 / 120 | 56 / 61 | 44.9 / 42.8 |

RθJA here includes heating by the other driver: (Tj − Ta) / own power.

One driver loaded (U7 only, h = 12, typ), base → b: DRV8876 1.5 A 181 → 167 °C; 1.25 A 115 → 108 °C; DRV8874 61 → 59 °C.

### Highest continuous current per driver for Tj ≤ 150 °C, both stalled, h = 12

| | base | v | a | b | c | base, h = 25 |
| --- | --- | --- | --- | --- | --- | --- |
| DRV8876 typ / max | 1.21 / 1.11 A | 1.22 / 1.12 | 1.23 / 1.12 | 1.24 / 1.13 | 1.28 / 1.17 | 1.42 / 1.30 |
| DRV8874 typ / max | 2.28 / 2.09 A | 2.30 / 2.10 | 2.31 / 2.11 | 2.33 / 2.13 | 2.40 / 2.20 | 2.68 / 2.46 |

## Short pushes (transient, cold start at 30 °C, h = 12)

Board copper and FR4 heat capacity only; no components, die or package capacity, so the first seconds are rough.

| Case | 3 s | 10 s | 30 s | 60 s | reaches 150 / 175 °C |
| --- | --- | --- | --- | --- | --- |
| base, 8876 1.5 A typ | 81 | 101 | 130 | 158 | 51 s / 84 s |
| b, 8876 1.5 A typ | 77 | 94 | 120 | 146 | 65 s / 105 s |
| base, 8876 1.5 A max | 93 | 121 | 161 | over 200 | 24 s / 39 s |
| b, 8876 1.5 A max | 87 | 111 | 148 | 186 | 32 s / 51 s |
| base, 8876 1.25 A typ | 65 | 76 | 91 | 106 | not within 180 s (137 °C) |
| b, 8876 1.25 A typ | 62 | 72 | 87 | 100 | not within 180 s (130 °C) |
| base, 8874 1.5 A typ | 44 | 48 | 54 | 59 | not within 180 s (68 °C) |

A warm start (second round right after the first) is worse than this table.

## Temperature maps

DRV8876, 1.5 A, both drivers, h = 12, steady state.

![maps](img/2026-12-24-drv-thermal-maps.png)

![whole board](img/2026-12-24-drv-thermal-board.png)

## Why the pad does so little

- The board already has a solid In1 GND plane 0.2 mm (assumed) under the drivers, tied by 7–8 vias. That is the main path, and it is already there.
- Two drivers at about 2 W each put 4 W into 61 cm² of total outer surface. At h = 12 the average board rise alone is about 14 °C per watt of total power, so about 55 °C before any spreading resistance from the driver. More copper near the driver cannot remove that part.
- TI's own curves agree: RθJA barely changes above 2 cm² of top copper.

## One lever the question did not include

A thermal path from B.Cu under each driver to a metal chassis changes the picture: with 0.3 W/K per driver (10 × 10 mm, 1 mm, 3 W/mK gap pad) and a chassis **held at 30 °C**, the base board gives DRV8876 1.5 A 86 / 101 °C and 1.25 A 67 / 75 °C; variant b gives 80 / 92 and 63 / 70. This is a best case: a real chassis warms up, and the mechanical gap, electrical insulation and B.Cu parts there (C9, C10) are **not checked**. It is worth a CAD check only if DRV8876 has to stay at 1.5 A.

## Model

`PCB/.work/thermal/variants.py` (kicad-python) makes the copies, refills zones and dumps every layer's copper. `PCB/.work/thermal/thermal.py` (system `python3 -s`: numpy 1.21.5, scipy 1.8.0, matplotlib 3.5.1; nothing installed) rasterizes it on a 0.2 mm grid (by net, so clearance gaps stay gaps) and solves a finite-volume network: in-plane copper (385 W/mK) and FR4 (0.8), through-plane FR4 (0.3), via and THT barrels (22 µm plating), convection + radiation on F.Cu and B.Cu. Heat enters the exposed-pad area (2.46 × 3.55 mm); Tj = mean pad temperature + P · RθJC(bot). Energy balance is asserted on every steady solve.

```bash
source PCB/scripts/pcb-env.sh   # from the repo root
cd PCB
for v in base v a b c; do for ph in strip build dump; do tools/bin/kicad-python .work/thermal/variants.py $v $ph; done; done
python3 -s .work/thermal/thermal.py   # about 45 min, results.json and the PNGs
```

### Check against TI data

The same solver on TI's 4-layer HTSSOP test board (datasheet Fig. 19–21, h = 10, spacing assumed):

| Top copper | DRV8874 model / TI | DRV8876 model / TI |
| --- | --- | --- |
| 2 cm² | 32.3 / 32.3 °C/W | 34.6 / 37.9 °C/W |
| 8 cm² | 31.3 / 30.8 | 33.6 / 36.6 |
| 16 cm² | 30.9 / 30.4 | 33.2 / 36.2 |

DRV8874 agrees within 2 %. For DRV8876 the model reads about 9 % low (cooler than TI). TI curves are read from graphs (±0.5) and are themselves simulations.

On our board with one driver powered, the model gives RθJA (U6 / U7) 45 / 49 °C/W for DRV8874 and 47 / 51 °C/W for DRV8876, against the datasheet JEDEC values 36.0 and 44.3. That is the expected direction: our board is smaller.

### Sensitivity (DRV8876 1.25 A typ, base → b)

| Assumption changed | base | b | gain |
| --- | --- | --- | --- |
| nominal (h = 12) | 162 | 154 | 8 |
| h = 8 | 213 | 207 | 6 |
| h = 25 | 113 | 107 | 6 |
| dielectric 3 × 0.49 mm | 167 | 157 | 10 |
| 15 % of heat through OUT/VM/PGND pins | 153 | 145 | 8 |
| grid 0.1 mm | 162 | 154 | 8 |

The gain from b stays at 6–10 °C. Absolute temperature depends mostly on h.

## Limits

- **h is assumed** and dominates the absolute temperature. Treat absolute values as ±30 % of the rise; differences between variants are much more reliable.
- Not modelled: motor wires, XT30, component bodies, mounting screws, chassis, the top of the package. These cool the board, so real temperatures are likely lower, especially for long loads.
- Not modelled: heat from other parts (buck, shunt, switch) and Joule heating in the tracks. These warm the board.
- Board treated as a rectangle; no air temperature rise inside the robot above 30 °C.
- Long continuous stall of both motors is a worst case; in a match current flows in shorter pushes.

## Verification on hardware

Run both motors stalled at the chosen ITRIP and time how long until nFAULT goes low, or read the package top with a thermocouple or thermal camera (ΨJT is about 1 °C/W, so it is close to Tj). One such run fixes h and replaces the largest assumption.
