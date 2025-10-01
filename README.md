cat > README.md <<'MD'

\# Humanoid Hand Project



Arduino + Raspberry Pi based robotic hand with vision tracking using MediaPipe.



\## Structure

\- `arduino/humanoid\_hand.ino` — Arduino servo driver (thumb, index, middle, ring, pinky).

\- `raspberrypi/finalhumanoid.py` — Main real-time tracking → servo control.

\- `raspberrypi/servo\_test.py` — Serial servo test.

\- `raspberrypi/hand\_test\_cam\_only.py` — Camera + hand landmarks test.

\- `requirements.txt` — Python deps.



\## Run

```bash

pip install -r requirements.txt

python raspberrypi/finalhumanoid.py

