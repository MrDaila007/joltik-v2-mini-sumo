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

GP4 is the START net: R8 pull-up to 3.3 V, KEY3 to GND, start module pin 3. A change from idle to active starts the match, the same as a button click or the IR start command. A level that is already active when the robot begins waiting is ignored. The default (active-low) suits KEY3. By default (momentary button) going inactive does not stop the robot, and the start has the 5 s countdown.

For a level-driven start module set `CONFIG_JOLTIK_START_MODULE_LEVEL=y`: GP4 going active starts at once without the countdown, going inactive stops the robot (MOTOR_EN low), and it waits for a new edge. Both edges are debounced 20 ms. The polarity must then be chosen explicitly, otherwise the build fails.

| Recipe | Kconfig | Arduino |
|---|---|---|
| **Preferred**: active-low / open-collector module | `CONFIG_JOLTIK_START_MODULE_LEVEL=y`, `CONFIG_JOLTIK_START_ACTIVE_LOW=y` | `START_MODULE_LEVEL=1`, `START_ACTIVE_LOW=1` |
| Active-high module | `CONFIG_JOLTIK_START_MODULE_LEVEL=y`, `CONFIG_JOLTIK_START_ACTIVE_HIGH=y` | `START_MODULE_LEVEL=1`, `START_ACTIVE_LOW=0` |

R8 is a pull-up to 3.3 V. With an active-high module a lost signal wire therefore reads as "start", and no stop can arrive. With an active-low module a lost wire reads as idle (stop). With an active-high module do not press KEY3 while the module drives the line high; with no module connected, releasing KEY3 starts the robot at once.

## IR Remote (RC5)

| Action | Command | Kconfig |
|---|---|---|
| Start (at once, no countdown) | 16 (VOL+) | `CONFIG_JOLTIK_RC5_CMD_START` |
| Stop (any time) | 12 (standby) | `CONFIG_JOLTIK_RC5_CMD_STOP` |
| Tactic 0-3 | 1-4 | fixed |

Only one address is obeyed: `CONFIG_JOLTIK_RC5_ADDRESS` (0-31). The default -1 latches the first address received after power-on until reset, so another remote heard first would lock ours out. Set the address for matches. Arduino: `RC5_ADDRESS`, `RC5_CMD_START`, `RC5_CMD_STOP`, same defaults.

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

Display: SSD1306 128x32, I2C address 0x3C.
