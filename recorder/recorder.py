import threading
import time
import cv2
from recorder.capture import capture_screen
from recorder.audio import AudioRecorder
from recorder.ffmpeg_merge import merge_audio_video
from recorder.config import OUTPUT_DIR, FPS

class ManualRecorder:
    def __init__(self):
        self.recording = False
        self.thread = None
        self.video_writer = None
        self.video_filename = None
        self.audio = AudioRecorder()

    def start(self):
        timestamp = time.strftime("%Y%m%d-%H%M%S")
        self.video_filename = f"{OUTPUT_DIR}/record_{timestamp}.mp4"
        frame = capture_screen()
        h, w, _ = frame.shape
        self.video_writer = cv2.VideoWriter(self.video_filename, cv2.VideoWriter_fourcc(*'mp4v'), FPS, (w, h))

        self.recording = True
        self.thread = threading.Thread(target=self._record)
        self.thread.start()

        self.audio.start()

        print(f"Started screen + audio recording: {self.video_filename}")

    def _record(self):
        while self.recording:
            frame = capture_screen()
            self.video_writer.write(frame)
            time.sleep(1 / FPS)

    def stop(self):
        if not self.recording:
            print("Manual recording was not running.")
            return

        self.recording = False
        if self.thread:
            self.thread.join()
        if self.video_writer:
            self.video_writer.release()

        audio_path = self.audio.stop()

        if self.video_filename and audio_path:
            merge_audio_video(self.video_filename, audio_path)

