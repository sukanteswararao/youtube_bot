import os
import json
import time
import urllib.parse
import urllib.request
import subprocess
import pickle
from datetime import datetime
from google import genai
from google.genai import types
from elevenlabs.client import ElevenLabs
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

# --- API KEYS ---
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "AQ.Ab8RN6LFzcGwuVJMyeaCbbR2AjM_o4sbvwLGKXxNvQayZk6Agw")
ELEVEN_API_KEY = os.environ.get("ELEVEN_API_KEY", "sk_32c20efe8fa0b7397a3caf8bd888d5999c48119532c78f54")

gemini_client = genai.Client(
    api_key=GEMINI_API_KEY,
    http_options={'api_version': 'v1alpha'}
)
eleven_client = ElevenLabs(api_key=ELEVEN_API_KEY)

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
AUDIO_OUTPUT = f"audio_{timestamp}.mp3"
FINAL_SHORT = f"short_{timestamp}.mp4"

def generate_viral_content():
    print("Fetching latest trending AI news and generating script with visuals...")
    prompt = """
    Search the latest breaking AI news from today (India or Worldwide: OpenAI, Google, humanoid robots, open-source AI, chips, breakthroughs).
    Select ONE highly engaging, shocking, or revolutionary story.
    
    Output strictly valid JSON with this format:
    {
      "title": "Shocking Catchy Title with emojis under 60 chars #Shorts #AI",
      "script": "A fast-paced, highly engaging 45-second voiceover script in English. No stage directions, no speaker tags. Pure spoken words.",
      "description": "Engaging description with hashtags #NextGenAIFeed #AI #TechNews #FutureTech",
      "image_prompts": [
        "futuristic artificial intelligence neural network glowing nodes dark tech vertical",
        "humanoid robot advanced cybernetic engineering high tech laboratory vertical",
        "quantum computer microchip glowing cyan circuits supercomputer vertical",
        "futuristic digital city with high speed fiber optics glowing vertical"
      ]
    }
    """
    
    candidate_models = [
        'gemini-3.7-flash',
        'gemini-3.8-flash',
        'gemini-3.5-flash-lite',
        'gemini-flash-latest'
    ]
    
    for model_name in candidate_models:
        try:
            print(f"Trying model: {model_name}...")
            response = gemini_client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json"
                )
            )
            print(f"Success with model: {model_name}!")
            return json.loads(response.text)
        except Exception as e:
            print(f"Model {model_name} failed: {e}. Moving to next candidate...")
            time.sleep(2)

    raise RuntimeError("All models failed to generate content.")

def generate_voiceover(script_text, output_file):
    print("Generating ElevenLabs high-quality voiceover...")
    audio_generator = eleven_client.text_to_speech.convert(
        voice_id="pNInz6obpgDQGcFmaJgB",
        optimize_streaming_latency="0",
        output_format="mp3_44100_128",
        text=script_text,
        model_id="eleven_multilingual_v2"
    )
    with open(output_file, "wb") as f:
        for chunk in audio_generator:
            if chunk:
                f.write(chunk)
    print(f"Audio saved to: {output_file}")

def create_fallback_visual(index, file_name):
    """Creates a futuristic abstract background natively if an external image API fails."""
    gradients = [
        "testsrc=size=1080x1920:rate=1,format=yuv420p,hue=s=0.6:h=180",
        "testsrc=size=1080x1920:rate=1,format=yuv420p,hue=s=0.8:h=260",
        "testsrc=size=1080x1920:rate=1,format=yuv420p,hue=s=0.7:h=320",
        "testsrc=size=1080x1920:rate=1,format=yuv420p,hue=s=0.9:h=40"
    ]
    grad = gradients[index % len(gradients)]
    cmd = f'ffmpeg -y -f lavfi -i "{grad}" -frames:v 1 {file_name}'
    subprocess.run(cmd, shell=True, check=True)

