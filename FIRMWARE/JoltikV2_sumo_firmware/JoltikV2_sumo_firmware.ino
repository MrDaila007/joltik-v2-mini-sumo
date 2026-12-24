// Joltik V2 - Mini Sumo Competition Firmware
// RP2040-Zero based board with TA6586 motor driver
// 4x digital opponent sensors, 2x analog line sensors
// WS2812 RGB LED, RC5 IR remote, servo, optional OLED

#include <RC5.h>
#include "GyverButton.h"
#include <Adafruit_NeoPixel.h>
#include <Wire.h>
#include <EEPROM.h>
#include <pico/time.h>

// Uncomment to enable OLED display (I2C 0.91" 128x32 SSD1306, SDA=GPIO2, SCL=GPIO3)
//#define USE_DISPLAY

// Uncomment to enable serial debug output
//#define DEBUG_ENABLE

// GP9 is either the front-centre opponent sensor (R16 fitted; supply 3.3 V or 5 V
// set by solder jumper JP1 FC_VSEL, level-shifted by U16) or the flag servo (R16 not fitted).
//#define GP9_CENTRE_SENSOR

// Bench only, never for a match: KEY1 hold / KEY3 start the robot (5 s
// countdown) and the flag servo is centred at boot
//#define JOLTIK_BENCH

#ifdef USE_DISPLAY
  // Board I2C (GP2/GP3) is I2C1 = Wire1; GyverOLED hardcodes Wire (I2C0, GP4/GP5 = START and left motor).
  #define Wire Wire1
  #include <GyverOLED.h>
  #undef Wire
  GyverOLED<SSD1306_128x32, OLED_BUFFER> oled;
#endif

// ==================== Pin Definitions ====================
// Motor Driver (TA6586 2-wire)
#define AIN_1 5
#define AIN_2 6
#define BIN_1 7
#define BIN_2 8
#define MOTOR_EN 27 // high = drivers enabled (TA6586 buffer / DRV8874 nSLEEP)

// Start input (START net: R8 pull-up to 3.3 V, KEY3 to GND, start module pin 3).
// Without a module, KEY3 starts only in a JOLTIK_BENCH build.
// Any start module needs START_MODULE_LEVEL 1.
// An active-high module (the startmodule.com one) needs R8 replaced by a 10k
// pull-down START->GND, KEY3 unused and START_ACTIVE_LOW 0.
#define START_PIN 4
// 1 = level-driven start module: active starts at once (the module runs the
// referee countdown), inactive stops the robot. The module is then the only
// start: the onboard receiver only stops. START_ACTIVE_LOW must then be
// defined explicitly. With R8 fitted a lost wire on an active-high module reads
// as "start": replace R8 with a pull-down first.
// 0 = no module (KEY3 in bench builds), release is ignored.
#ifndef START_MODULE_LEVEL
#define START_MODULE_LEVEL 0
#endif
#if START_MODULE_LEVEL && !defined(START_ACTIVE_LOW)
#error "START_MODULE_LEVEL 1 needs an explicit START_ACTIVE_LOW (1 = active-low, preferred; 0 = active-high)"
#endif
#ifndef START_ACTIVE_LOW
#define START_ACTIVE_LOW 1
#endif
#if START_ACTIVE_LOW != 0 && START_ACTIVE_LOW != 1
#error "START_ACTIVE_LOW must be 0 or 1"
#endif
#define START_DEBOUNCE_MS 20
// Level changes this soon after boot are the module powering up, not a start
#define START_BOOT_SETTLE_MS 500

// Opponent Sensors (digital, active-low)
#define SEN_FR 10   // Front right
#define SEN_FL 11   // Front left
#define SEN_R  12   // Side right
#define SEN_L  13   // Side left

// Line / Edge Sensors (analog)
#define SEN_Line_R A2
#define SEN_Line_L A3

// Peripherals
#define SERVO_PIN 9
#define BTN_PIN   15
#define IR_PIN    14
#define RGB_LED   16  // WS2812 x1

