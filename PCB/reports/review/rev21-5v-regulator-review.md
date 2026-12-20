# Rev 2.1 onboard 5 V regulator review

20 December 2026 · JOLTIK-40 · Engineering review for owner approval · TA6586 and DRV8874

**Disposition.** Select **Diodes AP63205WU-7 (`C2071056`)** as the primary bench candidate for the shared 5 V logic/sensor buck converter, with **TI LMR51420XDDCR (`C5246146`)** (highest VIN and thermal margin) and **TI TPS62932DRLR (`C3032935`)** (smallest package, lowest Iq) as qualified alternatives. Final part lock waits on measured sensor/logic load, chassis height clearance, bulk/clamp selection (`JOLTIK-39`), and the GP26/USB isolation plan (`JOLTIK-42`, `JOLTIK-43`).

## Baseline and design requirements

Both saved variants still carry external power connectors `J3` (6 V) and `J4` (5 V). Under the accepted Rev 2.1 architecture, `XT30` is the sole external power connection for normal operation, both motor bridges run directly from the battery rail, and an onboard buck converter generates regulated `+5V` for logic and sensors. [Battery-only power decision](../../../journal/decisions/2026-12-20-rev21-battery-only-power.md) · [PCB handoff](../../HANDOFF.md) · [Solder jumper decision](../../../journal/decisions/2026-12-20-rev21-solder-jumpers.md)

| Input condition | Voltage | Notes |
| --- | ---: | --- |
| 2S LiHV min (under load) | ≤ 6.0 V (3.0 V/cell cutoff) | Check actual pack sag during motor start/stall; generic LiHV instructions defer cutoff to pack label. |
| 2S LiHV nominal / full | 7.60 V / 8.70 V | 3.80 / 4.35 V per cell. |
| 3S LiHV nominal / full | 11.40 V / 13.05 V | **Warning:** TA6586 operating ceiling is 14 V (0.95 V margin at 3S full charge — see `JOLTIK-39`). |
| Fixture peak targets (`JOLTIK-39`) | 10.00 V (2S) / 13.50 V (3S) | Provisional targets pending actual pack/motor/clamp qualification. |

### Provisional 5 V rail load budget

From the JOLTIK-40 baseline audit (values are provisional estimates; measure actual hardware before lock):

- **Provisional rail allocation:** **535 mA** total
- **Continuous design target:** **0.75 A**
- **Transient design target:** **1.0 A**
- Connected `+5V` loads on saved nets:
  - **TA6586:** `5V_SEN` pins 2, 5, 8, 11 (4 outer Cytron MAKER-OBJECT sensors), `JP1:3` (optional 5 V center sensor), `U17:14` (SN74LV4T125PWR + `C18`), `R24:1` (10 kΩ pull-up), `JP2:1` → `MCU_5V` (RP2040-Zero 5 V input, feeding onboard 3.3 V LDO and all 3.3 V loads: buffers, TSOP, OLED, START module, INA238 candidate, optional Bluetooth), `C16`, `TP7`.
  - **DRV8874:** same minus `U17`/`C18`/`R24` (note `U6/U7:16` `PMODE` and `R20/R22` are on `3.3V`).

At minimum loaded 2S voltage (e.g., 6.0 V), converter input current scales as `I_in = 5 V × I_5V / (η × VIN)`. For an illustrative `η = 0.85` (unverified until datasheet curve/bench check):
- At 0.535 A load, 6.0 V in: `~0.52 A` input (nominal screen)
- At 0.75 A load, 6.0 V in: `~0.74 A` input
- At 1.0 A transient, 6.0 V in: `~0.98 A` input

## Candidate comparison

JLCPCB catalog data verified via `pcbparts` snapshot (`2026-12-20T12:02:37Z`); DigiKey lifecycle status checked as `Active` for all four entries.

| Parameter | AP63205WU-7 (**Primary**) | LMR51420XDDCR (Alt 1) | TPS62932DRLR (Alt 2) | LMR51420XFDDCR (Alt 1, FPWM) |
| --- | --- | --- | --- | --- |
| Manufacturer | Diodes Incorporated | Texas Instruments | Texas Instruments | Texas Instruments |
| LCSC / PCBA | `C2071056` / Extended (Eco) | `C5246146` / Extended (Eco) | `C3032935` / Extended (Eco) | `C5752071` / Extended (Eco) |
| Package | `TSOT-23-6` | `SOT-23-6` | `SOT-5x3-8` | `SOT-23-6` |
| VIN range | 3.8–32 V | 4.5–36 V | 3.8–30 V | 4.5–36 V |
| Output | **Fixed 5 V** | Adj. 0.6–34.2 V | Adj. 0.8–22 V | Adj. 0.6–34.2 V |
| IOUT max | 2 A | 2 A | 2 A | 2 A |
| Switching freq. | 1.1 MHz (spread spectrum) | 500 kHz | 200 kHz–2.2 MHz (SS) | 500 kHz (forced PWM) |
| Quiescent current | 22 µA | 40 µA | 12 µA | 40 µA |
| Temp rating | −40 to +85 °C (TA) | −40 to +150 °C (TJ) | −40 to +150 °C (TJ) | −40 to +150 °C (TJ) |
| JLCPCB stock | 18,880 | 17,216 | 12,294 | 514 |
| Price (1+ / 10+) | **$0.4608 / $0.3647** | $0.7376 / $0.5976 | $0.7473 / $0.6073 | $0.9020 / $0.7962 |

