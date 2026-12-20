# Rev 2.1 schematic delta and verified BOM (`JOLTIK-41`)

20 December 2026 · Owner-approved architecture · Applies to both `TA6586` and `DRV8874`

This document defines the exact schematic, net, pinout, and JLCPCB-verified BOM delta to apply to both working variants (`PCB/boards/TA6586/` and `PCB/boards/DRV8874/`). All catalog stock, prices, and lifecycles are from `pcbparts` (JLCPCB snapshot `2026-12-20T12:02:37Z`, live check noted where run). All three new ICs have local manufacturer datasheets in `PCB/docs/datasheets/`.

## Sourcing substitutions caught during BOM verification

| Baseline candidate | Issue found | Selected replacement | Verification |
| --- | --- | --- | --- |
| `INA238AIDGSR` (`C2868250`) | **Live stock = 1 pc, `$24.71`**; no Zephyr v4.3.0 binding | **`INA237AIDGSR` (`C2864837`)** | **10,893 pcs, `$1.8463`**, pin-compatible `VSSOP-10-0.5mm`, `-0.3..85 V`, `±163.84/±40.96 mV`, same `0x40` address & `SHUNT_CAL` formula, native Zephyr v4.3.0 `ti,ina237` driver. Datasheet: [TI-INA237-datasheet.pdf](../datasheets/TI-INA237-datasheet.pdf). |
| `Ohmite PCS2512FR0020ET` | Not in JLCPCB snapshot (`>= 10`) | **`YAGEO PA2512FKE7W0R002E` (`C728306`)** | **27,828 pcs, `$0.1665`**, `2512`, `2 mΩ`, `±1%`, `2 W`, `±50 ppm/°C`, Economic PCBA. |
| Baseline `C11`, `C13` (`RVT1A471M0607`) | **10 V rating** — unsafe on `2S/3S` raw battery (`8.70 / 13.05 V`) | **`KNSCHA FZ470UF25V90RV0113` (`C3445246`)** | **54,142 pcs, `$0.1686`**, `470 µF 25 V`, `D10×L10.5 mm`, low ESR `90 mΩ @ 100 kHz`, `5000 h @ 105 °C`. Verify height clearance in chassis! |

## Components to remove (both variants)

- `J3` (external 6 V JST VH input) — replaced by direct raw-battery feed from `XT30U` through the `2 mΩ` shunt (`BAT_IN → BAT_SYS`).
- `J4` (external 5 V input) — replaced by onboard `AP63205WU-7` buck converter.
- Legacy header footprints for `JP1` (3-pin) and `JP2` (2-pin) — replaced by **0805-scale hand-soldered SMD jumper footprints**.
- Through-hole switches for `KEY1`, `KEY3` — replaced by **SMD tactile switches** (subject to chassis actuator-height check).

## New and modified blocks (both variants)

### 1. Power entry, shunt, and `INA237` battery telemetry

- Split positive feed immediately after `XT30U:1`:
  - `BAT_IN`: `XT30U:1` → `R_SHUNT:1` (`2 mΩ`, outer pad copper), `U_INA:8` (`VBUS`, separate branch), `R1:1` (`39 kΩ` divider top).
  - `BAT_SYS`: `R_SHUNT:2` (`2 mΩ`) → both motor bridges (`VM`), bulk caps (`C11`, `C13`, `C14`), and `AP63205WU-7` `VIN`.
  - Keep **symmetric Kelvin sense traces** from inner pad edges of `R_SHUNT` through `R_INA1` / `R_INA2` (`10 Ω ±1%`) to `U_INA:10` (`IN+`) and `U_INA:9` (`IN–`), with `C_INA_DIFF` (`100 nF 50 V`) across `IN+`/`IN–` right at the IC.
- `U_INA` (`INA237AIDGSR`, `C2864837`, `VSSOP-10`):
  - `1` (`A1`) → `GND`, `2` (`A0`) → `GND` ⇒ 7-bit I²C address **`0x40`**
  - `3` (`ALERT`) → NC / test pad (open-drain; optional pull-up if used later)
  - `4` (`SDA`) → `I2C1_SDA` (`GP2`, `U15:2`, `DP0:4`)
  - `5` (`SCL`) → `I2C1_SCL` (`GP3`, `U15:3`, `DP0:3`)
  - `6` (`VS`) → `3.3V` (+ local `100 nF` bypass to `7`)
  - `7` (`GND`) → quiet logic `GND`
  - `8` (`VBUS`) → `BAT_IN`
  - `9` (`IN–`) ← Kelvin from `BAT_SYS` side via `10 Ω`
  - `10` (`IN+`) ← Kelvin from `BAT_IN` side via `10 Ω`

### 2. Onboard 5 V buck (`AP63205WU-7`, DS41326 Rev 3-2)

