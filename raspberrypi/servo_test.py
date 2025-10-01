cat > raspberrypi/servo_test.py <<'PY'
import serial
import time

arduino = serial.Serial('/dev/ttyACM0', 9600, timeout=1)
time.sleep(2)

print("Sending commands...")
arduino.write(b"A 180 180 180 180 180\n")
time.sleep(2)
arduino.write(b"A 0 0 0 0 0\n")
time.sleep(2)
arduino.write(b"A 90 90 90 90 90\n")
time.sleep(2)
print("Done.")

arduino.close()
PY
