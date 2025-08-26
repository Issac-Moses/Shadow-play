import pyautogui
import time
from recorder.config import SCREENSHOT_DIR

def take_screenshot():
    timestamp = time.strftime("%Y%m%d-%H%M%S")
    filename = f"{SCREENSHOT_DIR}/screenshot_{timestamp}.png"
    screenshot = pyautogui.screenshot()
    screenshot.save(filename)
    print(f"Saved screenshot to {filename}")