// ==================== IR Remote (RC5) ====================
// Onboard receiver for the robot-sumo start module remote
// (startmodule.com, github.com/p1rse/robot-sumo-start-module):
// address 0x0B programs stop_cmd = command & 0xFE (stored, LED double flash);
// on address 0x07, stop_cmd + 1 starts at once and stop_cmd stops until power
// cycle. Other addresses are ignored.
// An external start module on the header: START_MODULE_LEVEL 1,
// START_ACTIVE_LOW 0 (push-pull, high = started), R8 replaced by a 10k
// pull-down, cable pins 1 and 3 swapped (module 1=START 3=VCC). The module runs
// from our 3.3 V and keeps STARTED in EEPROM: a level already active at boot
// never starts the robot, so stop the module by the referee procedure first.
// In level mode the receiver ignores START and programming.
//
// Deliberate deviation from the reference module: no resume after a reset or
// brownout. The robot waits for a new start.
//
// A second, NEC remote (17-key HX1838 "car MP3" type) only selects the tactic
// (digits 1-4) before the start. KEY1: short press = next tactic, any press
// while running = stop; hold 1 s = start with countdown, bench builds only.
#define RC5_ADDR_COMP    0x07
#define RC5_ADDR_PROG    0x0B
#define DEFAULT_STOP_CMD 0x04
#define RC5_IDLE_US      5000  // silence before an RC5 frame; NEC has none inside
#define PROG_REPEAT_MS   250   // programming takes two equal frames this close

// ASSUMED codes, verify with DEBUG_ENABLE. Address 0x00.
// 1=45 2=46 3=47 4=44 5=40 6=43 7=07 8=15 9=09 0=19 *=16 #=0D
// up=18 down=52 left=08 right=5A OK=1C
#define NEC_ADDRESS 0x00
const uint8_t NEC_TACTIC_KEYS[] = {0x45, 0x46, 0x47, 0x44};  // digits 1-4

// ==================== Speed Constants ====================
#define MAX_SPEED          200
#define STRAIGHT_SPEED     125
#define SEARCH_SPEED       100
#define ROTATE_TANK_SPEED  125
#define ROTATE_SPEED       125
#define BREAKOUT_SPEED     160
#define ATTACK_SPEED       125

// ==================== Direction ====================
#define LEFT  0
#define RIGHT 1

// ==================== Objects ====================
Adafruit_NeoPixel pixels(1, RGB_LED, NEO_GRB + NEO_KHZ800);
RC5 rc5(IR_PIN);
GButton butt1(BTN_PIN);
#if defined(JOLTIK_BENCH) && !defined(GP9_CENTRE_SENSOR)
#include <Servo.h>
Servo plow;
#endif

// ==================== Colors ====================
#define COLOR_OFF     pixels.Color(0, 0, 0)
#define COLOR_WHITE   pixels.Color(255, 255, 255)
#define COLOR_RED     pixels.Color(255, 0, 0)
#define COLOR_GREEN   pixels.Color(0, 255, 0)
#define COLOR_BLUE    pixels.Color(0, 0, 255)
#define COLOR_YELLOW  pixels.Color(255, 255, 0)
#define COLOR_ORANGE  pixels.Color(255, 80, 0)
#define COLOR_CYAN    pixels.Color(0, 255, 255)
#define COLOR_MAGENTA pixels.Color(255, 0, 255)

// ==================== Global State ====================
uint8_t searchDir = LEFT;
int count = 0;
// Set by core 1 (IR, start module). Cleared only by core 0 in waitForStart(),
// before it samples the start, so a later stop is never lost.
volatile bool stopLatch = false;
volatile bool irStart = false;  // IR start request, consumed by the wait loops
bool startWasActive = false;
// Level mode: owned by core 1, pollStartModule()
volatile bool startReady = false;   // setup done: GP4 seeded, stopCmd loaded
volatile bool startLevel = false;   // debounced
volatile bool moduleStart = false;  // module start request
volatile uint8_t currentTactic = 0;
const uint8_t TACTIC_COUNT = 4;
// Start module protocol
volatile uint8_t stopCmd = DEFAULT_STOP_CMD;
volatile bool irStopped = false;    // core 1: referee STOP, final until power cycle
volatile bool irStarted = false;    // an IR start was accepted
volatile bool saveStopCmd = false;  // core 1 -> core 0: store and flash
volatile bool waiting = false;      // core 0: before the start, NEC accepted
volatile bool tacticAck = false;    // core 1 -> core 0: flash the tactic
volatile int32_t lastIRCommand = -1;   // address << 8 | command
repeating_timer_t stopTimer;

