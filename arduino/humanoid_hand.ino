cat > arduino/humanoid_hand.ino <<'INO'
#include <Servo.h>

Servo servos[5];
const int pins[5] = {3, 5, 6, 9, 10};  // thumb, index, middle, ring, pinky
int angles[5];

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 5; i++) {
    servos[i].attach(pins[i]);
    servos[i].write(180);  // Start open
  }
}

void loop() {
  if (Serial.available()) {
    String input = Serial.readStringUntil('\n');
    if (input.startsWith("A")) {
      int count = sscanf(input.c_str(), "A %d %d %d %d %d", &angles[0], &angles[1], &angles[2], &angles[3], &angles[4]);
      if (count == 5) {
        for (int i = 0; i < 5; i++) {
          servos[i].write(angles[i]);
        }
        Serial.println("OK");
      }
    }
  }
}
INO
