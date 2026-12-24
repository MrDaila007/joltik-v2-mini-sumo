# Architecture

## Modules

```
main.c ─────── State machine, init, main loop
  ├── motors     PWM drive control (-255..255)
  ├── sensors    4x opponent GPIO + 2x line ADC
  ├── combat     attack() / backoff() / search()
  ├── tactics    4 start routines
  ├── led        WS2812 color by state
  ├── servo      Plow angle (0-180)
  ├── button     Short / long press
  ├── rc5        RC5 and NEC IR decoder
  ├── remote     Start module RC5 protocol, NEC tactic keys, start/stop delivery, countdown policy
  ├── settings   NVS flash persistence
  ├── shell_cmds Debug commands over USB
  └── display    Optional SSD1306 OLED
```

## Threads

| Thread | Stack | Priority | Role |
|---|---|---|---|
| **main** | 4096 B | 0 (preemptive) | State machine, combat loop; only owner of motors and MOTOR_EN |
| **ir_thread** | 1024 B | -2 (cooperative) | RC5 message dispatch (flags only: start, stop, programming, tactic) |
| **system workqueue** | 2048 B | — | Deferred LED updates, display refresh |

## State Machine

```
                 ┌──────────┐
        power on │ WAITING  │ LED: white
                 │ (idle)   │ Hold button / IR / start_pin triggers start
                 └────┬─────┘
                      │ start event
                 ┌────▼─────┐
                 │COUNTDOWN │ LED: green, 5 s; button / KEY3 only (IR and module: none)
                 └────┬─────┘
                      │
                 ┌────▼─────┐
                 │ TACTIC   │ LED: yellow, executes selected tactic (0-3)
                 └────┬─────┘
                      │
              ┌───────▼────────┐
              │  COMBAT LOOP   │
              │                │
              │  ┌──────────┐  │
          no  │  │ SEARCH   │  │ LED: green
       opponent  │ (spin)   │  │ Rotate in searchDir
              │  └─────┬────┘  │
              │   opponent     │
              │   detected     │
              │  ┌─────▼────┐  │
              │  │ ATTACK   │  │ LED: blue
              │  │ (track)  │  │ Priority-based targeting
              │  └─────┬────┘  │
              │   edge         │
              │   detected     │
              │  ┌─────▼────┐  │
              │  │ BACKOFF  │  │ LED: red
              │  │ (escape) │  │ Reverse → rotate → forward
              │  └──────────┘  │
              └───────┬────────┘
                      │ button press
                 ┌────▼─────┐
                 │ WAITING  │ motors stop
                 └──────────┘
```

The IR thread and the start-module timer never touch the drivers. They latch a stop (`motors_stop_request()`), which the main thread applies at once, also from inside `motors_sleep()`. Restarts follow the same rules as the first start.

## Attack Priority

When opponent is detected, `attack()` checks sensors in this order:

1. **Both front** (FL + FR), or the GP9 centre sensor — straight ram at `max_speed` + ramp counter, side sensors ignored
2. **Front-left** — push, steer left
3. **Front-right** — push, steer right
4. **Side-left only** — tank rotate left
5. **Side-right only** — tank rotate right

The rotation (and the wait in the start routine) ends when any front sensor sees the target, after 200 ms, or on a ring edge (which runs `backoff()`).

## Start Tactics

| ID | Name | Behavior |
|---|---|---|
| 0 | Straight charge | Forward 150ms, then search for 200ms |
| 1 | Reverse start | Reverse 400ms, rotate 150ms, then tactic 0 |
| 2 | Left sweep | Rotate left 300ms, then tactic 0 |
| 3 | Right sweep | Rotate right 300ms, then tactic 0 |

## Edge Detection

Line sensors (ADC) are checked every loop iteration:
- `line_read_left()` / `line_read_right()` return 12-bit ADC values (0-4095)
- Value **above** threshold = on ring (black surface)
- Value **at or below** threshold = ring edge (white line)
- Left edge detected → `backoff(DIR_RIGHT)`
- Right edge detected → `backoff(DIR_LEFT)`
- Default threshold: **2000** (configurable via shell or NVS)

## Motor Control

`drive(left, right)` accepts values from -255 to 255:
- Positive = forward, negative = reverse
- Direction pin set to 0 (forward) or 1 (reverse)
- PWM duty: `pulse = period * abs(speed) / 255` forward; `period * (255 - abs(speed)) / 255` in reverse (PWM low drives, high brakes)
- Both motors share 50Hz PWM (20ms period)