// Line sensor threshold (above = on ring, below = edge/white)
#define LINE_THRESHOLD 500

// ==================== Sensor Functions ====================
// All opponent sensors are active-low: LOW = opponent detected

bool statusFR() {
  return !digitalRead(SEN_FR);
}

bool statusFL() {
  return !digitalRead(SEN_FL);
}

bool statusR() {
  return !digitalRead(SEN_R);
}

bool statusL() {
  return !digitalRead(SEN_L);
}

bool statusC() {
#ifdef GP9_CENTRE_SENSOR
  return !digitalRead(SERVO_PIN);
#else
  return false;
#endif
}

// "Front" = opponent dead ahead: both front sensors, or the centre sensor
bool statusFront() {
  return (statusFL() && statusFR()) || statusC();
}

// Any opponent sensor triggered
bool opponentDetected() {
  return statusFL() || statusFR() || statusC() || statusL() || statusR();
}

// Line sensors: return true if on ring (dark surface, high reading)
bool lineSensL() {
  return analogRead(SEN_Line_L) > LINE_THRESHOLD;
}

bool lineSensR() {
  return analogRead(SEN_Line_R) > LINE_THRESHOLD;
}

// ==================== Motor Control ====================
void drive(int left, int right) {
  left = constrain(left, -255, 255);
  right = constrain(right, -255, 255);

  if (left >= 0) {
    digitalWrite(AIN_2, LOW);
    analogWrite(AIN_1, abs(left));
  } else {
    // Other input HIGH: PWM high = brake, low = reverse, so invert duty.
    digitalWrite(AIN_2, HIGH);
    analogWrite(AIN_1, 255 - abs(left));
  }

  if (right >= 0) {
    digitalWrite(BIN_1, LOW);
    analogWrite(BIN_2, abs(right));
  } else {
    digitalWrite(BIN_1, HIGH);
    analogWrite(BIN_2, 255 - abs(right));
  }
}

// 1 ms timer on core 0: a stop flag from core 1 drops MOTOR_EN even while
// core 0 sits in a delay(). Core 1 never touches the motor pins.
bool stopGuard(repeating_timer_t *) {
  if (stopLatch) digitalWrite(MOTOR_EN, LOW);
  return true;
}

// Enable only with both motors commanded to stop, and not after an IR stop.
void motorsEnable() {
  drive(0, 0);
  if (!stopLatch) {
    digitalWrite(MOTOR_EN, HIGH);
    delay(2);  // DRV8874 nSLEEP wake-up (1 ms)
  }
  // A stop from core 1 may have raced the enable
  if (stopLatch) digitalWrite(MOTOR_EN, LOW);
}

void motorsDisable() {
  digitalWrite(MOTOR_EN, LOW);
  drive(0, 0);
}

// ==================== Start Input ====================
bool startActive() {
  return digitalRead(START_PIN) == (START_ACTIVE_LOW ? LOW : HIGH);
}

// Call on entering a wait loop: a level that is already active does not start.
void armStart() {
  irStart = false;
  moduleStart = false;
  startWasActive = startActive();
}

bool startRequested() {
#if START_MODULE_LEVEL
  return moduleStart || irStart;
#elif !defined(JOLTIK_BENCH)
  return irStart;  // KEY3 is a bench start only
#else
  bool now = startActive();
  bool edge = now && !startWasActive;
  startWasActive = now;
  return edge || irStart;
#endif
}

// Core 1: debounce both edges; flags only. Core 0 cuts the drivers (stopGuard)
// and enters stopRobot() (same path as an IR stop).
void pollStartModule() {
  static uint32_t since = 0;  // last poll that agreed with startLevel
  uint32_t now = millis();
  if (now < START_BOOT_SETTLE_MS) startLevel = startActive();
  if (!startReady || startActive() == startLevel) {
    since = now;
    return;
  }
  if (now - since < START_DEBOUNCE_MS) return;
  startLevel = !startLevel;
  moduleStart = startLevel;
  if (!startLevel) stopLatch = true;
}

