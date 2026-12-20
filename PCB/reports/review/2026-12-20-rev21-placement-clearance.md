# Rev 2.1 baseline placement clearances

20 December 2026. Checked the saved [TA6586 and DRV8874 placements](../../boards/revisions/2.1/README.md) before the onboard power and solder jumper updates.

| Variant | Side | Smallest courtyard bounding-box gap | Pair | Smallest gap between available fabrication graphics |
| --- | --- | ---: | --- | ---: |
| TA6586 | Front | 0.259 mm | KEY3 / R8 | 0.968 mm |
| TA6586 | Back | 0.250 mm | C18 / C28 | 0.950 mm |
| DRV8874 | Front | 0.250 mm | C10 / C20 | 0.950 mm |
| DRV8874 | Back | 0.240 mm | JP1 / U22 | 0.980 mm |

KiCad 10.0.9 DRC reported zero courtyard violations on either variant. The table gives conservative same-side distances between axis-aligned courtyard and fabrication-graphics bounds. These bounds describe the saved footprint artwork. Actual package tolerances, connector housings and cable plug envelopes remain unverified.

Ten front footprints per variant have no fabrication-layer body outline. They include the RP2040-Zero, HC-06, OLED, XT30, sensor and start headers, switches and IR receiver. Their courtyards were included in the check. Check the actual module or manufacturer's outline for these parts before accepting the next placement. Test point pads on the back have no mounted body.

Increase clearance where the new placement allows it. Use 0.5 mm between adjacent physical bodies as an initial placement target, subject to the actual component tolerances and mounting constraints. Check the closest pairs listed above, preserve room to insert and remove mating plugs, and keep the driver decoupling loops short. JP1 changes to bare solder pads, J3 and J4 are removed, and the onboard 5 V regulator changes the power placement. Recheck both board sides and tall or overhanging parts in assembly after those changes.
