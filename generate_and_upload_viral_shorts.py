import os
import json
import subprocess
import pickle
from google import genai
from elevenlabs.client import ElevenLabs
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

# --- API KEYS ---
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "AQ.Ab8RN6LFzcGwuVJMyeaCbbR2AjM_o4sbvwLGKXxNvQayZk6Agw")
ELEVEN_API_KEY = os.environ.get("ELEVEN_API_KEY", "sk_bf8eeb5442669d80ad7fed0a3d3dc2e5cba972ce0de78670")

BG_VIDEO = "bg_video.mp4"
AUDIO_OUTPUT = "english_voice.mp3"
FINAL_SHORT = "final_english_short.mp4"

gemini_client = genai.Client(api_key=GEMINI_API_KEY)
eleven_client = ElevenLabs(api_key=ELEVEN_API_KEY)

def generate_viral_content():
    print("1. Gemini ద్వారా వైరల్ స్క్రిప్ట్, టైటిల్, హ్యాష్‌ట్యాగ్‌లు జనరేట్ అవుతున్నాయి...")
    prompt = """
    You are an expert YouTube Shorts creator specializing in breaking AI & Tech news.
    Generate a highly engaging, fast-paced YouTube Short package about an exciting recent AI development.
    
    Output strictly valid JSON with these exact keys:
    {
      "script": "Narrator voiceover only. Engaging hook, ~55-65 words (about 30 seconds). No brackets, no audio cues.",
      "title": "A curiosity-inducing, clickable title (Max 60 chars) including #Shorts",
      "description": "2-3 lines of engaging summary, call to action, followed by 5-8 high-traffic viral hashtags (e.g. #Shorts #AI #TechNews #ArtificialIntelligence #FutureTech)",
      "tags": ["AI", "Shorts", "Tech", "Artificial Intelligence", "Tech News"]
    }
    """
    response = gemini_client.models.generate_content(
        model="gemini-3.8-flash",
        contents=prompt
    )
    raw_text = response.text.strip()
    if raw_text.startswith("```json"):
        raw_text = raw_text[7:]
    if raw_text.endswith("```"):
        raw_text = raw_text[:-3]
    return json.loads(raw_text.strip())

def create_voice(script_text):
    print("2. ElevenLabs ద్వారా ఇంగ్లీష్ వాయిస్ జనరేట్ అవుతోంది...")
    audio_stream = eleven_client.text_to_speech.convert(
        text=script_text,
        voice_id="pNInz6obpgDQGcFmaJgB",  # Adam - Crisp cinematic tone
        model_id="eleven_turbo_v2_5",
        output_format="mp3_44100_128",
    )
    with open(AUDIO_OUTPUT, "wb") as f:
        for chunk in audio_stream:
            if chunk:
                f.write(chunk)
    print("వాయిస్ సిద్ధమైంది!")

def render_short_video():
    print("3. FFmpeg ద్వారా వర్టికల్ 9:16 (Shorts) ఫార్మాట్‌లో వీడియో ప్రాసెస్ అవుతోంది...")
    # scale & crop filter వర్తించడం వల్ల వీడియో 1080x1920 కచ్చితమైన షార్ట్స్ నిష్పత్తికి మారుతుంది
    cmd = [
        "ffmpeg", "-y",
        "-stream_loop", "-1",
        "-i", BG_VIDEO,
        "-i", AUDIO_OUTPUT,
        "-shortest",
        "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "libx264",
        "-c:a", "aac",
        "-pix_fmt", "yuv420p",
        FINAL_SHORT
    ]
    subprocess.run(cmd, check=True)
    print(f"వీడియో రెండర్ పూర్తయింది: '{FINAL_SHORT}'")

def get_youtube_service():
    creds = None
    if os.path.exists("token.pickle"):
        with open("token.pickle", "rb") as token:
            creds = pickle.load(token)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "client_secrets.json", ["https://www.googleapis.com/auth/youtube.upload"]
            )
            creds = flow.run_local_server(port=0)
        with open("token.pickle", "wb") as token:
            pickle.dump(creds, token)
    return build("youtube", "v3", credentials=creds)

def upload_to_youtube_public(title, description, tags):
    print("4. YouTube కి Public Short గా అప్‌లోడ్ అవుతోంది...")
    youtube = get_youtube_service()
    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags,
            "categoryId": "28"  # Science & Technology
        },
        "status": {
            "privacyStatus": "public",  # నేరుగా పబ్లిక్ చేయడానికి
            "selfDeclaredMadeForKids": False
        }
    }
    media = MediaFileUpload(FINAL_SHORT, chunksize=-1, resumable=True, mimetype="video/mp4")
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"అప్‌లోడ్ పురోగతి: {int(status.progress() * 100)}%")

    print(f"\nవిజయవంతంగా అప్‌లోడ్ అయింది! Video ID: {response.get('id')}")
    print(f"Short లింక్: https://youtube.com/shorts/{response.get('id')}")

if __name__ == "__main__":
    content = generate_viral_content()
    print(f"Title: {content['title']}")
    print(f"Tags: {content['tags']}")
    
    create_voice(content["script"])
    render_short_video()
    upload_to_youtube_public(content["title"], content["description"], content["tags"])