import os
import subprocess
from google import genai
from elevenlabs.client import ElevenLabs

# --- API KEYS ---
GEMINI_API_KEY = "AQ.Ab8RN6LFzcGwuVJMyeaCbbR2AjM_o4sbvwLGKXxNvQayZk6Agw"
ELEVEN_API_KEY = "2e35a56e3f275383983dd4dd66eb62c4de4ebeb83b2eb65759550ae5709b83c1"  # Paste your valid ElevenLabs key here

# --- FILE PATHS ---
AUDIO_OUTPUT = "english_voice.mp3"
BG_VIDEO = "bg_video.mp4"
FINAL_VIDEO = "final_english_short.mp4"

# Initialize clients
gemini_client = genai.Client(api_key=GEMINI_API_KEY)
eleven_client = ElevenLabs(api_key=ELEVEN_API_KEY)


def generate_english_script():
    print("1. Generating English Shorts script with Gemini...")
    prompt = """
    Write a fast-paced, curiosity-driven YouTube Shorts script about an incredible AI or Tech innovation.
    Rules:
    - Length: ~50-65 words (about 25-30 seconds spoken).
    - Tone: Energetic, engaging, and authoritative.
    - Output ONLY the narrator's spoken words.
    - Do NOT include scene directions, timestamps, speaker tags, or music cues.
    """
    response = gemini_client.models.generate_content(
        model="gemini-3.8-flash",
        contents=prompt
    )
    return response.text.strip()


def create_english_voice(script_text):
    print("2. Converting script to natural English voice with ElevenLabs...")
    
    # Generate complete audio
    audio_stream = eleven_client.text_to_speech.convert(
        text=script_text,
        voice_id="pNInz6obpgDQGcFmaJgB",  # Adam
        model_id="eleven_turbo_v2_5",
        output_format="mp3_44100_128",
    )

    with open(AUDIO_OUTPUT, "wb") as f:
        for chunk in audio_stream:
            if chunk:
                f.write(chunk)
                
    print(f"Voice saved to '{AUDIO_OUTPUT}'.")


def render_video():
    print("3. Merging audio and video using FFmpeg...")
    if not os.path.exists(BG_VIDEO):
        print(f"Error: '{BG_VIDEO}' not found in the project directory.")
        return

    cmd = [
        "ffmpeg", "-y",
        "-stream_loop", "-1",
        "-i", BG_VIDEO,
        "-i", AUDIO_OUTPUT,
        "-shortest",
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "libx264",
        "-c:a", "aac",
        "-pix_fmt", "yuv420p",
        FINAL_VIDEO
    ]

    subprocess.run(cmd, check=True)
    print(f"\nFinal video generated: '{FINAL_VIDEO}'")


if __name__ == "__main__":
    # 1. Script
    script = generate_english_script()
    print("\n--- SCRIPT ---")
    print(script)
    print("--------------\n")

    # 2. Voice
    create_english_voice(script)

    # 3. Video Render
    render_video()