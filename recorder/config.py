import os

OUTPUT_DIR = "recordings"
SCREENSHOT_DIR = "screenshots"
FPS = 30
REPLAY_SECONDS = 20
AUDIO_SAMPLE_RATE = 44100
AUDIO_CHANNELS = 2
AUDIO_BLOCK_SIZE = 1024

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(SCREENSHOT_DIR, exist_ok=True)
