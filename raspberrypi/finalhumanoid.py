cat > raspberrypi/finalhumanoid.py <<'PY'
import cv2
import serial
import time
from picamera2 import Picamera2
import mediapipe as mp

# =========================
#  CONFIG
# =========================
SERIAL_PORT = '/dev/ttyACM0'
BAUD = 9600

# Flip any servo direction if it moves opposite
# Order = Arduino servo order after mapping: [pinky, ring, middle, index, thumb]
INVERT_SERVO = [False, False, False, False, False]

MIN_SEND_INTERVAL = 0.03  # ~33 Hz
# =========================

# === Serial ===
arduino = serial.Serial(SERIAL_PORT, BAUD, timeout=1)
time.sleep(2)

# === PiCamera2 ===
picam2 = Picamera2()
picam2.preview_configuration.main.size = (640, 480)
picam2.preview_configuration.main.format = "RGB888"
picam2.preview_configuration.align()
picam2.configure("preview")
picam2.start()
time.sleep(1)

# === Mediapipe ===
mp_hands = mp.solutions.hands
mp_draw  = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

def fingers_up(hand_landmarks, handedness_label: str):
    """
    Return [Thumb, Index, Middle, Ring, Pinky] as 1 (up) / 0 (down).
    """
    finger_states = []

    # ---- Thumb ----
    tip_x = hand_landmarks.landmark[4].x
    ip_x  = hand_landmarks.landmark[3].x
    if handedness_label == "Right":
        thumb_open = 1 if tip_x < ip_x else 0
    else:
        thumb_open = 1 if tip_x > ip_x else 0
    finger_states.append(thumb_open)

    # ---- Fingers (Index..Pinky) ----
    tips = [8, 12, 16, 20]
    for tip in tips:
        is_up = 1 if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y else 0
        finger_states.append(is_up)

    return finger_states  # [T, I, M, R, P]

last_sent = None
last_time = 0.0

try:
    while True:
        frame = picam2.capture_array()
        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)

        if results.multi_hand_landmarks:
            handLms = results.multi_hand_landmarks[0]
            mp_draw.draw_landmarks(frame, handLms, mp_hands.HAND_CONNECTIONS)

            handed_label = "Right"
            if results.multi_handedness:
                handed_label = results.multi_handedness[0].classification[0].label

            fingers = fingers_up(handLms, handed_label)      # [T, I, M, R, P]
            angles  = [180 if f else 0 for f in fingers]     # 0/1 -> 0/180

            # --- Reorder: Mediapipe [T,I,M,R,P] → Arduino physical [P,R,M,I,T] ---
            MAPPING = [4, 3, 2, 1, 0]
            angles = [angles[i] for i in MAPPING]

            # Invert any servo if needed
            for i in range(5):
                if INVERT_SERVO[i]:
                    angles[i] = 180 - angles[i]

            now = time.time()
            if angles != last_sent and (now - last_time) >= MIN_SEND_INTERVAL:
                msg = f"A {' '.join(str(a) for a in angles)}\n"
                arduino.write(msg.encode())
                last_sent = angles[:]
                last_time = now
                print("Sending:", msg.strip())

        cv2.imshow("Hand Control", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

finally:
    cv2.destroyAllWindows()
    try: hands.close()
    except: pass
    try: picam2.stop()
    except: pass
    try: arduino.close()
    except: pass
PY