// ==================== LED Helpers ====================
void setLED(uint32_t color) {
  pixels.setPixelColor(0, color);
  pixels.show();
}

// ==================== Start Routine ====================
void startRoutine() {
  setLED(COLOR_GREEN);

  // Initial charge forward
  drive(STRAIGHT_SPEED, STRAIGHT_SPEED);
  delay(150);

  drive(0, 0);
  delay(50);

  // Briefly search for opponent
  waitForFront(millis());
}

// Wait up to 200 ms for either front sensor; an edge preempts the wait.
void waitForFront(uint32_t since) {
  while (!statusFL() && !statusFR() && !statusC()) {
    if (millis() - since > 200) break;
    if (!lineSensL()) {
      backoff(RIGHT);
      break;
    }
    if (!lineSensR()) {
      backoff(LEFT);
      break;
    }
  }
}

// ==================== Back Off ====================
void backoff(uint8_t dir) {
  setLED(COLOR_RED);

  // Reverse
  drive(-BREAKOUT_SPEED, -BREAKOUT_SPEED);
#ifdef DEBUG_ENABLE
  Serial.println("Reverse");
#endif
  delay(200);

  // Stop briefly
  drive(0, 0);
  delay(50);

  // Rotate away from edge
  if (dir == LEFT) {
    drive(-ROTATE_SPEED, ROTATE_SPEED);
#ifdef DEBUG_ENABLE
    Serial.println("Dir_Left");
#endif
  } else {
    drive(ROTATE_SPEED, -ROTATE_SPEED);
#ifdef DEBUG_ENABLE
    Serial.println("Dir_Right");
#endif
  }
  delay(100);

  // Look for opponent during rotation
  uint32_t uTurnTimestamp = millis();
  while (millis() - uTurnTimestamp < 200) {
    if (opponentDetected()) {
      drive(0, 0);
      delay(50);
#ifdef DEBUG_ENABLE
      Serial.println("Backoff Trig");
#endif
      return;
    }
  }

  // If no opponent found, move forward
  drive(STRAIGHT_SPEED, STRAIGHT_SPEED);
  delay(100);
}

// ==================== Search ====================
void search() {
  setLED(COLOR_GREEN);

  if (searchDir == LEFT) {
    drive(-SEARCH_SPEED, SEARCH_SPEED);
#ifdef DEBUG_ENABLE
    Serial.println("Search_Left");
#endif
  } else {
    drive(SEARCH_SPEED, -SEARCH_SPEED);
#ifdef DEBUG_ENABLE
    Serial.println("Search_Right");
#endif
  }
}

// ==================== Attack ====================
void attack() {
  setLED(COLOR_BLUE);
  uint32_t attackTimestamp = millis();

  // Check line sensors first
  bool lineL = lineSensL();
  bool lineR = lineSensR();

  if (!lineL && !lineR) {
    // Both edges detected - back off right
    backoff(RIGHT);
    return;
  }
  if (!lineL) {
    // Left edge detected - back off right (turn away from left edge)
    backoff(RIGHT);
    return;
  }
  if (!lineR) {
    // Right edge detected - back off left (turn away from right edge)
    backoff(LEFT);
    return;
  }

  // Decision table (front pair is 5 deg toe-out, sensor centres 34 mm apart):
  //   FL + FR      -> straight, full push (side sensors ignored)
  //   FL only      -> push, steer left
  //   FR only      -> push, steer right
  //   no front, L  -> spin left until a front sensor sees the target
  //   no front, R  -> spin right until a front sensor sees the target
  // An edge always wins: it is checked above and inside the spin wait.

  // Priority 1: Both front sensors - full speed ram
  if (statusFront()) {
    drive(MAX_SPEED + count, MAX_SPEED + count);
    count++;
#ifdef DEBUG_ENABLE
    Serial.println("Attack Front Max Speed");
#endif
  }
  // Priority 2: Front-left only - slight left turn
  else if (statusFL()) {
    searchDir = LEFT;
    drive(ATTACK_SPEED - 30, ATTACK_SPEED + 10);
#ifdef DEBUG_ENABLE
    Serial.println("Attack Front-Left");
#endif
  }
  // Priority 3: Front-right only - slight right turn
  else if (statusFR()) {
    searchDir = RIGHT;
    drive(ATTACK_SPEED + 10, ATTACK_SPEED - 30);
#ifdef DEBUG_ENABLE
    Serial.println("Attack Front-Right");
#endif
  }
  // Priority 4: Side-left only - rotate left
  else if (statusL()) {
    searchDir = LEFT;
    drive(-ROTATE_SPEED, ROTATE_SPEED);
#ifdef DEBUG_ENABLE
    Serial.println("Attack Side-Left");
#endif
    waitForFront(attackTimestamp);
  }
  // Priority 5: Side-right only - rotate right
  else if (statusR()) {
    searchDir = RIGHT;
    drive(ROTATE_SPEED, -ROTATE_SPEED);
#ifdef DEBUG_ENABLE
    Serial.println("Attack Side-Right");
#endif
    waitForFront(attackTimestamp);
  }
}

