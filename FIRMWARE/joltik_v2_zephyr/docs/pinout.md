# Pin Mapping

RP2040-Zero pinout for the Joltik V2 sumo board. Defined in `boards/rp2040_zero.overlay`.

## GPIO Assignment

| Function | GPIO | Type | Notes |
|---|---|---|---|
| Start (KEY3 / start module) | 4 | Input, active-low by default | `CONFIG_JOLTIK_START_ACTIVE_LOW`; see below |
| Motor L speed | 5 | PWM (slice 2B) | 50 Hz, duty 0-100% |
| Motor L direction | 6 | Output | 0 = forward, 1 = reverse |
| Motor R direction | 7 | Output | 0 = forward, 1 = reverse |
| Motor R speed | 8 | PWM (slice 4A) | 50 Hz, duty 0-100% |
| Servo (default) | 9 | PWM (slice 4B) | 50 Hz, 500-2500 us pulse; R16 not fitted |
| Opponent front-centre (`GP9=sensor`) | 9 | Input, active-low | R16 fitted; see below |
| Opponent front-right | 10 | Input, active-low | IR distance sensor |
| Opponent front-left | 11 | Input, active-low | IR distance sensor |
| Opponent side-right | 12 | Input, active-low | IR distance sensor |
| Opponent side-left | 13 | Input, active-low | IR distance sensor |
| IR receiver | 14 | Input, active-low | RC5 protocol |
| Button | 15 | Input, active-low (pull-up, KEY1 to GND) | 50ms debounce |
| WS2812 LED | 16 | LED strip (PIO) | Single RGB pixel |
| Motor enable | 27 | Output | High = drivers enabled; low at boot and when stopped |
| Line sensor right | 28 (A2) | ADC channel 2 | 12-bit, 0-4095 |
| Line sensor left | 29 (A3) | ADC channel 3 | 12-bit, 0-4095 |

## Start Input

GP4 is the START net: R8 pull-up to 3.3 V, KEY3 to GND, start module pin 3. By default (momentary button) KEY3 does nothing in a match build. In a bench build (`CONFIG_JOLTIK_BENCH=y`, Arduino `JOLTIK_BENCH`) a change from idle to active starts with the 5 s countdown, going inactive does not stop the robot, and a level already active when the robot begins waiting is ignored. The internal pull-up (active-low) or pull-down (active-high) is enabled to match the polarity.

For a level-driven start module set `CONFIG_JOLTIK_START_MODULE_LEVEL=y`: GP4 going active starts at once without the countdown, going inactive stops the robot (MOTOR_EN low), and it waits for a new edge. Both edges are debounced 20 ms. A level that is active at boot, or becomes active in the first 500 ms (a module still powering up), never starts the robot. The module is then the only start source: the onboard receiver ignores START and programming, and still obeys STOP with the stored `stop_cmd`. The polarity must then be chosen explicitly, otherwise the build fails.

| Recipe | Kconfig | Arduino |
|---|---|---|
| Active-low / open-collector module | `CONFIG_JOLTIK_START_MODULE_LEVEL=y`, `CONFIG_JOLTIK_START_ACTIVE_LOW=y` | `START_MODULE_LEVEL=1`, `START_ACTIVE_LOW=1` |
| Active-high module, incl. startmodule.com (board change needed, see below) | `CONFIG_JOLTIK_START_MODULE_LEVEL=y`, `CONFIG_JOLTIK_START_ACTIVE_HIGH=y` | `START_MODULE_LEVEL=1`, `START_ACTIVE_LOW=0` |

Any start module uses level mode; edge mode is for the KEY3 bench start only. R8 is a pull-up to 3.3 V, so with an active-low module a lost wire reads as idle (stop). An active-high module needs R8 replaced by a 10k pull-down from START to GND and KEY3 unused: with R8 fitted a lost signal wire reads as "start", and no stop can arrive.

## IR Remote (RC5)

