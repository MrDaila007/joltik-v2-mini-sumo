---
date: 2026-12-20
type: decision
area: cad
status: accepted
tags:
  - decision
  - cad
  - materials
---

# Part materials

## Context

The SolidCraft redraw measured geometry from the imported STEP assembly. The archive did not name a material, so the part reports left mass unclaimed.

## Decision

All plates are steel. Other custom parts are 3D printed in PETG, except the wheel and the tire.

Plates are the sheet parts with cut files in `CAD/CUT/`: base plate, top plate, front plate, side panels, and weight boosts.

PETG prints include the motor bracket, main chassis, servo mount, charger port, and logo.

The wheel disc (`Sumo_weel`) is aluminium. The tire (`Tire_new`) is silicone.

Purchased parts stay purchased parts. They are not reassigned to these materials.

Steel grade, aluminium grade, PETG density, and silicone density are not stated. Mass is still not claimed.

## Consequences

- Later rebuilds use this material split for process notes.
- SolidCraft `Default` density on the imported bodies is still not a material.
- A mass figure needs a stated density.

## Links

- Daily: [[daily/2026-12-20]]
- Plan: [[plans/2026-12-20-solidcraft-redraw]]