// ==================== Tactics ====================
void tactics(uint8_t mode) {
  // Placeholder for different starting strategies
  switch (mode) {
    case 0: // Default: straight charge
      startRoutine();
      break;
    case 1: // Reverse start
      drive(-MAX_SPEED + 10, -MAX_SPEED);
      delay(400);
      drive(-ROTATE_TANK_SPEED, ROTATE_TANK_SPEED);
      delay(150);
      drive(0, 0);
      delay(50);
      startRoutine();
      break;
    case 2: // Left sweep
      drive(-SEARCH_SPEED, SEARCH_SPEED);
      delay(300);
      startRoutine();
      break;
    case 3: // Right sweep
      drive(SEARCH_SPEED, -SEARCH_SPEED);
      delay(300);
      startRoutine();
      break;
  }
}

// ==================== Wait for Start ====================
// First start and every restart: wait, count down (button / KEY3 only; IR and
// start module move at once), enable the drivers. False: a stop aborted the start.
// LED feedback runs on timestamps so it never holds up a start or a stop.
bool waitForStart(bool stopped) {
  bool immediate = false;
  uint32_t flashFrom = 0, flashMs = 0, flashPeriod = 300, flashOff = 150;
  uint32_t flashColor = COLOR_YELLOW;
  bool ownPress = false;  // the press that stopped the robot does not count
  armStart();
  butt1.resetStates();
  tacticAck = false;
  waiting = true;

  while (true) {
    stopLatch = false;  // before sampling: a stop from here on stays latched

    // The referee STOP is final: blink red until power cycle
    if (irStopped) {
#ifdef USE_DISPLAY
      showWaiting();
#endif
      setLED((millis() / 250) % 2 ? COLOR_OFF : COLOR_RED);
      delay(10);
      continue;
    }

    // Stored here, motors off. Two long cyan flashes confirm it, fast magenta
    // blinking means the flash write failed.
    if (saveStopCmd) {
      saveStopCmd = false;
      uint8_t cmd = stopCmd;
      EEPROM.write(0, cmd);
      EEPROM.write(1, (uint8_t)~cmd);
      bool ok = EEPROM.commit();
      flashFrom = millis();
      flashMs = ok ? 1400 : 2000;
      flashPeriod = ok ? 700 : 200;
      flashOff = ok ? 200 : 100;
      flashColor = ok ? COLOR_CYAN : COLOR_MAGENTA;
    }

    butt1.tick();
    // Read all three every time so no flag goes stale
    ownPress |= butt1.isPress();
    [[maybe_unused]] bool longPress = butt1.isHolded();
    bool shortPress = butt1.isClick();

#ifdef JOLTIK_BENCH
    if (ownPress && longPress) break;  // bench start
#endif
    if (startRequested()) {
      immediate = irStart || moduleStart;
      if (irStart) irStarted = true;  // further IR STARTs are ignored
      break;
    }

    if (ownPress && shortPress) {
      currentTactic = (currentTactic + 1) % TACTIC_COUNT;
      tacticAck = true;
    }

    // Flash the tactic number
    if (tacticAck) {
      tacticAck = false;
#ifdef DEBUG_ENABLE
      Serial.print("Tactic selected: ");
      Serial.println(currentTactic + 1);
#endif
      flashFrom = millis();
      flashMs = (currentTactic + 1) * 300;
      flashPeriod = 300;
      flashOff = 150;
      flashColor = COLOR_YELLOW;
    }

    // Steady white before the first start, blink after a stop
    uint32_t now = millis();
    uint32_t color = stopped && (now / 500) % 2 ? COLOR_OFF : COLOR_WHITE;
    if (now - flashFrom < flashMs) {
      color = (now - flashFrom) % flashPeriod < flashPeriod - flashOff ? flashColor : COLOR_OFF;
    }
    setLED(color);

#ifdef USE_DISPLAY
    showWaiting();
#endif

#ifdef DEBUG_ENABLE
    // Print sensor debug info periodically
    static uint32_t lastDebug = 0;
    if (millis() - lastDebug > 500) {
      lastDebug = millis();
      Serial.print("FL:");
      Serial.print(statusFL());
      Serial.print(" FR:");
      Serial.print(statusFR());
      Serial.print(" L:");
      Serial.print(statusL());
      Serial.print(" R:");
      Serial.print(statusR());
      Serial.print(" LineL:");
      Serial.print(analogRead(SEN_Line_L));
      Serial.print(" LineR:");
      Serial.print(analogRead(SEN_Line_R));
      Serial.print(" Tactic:");
      Serial.println(currentTactic);
    }
#endif
    delay(10);  // the button and start input need frequent polling
  }

  // Start!
  waiting = false;
  setLED(COLOR_GREEN);

  // 5-second countdown, bench starts only
  for (int i = immediate ? 0 : 5; i > 0 && !stopLatch; i--) {
#ifdef DEBUG_ENABLE
    Serial.println(i);
#endif
#ifdef USE_DISPLAY
    oled.clear();
    oled.setScale(3);
    oled.setCursor(50, 0);
    oled.print(i);
    oled.update();
#endif
    setLED(i % 2 ? COLOR_GREEN : COLOR_OFF);
    for (uint32_t t = millis(); millis() - t < 1000 && !stopLatch;) {
      butt1.tick();
      if (butt1.isPress()) stopLatch = true;  // KEY1 cancels the countdown
      delay(1);
    }
  }
  setLED(COLOR_GREEN);
  motorsEnable();
  return !stopLatch;
}

