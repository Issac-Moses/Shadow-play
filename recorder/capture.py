import mss
import numpy as np
import cv2

def capture_screen():
    with mss.mss() as sct:  # <-- Moved inside
        monitor = sct.monitors[1]  # Primary monitor
        img = np.array(sct.grab(monitor))
        return cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