### Why AP63205WU-7 is the primary bench candidate

- **Smallest external BOM:** fixed 5 V eliminates the external feedback divider (TI LMR51420 typical circuit uses 100 kΩ / 13.7 kΩ).
- **Clear VIN margin:** 32 V rating gives 18.95 V margin above 3S LiHV full charge (13.05 V), and 3.8 V min leaves headroom under 2S sag (verify actual dropout at 1 A and 85 °C from Diodes DS41326 before lock).
- **Reference EVB BOM** (Diodes AP63205 EVB User Guide, p. 4): 4.7 µH inductor, 10 µF 35 V X5R/X7R (1206) + 0.1 µF 50 V (0603) input, 0.1 µF 50 V (0603) bootstrap, 2 × 22 µF 25 V X5R/X7R (1206) output, 100 pF (0603) feedback cap.
- **EMI:** spread-spectrum switching at 1.1 MHz helps keep harmonics off the sensitive opponent IR/TSOP bands; verify on the bench with motors running.
- **Cost & stock:** lowest unit price ($0.46 @ 1+) and highest JLCPCB stock (18,880).

### When to switch to an alternative

- **Switch to `LMR51420XDDCR` (`C5246146`)** if thermal margin above 85 °C ambient or higher input transient headroom (36 V vs 32 V) is required, or if 500 kHz switching shows cleaner EMI margin (typical TI circuit: 10 µH, 2.2 µF CIN, 44 µF COUT, 0.1 µF CBOOT, 100 kΩ / 13.7 kΩ).
- **Switch to `TPS62932DRLR` (`C3032935`)** if board area is tighter than a TSOT-23-6 footprint or adjustable soft-start / 12 µA IQ is needed (requires SOT-583 0.5 mm pitch assembly check).

## Mechanical placement check

Read-only KiCad 10.0.9 bounding-box inspection of both working boards (coordinates in mm):
- Board outline (`Edge.Cuts`): roughly `105.93–186.21` × `82.17–120.48` mm (~80 × 38 mm).
- After removing `J3` (JST VH, ~`175.16–184.75` × `95.75–104.70` on TA6586) and `J4`, both boards expose a **provisional 10 × 10 mm rear-board pocket** near the XT30 battery entry.
- **Still open before layout:** chassis vertical height clearance (inductor height + bulk capacitors), raw-rail clamp/TVS and shunt placement (`JOLTIK-39` / `JOLTIK-42`), and USB/`JP2` isolation clearances (`JOLTIK-43`).

## Open items and owner review gate

1. **Measure actual 5 V and 3.3 V load currents** (Cytron MAKER-OBJECT × 5 active, OLED full white, RP2040-Zero, TSOP, optional Bluetooth) to confirm the provisional 535 mA / 0.75 A continuous / 1.0 A transient targets.
2. **Verify dropout and EN/UVLO behavior** under loaded 2S sag (down to pack cutoff) directly from the downloaded manufacturer datasheets (`DS41326` for AP63205WU-7; `SLUSEA5` for LMR51420; `SLVSG30` for TPS62932) — note Diodes datasheet PDF download was blocked in the earlier web tool session and should be saved locally in `PCB/docs/datasheets/`.
3. **Confirm 3.3 V / 5 V power sequencing and backfeed** with `JOLTIK-42` (GP26 isolation) and `JOLTIK-43` (JP2 open USB-only vs bridged battery-only).
4. **Select inductor and capacitors** (exact MPNs, Isat ≥ 2.5–3 A screening, DC-bias derated COUT, 25 V+ CIN) once the primary regulator IC is approved.

**Owner gate:** approve **AP63205WU-7** (with LMR51420XDDCR / TPS62932DRLR as alternates) or request a different part before `JOLTIK-41` updates both Rev 2.1 schematics.

## Sources

- [PCB handoff](../../HANDOFF.md)
- [Battery-only power decision](../../../journal/decisions/2026-12-20-rev21-battery-only-power.md)
- [Motor power qualification](rev21-motor-power-qualification.md)
- [Battery telemetry review](rev21-battery-telemetry-review.md)
- [Interface verification](rev21-interface-verification.md)
- [Diodes AP63205 EVB User Guide](https://www.diodes.com/assets/Evaluation-Boards/AP63205-EVB-User-Guide.pdf)
- [TI LMR51420 datasheet](https://www.ti.com/lit/ds/symlink/lmr51420.pdf)
- [TI TPS62932 product page](https://www.ti.com/product/TPS62932/part-details/TPS62932DRLR)