// ==================== Stop ====================
bool stopRobot() {
  motorsDisable();
  count = 0;
#ifdef DEBUG_ENABLE
  Serial.println("STOPPED");
#endif
  return waitForStart(true);
}

// ==================== IR Remote (Core 1) ====================
// Core 1 only sets flags; motors, MOTOR_EN and the LED belong to core 0.
void loop1() {
  if (!startReady) return;
#if START_MODULE_LEVEL
  pollStartModule();
#endif
  pollIR();
}

// NEC: 9 ms leader mark, 4.5 ms space, 32 bits LSB first. True: the edge
// belongs to NEC and must not reach RC5. A repeat code never completes.
bool necEdge(bool burst, uint32_t us) {
  static uint8_t state = 0, count = 0;  // 0 idle, 1 leader, 2 data
  static uint32_t bits = 0;

  if (!burst) {  // a mark ended
    if (us >= 8000 && us <= 10000) state = 1;
    else if (state != 2 || us < 300 || us > 900) state = 0;
    return state != 0;
  }
  if (state == 1) {  // leader space ended
    // Anything else is a truncated frame: not consumed, so the edge can arm
    // RC5. The limit is below RC5_IDLE_US to keep the two apart.
    if (us < 3500 || us >= RC5_IDLE_US) {
      state = 0;
      return false;
    }
    state = 2;
    bits = 0;
    count = 0;
    return true;
  }
  if (state != 2) return false;
  if (us >= 1300 && us <= 2100) {
    bits |= 1UL << count;
  } else if (us < 200 || us > 900) {
    state = 0;
    return false;
  }
  if (++count == 32) {
    state = 0;
    uint8_t address = bits, command = bits >> 16;
    if ((uint8_t)(bits >> 8) == (uint8_t)~address && (uint8_t)(bits >> 24) == (uint8_t)~command) {
      handleNEC(address, command);
    }
  }
  return true;
}

