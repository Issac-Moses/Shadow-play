import cv2
from collections import deque
import threading
import time
from recorder.config import FPS, REPLAY_SECONDS, OUTPUT_DIR
from recorder.capture import capture_screen

class ReplayBuffer:
    def __init__(self):
        self.frames = deque(maxlen=FPS * REPLAY_SECONDS)
        self.running = False
        self.thread = None

    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._record_loop)
        self.thread.start()

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join()

    def _record_loop(self):
        while self.running:
            frame = capture_screen()
            self.frames.append(frame)
            time.sleep(1 / FPS)

    def save_replay(self):
        if not self.frames:
            print("Replay buffer is empty.")
            return

        timestamp = time.strftime("%Y%m%d-%H%M%S")
        filename = f"{OUTPUT_DIR}/replay_{timestamp}.mp4"
        h, w, _ = self.frames[0].shape
        out = cv2.VideoWriter(filename, cv2.VideoWriter_fourcc(*'mp4v'), FPS, (w, h))

        # ⚠️ Fix: Copy the deque before iterating
        frames_copy = list(self.frames)
        for frame in frames_copy:
            out.write(frame)

        out.release()
        print(f"Saved replay to {filename}")

