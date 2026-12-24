// Joltik V2 - Mini Sumo Competition Firmware
// RP2040-Zero based board with TA6586 motor driver
// 4x digital opponent sensors, 2x analog line sensors
// WS2812 RGB LED, RC5 IR remote, servo, optional OLED

#include <RC5.h>
#include "GyverButton.h"
#include <Adafruit_NeoPixel.h>
#include <Wire.h>

// Uncomment to enable OLED display (I2C 0.91" 128x32 SSD1306, SDA=GPIO2, SCL=GPIO3)
//#define USE_DISPLAY

// Uncomment to enable serial debug output
//#define DEBUG_ENABLE

// GP9 is either the front-centre opponent sensor (R16 fitted; supply 3.3 V or 5 V
// set by solder jumper JP1 FC_VSEL, level-shifted by U16) or the flag servo (R16 not fitted).
//#define GP9_CENTRE_SENSOR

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
// 1 = onboard KEY3 (active-low). A standard active-high start module needs 0,
// and KEY3 must then not be pressed while the module drives the line high.
#define START_PIN 4
#ifndef START_ACTIVE_LOW
#define START_ACTIVE_LOW 1
#endif
// 1 = level-driven start module: active starts at once (the module runs the
// referee countdown), inactive stops the robot. Also set START_ACTIVE_LOW 0
// for a standard module. 0 = momentary button (KEY3), release is ignored.
#ifndef START_MODULE_LEVEL
#define START_MODULE_LEVEL 0
#endif
#define START_DEBOUNCE_MS 20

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
#ifndef GP9_CENTRE_SENSOR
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

// ==================== Global State ====================
uint8_t searchDir = LEFT;
int count = 0;
volatile bool running = false;  // shared with core 1 (IR)
volatile bool irStart = false;  // IR start request, consumed by the wait loops
bool startWasActive = false;
// Level mode: owned by core 1, pollStartModule()
volatile bool startReady = false;   // GP4 configured and startLevel seeded
volatile bool startLevel = false;   // debounced
volatile bool moduleStart = false;  // module start request
uint8_t currentTactic = 0;
const uint8_t TACTIC_COUNT = 4;
String lastIRCommand = "None";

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

// Enable only with both motors commanded to stop, and not after an IR stop.
void motorsEnable() {
  drive(0, 0);
  if (running) {
    digitalWrite(MOTOR_EN, HIGH);
    delay(2);  // DRV8874 nSLEEP wake-up (1 ms)
  }
  // A stop from core 1 may have raced the enable
  if (!running) digitalWrite(MOTOR_EN, LOW);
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
#else
  bool now = startActive();
  bool edge = now && !startWasActive;
  startWasActive = now;
  return edge || irStart;
#endif
}

// Enter the running state; true = started by the module (no countdown).
bool enterRunning() {
  bool byModule = moduleStart;
  running = true;
  // The module may have dropped before `running` was set
  if (byModule && !startLevel) running = false;
  return byModule;
}

