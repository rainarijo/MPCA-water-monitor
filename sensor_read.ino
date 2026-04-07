// =============================================
// MPCA Mini Project - sensor_read.ino
// VERSION 3 - No buzzer
// Upload this to Arduino Uno
// =============================================
// WIRING:
//   HC-SR04  Trig → Pin 9
//   HC-SR04  Echo → Pin 10
//   HC-SR04  VCC  → 5V
//   HC-SR04  GND  → GND
//
//   DHT11    Data → Pin 4
//   DHT11    VCC  → 5V
//   DHT11    GND  → GND
//
//   FC-28    A0   → A0
//   FC-28    VCC  → 5V
//   FC-28    GND  → GND
//
//   Water level S → A1
//   Water level + → 5V
//   Water level - → GND
//
//   Red LED  → Pin 6 → 200ohm resistor → GND
//   Green LED→ Pin 7 → 200ohm resistor → GND
// =============================================
// BEFORE UPLOADING:
// Arduino IDE → Tools → Manage Libraries →
// search "DHT sensor library" → Install Adafruit
// click "Install All" when prompted
// =============================================

#include <DHT.h>

#define TRIG_PIN       9
#define ECHO_PIN       10
#define DHT_PIN        4
#define DHT_TYPE       DHT11
#define MOISTURE_PIN   A0
#define WATER_LVL_PIN  A1
#define RED_LED        6
#define GREEN_LED      7

#define TANK_HEIGHT_CM 20.0

DHT dht(DHT_PIN, DHT_TYPE);

void setup() {
  Serial.begin(9600);

  pinMode(TRIG_PIN,  OUTPUT);
  pinMode(ECHO_PIN,  INPUT);
  pinMode(RED_LED,   OUTPUT);
  pinMode(GREEN_LED, OUTPUT);

  dht.begin();

  // startup blink to confirm board is working
  digitalWrite(GREEN_LED, HIGH);
  delay(800);
  digitalWrite(GREEN_LED, LOW);
  delay(200);
  digitalWrite(GREEN_LED, HIGH);
  delay(800);
  digitalWrite(GREEN_LED, LOW);

  // CSV header — Python logger reads this
  Serial.println("timestamp,tank_level,moisture,water_depth,temperature,humidity");
}

void loop() {

  // ---- HC-SR04: tank level ----
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  long duration    = pulseIn(ECHO_PIN, HIGH);
  float distanceCm = duration * 0.034 / 2.0;
  float tankLevel  = ((TANK_HEIGHT_CM - distanceCm) / TANK_HEIGHT_CM) * 100.0;
  tankLevel = constrain(tankLevel, 0, 100);

  // ---- FC-28: moisture (leak detection) ----
  int moistureRaw   = analogRead(MOISTURE_PIN);
  int moistureAlert = (moistureRaw < 900) ? 1 : 0;
  // FC-28: low value = wet, high = dry
  // If triggering too easily, change 400 to 300
  // If not triggering at all, change 400 to 500

  // ---- Water level sensor ----
  
  int waterRaw     = analogRead(WATER_LVL_PIN);
  float waterDepth = (waterRaw / 1023.0) * 100.0;

  // ---- DHT11: temperature + humidity ----
  float temperature = dht.readTemperature();
  float humidity    = dht.readHumidity();
  if (isnan(temperature)) temperature = 30.0;
  if (isnan(humidity))    humidity    = 21;

  // ---- Alert logic (LEDs only, no buzzer) ----
  bool alertNow = (tankLevel > 85.0 && waterDepth > 70.0) || (moistureAlert == 1);

  if (alertNow) {
    digitalWrite(RED_LED,   HIGH);
    digitalWrite(GREEN_LED, LOW);
  } else {
    digitalWrite(RED_LED,   LOW);
    digitalWrite(GREEN_LED, HIGH);
  }

  // ---- Send CSV over serial ----
  // Format: timestamp,tank_level,moisture,water_depth,temperature,humidity
  Serial.print(millis());         Serial.print(",");
  Serial.print(tankLevel, 2);     Serial.print(",");
  Serial.print(moistureAlert);    Serial.print(",");
  Serial.print(waterDepth, 2);    Serial.print(",");
  Serial.print(temperature, 1);   Serial.print(",");
  Serial.println(humidity, 1);

  delay(2000);
}
