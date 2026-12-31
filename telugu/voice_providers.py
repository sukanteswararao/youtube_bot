"""Telugu narration providers. A comparison never substitutes a different voice."""
import base64
import os
import re
import subprocess
from pathlib import Path

import requests


def synthesize(engine, speaker, text):
    if engine == "sarvam":
        key = os.getenv("SARVAM_API_KEY")
        if not key:
            raise ValueError("SARVAM_API_KEY missing")
        voice = {"n": "chiranjeevi_te_stories", "f": "kavitha_te_narration",
                 "m": "tarun_te_narration"}[speaker]
        url = "https://api.sarvam.ai/text-to-speech"
        headers = {"api-subscription-key": key}
        payload = dict(text=text, model="bulbul:v4-flash", language_code="te-IN",
                       speaker=voice, pace=0.96, output_audio_codec="mp3",
                       speech_sample_rate=24000)
    elif engine == "elevenlabs":
        key = os.getenv("ELEVEN_API_KEY")
        if not key:
            raise ValueError("ELEVEN_API_KEY missing")
        defaults = {"f": "EXAVITQu4vr4xnSDxMaL", "m": "pNInz6obpgDQGcFmaJgB",
                    "n": "JBFqnCBsd6RMkjVDRZzb"}
        voice = os.getenv("VOICE_" + speaker.upper()) or defaults[speaker]
        if not re.fullmatch("[a-zA-Z0-9_-]+", voice):
            raise ValueError("Invalid voice ID")
        url = "https://api.elevenlabs.io/v1/text-to-speech/" + voice
        headers = {"xi-api-key": key, "Accept": "audio/mpeg"}
        payload = dict(text=text, model_id="eleven_v3", language_code="te")
    else:
        raise ValueError("Unknown voice engine")

    response = requests.post(url, headers=headers, json=payload, timeout=75,
                             allow_redirects=False)
    if response.status_code != 200:
        # Never print the response body, request headers or credentials.
        raise RuntimeError(f"{engine} HTTP {response.status_code}")
    if engine == "sarvam":
        data = base64.b64decode(response.json()["audios"][0], validate=True)
    else:
        data = response.content
    if len(data) < 2400 or not (data.startswith(b"ID3") or
                                (data[0] == 255 and data[1] & 224 == 224)):
        raise ValueError("Invalid MP3")
    return data


SAMPLE = """అర్ధరాత్రి మా ఊరి బడి గంట మోగింది.
ఆ బడికి తాళం వేసి పదేళ్లయింది కదా!
తాతయ్య లాంతరు పట్టుకుని గుమ్మం దగ్గరికి వెళ్లాడు.
మళ్లీ గంట మోగింది... ఈసారి చాలా గట్టిగా!
గంట తాడుకు ఓ దూడ కాలు చిక్కుకుంది.
తాతయ్య మెల్లగా ఆ ముడి విప్పాడు.
దూడ పరుగెత్తుకుంటూ వెళ్లి తల్లి పక్కన చేరింది.
తెల్లారేసరికి ఊరంతా దెయ్యం కథ చెప్పుకుంటున్నారు.
తాతయ్య మాత్రం ఆ దూడని చూసి నవ్వుకున్నాడు."""


def compare():
    import array
    folder = Path("voice-preview")
    folder.mkdir(exist_ok=True)
    failures = []
    for engine in ("sarvam", "elevenlabs"):
        try:
            data = synthesize(engine, "n", SAMPLE)
            pcm = subprocess.run(
                ["ffmpeg", "-v", "error", "-xerror", "-i", "pipe:0", "-ac", "1",
                 "-ar", "24000", "-f", "s16le", "pipe:1"],
                input=data, capture_output=True, check=True).stdout
            samples = array.array("h", pcm)
            duration = len(samples) / 24000
            if not 9 < duration < 70 or sum(abs(s) > 250 for s in samples) < 48000:
                raise ValueError("Insufficient speech")
            (folder / (engine + ".mp3")).write_bytes(data)
            print(f"{engine} OK, {duration:.1f} seconds")
        except Exception as exc:
            detail = str(exc) if type(exc) is RuntimeError else type(exc).__name__
            print(f"{engine} failed: {detail}")
            failures.append(engine)
    if failures:
        raise SystemExit("Check providers: " + ", ".join(failures))


if __name__ == "__main__":
    compare()
