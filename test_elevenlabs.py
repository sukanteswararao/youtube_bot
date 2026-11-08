from elevenlabs.client import ElevenLabs

API_KEY = "sk_bf8eeb5442669d80ad7fed0a3d3dc2e5cba972ce0de78670"

client = ElevenLabs(api_key=API_KEY)

text = "Did you know that AI can now write, edit, and publish videos automatically? The future is here!"

audio = client.text_to_speech.convert(
    text=text,
    voice_id="pNInz6obpgDQGcFmaJgB",  # Adam - సినిమాటిక్ ఇంగ్లీష్ వాయిస్
    model_id="eleven_turbo_v2_5",     # సూపర్ ఫాస్ట్ & క్లియర్ ఇంగ్లీష్ మోడల్
)

with open("english_voice.mp3", "wb") as f:
    for chunk in audio:
        if chunk:
            f.write(chunk)

print("ఇంగ్లీష్ వాయిస్ సిద్ధమైంది!")