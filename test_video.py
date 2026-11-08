import subprocess
import os

AUDIO_FILE = "auto_script_voice.mp3"
BG_VIDEO = "bg_video.mp4"
OUTPUT_VIDEO = "final_short.mp4"

def make_video_with_ffmpeg():
    if not os.path.exists(BG_VIDEO):
        print(f"Error: '{BG_VIDEO}' ఫైల్ దొరకలేదు!")
        return

    if not os.path.exists(AUDIO_FILE):
        print(f"Error: '{AUDIO_FILE}' ఫైల్ దొరకలేదు!")
        return

    print("1. వీడియో మరియు ఆడియోను FFmpeg తో మెర్జ్ చేస్తోంది...")
    
    cmd = [
        "ffmpeg", "-y",
        "-stream_loop", "-1",
        "-i", BG_VIDEO,
        "-i", AUDIO_FILE,
        "-shortest",
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "libx264",
        "-c:a", "aac",
        "-pix_fmt", "yuv420p",
        OUTPUT_VIDEO
    ]
    
    try:
        subprocess.run(cmd, check=True)
        print(f"\n2. వీడియో విజయవంతంగా తయారైంది! '{OUTPUT_VIDEO}' ఫైల్ చూడండి.")
    except FileNotFoundError:
        print("\nError: FFmpeg మీ ల్యాప్‌టాప్‌లో ఇంకా ఇన్‌స్టాల్ కాలేదు.")
        print("దయచేసి PowerShell ఓపెన్ చేసి 'winget install Gyan.FFmpeg' రన్ చేయండి.")

if __name__ == "__main__":
    make_video_with_ffmpeg()