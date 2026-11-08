import asyncio
import edge_tts
from google import genai

API_KEY = "AQ.Ab8RN6LFzcGwuVJMyeaCbbR2AjM_o4sbvwLGKXxNvQayZk6Agw"
client = genai.Client(api_key=API_KEY)

async def create_audio_from_text(text, filename="output_voice.mp3"):
    voice = "te-IN-MohanNeural"
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(filename)
    print(f"వాయిస్ ఫైల్ {filename} సేవ్ అయ్యింది!")

def generate_script():
    print("1. AI కొత్త తెలుగు స్క్రిప్ట్‌ని రాస్తోంది...")
    prompt = """
    Nuvvu oka Telugu YouTube Creator vi.
    Technology meeda oka 30 seconds YouTube Shorts script Telugu lo rayi.
    Direct ga kevalam matladalsina narration matrame Telugu lo ivvu.
    Camera cues leda screen directions ivvaku.
    """
    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=prompt
    )
    return response.text

async def main():
    # 1. AI స్క్రిప్ట్ రాయిస్తుంది
    script_text = generate_script()
    print("\n--- జనరేట్ అయిన స్క్రిప్ట్ ---")
    print(script_text)
    
    # 2. ఆ స్క్రిప్ట్‌ను నేరుగా వాయిస్‌గా మారుస్తుంది
    print("\n2. ఆ స్క్రిప్ట్‌ను తెలుగు వాయిస్‌గా మారుస్తోంది...")
    await create_audio_from_text(script_text, "auto_script_voice.mp3")
    print("\nవిజయవంతంగా పూర్తయింది! 'auto_script_voice.mp3' ప్లే చేసి చూడండి.")

if __name__ == "__main__":
    asyncio.run(main())