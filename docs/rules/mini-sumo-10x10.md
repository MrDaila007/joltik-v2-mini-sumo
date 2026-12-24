# Mini Sumo 10x10 competition rules (owner-provided, 2026-12-22)

Source: rules text the owner pasted on 2026-12-22. This is a working copy for the CAD, PCB and firmware agents; the organiser's text wins on any doubt.

## Robot

- Width < 100 mm, length < 100 mm, height unlimited, mass < 500 g.
- Must have an infrared receiver; starts moving or acting only after the start signal from the team's own IR transmitter. Starting before the round = warning.
- May expand after the start but must stay one piece. Detached parts > 2 % of max mass (10 g) lose the round.
- Fully autonomous; no remote control; program written by the team.
- Must be strong enough for contact; control components, sensors and start parts need sufficient and reasonable protection. Damage to unprotected parts protruding beyond the body is not the opponent's fault.
- Prohibited: interference sources that blind opponent sensors (e.g. IR LEDs), absorbing materials/coatings that reduce detectability, devices that disable or damage the opponent's electronics, liquid/powder/gas containers, projectiles, sticky substances, downforce devices (vacuum, magnets). Tyres must not lift and hold an A4 80 g/m2 sheet for more than 2 s. No sharp or cutting contact surfaces.
- Contact-surface check: a 0.1 mm feeler blade must go at least 20 mm under any point of the lower plane (frame, chassis, fasteners); the robot may rise smoothly on a rounded/inclined edge. No gap = critical violation.
- Repairs and power-component swaps are allowed between rounds if the robot stays compliant.

## Arena

Black ring 770 mm diameter, height >= 25 mm, white boundary line 25 mm wide (part of the ring), clear outer area >= 500 mm with a barrier.

## Procedure

- Round up to 90 s or one point; match up to 3 rounds or two points.
- Robots placed simultaneously in opposite quadrants at the ring boundary; projection must partly overlap the boundary; placement within 1 s, not after the opponent.
- Before the start the robot may be switched on and its mode changed with toggle switches, buttons or rotary encoders located on its TOP or SIDE, without moving it.
- Start by the team's IR remote after the judge's verbal start.
- Replays: interlocked or idle for > 10 s, simultaneous exit, infringements; at most 3 replays.
- Point: opponent touches the area outside the ring (incl. the ring side), or the opponent stays motionless for 5 s while our robot moves.

## Consequences for this project

- Power switch and mode buttons must be operable from the top or side of the closed robot; the power-switch knob must sit recessed in the case (protection), not protrude beyond the body.
- The IR receiver (TSOP) needs a line of sight to the operator's remote from outside the ring.
- Firmware: motors stay off until the IR start signal, even when powered.
- Tactic selection before the start with the small NEC IR remote is allowed (owner confirmed with the organisers, 2026-12-24). The NEC remote never starts or stops the robot, and the firmware ignores it after the start.
- Active IR opponent sensors are standard in mini sumo, but the "IR LED interference" clause is broad: confirm with the organisers.
