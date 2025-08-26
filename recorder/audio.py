import sounddevice as sd
import soundfile as sf
import threading
import time
import os
from recorder.config import AUDIO_SAMPLE_RATE, OUTPUT_DIR

class AudioRecorder:
    def __init__(self):
        self.recording = False
        self.thread = None
        self.filename = None

        # Detect default input device info
        try:
            default_input = sd.query_devices(kind='input')
            self.channels = min(default_input['max_input_channels'], 2)
            if self.channels < 1:
                raise ValueError("No valid input device found.")
        except Exception as e:
            print("Audio input device error:", e)
            self.channels = 1  # fallback

    def start(self):
        timestamp = time.strftime("%Y%m%d-%H%M%S")
        self.filename = os.path.join(OUTPUT_DIR, f"audio_{timestamp}.wav")
        self.recording = True
        self.thread = threading.Thread(target=self._record)
        self.thread.start()
        print(f"Started audio recording: {self.filename}")

    def _record(self):
        with sf.SoundFile(self.filename, mode='x', samplerate=AUDIO_SAMPLE_RATE,
                          channels=self.channels, subtype='PCM_16') as file:
            with sd.InputStream(samplerate=AUDIO_SAMPLE_RATE, channels=self.channels,
                                blocksize=1024) as stream:
                while self.recording:
                    data, _ = stream.read(1024)
                    file.write(data)

    def stop(self):
        self.recording = False
        if self.thread:
            self.thread.join()
        print("Stopped audio recording")
        return self.filename
