# Rev 2.1 TA6586 and DRV8874 routing baseline

Reviewed 20 December 2026 against the two four-layer KiCad 10 boards and their paired EasyEDA schematics listed in the [handoff](../../HANDOFF.md). The scope was to verify the electrical connections and placement baseline before designing power routing. The saved baseline uses separate battery VCC, regulated 5 V logic and regulated 6 V motor nets with common ground.

| Variant | Electrical footprints | Numbered pads matched | Assigned nets | Placement DRC errors | DRC warnings | Unconnected items |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| TA6586 | 59 | 202/202 | 44 | 0 | 52 | 148 |
| DRV8874 | 63 | 212/212 | 48 | 0 | 47 | 154 |

The EasyEDA pin and wire graph was extracted using the existing local EasyEDA helper and compared with numbered pads loaded directly through KiCad pcbnew. The comparison covered named nets, complete pin groups on anonymous nets, and unassigned pads. The saved `nets.json` snapshots and the board values also agreed with the respective sources. Each board has four additional mechanical footprints. KiCad 10.0.9 found zero geometric errors, zero tracks and zero copper zones at this stage. Warning types were silk overlap, silk over copper, silk edge clearance, text height, and footprint library mismatch. Native ERC and KiCad schematic parity remain unverified. [TA6586 DRC](../drc/MiniSumo_TA6586.placement.drc.json), [DRV8874 DRC](../drc/MiniSumo_DRV8874.placement.drc.json).

The owner subsequently required battery-only power for Rev 2.1. The J3/J4 table entries describe the saved baseline. The revised design feeds the motor driver supply directly from XT30 and generates the 5 V logic rail on the PCB. [Battery-only power decision](../../../journal/decisions/2026-12-20-rev21-battery-only-power.md).

## Shared interfaces and open items

| Interface | Verified schematic-to-pad assignment |
| --- | --- |
| Battery and regulators | XT30U pin 1 is VCC. J3 pin 1 is VMOT_6V. J4 pin 1 is +5V. Pin 2 is GND on all three. Check harness polarity during bring-up. |
| Center sensor | JP1 pins 1/2/3 are 3.3V, FC_VSEL, +5V. FC_VSEL continues to 5V_SEN pin 14. |
| USB isolation | JP2 connects the external +5V rail to MCU_5V on U15 pin 22 when fitted. |
| Battery measurement | R1 = 33 kΩ from VCC to VBAT, R3 = 10 kΩ from VBAT to GND, and C31 = 100 nF from VBAT to GND. VBAT reaches U15 pin 16 (GP26). |
| Motor enable | U15 pin 17 (GP27) feeds the TA6586 buffer-enable transistor circuit or both DRV8874 nSLEEP inputs. The current Zephyr overlay declares the motor PWM and direction signals and has no GP27 motor-enable declaration. |
| Motor outputs | TA6586 U6 and U7 pins 7/8 reach M2 and M1 pin 1 respectively. Pins 5/6 reach pin 2. DRV8874 OUT1 and OUT2 reach pins 1 and 2, respectively, on M2 (U6) and M1 (U7). Verify physical direction and the firmware truth table during bring-up. |

With a 3S LiHV pack at 4.35 V per cell, the nominal divider calculation yields 3.035 V at GP26 for 13.05 V at VCC. Assuming ±1% resistors, the high-side tolerance case is 3.082 V before ADC loading and battery transients. The schematic does not specify R1 or R3 tolerance. Confirm actual parts and the ADC supply before applying this margin to hardware. [LiHV manual](../../docs/datasheets/GensAce-Tattu-LiHV-manual.pdf), [Zephyr overlay](../../../FIRMWARE/joltik_v2_zephyr/boards/rp2040_zero.overlay).

## Power routing review gate

The handoff specifies two motors rated at 6 V and approximately 1.5 A stall each at that voltage. The 3 A total applies to the former 6 V baseline. The direct battery feed requires a new current budget. Reverse and braking current and supply rise remain unverified. Both layout files are at the placement stage on four copper layers with 1.6 mm nominal board thickness. The intended fabricator, finished copper thickness, regulator model, and allowable supply rise are still open inputs.

Next stage after the baseline is accepted is the power-path and stackup plan. It needs to cover the common battery feed and return, local motor decoupling and, for DRV8874, charge-pump connections and thermal-pad return. The plan and routing mode require owner review before adding copper.
