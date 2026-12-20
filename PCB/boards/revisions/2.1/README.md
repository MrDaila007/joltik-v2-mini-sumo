# Mini Sumo Rev 2.1

Active four-layer revision. Both motor-driver alternatives have updated Rev 2.1 schematics. Placement still matches the previous power architecture.

Rev 2.1 uses XT30 as its sole external power input in normal operation. Both motor drivers take battery voltage directly. The PCB generates regulated 5 V for logic and sensors. The working schematics no longer contain J3 or J4. Placement and copper still need that update. [Battery-only power decision](../../../../journal/decisions/2026-12-20-rev21-battery-only-power.md). [Schematic check](../../../reports/review/rev21-schematic-check.md).

Include pack voltage and current telemetry. The working schematics use `INA237AIDGSR` and a 2 mΩ input shunt. [Battery monitor decision](../../../../journal/decisions/2026-12-20-rev21-battery-monitor.md).

KEY1 and KEY3 may use SMD tactile switches. Check actuator height and access against the chassis. [Button decision](../../../../journal/decisions/2026-12-20-rev21-smd-buttons.md).

JP1 and JP2 use open SMD pads at 0805 scale, configured by hand with solder. JP1 has three pads and JP2 has two. The footprint update is pending in both CAD projects. [Solder jumper decision](../../../../journal/decisions/2026-12-20-rev21-solder-jumpers.md).

| Alternative | Working KiCad project | Working KiCad schematic | Working EasyEDA schematic | Earlier schematic draft |
| --- | --- | --- | --- | --- |
| TA6586 | [Project](../../TA6586/MiniSumo_TA6586.kicad_pro) | [Schematic](../../TA6586/MiniSumo_TA6586.kicad_sch) | [EasyEDA](../../TA6586/MiniSumo_TA6586.json) | [Draft](Schematic_Mini_sumo_rp2040_TA6586.json) |
| DRV8874 | [Project](../../DRV8874/MiniSumo_DRV8874.kicad_pro) | [Schematic](../../DRV8874/MiniSumo_DRV8874.kicad_sch) | [EasyEDA](../../DRV8874/MiniSumo_DRV8874.json) | [Draft](Schematic_Mini_sumo_rp2040_DRV8874.json) |

Both layouts carry the original JOLTIK and JOLTIK HEART graphics and rear header pin markings. [Silkscreen source and DRC](../../../../journal/decisions/2026-12-20-rev21-original-silkscreen.md).

[Baseline component clearances](../../../reports/review/2026-12-20-rev21-placement-clearance.md).

[Routing handoff](../../../HANDOFF.md) and [schematic-to-layout baseline](../../../reports/review/2026-12-20-variant-routing-baseline.md).