The onboard TSOP receives the robot-sumo start module remote ([startmodule.com](http://www.startmodule.com), [source](https://github.com/p1rse/robot-sumo-start-module)). No configuration; `CONFIG_JOLTIK_IR_REMOTE=n` turns it off.

| RC5 address | Command | Effect |
|---|---|---|
| 0x0B (programming) | even, 4 or higher | `stop_cmd = command`, stored in flash, two long cyan flashes (fast magenta blinking: flash write failed), back to waiting |
| 0x07 (competition) | `stop_cmd + 1` | start at once, no countdown |
| 0x07 (competition) | `stop_cmd` | stop, final until power cycle (red blink; button and every frame ignored) |

One clean programming frame is enough (the referee remote sends exactly one per press); odd commands and commands below 4 are ignored. A timing error inside a frame drops the whole frame. In level module builds only the STOP row applies; to change `stop_cmd` there, program it with a non-level build of the same firmware first (the value stays in flash; not verified on hardware).

Other addresses are ignored. `stop_cmd` is 0x04 until programmed. One IR start is accepted per power-on or programming: after a button stop a repeated START does nothing. Arduino: same protocol, stored with the EEPROM library.

### Reset and brownout (deliberate deviation)

The reference start module stores STARTED and resumes after a reset. **Joltik does not resume**: after any reset or brownout it waits for a new start, and a referee STOP lockout is also forgotten. Resuming could make the robot charge at the next power-on, and the RP2040 cannot tell a brownout from a power cycle.

### Tactic remote (NEC)

The same TSOP also decodes a generic 17-key NEC remote (HX1838, "car MP3" type). Keys 1-4 select tactic 1-4 (IDs 0-3), the LED flashes the number. Accepted only while waiting before the start: ignored during the countdown, while running, after an accepted IR start and after the referee STOP. It never starts or stops the robot. Repeat codes are ignored.

**Assumed codes, not verified on the owner's remote** (address 0x00): 1=0x45 2=0x46 3=0x47 4=0x44 5=0x40 6=0x43 7=0x07 8=0x15 9=0x09 0=0x19 *=0x16 #=0x0D up=0x18 down=0x52 left=0x08 right=0x5A OK=0x1C. Check them in the `IR: NEC` log line (USB console; Arduino `DEBUG_ENABLE`) and edit the table in `src/remote.c` / the sketch.

## Button (KEY1)

| State | Press | Effect |
|---|---|---|
| Waiting | short (< 1 s) | next tactic, LED flashes its number |
| Waiting | hold 1 s | bench build only: start after a 5 s countdown; match build: nothing |
| Countdown or running | any | stop |
| After referee STOP | any | nothing until power cycle |

## External Start Module

The prebuilt startmodule.com module has a push-pull **active-high** START output (HIGH = started). Recipe: `CONFIG_JOLTIK_START_MODULE_LEVEL=y` + `CONFIG_JOLTIK_START_ACTIVE_HIGH=y` (Arduino `START_MODULE_LEVEL=1`, `START_ACTIVE_LOW=0`), R8 replaced by a 10k pull-down, KEY3 unused. **The cable must swap pins 1 and 3**: module JP1 is 1=START, 2=GND, 3=VCC_IN; our header is 1=3V3, 2=GND, 3=START. Power the module from our 3.3 V (header pin 1); confirm it runs at that voltage.

The module keeps its state in EEPROM. If it was switched off while STARTED, it drives START high again at power-on: the robot ignores a level that is active at boot, and the module ignores a new START until it is stopped. Stop and reset the module by the referee procedure (STOP, then power cycle) before a round.

## PWM Notes

- GPIO 8 (motor R) and GPIO 9 (servo) share **PWM slice 4** — both run at 50 Hz
- GPIO 5 (motor L) uses **PWM slice 2**
- Motor PWM period: 20 ms (50 Hz)
- Servo pulse: 500 us (0 deg) to 2500 us (180 deg)

## GP9 Option

GP9 has one function per build:

- **Flag servo** (default, `CONFIG_JOLTIK_GP9_SERVO`): R16 not fitted.
- **Front-centre opponent sensor** (`make GP9=sensor`, adds `gp9_centre_sensor.overlay` and `.conf`): R16 fitted. The sensor supply (3.3 V or 5 V) is selected by solder jumper JP1 `FC_VSEL`; U16 (SN74LVC1G17) level-shifts the output to 3.3 V. The servo PWM is not configured. GP8 motor PWM stays on slice 4A.

Never fit R16 with the default servo build: the MCU would drive against U16.

## USB

- CDC ACM UART on USB for shell console and logging (115200 baud)

## Flash Layout

| Region | Offset | Size | Purpose |
|---|---|---|---|
| Code | 0x100 | ~1984 KB | Application firmware |
| NVS storage | 0x1F0000 | 64 KB | Persistent settings |

## I2C (optional OLED)

Enabled with `CONFIG_JOLTIK_DISPLAY=y`:

| Function | GPIO |
|---|---|
| SDA | 2 |
| SCL | 3 |

Display: SSD1306 128x32, I2C address 0x3C (node in `boards/rp2040_zero.overlay`). It shows the selected tactic and the state while waiting and is not refreshed during the match. Arduino: `USE_DISPLAY`.
