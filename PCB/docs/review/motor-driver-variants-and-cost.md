# Two motor-node variants

| Variant | EasyEDA file | Motor node |
| --- | --- | --- |
| A · TA6586 | [Full schematic A](../../boards/revisions/2.1/Schematic_Mini_sumo_rp2040_TA6586.json) | Two DIP-8 TA6586. SN74LV4T125PWR raises four PWM signals from 3.3 V to 5 V. Q1 MMBT3904LT1G enables the buffer from MOTOR_EN. At reset, pull-downs hold TA6586 inputs LOW. An adjustable current threshold outside TA6586 is not implemented. |
| B · DRV8874 | [Full schematic B](../../boards/revisions/2.1/Schematic_Mini_sumo_rp2040_DRV8874.json) | Two DRV8874PWPR. Direct 3.3 V control, PWM mode, shared nSLEEP. PMODE to 3.3 V and IMODE to GND. IPROPI of each channel is brought to a test pad; shared nFAULT is pulled to 3.3 V and brought to TP3. The thermal pad of each driver goes to GND. |

These are two independent variants of one board. The working EasyEDA source and the old KiCad layout are kept separately. For production, one variant must be transferred to PCB and checked in the editor.

## Common to both schematics

- Two 50:1 HPCB 6 V motors. J3 takes **regulated 6 V** from an external converter. The raw VCC rail from 2S–3S LiHV stays separate. The motor rail needs margin above **3 A combined** during start, and the regulator needs protection against voltage rise during braking. If only 2S is available, check that the source still holds 6 V at end of discharge under load.
- J3 is JST VH 2-pin, **1 = 6 V, 2 = GND**. On the DRV8874 version, outer M1 and M2 also use JST VH. The TA version keeps the existing M1/M2 from the original schematic.
- GP27 is used as `MOTOR_EN`. HIGH allows motion; LOW leaves both bridges off. Apply enable after PWM setup and start according to robot rules. For DRV8874, account for nSLEEP delay after enable.
- C14 on raw VCC was replaced with Panasonic **EEE-FK1E471P 470 uF 25 V**; it needs a larger footprint. C11 and C13 on regulated 6 V stayed 470 uF 10 V. Check spikes on the real converter. Tasks for U4, USB, and DRC from the [review](hardware-review-2026-12-20.md) remain open.
- Existing sensors, center-sensor JP1, and the VBAT divider are kept. For DRV8874, the starting calculation `1.50 V / (2.2 kohm × 455 uA/A)` gives about **1.50 A per motor**. Confirm the setpoint on the bench. 100 nF between VCP and VM and 22 nF between CPH and CPL are fitted on each bridge. [DRV8874 datasheet](../datasheets/TI-DRV8874-datasheet.pdf)

## Kit price for two motors

Snapshot of public retail listings on 20 December 2026, converted at the ECB rate for 18 December **1 EUR = 1.0704 USD**. The comparison covers the main ICs. The TA variant also needs Q1 and passives; the DRV variant needs external capacitors, resistors, and thermal layout. Shipping, tax, PCB, assembly, and the shared 6 V source are not included. [ECB rate](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html?date=2026-12-18)

| Variant | Retail price of listed parts | Total |
| --- | --- | --- |
| TA6586 | 2 × €1.135 TA6586 and $0.95 for SN74LV4T125PWR. [HESTORE](https://www.hestore.eu/en/prod_10043462.html), [DigiKey](https://www.digikey.com/en/products/detail/texas-instruments/SN74LV4T125PWR/4806529) | **≈ €3.16** |
| DRV8874 | 2 × $4.08 for DRV8874PWPR. [DigiKey](https://www.digikey.com/en/products/detail/texas-instruments/DRV8874PWPR/11502339) | **≈ €7.62** |

From these listings the difference is about **€4.47** per pair of channels. If TA6586 parts are already on hand, the main extra IC for variant A costs about $0.95. The LCSC listing for TA6586 C128851 shows no availability, so the TA price was taken from HESTORE. [LCSC TA6586](https://www.lcsc.com/product-detail/C128851.html)

**For a budget prototype**, choose TA6586 with the buffer. **For a competition board**, two DRV8874 devices add measurable hardware current limit on each motor and a fault output. Check both approaches at start, brief stall, and reverse.

## File check

Pinouts, supply ratings, control nets, typical support circuits, and electrical connectivity were checked. A contains **50 components and 180 pins**, B contains **54 components and 190 pins**. New layout and standard ERC/DRC for these variants have not been run yet.