// Tactic selection before the start only; never starts or stops
void handleNEC(uint8_t address, uint8_t command) {
#ifdef DEBUG_ENABLE
  Serial.println("IR: NEC A:" + String(address, HEX) + " C:" + String(command, HEX));
#endif
  if (!waiting || irStarted || irStopped || address != NEC_ADDRESS) return;
  for (uint8_t i = 0; i < TACTIC_COUNT; i++) {
    if (command == NEC_TACTIC_KEYS[i]) {
      currentTactic = i;
      tacticAck = true;
    }
  }
}

// The same pin carries RC5 and NEC, so edges are timed here and RC5 frames are
// fed to the library's decoder. TSOP output is low while a carrier is present.
void pollIR() {
  static int level = HIGH;
  static uint32_t lastEdge = 0;
  static bool armed = false;

  int now = digitalRead(IR_PIN);
  if (now == level) return;
  uint32_t t = micros();
  uint32_t us = t - lastEdge;
  lastEdge = t;
  level = now;

  if (necEdge(now == LOW, us)) {
    armed = false;
    return;
  }
  if (now == LOW && us >= RC5_IDLE_US) {
    rc5.reset();
    armed = true;
    return;
  }
  if (!armed) return;
  if (us > 2222) {  // longer than any RC5 period
    armed = false;
    return;
  }
  rc5.decodePulse(now, us);
  // The library reset itself (bad timing): drop the frame, no resync
  if (rc5.state == 1 && rc5.bits == 1) {  // STATE_MID1, only the start bit
    armed = false;
    return;
  }
  if (rc5.bits == 14) {
    armed = false;
    // S1 S2 T AAAAA CCCCCC; inverted S2 is command bit 6
    handleRC5((rc5.command >> 6) & 0x1F, (rc5.command & 0x3F) | ((~rc5.command & 0x1000) >> 6));
  }
}

void handleRC5(uint8_t address, uint8_t command) {
  if (irStopped) return;

  lastIRCommand = (int32_t)address << 8 | command;
#ifdef DEBUG_ENABLE
  Serial.println("IR: RC5 A:" + String(address) + " C:" + String(command));
#endif

#if START_MODULE_LEVEL
  // The module is the only start authority; the onboard receiver stops
  if (address != RC5_ADDR_COMP || command != stopCmd) return;
#endif

  if (address == RC5_ADDR_PROG) {
    // One corrupted or noise frame must not change stopCmd
    static int progCmd = -1;
    static uint32_t progAt = 0;
    bool repeat = command == progCmd && millis() - progAt <= PROG_REPEAT_MS;
    progCmd = command;
    progAt = millis();
    if (!repeat) return;
    stopCmd = command & 0xFE;
    irStarted = false;
    saveStopCmd = true;
  } else if (address != RC5_ADDR_COMP) {
    return;
  } else if (command == stopCmd) {
    irStopped = true;
  } else {
    if (command == stopCmd + 1 && !irStarted) irStart = true;
    return;
  }
  // Referee STOP or programming: cancel a pending start and cut the drivers.
  // irStart first: core 0 clears the latch, then reads irStart.
  irStart = false;
  stopLatch = true;
}

// ==================== OLED Display ====================
#ifdef USE_DISPLAY
void updateDisplay() {
  oled.clear();

  bool fr = statusFR();
  bool fl = statusFL();
  bool r = statusR();
  bool l = statusL();
  int lineRVal = analogRead(SEN_Line_R);
  int lineLVal = analogRead(SEN_Line_L);

  // Row 0: Sensor rectangles
  drawSensorRect(0, 0, fl);    // Front-Left
  drawSensorRect(34, 0, fr);   // Front-Right
  drawSensorRect(68, 0, l);    // Side-Left
  drawSensorRect(102, 0, r);   // Side-Right

  // Row 2: Line sensor values
  oled.setCursor(0, 2);
  oled.print("L:");
  oled.print(lineLVal);
  oled.print(" R:");
  oled.print(lineRVal);

  // Row 3: Tactic and state
  oled.setCursor(0, 3);
  oled.print("T:");
  oled.print(currentTactic + 1);
  oled.print(digitalRead(MOTOR_EN) ? " RUN" : " STOP");

  // IR command
  int32_t ir = lastIRCommand;
  oled.setCursor(70, 3);
  if (ir >= 0) oled.print(String(ir >> 8) + ":" + String(ir & 0xFF));

  oled.update();
}