- Datasheet verified (`PCB/docs/datasheets/Diodes-AP63205-datasheet.pdf`):
  - `VIN`: `3.8–32 V` rec., `−0.3..+35 V` DC abs max (`+40 V` for `400 ms`)
  - `VEN`: `−0.3..+35 V` abs max (internal `1.18 V` UVLO/EN; leave floating or pull to `VIN` — confirm startup/sag with `2S` min)
  - `VSW`: `−1.0..VIN+0.3 V`, `tON min = 80 ns` (`~348 ns` @ `13.05 V → 5 V, 1.1 MHz` — 4.3× margin)
  - `RDS(on)`: `125 mΩ` HS / `68 mΩ` LS; `IPEAK = 2.5–3.1 A`; `θJA = 89 °C/W` (2 oz)
- Pinout (`TSOT-23-6`, DS41326 p. 2 Fig. 1 & p. 12 Table 3): `1 FB` → `+5V` **directly** (fixed 5 V version; no divider or `C_FF` required — `C4` 100 pF is only for adjustable `AP63200/AP63201`), `2 EN` → `BAT_SYS` (or optional divider if raising UVLO), `3 VIN` → `BAT_SYS` (`10 µF 50 V` + `100 nF 50 V` close to pins `3–4`), `4 GND` → `PGND`/`GND` thermal copper, `5 SW` → `L1` (`4.7 µH`), `6 BST` → `100 nF 50 V` (`C3`) to `SW`.
- Output: `L1` (`4.7 µH`, `APV PNR4020-4R7M`, `Isat 4.9 A`, `Irms 3.3 A`, `DCR 108 mΩ`) → `+5V` with `2 × 22 µF 25 V X5R 1206` (`Samsung CL31A226KAHNNNE`, JLCPCB Basic).

### 3. `VBAT` divider + powered-off isolation (`GP26` / ADC0)

- Upgrade `R1` from `33 kΩ` to **`39 kΩ ±1%`** (`R3 = 10 kΩ ±1%`, `C31 = 100 nF`):
  - Ratio = `10 / 49 = 0.20408`
  - `2S full (8.70 V)`: `1.776 V` nom
  - `3S full (13.05 V)`: **`2.663 V` nom / `2.706 V` high corner** (0.528 V margin to `3.234 V` RT9013 −2% — vs only `0.152 V` with `33 kΩ`!)
- Add `U_ISO` (`TI TS5A3167DBVR`, `C128416`, `SOT-23-5`) between divider node `VBAT_RAW` and `GP26` (`VBAT`):
  - `1` (`NC`) → `VBAT_RAW` (divider midpoint `R1/R3`)
  - `2` (`COM`) → `VBAT` (`U15:16` / `GP26` + `C31` `100 nF` to `GND`)
  - `3` (`GND`) → `GND`
  - `4` (`IN`) → `GND` (closed when `VCC = 3.3 V`; high-Z powered-off isolation `INC/ICOM(PWROFF)` ±10 µA @ 25 °C when `VCC = 0 V`, per [TI-TS5A3167-datasheet.pdf](../datasheets/TI-TS5A3167-datasheet.pdf) §6.1 & §8.3.1)
  - `5` (`VCC`) → `3.3V` (+ local `100 nF` or shared with nearby decoupling)
  - *Bring-up check:* verify `VBAT` stays `≤ IOVDD` while `3.3 V` ramps `0 → 1.65 V` with `3S` connected and `JP2` open!

### 4. Conflict-free pin reassignments (both variants)

- `DP0:4` (`SDA`) + `U_INA:4` → **`U15:2` (`GP2`, `I²C1_SDA`)** (was `GP3`)
- `DP0:3` (`SCL`) + `U_INA:5` → **`U15:3` (`GP3`, `I²C1_SCL`)** (was `GP4`)
- `START_MODULE:3` + `KEY3` + `R8` (`10 kΩ` to `3.3V`) + `TP8` → **`U15:4` (`GP4`, `START`)** (was `GP2`; matches Rev 1!)
- Add two `0603` pull-up pads (`R_SDA`, `R_SCL`, `4.7 kΩ ±1%` to `3.3V`) — stuff/DNP after measuring OLED onboard pull-ups.
- Keep `GP5–GP8` (`BIN_L/AIN_L/BIN_R/AIN_R`), `GP9` (`FC` only), `GP10–GP13` (`FR/FL/R/L`), `GP14` (`TSOP` + `100 Ω / 1 µF`), `GP15` (`KEY1`), `GP27` (`MOTOR_EN`), `GP28/GP29` (`LINE_R/LINE_L`).

### 5. Protection note (`TA6586` at `3S` vs `DRV8874`)