def download_ai_images(image_prompts):
    print("Generating 4 unique visual scenes...")
    image_paths = []
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}

    for i, p in enumerate(image_prompts):
        file_name = f"scene_{i}.jpg"
        clean_prompt = urllib.parse.quote(p)
        img_url = f"https://image.pollinations.ai/prompt/{clean_prompt}?width=1080&height=1920&nologo=true"
        
        try:
            req = urllib.request.Request(img_url, headers=headers)
            with urllib.request.urlopen(req, timeout=12) as resp, open(file_name, 'wb') as f:
                f.write(resp.read())
            print(f"Downloaded scene {i+1}/4 from AI image provider")
            time.sleep(3)
        except Exception as e:
            print(f"Image API returned error ({e}). Generating fallback high-tech scene {i+1}...")
            create_fallback_visual(i, file_name)
            
        image_paths.append(file_name)
        
    return image_paths

def render_dynamic_short(image_paths, audio_file, output_file, meta):
    print("Rendering video with dynamic zoom, headline overlays, and audio sync...")
    
    cmd_probe = f'ffprobe -i {audio_file} -show_entries format=duration -v quiet -of csv="p=0"'
    duration = float(subprocess.check_output(cmd_probe, shell=True).decode().strip())
    per_img_duration = duration / len(image_paths)
    
    headline = meta.get("title", "AI BREAKTHROUGH").replace('"', '').replace("'", "")[:45]
    
    filter_complex = ""
    inputs = ""
    for i, img in enumerate(image_paths):
        inputs += f"-loop 1 -t {per_img_duration} -i {img} "
        filter_complex += f"[{i}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,zoompan=z='min(zoom+0.0015,1.25)':d={int(per_img_duration*30)}:s=1080x1920:fps=30[v{i}];"
    
    concat_inputs = "".join([f"[v{i}]" for i in range(len(image_paths))])
    filter_complex += (
        f"{concat_inputs}concat=n={len(image_paths)}:v=1:a=0[rawv];"
        f"[rawv]drawtext=text='NEXTGEN AI FEED':fontcolor=yellow:fontsize=46:x=(w-text_w)/2:y=240,"
        f"drawtext=text='{headline}':fontcolor=white:fontsize=40:x=(w-text_w)/2:y=350:box=1:boxcolor=black@0.6:boxborderw=15[outv]"
    )
    
    ffmpeg_cmd = (
        f'ffmpeg -y {inputs}-i {audio_file} '
        f'-filter_complex "{filter_complex}" '
        f'-map "[outv]" -map {len(image_paths)}:a -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest {output_file}'
    )
    subprocess.run(ffmpeg_cmd, shell=True, check=True)
    print(f"Render complete: {output_file}")

def get_authenticated_service():
    SCOPES = ['https://www.googleapis.com/auth/youtube.upload']
    creds = None
    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file('client_secrets.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)
    return build('youtube', 'v3', credentials=creds)

def upload_to_youtube(video_path, meta):
    print("Uploading to YouTube...")
    youtube = get_authenticated_service()
    body = {
        'snippet': {
            'title': meta['title'],
            'description': meta['description'],
            'tags': ['Shorts', 'AI', 'NextGenAIFeed', 'TechNews'],
            'categoryId': '28'
        },
        'status': {
            'privacyStatus': 'public',
            'selfDeclaredMadeForKids': False
        }
    }
    media = MediaFileUpload(video_path, mimetype='video/mp4', resumable=True)
    request = youtube.videos().insert(part='snippet,status', body=body, media_body=media)
    response = request.execute()
    video_id = response.get('id')
    print(f"Upload complete. Video ID: {video_id}")
    print(f"Link: https://youtu.be/{video_id}")

if __name__ == "__main__":
    content = generate_viral_content()
    generate_voiceover(content['script'], AUDIO_OUTPUT)
    images = download_ai_images(content['image_prompts'])
    render_dynamic_short(images, AUDIO_OUTPUT, FINAL_SHORT, content)
    upload_to_youtube(FINAL_SHORT, content)