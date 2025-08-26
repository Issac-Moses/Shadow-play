import subprocess
import os

def merge_audio_video(video_path, audio_path, output_path=None):
    if not output_path:
        base = os.path.splitext(video_path)[0]
        output_path = f"{base}_final.mp4"

    cmd = [
        'ffmpeg',
        '-y',
        '-i', video_path,
        '-i', audio_path,
        '-c:v', 'copy',
        '-c:a', 'aac',
        '-strict', 'experimental',
        output_path
    ]

    try:
        subprocess.run(cmd, check=True)
        print(f"Merged video saved to {output_path}")
    except subprocess.CalledProcessError:
        print("FFmpeg failed to merge audio and video.")