- `DRV8874` (`37 V` op / `40 V` abs) + `AP63205WU-7` (`32 V` op / `35 V` abs): fit optional **`SMBJ15A` (`C188412`, `Vrwm 15 V`, `Vclamp 24.4 V`)** across `BAT_SYS` for extreme inductive/ESD spikes.
- **`TA6586` (`14 V` op / `15 V` abs) at `3S` (`13.05 V` full):** `SMBJ15A` (`24.4 V` clamp) **does NOT protect `TA6586`!** Reserve footprint space for an optional **active shunt clamp** (e.g., `TL431AIDBZR` `C23892` + power NPN/MOSFET + dump resistor set to `~13.5–13.8 V`) and require bench VM-peak verification before sustained `3S` operation.

## JLCPCB-verified new/changed BOM table

All entries `pcba_type: economic`, snapshot `2026-12-20T12:02:37Z`.

| Ref / Role | MPN | Manufacturer | Package | LCSC | Lib | Stock | Unit $ (1+) | Qty/board |
| --- | --- | --- | --- | --- | --- | ---: | ---: | ---: |
| `U_BUCK` (5 V buck) | `AP63205WU-7` | Diodes Inc. | `TSOT-23-6` | `C2071056` | Ext | 18,880 | $0.4608 | 1 |
| `L1` (4.7 µH) | `PNR4020-4R7M` | APV | `SMD 4×4×2` | `C54620127` | Ext | 31,652 | $0.0761 | 1 |
| `C_IN_BUCK` (10 µF 50 V) | `CL31B106KBHNNNE` | Samsung | `1206` | `C89632` | Ext | 194,849 | $0.1662 | 1 |
| `C_OUT_BUCK` (22 µF 25 V) | `CL31A226KAHNNNE` | Samsung | `1206` | `C12891` | **Basic** | 2,331,984 | $0.0800 | 2 |
| `C_100nF` (50 V X7R) | `CC0603KRX7R9BB104` | YAGEO | `0603` | `C14663` | **Basic** | 29,089,164 | $0.0045 | ~4–5 |
| `C_FF` (100 pF 50 V C0G) | `CL10C101JB8NNNC` | Samsung | `0603` | `C14858` | **Basic** | 5,239,679 | $0.0048 | 0 (DNP / adj. only) |
| `C11, C13` (470 µF 25 V) | `FZ470UF25V90RV0113` | KNSCHA | `D10×L10.5` | `C3445246` | Ext | 54,142 | $0.1686 | 2 |
| `U_INA` (power monitor) | `INA237AIDGSR` | TI | `VSSOP-10` | `C2864837` | Ext | 10,893 | $1.8463 | 1 |
| `R_SHUNT` (2 mΩ 2 W 1%) | `PA2512FKE7W0R002E` | YAGEO | `2512` | `C728306` | Ext | 27,828 | $0.1665 | 1 |
| `R_INA1/2` (10 Ω 1%) | `0603WAF100JT5E` | UNI-ROYAL | `0603` | `C22859` | **Basic** | 5,116,988 | $0.0013 | 2 |
| `U_ISO` (`GP26` switch) | `TS5A3167DBVR` | TI | `SOT-23-5` | `C128416` | Ext | 5,801 | $0.3625 | 1 |
| `R1` (`39 kΩ 1%`) | `0603WAF3902T5E` | UNI-ROYAL | `0603` | `C23153` | **Basic** | 940,946 | $0.0017 | 1 |
| `R3` (`10 kΩ 1%`) | `0603WAF1002T5E` | UNI-ROYAL | `0603` | `C25804` | **Basic** | 47,568,749 | $0.0017 | 1 |
| `R_SDA/SCL` (`4.7 kΩ 1%`) | `0603WAF4701T5E` | UNI-ROYAL | `0603` | `C23162` | **Basic** | 23,786,134 | $0.0016 | 2 |
| `KEY1, KEY3` (SMD tact) | `HX 3x4x2-2P-1.6N` | hanxia | `SMD 4×3×2` | `C49234124` | Ext | 247,092 | $0.0253 | 2 |
| `D_TVS` (DRV8874 opt.) | `SMBJ15A` | Jingdao | `SMB` | `C188412` | Ext | 52,375 | $0.0406 | 0–1 |
| `U_REF` (TA6586 3S clamp opt.) | `TL431AIDBZR` | TI | `SOT-23-3` | `C23892` | Ext | 175,642 | $0.0842 | 0–1 |

**Incremental BOM cost (delta):** roughly **~$3.25 / board** (excluding extended feeder fees and optional TVS/shunt clamp).

## Next action (`JOLTIK-41`)

Both variants now have updated EasyEDA Standard `.json`, regenerated `nets.json`, and native KiCad 10 `.kicad_sch` files. ERC and pin-net checks passed. [Schematic check](../../reports/review/rev21-schematic-check.md). Do not edit copper until placement is updated (`JOLTIK-44` / `JOLTIK-45`). Schematic-to-PCB parity is expected to fail until that placement update.
