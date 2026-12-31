"""Pick a voice once per role, then time every shot to the selected recording."""
from collections import Counter
import subprocess

RATE = 24000


def supporting_role(rows):
    counts = Counter(r["line"][1] for r in rows if not r.get("outro"))
    # Spend at most one extra comparison per episode. Preserve the main voice.
    options = [s for s in ("f", "m") if 0 < counts[s] <= sum(counts.values()) * .4]
    return min(options, key=counts.get, default=None)


def shorter(primary, alternate):
    # Ignore small timing differences and implausibly short deliveries.
    return .73 * primary <= alternate <= .90 * primary and primary - alternate >= .32


def decode(data, speed=1):
    import numpy as np
    args = ["ffmpeg", "-v", "error", "-xerror", "-i", "pipe:0", "-ac", "1",
            "-ar", str(RATE)]
    if speed != 1:
        args.extend(["-af", f"atempo={speed}"])
    pcm = subprocess.run(args + ["-f", "f32le", "pipe:1"], input=data,
                         capture_output=True, check=True, timeout=35).stdout
    samples = np.frombuffer(pcm, dtype="<f4").astype(float)
    if len(samples) < .4 * RATE or not np.isfinite(samples).all():
        raise ValueError("No usable speech")
    if np.count_nonzero(np.abs(samples) > .006) < RATE * .12:
        raise ValueError("Silent speech")
    voiced = np.flatnonzero(np.abs(samples) > .003)
    return samples[max(0, voiced[0]-1440):voiced[-1]+2400]


class VoiceMix:
    def __init__(self, rows):
        self.compare = supporting_role(rows)
        self.cast = {}
        self.offline = set()

    def take(self, engine, speaker, text):
        from voice_providers import synthesize
        import requests
        if engine in self.offline:
            return None
        try:
            data = synthesize(engine, speaker, text)
            samples = decode(data, 1.055 if engine == "elevenlabs" else 1)
            seconds = len(samples) / RATE
            if seconds < max(.45, .15 * len(text.split())) or seconds > max(8, len(text.split()) * 1.6):
                raise ValueError("Unlikely duration")
            return samples
        except (requests.RequestException, ValueError, KeyError, TypeError, IndexError,
                RuntimeError, subprocess.SubprocessError) as err:
            print(f"{engine} unavailable ({type(err).__name__})")
            if isinstance(err, RuntimeError) and str(err).endswith(("401","402","403","429")):
                self.offline.add(engine)
            return None

    def choose(self, speaker, text):
        first = self.cast.get(speaker, "elevenlabs")
        other = "sarvam" if first == "elevenlabs" else "elevenlabs"
        audio = self.take(first, speaker, text)
        if audio is None:
            first, audio = other, self.take(other, speaker, text)
        elif speaker == self.compare and speaker not in self.cast:
            alt = self.take(other, speaker, text)
            if alt is not None and shorter(len(audio)/RATE, len(alt)/RATE):
                first, audio = other, alt
        if audio is not None:
            self.cast[speaker] = first
            print(f"Voice {speaker} {first} {len(audio)/RATE:.2f}s")
        return audio