// Core 1: debounce both edges; inactive cuts the drivers at once, core 0
// then enters stopRobot() (same path as an IR stop).
void pollStartModule() {
  static uint32_t since = 0;  // last poll that agreed with startLevel
  uint32_t now = millis();
  if (!startReady || startActive() == startLevel) {
    since = now;
    return;
  }
  if (now - since < START_DEBOUNCE_MS) return;
  startLevel = !startLevel;
  moduleStart = startLevel;
  if (!startLevel && running) {
    running = false;
    digitalWrite(MOTOR_EN, LOW);
  }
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

// ==================== Stop (blink LED) ====================
void stopRobot() {
  running = false;
  motorsDisable();
  count = 0;
  armStart();
#ifdef DEBUG_ENABLE
  Serial.println("STOPPED");
#endif

  // Blink white/off to indicate stopped state
  while (true) {
    butt1.tick();
    if (butt1.isSingle() || startRequested()) {
      break;
    }
    if (butt1.isDouble()) {
      currentTactic = (currentTactic + 1) % TACTIC_COUNT;
#ifdef DEBUG_ENABLE
      Serial.print("Tactic: ");
      Serial.println(currentTactic);
#endif
      // Flash tactic number
      for (uint8_t i = 0; i <= currentTactic; i++) {
        setLED(COLOR_YELLOW);
        delay(150);
        setLED(COLOR_OFF);
        delay(150);
      }
    }

    // Non-blocking blink: the button and start input need frequent polling
    setLED((millis() / 500) % 2 ? COLOR_OFF : COLOR_WHITE);
    delay(10);
  }

  enterRunning();
  motorsEnable();
}

// ==================== IR Remote (Core 1) ====================
void loop1() {
#if START_MODULE_LEVEL
  pollStartModule();
#endif
  processIR();
}

void processIR() {
  unsigned char toggle, address, command;
  if (rc5.read(&toggle, &address, &command)) {
    lastIRCommand = "A:" + String(address) + " C:" + String(command);
#ifdef DEBUG_ENABLE
    Serial.println("IR: " + lastIRCommand);
#endif

    // Map IR commands
    switch (command) {
      case 1: // Tactic 0
      case 2: // Tactic 1
      case 3: // Tactic 2
      case 4: // Tactic 3
        currentTactic = command - 1;
        // Flash to confirm
        setLED(COLOR_ORANGE);
        delay(100);
        break;
      case 12: { // Power/Start-Stop toggle
        // A held key repeats every 114 ms: act on the first frame only
        static uint32_t lastPower = 0;
        bool repeat = millis() - lastPower < 500;
        lastPower = millis();
        if (repeat) break;
        if (running) {
          // Cut the drivers now; core 0 then enters stopRobot()
          running = false;
          digitalWrite(MOTOR_EN, LOW);
        } else {
          irStart = true;
        }
        break;
      }
    }
  }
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
  oled.print(currentTactic);
  oled.print(running ? " RUN" : " STOP");

  // IR command
  oled.setCursor(70, 3);
  oled.print(lastIRCommand);

  oled.update();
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

  pinMode(START_PIN, START_ACTIVE_LOW ? INPUT_PULLUP : INPUT);
  startLevel = startActive();  // already active at boot is not a start
  startReady = true;

  // Button setup
  butt1.setDebounce(50);
  butt1.setTimeout(300);
  butt1.setClickTimeout(600);
  butt1.setType(HIGH_PULL);
  butt1.setDirection(NORM_OPEN);

  // NeoPixel
  pixels.begin();
  pixels.setBrightness(50);
  setLED(COLOR_WHITE);

  // Servo
#ifdef GP9_CENTRE_SENSOR
  pinMode(SERVO_PIN, INPUT);
#else
  plow.attach(SERVO_PIN);
  plow.write(90); // neutral position
#endif

  // OLED
#ifdef USE_DISPLAY
  Wire1.setSDA(2);
  Wire1.setSCL(3);
  oled.init();
  oled.clear();
  oled.setScale(1);
  oled.home();
  oled.print("Joltik V2 Ready");
  oled.update();
#endif

  // Stop motors
  drive(0, 0);

  // ---- Wait for start (button, IR or start input) ----
  setLED(COLOR_WHITE);

#ifdef DEBUG_ENABLE
  Serial.println("Waiting for start...");
#endif

  armStart();
  while (true) {
    butt1.tick();

    // Single click, IR power command or start input
    if (butt1.isSingle() || startRequested()) {
      break;
    }

    // Double click to cycle tactics while waiting
    if (butt1.isDouble()) {
      currentTactic = (currentTactic + 1) % TACTIC_COUNT;
#ifdef DEBUG_ENABLE
      Serial.print("Tactic selected: ");
      Serial.println(currentTactic);
#endif
      // Flash tactic number
      for (uint8_t i = 0; i <= currentTactic; i++) {
        setLED(COLOR_YELLOW);
        delay(150);
        setLED(COLOR_OFF);
        delay(150);
      }
      setLED(COLOR_WHITE);
    }

#ifdef USE_DISPLAY
    updateDisplay();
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
  }

  // Start!
  bool byModule = enterRunning();
  setLED(COLOR_GREEN);

  // 5-second countdown (none for a start-module start)
  for (int i = byModule ? 0 : 5; i > 0 && running; i--) {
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
    delay(1000);
  }
  setLED(COLOR_GREEN);
  motorsEnable();

#ifdef USE_DISPLAY
  oled.clear();
  oled.setScale(1);
  oled.home();
  oled.print("GO!");
  oled.update();
#endif

  // Execute selected tactic start routine
  tactics(currentTactic);
}

// ==================== Main Loop ====================
void loop() {
  butt1.tick();

  // Button press or IR command stops the robot
  if (butt1.isSingle() || !running) {
    stopRobot();
    // When stopRobot returns, we were restarted
    tactics(currentTactic);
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

#ifdef USE_DISPLAY
  static uint32_t lastDisplayUpdate = 0;
  if (millis() - lastDisplayUpdate > 100) {
    lastDisplayUpdate = millis();
    updateDisplay();
  }
#endif
}