// Waiting state only: a frame blocks for milliseconds, never during the match
void showWaiting() {
  static uint32_t last = 0;
  if (millis() - last < 100) return;
  last = millis();
  updateDisplay();
}

void drawSensorRect(int x, int y, bool filled) {
  if (filled) {
    oled.rect(x, y, x + 30, y + 7, OLED_FILL);
  } else {
    oled.rect(x, y, x + 30, y + 7, OLED_STROKE);
  }
}
#endif

// ==================== Setup ====================
void setup() {
  // Motors stay disabled until the start signal
  digitalWrite(MOTOR_EN, LOW);
  pinMode(MOTOR_EN, OUTPUT);

#ifdef DEBUG_ENABLE
  Serial.begin(115200);
#endif

  // Motor pins
  pinMode(AIN_1, OUTPUT);
  pinMode(AIN_2, OUTPUT);
  pinMode(BIN_1, OUTPUT);
  pinMode(BIN_2, OUTPUT);

  // Opponent sensor pins (active-low, need pullup)
  pinMode(SEN_FR, INPUT);
  pinMode(SEN_FL, INPUT);
  pinMode(SEN_R, INPUT);
  pinMode(SEN_L, INPUT);

  pinMode(START_PIN, START_ACTIVE_LOW ? INPUT_PULLUP : INPUT_PULLDOWN);
  startLevel = startActive();  // already active at boot is not a start
  // Stored STOP command with its complement; anything else = default
  EEPROM.begin(256);
  uint8_t stored = EEPROM.read(0);
  if (EEPROM.read(1) == (uint8_t)~stored && !(stored & 1) && stored <= 0x7E) stopCmd = stored;
  startReady = true;

  // Button setup
  butt1.setDebounce(50);
  butt1.setTimeout(1000);  // long press
  butt1.setType(HIGH_PULL);
  butt1.setDirection(NORM_OPEN);

  // NeoPixel
  pixels.begin();
  pixels.setBrightness(50);
  setLED(COLOR_WHITE);

  // Without the stop guard the robot must not run: blink red, drivers disabled
  if (!add_repeating_timer_ms(-1, stopGuard, NULL, &stopTimer)) {
    while (true) {
      setLED(COLOR_RED);
      delay(200);
      setLED(COLOR_OFF);
      delay(200);
    }
  }

  // Servo
#ifdef GP9_CENTRE_SENSOR
  pinMode(SERVO_PIN, INPUT);
#elif defined(JOLTIK_BENCH)
  plow.attach(SERVO_PIN);
  plow.write(90); // neutral position
#endif

  // OLED
#ifdef USE_DISPLAY
  Wire1.setSDA(2);
  Wire1.setSCL(3);
  oled.init();
  Wire1.setClock(400000);
  oled.clear();
  oled.setScale(1);
  oled.home();
  oled.print("Joltik V2 Ready");
  oled.update();
#endif

  // Stop motors
  drive(0, 0);

  // ---- Wait for start (button, IR or start input) ----
#ifdef DEBUG_ENABLE
  Serial.println("Waiting for start...");
#endif
  // Execute selected tactic start routine, unless a stop aborted the start
  if (waitForStart(false)) tactics(currentTactic);
}

// ==================== Main Loop ====================
void loop() {
  butt1.tick();

  // Button press or IR command stops the robot
  if (butt1.isPress() || stopLatch) {
    // When stopRobot returns, we were restarted (or stopped again)
    if (stopRobot()) tactics(currentTactic);
    return;
  }

  // Check line sensors (always active)
  bool lineL = lineSensL();
  bool lineR = lineSensR();

  if (!lineL && !lineR) {
    backoff(RIGHT);
    return;
  }
  if (!lineL) {
    // Left edge - back off turning right
    backoff(RIGHT);
    return;
  }
  if (!lineR) {
    // Right edge - back off turning left
    backoff(LEFT);
    return;
  }

  // No opponent detected - search
  if (!opponentDetected()) {
    search();
    count = 0;
#ifdef DEBUG_ENABLE
    Serial.println("Searching");
#endif
  }
  // Opponent detected - attack
  else {
    attack();
#ifdef DEBUG_ENABLE
    Serial.println("Attacking");
#endif
  }
}
