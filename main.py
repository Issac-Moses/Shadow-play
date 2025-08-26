from recorder.replay_buffer import ReplayBuffer
from recorder.recorder import ManualRecorder
from recorder.screenshot import take_screenshot
import time

if __name__ == "__main__":
    print("[1] Start Instant Replay Buffer")
    print("[2] Start Manual Recording")
    print("[3] Stop Manual Recording")
    print("[4] Save Replay")
    print("[5] Take Screenshot")
    print("[0] Exit")

    replay = ReplayBuffer()
    manual = ManualRecorder()

    replay.start()

    while True:
        cmd = input("Enter command: ")
        if cmd == "1":
            replay.start()
        elif cmd == "2":
            manual.start()
        elif cmd == "3":
            manual.stop()
        elif cmd == "4":
            replay.save_replay()
        elif cmd == "5":
            take_screenshot()
        elif cmd == "0":
            manual.stop()
            replay.stop()
            break
