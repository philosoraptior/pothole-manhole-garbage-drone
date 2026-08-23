/*
  drone_detector.ino
  ------------------
  Runs on the STM32U585 (MCU) side of the Arduino UNO Q.

  Responsibilities (real-time side):
    - Listen for hazard-alert messages from the MPU (Linux/Python) side,
      sent over the internal UNO Q bridge / serial link.
    - Drive the buzzer + status LED the instant a hazard is confirmed.
    - Poll auxiliary sensors that need deterministic timing.

  The heavy lifting (camera capture + AI inference + GPS logging) happens
  on the MPU side in app/detect.py. This sketch only reacts to messages
  it receives from that process.
*/

#include <Arduino.h>

const int BUZZER_PIN = 5;
const int LED_PIN     = 6;
const unsigned long ALERT_DURATION_MS = 400;

String inputBuffer = "";

void setup() {
  // initialises the buzzer/LED and the serial link to the MPU side
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(BUZZER_PIN, LOW);
  digitalWrite(LED_PIN, LOW);

  Serial.begin(115200);
  while (!Serial) { ; }
  Serial.println("drone_detector: MCU side ready");
}

void loop() {
  // continuously checks for incoming hazard alerts from the MPU side
  readSerialMessage();
}

void readSerialMessage() {
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == '\n') {
      handleMessage(inputBuffer);
      inputBuffer = "";
    } else {
      inputBuffer += c;
    }
  }
}

// Expected message format from app/alert_bridge.py:
//   HAZARD:<class>:<confidence>
// e.g.  HAZARD:pothole:0.91
void handleMessage(const String &msg) {
  if (msg.startsWith("HAZARD:")) {
    String rest = msg.substring(String("HAZARD:").length());
    int sep = rest.indexOf(':');
    String hazardClass = (sep >= 0) ? rest.substring(0, sep) : rest;
    triggerAlert(hazardClass);
  }
}

// pulses the buzzer/LED the moment a new hazard is confirmed
void triggerAlert(const String &hazardClass) {
  digitalWrite(BUZZER_PIN, HIGH);
  digitalWrite(LED_PIN, HIGH);
  delay(ALERT_DURATION_MS);
  digitalWrite(BUZZER_PIN, LOW);
  digitalWrite(LED_PIN, LOW);

  Serial.print("ALERT_ACK:");
  Serial.println(hazardClass);
}
