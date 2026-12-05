# SHADOW — Recorder

A desktop capture tool with an **instant replay buffer**: it is always recording, and
when something worth keeping happens you hit one button and the last N seconds are
saved — no restart, no lost moment.

![SHADOW Recorder controls](docs/controls.png)

*The three controls, live stats, and the rolling timer. The window also shows a live
preview of the capture target — omitted here deliberately.*

## Why

Ordinary recorders make you decide *before* the moment. By the time you press
record, the thing already happened. SHADOW keeps a rolling buffer in memory and
writes it to disk only when you ask, so you always get the part you wanted.

## Features

| Control | What it does |
| --- | --- |
| **REC** | Start a normal full recording |
| **REPLAY** | Save the last N seconds from the rolling buffer |
| **SHOT** | Instant PNG screenshot |

Plus:

- **Live preview** of the capture target with a frame counter
- **System stats** — CPU and RAM, so you know when recording is the bottleneck
- **Audio capture** through `sounddevice`, muxed with video by `ffmpeg`
- **Configurable buffer** length, resolution and frame rate
- **Tray / background operation** — runs quiet until you need it

## Tech Stack

| Layer | Choice |
| --- | --- |
| UI | PyQt5 |
| Capture | `mss` (fast screen grab), `opencv-python` |
| Audio | `sounddevice`, `soundfile` |
| Encoding | `ffmpeg` |
| Hotkeys | `keyboard` |
| System stats | `psutil` |

## Getting Started

```bash
git clone https://github.com/Issac-Moses/shadowplay.git
cd shadowplay

python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate    # macOS / Linux

pip install -r requirements.txt
python run_gui.py
```

### Requirements

**ffmpeg must be on your PATH** — it does the final mux and encode.

```bash
winget install Gyan.FFmpeg        # Windows
brew install ffmpeg               # macOS
sudo apt install ffmpeg           # Debian / Ubuntu
```

### Headless mode

`headless_runner.py` runs the recorder without the UI — useful for scripted or
long unattended captures:

```bash
python headless_runner.py
```

## Project Structure

```
shadowplay/
├── run_gui.py              # Entry point for the desktop app
├── headless_runner.py      # No-UI runner
├── main.py
├── recorder/
│   ├── recorder.py         # Capture loop and state machine
│   ├── replay_buffer.py    # The rolling buffer that makes REPLAY work
│   ├── capture.py          # mss screen grabbing
│   ├── audio.py            # Microphone capture
│   ├── ffmpeg_merge.py     # Video + audio muxing
│   ├── screenshot.py       # SHOT
│   └── config.py           # Settings model
├── ui/
│   ├── main_window.py      # Window shell and controls
│   └── components/         # Preview panel, status bar
└── docs/                   # Screenshot
```

## How the replay buffer works

Frames are captured continuously and appended to a deque bounded by duration rather
than count — so the buffer holds a constant *time* window regardless of frame rate.
When REPLAY is pressed the deque is drained to a temporary segment and handed to
ffmpeg, which muxes it with the matching audio slice.

## Notes

- Capture is CPU-bound; on a busy machine lower the frame rate in the config rather
  than the resolution — resolution hits quality harder per frame.
- The preview panel mirrors the live desktop. That is expected: it is showing you
  exactly what is being buffered.

## License

MIT © Issac Moses D
