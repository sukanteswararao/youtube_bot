#!/usr/bin/env python3
"""Master Stickman YouTube Shorts Generator.

Combines:
1. Gemini API -> 30-45s viral comedy/relatable stickman Shorts script, action cues, & metadata
2. ElevenLabs API -> Expressive comedy voiceover + word/phrase-level timestamps
3. stickman_director (B-Code Motion Kit + B-Audio Library) + FFmpeg ->
   9:16 (1080x1920) animated stickman video with comedy BGM/SFX & burned-in bold captions.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import subprocess
import sys
import textwrap
import time
from datetime import datetime
from pathlib import Path
from typing import Any

from elevenlabs.client import ElevenLabs
from elevenlabs.types import VoiceSettings
from google import genai
from google.genai import types

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))
from upload_youtube import upload_short  # noqa: E402

SKILL_ROOT = ROOT_DIR / "stickman_director" / "skills" / "directing-stickman-videos"
SCRIPTS_DIR = SKILL_ROOT / "scripts"
FONTS_DIR = SKILL_ROOT / "assets" / "fonts"
OUTPUT_BASE = ROOT_DIR / "stickman_output"
USED_TOPICS_FILE = ROOT_DIR / "used_topics.json"
CHANNEL_NAME = "Daily Stick Comedy"

DAILY_COMEDY_TOPICS = [
    # Overthinking at 2 AM & student/exam panic
    "Overthinking embarrassing moments at 2 AM vs. your brain going completely blank during an exam or meeting",
    "Studying one chapter all night only for the exam paper to be 100% from the chapter you skipped",
    # Office / boss awkwardness & friend group chaos
    "Trying to act completely normal when walking past your crush or a strict boss/professor",
    "Pretending to type furiously on an unplugged laptop when your boss walks behind your desk",
    "Group project teammates doing zero work until 10 minutes before the final deadline",
    "Making a weekend trip plan in the friend group chat that collapses 5 minutes before leaving",
    # Strict Indian / family moments
    "Strict Indian parents comparing your 92% exam marks to Sharma ji's kid",
    "Relatives cornering you at a family function to ask 'Beta, what are your future plans?'",
    "Mom or family barging into your room without knocking right when a weird scene plays on screen",
    # Money / online shopping regrets
    "Checking your bank balance right after ordering overpriced food delivery online",
    "Adding 10 items to your online shopping cart at midnight vs. deleting them after seeing delivery fees",
    # Public embarrassment & everyday chaos
    "Pretending you understood what someone said after already asking 'What?' three times",
    "Saying 'you too!' when the waiter or delivery driver tells you 'enjoy your meal'",
    "Holding the door open for someone who is awkwardly far away so they have to do the fake jog",
    "Alarm clock betrayal when 'just 5 more minutes' magically teleports you 2 hours into the future",
    "Slow Wi-Fi buffering at the exact climax of an intense game or video",
    "Sending a risky text and immediately throwing your phone across the room in panic",
    "Opening the fridge five times in ten minutes expecting new food to magically spawn",
]

# Inherit existing workspace API key defaults while honoring environment overrides.
DEFAULT_GEMINI_KEY = os.environ.get(
    "GEMINI_API_KEY",
    "AQ.Ab8RN6LFzcGwuVJMyeaCbbR2AjM_o4sbvwLGKXxNvQayZk6Agw",
)
DEFAULT_ELEVEN_KEY = os.environ.get(
    "ELEVEN_API_KEY",
    os.environ.get("ELEVENLABS_API_KEY", "sk_32c20efe8fa0b7397a3caf8bd888d5999c48119532c78f54"),
)
DEFAULT_VOICE_ID = os.environ.get("ELEVEN_VOICE_ID", "pNInz6obpgDQGcFmaJgB")  # Adam

GEMINI_CANDIDATE_MODELS = [
    "gemini-3.7-flash",
    "gemini-3.8-flash",
    "gemini-3.5-flash-lite",
    "gemini-2.5-flash",
    "gemini-flash-latest",
]

VALID_BGMS = {
    "bgm-monkeys-spinning-monkeys",
    "bgm-fluffing-a-duck",
    "bgm-sneaky-snitch",
    "bgm-meatball-parade",
    "bgm-merry-go",
    "bgm-jaunty-gumption",
    "bgm-local-forecast-elevator",
    "bgm-carefree",
}
VALID_SETTINGS = {"bedroom", "office", "street", "cafe", "void", "living_room"}
VALID_PALETTES = {"warm_paper", "midnight_blue", "cafe_cream", "chaos_red", "studio_white"}
VALID_POSES = {"stand", "walk", "panic", "facepalm", "type", "point", "celebrate", "slump", "sneak", "phone"}
VALID_EXPRESSIONS = {"calm", "smile", "surprised", "frown", "panic", "smug"}
VALID_PROPS = {"none", "phone", "laptop", "coffee", "alarm", "money", "clipboard", "idea_bulb", "trophy", "couch"}
VALID_CAMERAS = {"medium", "push_in", "shake", "wide", "tilt_dramatic"}
VALID_FX = {"none", "impact", "speed_lines", "steam", "rain", "sweat", "question_marks", "hearts"}
VALID_SFX = {
    "none", "boing", "boing2", "bounce", "swish", "swish2", "swish_fast",
    "rimshot", "bah_dum", "drumroll", "scratch", "slide_down", "pop", "pop2",
    "click", "bong", "confirm", "drop", "error", "close", "door_open",
    "door_close", "footstep", "impact_light", "jingle_hit", "digital_up",
    "digital_down", "pep",
}


def run_cmd(cmd: list[str], cwd: Path | None = None, capture: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        check=True,
        text=True,
        encoding="utf-8",
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.PIPE if capture else None,
    )


def ensure_stickman_director_ready() -> None:
    if not (SCRIPTS_DIR / "b-code-motion-kit.mjs").is_file():
        raise FileNotFoundError(
            f"stickman_director runtime not found at {SCRIPTS_DIR}. "
            "Verify the repository was cloned into stickman_director/."
        )
    node_modules = SKILL_ROOT / "node_modules"
    if not node_modules.exists():
        print("[Setup] Installing stickman_director Node dependencies (npm ci)...")
        run_cmd(["npm", "ci"], cwd=SKILL_ROOT)


def probe_duration(media_file: Path) -> float:
    proc = run_cmd(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(media_file),
        ],
        capture=True,
    )
    return float(proc.stdout.strip())


# ---------------------------------------------------------------------------
# 1. Topic Rotation History + Gemini Script, Action Cues & Viral Metadata
# ---------------------------------------------------------------------------
def load_used_topics() -> list[dict[str, str]]:
    if not USED_TOPICS_FILE.is_file():
        return []
    try:
        data = json.loads(USED_TOPICS_FILE.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("history"), list):
            return [x for x in data["history"] if isinstance(x, dict) and x.get("topic")]
        if isinstance(data, list):
            return [{"topic": str(x)} for x in data if str(x).strip()]
    except Exception:
        pass
    return []


def select_daily_topic(explicit_topic: str | None = None) -> tuple[str, list[str]]:
    history = load_used_topics()
    recent_topics = [item["topic"] for item in history]
    if explicit_topic:
        return explicit_topic, recent_topics[-10:]

    # Track current rotation cycle so every pool topic gets used before repeating.
    pool_set = set(DAILY_COMEDY_TOPICS)
    cycle_used: set[str] = set()
    for item in history:
        t = item["topic"]
        if t in pool_set:
            cycle_used.add(t)
            if len(cycle_used) >= len(DAILY_COMEDY_TOPICS):
                cycle_used.clear()

    available = [t for t in DAILY_COMEDY_TOPICS if t not in cycle_used] or list(DAILY_COMEDY_TOPICS)
    # Pick deterministically by day-of-year/history length rotation with variety
    idx = len(history) % len(available)
    chosen = available[idx]
    return chosen, recent_topics[-10:]


def record_used_topic(topic: str, title: str) -> None:
    history = load_used_topics()
    history.append({
        "topic": topic,
        "title": title,
        "used_at": datetime.now().isoformat(timespec="seconds"),
    })
    # Retain latest 100 entries
    payload = {
        "channel": CHANNEL_NAME,
        "updated_at": datetime.now().isoformat(timespec="seconds"),
        "history": history[-100:],
    }
    USED_TOPICS_FILE.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def generate_comedy_script_plan(gemini_key: str, topic: str | None = None) -> dict[str, Any]:
    chosen_topic, recent_topics = select_daily_topic(topic)
    print(f"[1/4] Generating 30-40s '{CHANNEL_NAME}' script via Gemini...")
    print(f"      Selected Topic: {chosen_topic}")

    avoid_block = (
        "\nRECENTLY USED TOPICS/JOKES (STRICTLY DO NOT REPEAT THESE ANGLES OR PUNCHLINES):\n"
        + "\n".join(f"- {t}" for t in recent_topics)
        if recent_topics
        else ""
    )

    prompt = f"""
You are the head comedy writer and stickman director for the viral YouTube Shorts channel "{CHANNEL_NAME}".
Write a hilarious, fast-paced, hyper-relatable real-life stickman comedy skit based on this scenario:
"{chosen_topic}"
{avoid_block}

CHANNEL STYLE & DURATION TARGET:
- Theme: Everyday relatable chaos (student/exam panic, office/boss awkwardness, strict Indian/family moments, 2 AM overthinking, money/online shopping regrets, friend group chaos, public embarrassment).
- Length: Strictly 30 to 40 seconds when spoken energetically (~80 to 105 words total across 7 to 9 scenes).
- Snappy, conversational English dialogue with sharp comedic timing (use "..." or "—" occasionally for awkward pauses and punchy beats).

COMEDY STRUCTURE (MANDATORY):
1. **0-3s HOOK (`scenes[0]`, ~8-12 words):** Drop straight MID-CHAOS into the funniest, most relatable moment. NEVER use slow intros like "Have you ever...", "Today we are talking about...", or "Hey guys...".
2. **ESCALATING CHAOS (`scenes[1..n-2]`):** Contrast exaggerated inner-monologue panic vs. calm/awkward outer reactions, include second-character interactions (`"second_character": true`) where relevant (mom, boss, strict Indian parent, crush, teammate, friend), and escalate the absurdity fast.
3. **30-40s TWIST PUNCHLINE (`scenes[-1]`):** Land a sharp, unexpected punchline or twist whose final words loop smoothly back into `scenes[0]`!

STICKMAN ACTION & VISUAL DIRECTION:
- Each scene needs vivid physical stickman gag cues for `stickman_director` (panicking, sweating, dramatic push-ins, camera shakes, facepalms, sneaking, typing frantically, etc.).
- Every `spoken_segment` must contain ONLY plain spoken English words (NO stage directions, NO speaker names, NO brackets, NO emojis).
- Choose ONLY from these allowed enum values per scene:
  - bgm: one of {sorted(VALID_BGMS)}
  - setting: one of {sorted(VALID_SETTINGS)}
  - palette: one of {sorted(VALID_PALETTES)}
  - pose: one of {sorted(VALID_POSES)}
  - expression: one of {sorted(VALID_EXPRESSIONS)}
  - prop: one of {sorted(VALID_PROPS)}
  - camera: one of {sorted(VALID_CAMERAS)}
  - fx: one of {sorted(VALID_FX)}
  - sfx: one of {sorted(VALID_SFX)}

VIRAL SHORTS METADATA (STRICT RULES):
- `title`: Curiosity-driven, relatable title strictly UNDER 46 characters, followed by `#Shorts` (full title under 55 chars total so it never truncates in the Shorts feed!).
- `description`: Punchy 2-line relatable description inviting comments, mentioning "{CHANNEL_NAME}" (do NOT include hashtags inside `description`; they will be appended cleanly from `hashtags`).
- `hashtags`: Return 5 to 7 focused tags using the 3-slot Shorts formula:
  1. Broad Shorts reach (include `#Shorts`, plus `#YouTubeShorts` or `#ViralShorts`)
  2. Niche animation/comedy (2-3 tags from `#Stickman`, `#StickmanAnimation`, `#ComedyShorts`, `#Relatable`)
  3. 1-2 specific topic hashtags matching this exact joke (e.g., `#StudentLife`, `#OfficeHumor`, `#Overthinking`, `#ExamStress`, `#IndianParents`, `#ShoppingRegret`)

Return strictly valid JSON matching this schema:
{{
  "title": "My Brain at 2AM vs Exam Day #Shorts",
  "description": "Why does my brain freeze the second the exam starts?! Subscribe to Daily Stick Comedy for daily laughs.",
  "hashtags": ["#Shorts", "#YouTubeShorts", "#Stickman", "#StickmanAnimation", "#ComedyShorts", "#Overthinking", "#ExamStress"],
  "hook_headline": "2-4 WORD HOOK",
  "bgm": "bgm-monkeys-spinning-monkeys",
  "scenes": [
    {{
      "spoken_segment": "Exact spoken words for this comedic beat.",
      "setting": "bedroom",
      "palette": "midnight_blue",
      "pose": "panic",
      "expression": "panic",
      "prop": "alarm",
      "second_character": false,
      "camera": "push_in",
      "fx": "sweat",
      "sfx": "boing",
      "banner": "2:00 AM"
    }}
  ]
}}
""".strip()

    clients = [
        genai.Client(api_key=gemini_key, http_options={"api_version": "v1alpha"}),
        genai.Client(api_key=gemini_key),
    ]

    last_err: Exception | None = None
    for client in clients:
        for model_name in GEMINI_CANDIDATE_MODELS:
            try:
                print(f"      Trying Gemini model: {model_name}...")
                resp = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0.85,
                    ),
                )
                raw = (resp.text or "").strip()
                raw = re.sub(r"^```json\s*|\s*```$", "", raw, flags=re.IGNORECASE | re.DOTALL).strip()
                plan = json.loads(raw)
                plan = sanitize_plan(plan)
                plan["topic"] = chosen_topic
                print(f"      Script generated via {model_name} ({len(plan['script'].split())} words, {len(plan['scenes'])} scenes).")
                return plan
            except Exception as exc:
                last_err = exc
                print(f"      Model {model_name} failed: {exc}")
                time.sleep(1)

    raise RuntimeError(f"All Gemini models failed: {last_err}")


def sanitize_plan(plan: dict[str, Any]) -> dict[str, Any]:
    scenes = plan.get("scenes") or []
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("Gemini output missing non-empty 'scenes' array.")

    cleaned_scenes = []
    spoken_parts = []
    for idx, s in enumerate(scenes):
        seg_text = re.sub(r"\s+", " ", str(s.get("spoken_segment", "")).strip())
        if not seg_text:
            continue
        spoken_parts.append(seg_text)
        cleaned_scenes.append({
            "index": idx,
            "spoken_segment": seg_text,
            "setting": s.get("setting") if s.get("setting") in VALID_SETTINGS else "bedroom",
            "palette": s.get("palette") if s.get("palette") in VALID_PALETTES else "warm_paper",
            "pose": s.get("pose") if s.get("pose") in VALID_POSES else "stand",
            "expression": s.get("expression") if s.get("expression") in VALID_EXPRESSIONS else "calm",
            "prop": s.get("prop") if s.get("prop") in VALID_PROPS else "none",
            "second_character": bool(s.get("second_character", False)),
            "camera": s.get("camera") if s.get("camera") in VALID_CAMERAS else "medium",
            "fx": s.get("fx") if s.get("fx") in VALID_FX else "none",
            "sfx": s.get("sfx") if s.get("sfx") in VALID_SFX else "pop",
            "banner": str(s.get("banner") or "").strip()[:24],
        })

    if not cleaned_scenes:
        raise ValueError("No valid spoken segments in Gemini scenes.")

    full_script = " ".join(spoken_parts).strip()

    # Enforce 3-slot Shorts hashtag formula (5 to 7 focused tags, deduplicated)
    broad_defaults = ["#Shorts", "#YouTubeShorts", "#ViralShorts"]
    niche_defaults = ["#Stickman", "#StickmanAnimation", "#ComedyShorts", "#Relatable"]
    seen_lower: set[str] = set()
    topic_tags: list[str] = []
    broad_niche_pool = {t.lower() for t in broad_defaults + niche_defaults}

    for raw_tag in plan.get("hashtags") or []:
        cleaned = re.sub(r"[^A-Za-z0-9_]", "", str(raw_tag).lstrip("#"))
        if not cleaned:
            continue
        tag = f"#{cleaned}"
        if tag.lower() not in seen_lower and tag.lower() not in broad_niche_pool:
            seen_lower.add(tag.lower())
            topic_tags.append(tag)

    # Assemble 5-7 focused hashtags: broad (1-2) + niche (3) + topic-specific (1-2)
    hashtags: list[str] = []
    used_lower: set[str] = set()
    for t in ["#Shorts", "#YouTubeShorts", "#Stickman", "#StickmanAnimation", "#ComedyShorts"]:
        hashtags.append(t)
        used_lower.add(t.lower())

    for t in topic_tags[:2]:
        if t.lower() not in used_lower and len(hashtags) < 7:
            hashtags.append(t)
            used_lower.add(t.lower())

    # If model gave no extra topic tags, include #Relatable / #ViralShorts up to 6 tags
    for t in ["#Relatable", "#ViralShorts"]:
        if t.lower() not in used_lower and len(hashtags) < 6:
            hashtags.append(t)
            used_lower.add(t.lower())

    raw_title = str(plan.get("title") or "Daily Stickman Chaos").strip()
    core_title = re.sub(r"\s*#shorts\b", "", raw_title, flags=re.IGNORECASE).strip(" -|:")
    if len(core_title) > 46:
        core_title = core_title[:46].rsplit(" ", 1)[0].strip(" -|:")
    title = f"{core_title} #Shorts"
    desc_base = re.sub(r"(?:\s+#\w+)+\s*$", "", str(plan.get("description") or f"Subscribe to {CHANNEL_NAME} for daily relatable laughs!").strip()).strip()
    description = f"{desc_base}\n\n{' '.join(hashtags)}"

    bgm = plan.get("bgm")
    if bgm not in VALID_BGMS:
        bgm = "bgm-monkeys-spinning-monkeys"

    return {
        "title": title,
        "description": description,
        "hashtags": hashtags,
        "hook_headline": str(plan.get("hook_headline") or "WAIT FOR IT...").strip().upper()[:28],
        "bgm": bgm,
        "script": full_script,
        "scenes": cleaned_scenes,
    }


# ---------------------------------------------------------------------------
# 2. ElevenLabs Voiceover & Synchronized Word/Phrase Subtitles
# ---------------------------------------------------------------------------
def extract_words_from_char_alignment(alignment: Any) -> list[dict[str, Any]]:
    if alignment is None:
        return []
    chars = getattr(alignment, "characters", None) or (alignment.get("characters") if isinstance(alignment, dict) else None)
    starts = getattr(alignment, "character_start_times_seconds", None) or (
        alignment.get("character_start_times_seconds") if isinstance(alignment, dict) else None
    )
    ends = getattr(alignment, "character_end_times_seconds", None) or (
        alignment.get("character_end_times_seconds") if isinstance(alignment, dict) else None
    )
    if not chars or not starts or not ends:
        return []

    words: list[dict[str, Any]] = []
    buf: list[str] = []
    w_start: float | None = None
    w_end: float = 0.0

    for ch, st, en in zip(chars, starts, ends):
        if ch.isspace():
            if buf and w_start is not None:
                words.append({"word": "".join(buf), "start": round(float(w_start), 4), "end": round(max(float(w_end), float(w_start) + 0.02), 4)})
                buf = []
                w_start = None
        else:
            if w_start is None:
                w_start = float(st)
            buf.append(ch)
            w_end = float(en)

    if buf and w_start is not None:
        words.append({"word": "".join(buf), "start": round(float(w_start), 4), "end": round(max(float(w_end), float(w_start) + 0.02), 4)})

    # Enforce monotonically non-decreasing start times required by autopilot.mjs captions
    prev_end = 0.0
    for w in words:
        w["start"] = max(w["start"], prev_end)
        w["end"] = max(w["end"], w["start"] + 0.02)
        prev_end = w["end"]
    return words


def fallback_proportional_words(script_text: str, duration: float) -> list[dict[str, Any]]:
    tokens = script_text.split()
    if not tokens:
        return []
    weights = [max(2, len(re.sub(r"[^\w]", "", t))) for t in tokens]
    total_w = sum(weights)
    usable = max(0.5, duration - 0.1)
    cursor = 0.05
    words = []
    for tok, wt in zip(tokens, weights):
        span = usable * (wt / total_w)
        words.append({
            "word": tok,
            "start": round(cursor, 4),
            "end": round(cursor + max(0.05, span - 0.01), 4),
        })
        cursor += span
    return words


def generate_voiceover_and_words(
    eleven_key: str,
    voice_id: str,
    script_text: str,
    audio_path: Path,
) -> tuple[float, list[dict[str, Any]]]:
    print("[2/4] Generating expressive comedy voiceover + word timestamps via ElevenLabs...")
    client = ElevenLabs(api_key=eleven_key)

    words: list[dict[str, Any]] = []
    voice_settings = VoiceSettings(
        stability=0.30,
        similarity_boost=0.80,
        style=0.65,
        speed=1.10,
        use_speaker_boost=True,
    )

    try:
        resp = client.text_to_speech.convert_with_timestamps(
            voice_id=voice_id,
            text=script_text,
            model_id="eleven_multilingual_v2",
            output_format="mp3_44100_128",
            voice_settings=voice_settings,
        )
        audio_bytes = base64.b64decode(resp.audio_base_64)
        audio_path.write_bytes(audio_bytes)
        alignment = resp.alignment or resp.normalized_alignment
        words = extract_words_from_char_alignment(alignment)
        print(f"      Saved voiceover ({len(words)} timestamped words) -> {audio_path.name}")
    except Exception as exc:
        print(f"      convert_with_timestamps fallback ({exc}); trying standard convert...")
        stream = client.text_to_speech.convert(
            voice_id=voice_id,
            text=script_text,
            model_id="eleven_turbo_v2_5",
            output_format="mp3_44100_128",
            voice_settings=voice_settings,
        )
        with audio_path.open("wb") as f:
            for chunk in stream:
                if chunk:
                    f.write(chunk)

    duration = probe_duration(audio_path)
    if not words:
        words = fallback_proportional_words(script_text, duration)
        print(f"      Built proportional word timing fallback ({len(words)} words).")
    return duration, words


def align_scenes_to_words(
    scenes: list[dict[str, Any]],
    words: list[dict[str, Any]],
    audio_duration: float,
    tail_pad: float = 0.45,
) -> tuple[list[dict[str, Any]], float]:
    total_duration = round(audio_duration + tail_pad, 3)
    if not words:
        per = total_duration / len(scenes)
        timed = []
        for i, s in enumerate(scenes):
            timed.append({**s, "start": round(i * per, 3), "end": round((i + 1) * per, 3)})
        timed[-1]["end"] = total_duration
        return timed, total_duration

    word_idx = 0
    n_words = len(words)
    timed_scenes = []
    prev_end = 0.0

    for i, scene in enumerate(scenes):
        seg_word_count = max(1, len(scene["spoken_segment"].split()))
        if i == len(scenes) - 1:
            end_idx = n_words - 1
        else:
            remaining_scenes = len(scenes) - i - 1
            end_idx = min(n_words - 1 - remaining_scenes, word_idx + seg_word_count - 1)
            end_idx = max(word_idx, end_idx)

        s_start = 0.0 if i == 0 else prev_end
        if i == len(scenes) - 1:
            s_end = total_duration
        else:
            next_word_start = words[min(n_words - 1, end_idx + 1)]["start"]
            cur_word_end = words[end_idx]["end"]
            s_end = round(max(s_start + 0.4, (cur_word_end + next_word_start) / 2.0), 3)

        timed_scenes.append({
            **scene,
            "start": round(s_start, 3),
            "end": round(s_end, 3),
        })
        prev_end = round(s_end, 3)
        word_idx = min(n_words - 1, end_idx + 1)

    return timed_scenes, total_duration


def fmt_srt_time(sec: float) -> str:
    ms = max(0, int(round(sec * 1000)))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def fmt_ass_time(sec: float) -> str:
    cs = max(0, int(round(sec * 100)))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h:d}:{m:02d}:{s:02d}.{cs:02d}"


def escape_ass_text(text: str) -> str:
    return text.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")


def build_subtitles(
    run_dir: Path,
    words: list[dict[str, Any]],
) -> tuple[Path, Path, Path]:
    words_json = run_dir / "words.json"
    words_json.write_text(json.dumps({"words": words}, indent=2, ensure_ascii=False), encoding="utf-8")

    # Use stickman_director's own caption grouper for semantic phrase cues (captions.json)
    captions_json = run_dir / "captions.json"
    if captions_json.exists():
        captions_json.unlink()
    run_cmd([
        "node",
        str(SCRIPTS_DIR / "autopilot.mjs"),
        "captions",
        str(words_json),
        str(captions_json),
        "--lead", "0",
    ])
    cues = json.loads(captions_json.read_text(encoding="utf-8"))

    # Write standard SRT from stickman_director phrase cues
    srt_path = run_dir / "captions.srt"
    srt_lines = []
    for idx, cue in enumerate(cues, start=1):
        srt_lines.append(f"{idx}\n{fmt_srt_time(cue['start'])} --> {fmt_srt_time(cue['end'])}\n{cue['text']}\n")
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")

    # Build punchy 2-4 word Shorts ASS chunks with active-word yellow highlight & thick black outline
    chunks: list[list[dict[str, Any]]] = []
    cur: list[dict[str, Any]] = []
    for w in words:
        cur_chars = sum(len(x["word"]) + 1 for x in cur)
        gap = (w["start"] - cur[-1]["end"]) if cur else 0.0
        if cur and (len(cur) >= 3 or cur_chars + len(w["word"]) > 20 or gap > 0.38):
            chunks.append(cur)
            cur = []
        cur.append(w)
        if re.search(r"[.!?]$", w["word"]) and cur:
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)

    ass_header = textwrap.dedent("""\
    [Script Info]
    ScriptType: v4.00+
    PlayResX: 1080
    PlayResY: 1920
    WrapStyle: 2
    ScaledBorderAndShadow: yes

    [V4+ Styles]
    Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
    Style: ShortsPop,Archivo Black,82,&H00FFFFFF,&H0000EAFF,&H00000000,&H99000000,-1,0,0,0,100,100,1,0,1,8,4,2,60,60,410,1

    [Events]
    Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
    """)

    events: list[str] = []
    for c_idx, chunk in enumerate(chunks):
        c_start = chunk[0]["start"]
        next_start = chunks[c_idx + 1][0]["start"] if c_idx + 1 < len(chunks) else chunk[-1]["end"] + 0.35
        c_end = min(next_start, chunk[-1]["end"] + 0.35)
        for active_i, w in enumerate(chunk):
            ev_start = w["start"] if active_i > 0 else c_start
            ev_end = chunk[active_i + 1]["start"] if active_i + 1 < len(chunk) else c_end
            if ev_end <= ev_start:
                ev_end = ev_start + 0.04
            rendered_tokens = []
            for j, tok in enumerate(chunk):
                upper_tok = escape_ass_text(tok["word"].upper())
                if j == active_i:
                    rendered_tokens.append(f"{{\\c&H0000EAFF&\\fscx108\\fscy108}}{upper_tok}{{\\c&H00FFFFFF&\\fscx100\\fscy100}}")
                else:
                    rendered_tokens.append(upper_tok)
            line = "{\\an2\\pos(540,1470)}" + " ".join(rendered_tokens)
            events.append(f"Dialogue: 0,{fmt_ass_time(ev_start)},{fmt_ass_time(ev_end)},ShortsPop,,0,0,0,,{line}")

    ass_path = run_dir / "captions.ass"
    ass_path.write_text(ass_header + "\n".join(events) + "\n", encoding="utf-8")
    return captions_json, srt_path, ass_path


# ---------------------------------------------------------------------------
# 3. stickman_director 9:16 Render + Comedy BGM/SFX + FFmpeg Caption Burn-In
# ---------------------------------------------------------------------------
RENDER_SCRIPT_TEMPLATE = r"""import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const SKILL_ROOT = __SKILL_ROOT__;
const kitUrl = pathToFileURL(path.join(SKILL_ROOT, 'scripts', 'b-code-motion-kit.mjs')).href;
const {
  clamp, lerp, seg, EASE, withParallax, drawPuppet,
  drawSteamWisps, drawRainStreaks, drawComicImpact, drawSpeedLines,
  registerBundledFonts, renderCodeAnimation,
} = await import(kitUrl);

const plan = JSON.parse(fs.readFileSync(__PLAN_PATH__, 'utf8'));
const wordsData = JSON.parse(fs.readFileSync(__WORDS_PATH__, 'utf8'));
const words = wordsData.words || [];

registerBundledFonts(SKILL_ROOT);

const PALETTES = {
  warm_paper:    { bg: '#FBF7EE', floor: '#E8DFCC', wall: '#F4ECDC', accent: '#E63946', ink: '#1C1B1A', dark: false },
  midnight_blue: { bg: '#131B2E', floor: '#1D2944', wall: '#18223A', accent: '#EF4444', ink: '#141414', dark: true },
  cafe_cream:    { bg: '#F7EFE2', floor: '#DFCBB2', wall: '#EFE2CE', accent: '#D96B27', ink: '#1E1A17', dark: false },
  chaos_red:     { bg: '#FFF0EE', floor: '#F3D2CE', wall: '#FBE0DC', accent: '#D62828', ink: '#181414', dark: false },
  studio_white:  { bg: '#FDFDFC', floor: '#ECECE8', wall: '#F7F7F4', accent: '#2563EB', ink: '#191916', dark: false },
};

function isSpeakingAt(t) {
  for (const w of words) {
    if (t >= w.start && t <= w.end) return true;
  }
  return false;
}

function sceneAt(t) {
  for (const s of plan.scenes) {
    if (t >= s.start && t < s.end) return s;
  }
  return plan.scenes[plan.scenes.length - 1];
}

function drawBackground(ctx, W, H, scene, pal, t) {
  ctx.fillStyle = pal.bg;
  ctx.fillRect(0, 0, W, H);

  // Subtle architectural / grid lines
  ctx.save();
  ctx.strokeStyle = pal.dark ? 'rgba(255,255,255,0.06)' : 'rgba(30,28,26,0.05)';
  ctx.lineWidth = 2;
  for (let x = 60; x < W; x += 90) {
    ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, 1280); ctx.stroke();
  }
  for (let y = 60; y < 1280; y += 90) {
    ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
  }
  ctx.restore();

  // Floor plane (keeps bottom clean for Shorts captions)
  const floorY = 1230;
  ctx.fillStyle = pal.floor;
  ctx.fillRect(0, floorY, W, H - floorY);
  ctx.strokeStyle = pal.dark ? '#F5F1E8' : pal.ink;
  ctx.lineWidth = 6;
  ctx.beginPath(); ctx.moveTo(0, floorY); ctx.lineTo(W, floorY); ctx.stroke();

  // Setting details
  const lineCol = pal.dark ? '#E8EDF7' : pal.ink;
  ctx.save();
  ctx.strokeStyle = lineCol;
  ctx.lineWidth = 5;
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';

  if (scene.setting === 'bedroom') {
    // Window + moon/stars + bed silhouette
    ctx.fillStyle = pal.dark ? '#0D1321' : '#CFE2F3';
    ctx.fillRect(110, 340, 240, 260);
    ctx.strokeRect(110, 340, 240, 260);
    ctx.beginPath(); ctx.moveTo(230, 340); ctx.lineTo(230, 600); ctx.moveTo(110, 470); ctx.lineTo(350, 470); ctx.stroke();
    ctx.fillStyle = '#FFD166';
    ctx.beginPath(); ctx.arc(285, 405, 28, 0, Math.PI * 2); ctx.fill();
    // Bed at left back
    ctx.fillStyle = pal.dark ? '#2E3C5E' : '#DCE4EE';
    ctx.fillRect(70, floorY - 120, 290, 120);
    ctx.strokeRect(70, floorY - 120, 290, 120);
    ctx.fillStyle = '#FFFFFF';
    ctx.fillRect(90, floorY - 155, 110, 38);
    ctx.strokeRect(90, floorY - 155, 110, 38);
  } else if (scene.setting === 'office') {
    // Desk & wall clock
    ctx.fillStyle = pal.dark ? '#2B3347' : '#D8C3A5';
    ctx.fillRect(670, floorY - 165, 310, 24);
    ctx.strokeRect(670, floorY - 165, 310, 24);
    ctx.beginPath(); ctx.moveTo(705, floorY - 141); ctx.lineTo(705, floorY); ctx.moveTo(945, floorY - 141); ctx.lineTo(945, floorY); ctx.stroke();
    // Wall clock
    ctx.fillStyle = '#FFFFFF';
    ctx.beginPath(); ctx.arc(820, 420, 65, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(820, 420); ctx.lineTo(820, 378); ctx.moveTo(820, 420); ctx.lineTo(855, 435); ctx.stroke();
  } else if (scene.setting === 'cafe') {
    // Cafe chalkboard + round table
    ctx.fillStyle = '#2B3A2E';
    ctx.fillRect(100, 350, 280, 180);
    ctx.strokeRect(100, 350, 280, 180);
    ctx.fillStyle = '#F5EFE6';
    ctx.font = '700 32px Caveat';
    ctx.fillText('COFFEE $9', 155, 450);
    ctx.fillStyle = '#C99B6B';
    ctx.fillRect(700, floorY - 160, 230, 20);
    ctx.strokeRect(700, floorY - 160, 230, 20);
    ctx.beginPath(); ctx.moveTo(815, floorY - 140); ctx.lineTo(815, floorY); ctx.moveTo(755, floorY); ctx.lineTo(875, floorY); ctx.stroke();
  } else if (scene.setting === 'street') {
    // Streetlamp + distant buildings
    ctx.fillStyle = pal.dark ? '#1F2A44' : '#DCE2EC';
    ctx.fillRect(70, 560, 160, floorY - 560);
    ctx.strokeRect(70, 560, 160, floorY - 560);
    ctx.beginPath(); ctx.moveTo(880, floorY); ctx.lineTo(880, 410); ctx.lineTo(790, 410); ctx.stroke();
    ctx.fillStyle = '#FFE066';
    ctx.beginPath(); ctx.arc(790, 430, 24, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  } else if (scene.setting === 'living_room') {
    // Sofa & wall frame
    ctx.fillStyle = pal.dark ? '#384664' : '#E5989B';
    ctx.fillRect(110, floorY - 145, 360, 145);
    ctx.strokeRect(110, floorY - 145, 360, 145);
    ctx.fillStyle = '#FFF8EC';
    ctx.fillRect(150, 380, 180, 140);
    ctx.strokeRect(150, 380, 180, 140);
  }
  ctx.restore();
}

function drawProp(ctx, prop, px, py, pal, t) {
  if (!prop || prop === 'none') return;
  ctx.save();
  ctx.translate(px, py);
  ctx.strokeStyle = '#181716';
  ctx.lineWidth = 4.5;
  ctx.lineJoin = 'round';
  ctx.lineCap = 'round';

  if (prop === 'phone') {
    ctx.fillStyle = '#22262E';
    ctx.beginPath(); ctx.roundRect(-24, -44, 48, 88, 9); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#60A5FA';
    ctx.fillRect(-17, -33, 34, 62);
  } else if (prop === 'laptop') {
    ctx.fillStyle = '#D1D5DB';
    ctx.fillRect(-62, -46, 124, 72); ctx.strokeRect(-62, -46, 124, 72);
    ctx.fillStyle = '#3B82F6';
    ctx.fillRect(-52, -38, 104, 56);
    ctx.fillStyle = '#9CA3AF';
    ctx.fillRect(-74, 26, 148, 14); ctx.strokeRect(-74, 26, 148, 14);
  } else if (prop === 'coffee') {
    ctx.fillStyle = '#FFFFFF';
    ctx.fillRect(-26, -34, 52, 58); ctx.strokeRect(-26, -34, 52, 58);
    ctx.beginPath(); ctx.arc(28, -5, 14, -Math.PI / 2, Math.PI / 2); ctx.stroke();
    drawSteamWisps(ctx, 0, -45, t, 3, pal.dark ? 'rgba(255,255,255,0.65)' : 'rgba(90,90,90,0.45)');
  } else if (prop === 'alarm') {
    ctx.fillStyle = '#EF4444';
    ctx.beginPath(); ctx.arc(0, 0, 38, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#FFFFFF';
    ctx.beginPath(); ctx.arc(0, 0, 28, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, -18); ctx.moveTo(0, 0); ctx.lineTo(14, 6); ctx.stroke();
  } else if (prop === 'money') {
    ctx.fillStyle = '#4ADE80';
    ctx.fillRect(-46, -24, 92, 48); ctx.strokeRect(-46, -24, 92, 48);
    ctx.fillStyle = '#14532D';
    ctx.font = '700 32px ArchivoBlack';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('$$$', 0, 2);
  } else if (prop === 'idea_bulb') {
    const glow = 0.7 + 0.3 * Math.sin(t * 7);
    ctx.fillStyle = `rgba(255, 224, 66, ${glow})`;
    ctx.beginPath(); ctx.arc(0, -10, 34, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#9CA3AF';
    ctx.fillRect(-14, 22, 28, 16); ctx.strokeRect(-14, 22, 28, 16);
  } else if (prop === 'clipboard') {
    ctx.fillStyle = '#D97706';
    ctx.fillRect(-38, -50, 76, 100); ctx.strokeRect(-38, -50, 76, 100);
    ctx.fillStyle = '#FFFFFF';
    ctx.fillRect(-30, -38, 60, 78);
    ctx.beginPath(); ctx.moveTo(-18, -16); ctx.lineTo(18, -16); ctx.moveTo(-18, 4); ctx.lineTo(18, 4); ctx.moveTo(-18, 24); ctx.lineTo(10, 24); ctx.stroke();
  } else if (prop === 'trophy') {
    ctx.fillStyle = '#FBBF24';
    ctx.beginPath(); ctx.moveTo(-34, -42); ctx.lineTo(34, -42); ctx.lineTo(22, 8); ctx.lineTo(-22, 8); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.fillRect(-10, 8, 20, 26); ctx.strokeRect(-10, 8, 20, 26);
    ctx.fillRect(-26, 34, 52, 14); ctx.strokeRect(-26, 34, 52, 14);
  }
  ctx.restore();
}

function getPoseRig(pose, t, localT, px, footY, scale = 1.65) {
  const shY = footY - 168 * scale;
  const hipY = footY - 92 * scale;
  let walkPhase = null;
  let headTilt = Math.sin(t * 2.5) * 0.04;
  let facing = 1;
  let leftHand = { x: px - 58 * scale, y: shY + 62 * scale, bend: 1 };
  let rightHand = { x: px + 62 * scale, y: shY + 58 * scale, bend: -1 };

  if (pose === 'walk') {
    walkPhase = t * 8.5;
    leftHand = { x: px - 35 * scale + Math.sin(walkPhase) * 35 * scale, y: shY + 55 * scale, bend: 1 };
    rightHand = { x: px + 35 * scale - Math.sin(walkPhase) * 35 * scale, y: shY + 55 * scale, bend: -1 };
  } else if (pose === 'panic') {
    headTilt = Math.sin(t * 18) * 0.14;
    leftHand = { x: px - 88 * scale, y: shY - 52 * scale + Math.sin(t * 20) * 14, bend: 1 };
    rightHand = { x: px + 88 * scale, y: shY - 52 * scale + Math.cos(t * 20) * 14, bend: -1 };
  } else if (pose === 'facepalm') {
    headTilt = 0.16;
    rightHand = { x: px + 42 * scale, y: footY - 238 * scale, bend: -1 };
    leftHand = { x: px - 52 * scale, y: hipY + 15 * scale, bend: 1 };
  } else if (pose === 'point') {
    rightHand = { x: px + 95 * scale, y: shY - 12 * scale + Math.sin(t * 6) * 8, bend: -1 };
    leftHand = { x: px - 45 * scale, y: hipY - 5 * scale, bend: 1 };
  } else if (pose === 'celebrate') {
    headTilt = Math.sin(t * 8) * 0.1;
    leftHand = { x: px - 72 * scale, y: shY - 78 * scale + Math.sin(t * 10) * 16, bend: 1 };
    rightHand = { x: px + 72 * scale, y: shY - 78 * scale + Math.cos(t * 10) * 16, bend: -1 };
  } else if (pose === 'slump') {
    headTilt = 0.32;
    leftHand = { x: px - 36 * scale, y: hipY + 34 * scale, bend: 1 };
    rightHand = { x: px + 36 * scale, y: hipY + 34 * scale, bend: -1 };
  } else if (pose === 'sneak') {
    walkPhase = t * 4.5;
    headTilt = 0.15;
    leftHand = { x: px + 26 * scale, y: shY + 28 * scale, bend: 1 };
    rightHand = { x: px + 52 * scale, y: shY + 20 * scale, bend: -1 };
  } else if (pose === 'phone') {
    headTilt = 0.14;
    rightHand = { x: px + 46 * scale, y: shY + 8 * scale, bend: -1 };
    leftHand = { x: px - 44 * scale, y: hipY + 12 * scale, bend: 1 };
  } else if (pose === 'type') {
    leftHand = { x: px + 45 * scale, y: shY + 24 * scale + Math.sin(t * 28) * 10, bend: 1 };
    rightHand = { x: px + 68 * scale, y: shY + 24 * scale + Math.cos(t * 28) * 10, bend: -1 };
  } else {
    // Expressive stand with conversational gesture bounce
    rightHand = { x: px + 66 * scale, y: shY + 22 * scale + Math.sin(t * 5) * 18, bend: -1 };
  }
  return { walkPhase, headTilt, facing, leftHand, rightHand };
}

function drawFX(ctx, fx, cx, cy, t, localT, W, H, pal) {
  if (!fx || fx === 'none') return;
  if (fx === 'impact') {
    drawComicImpact(ctx, cx, cy - 180, clamp(localT / 0.65), 170, pal.accent);
  } else if (fx === 'speed_lines') {
    drawSpeedLines(ctx, W, H, t, 0.42, pal.dark ? 'rgba(255,255,255,0.28)' : 'rgba(20,20,20,0.16)');
  } else if (fx === 'steam') {
    drawSteamWisps(ctx, cx, cy - 420, t, 4, pal.accent);
  } else if (fx === 'rain') {
    drawRainStreaks(ctx, 0, 220, W, 1020, t, 48);
  } else if (fx === 'sweat') {
    ctx.save();
    ctx.fillStyle = '#38BDF8';
    ctx.strokeStyle = '#0C4A6E';
    ctx.lineWidth = 3;
    const dropY = (t * 95) % 45;
    ctx.beginPath();
    ctx.arc(cx + 85, cy - 350 + dropY, 11, 0, Math.PI * 2);
    ctx.fill(); ctx.stroke();
    ctx.restore();
  } else if (fx === 'question_marks') {
    ctx.save();
    ctx.fillStyle = pal.accent;
    ctx.font = '700 68px ArchivoBlack';
    ctx.fillText('?', cx - 105, cy - 440 + Math.sin(t * 6) * 10);
    ctx.fillText('?!', cx + 80, cy - 465 + Math.cos(t * 6) * 10);
    ctx.restore();
  } else if (fx === 'hearts') {
    ctx.save();
    ctx.fillStyle = '#EF4444';
    ctx.font = '700 54px NotoSans';
    ctx.fillText('♥', cx - 80, cy - 440 - ((t * 40) % 40));
    ctx.fillText('♥', cx + 70, cy - 470 - ((t * 55) % 45));
    ctx.restore();
  }
}

function drawExpressiveFace(ctx, hx, hy, headR, headTilt, facing, blink, mouthState, expression) {
  ctx.save();
  ctx.translate(hx, hy);
  ctx.rotate(headTilt);

  // Crisp head outline so white head stands out on both light and dark backgrounds
  ctx.fillStyle = '#FDFBF7';
  ctx.strokeStyle = '#181716';
  ctx.lineWidth = 7;
  ctx.beginPath();
  ctx.arc(0, 0, headR, 0, Math.PI * 2);
  ctx.fill();
  ctx.stroke();

  const ex = facing * 12;
  ctx.fillStyle = '#181716';
  ctx.strokeStyle = '#181716';
  ctx.lineCap = 'round';

  // Eyes
  if (blink) {
    ctx.lineWidth = 5;
    ctx.beginPath();
    ctx.moveTo(ex - 24, -6); ctx.lineTo(ex - 8, -6);
    ctx.moveTo(ex + 8, -6); ctx.lineTo(ex + 24, -6);
    ctx.stroke();
  } else {
    ctx.beginPath();
    ctx.ellipse(ex - 16, -8, 6.5, 10.5, 0, 0, Math.PI * 2);
    ctx.ellipse(ex + 16, -8, 6.5, 10.5, 0, 0, Math.PI * 2);
    ctx.fill();
  }

  // Expressive eyebrows
  ctx.lineWidth = 5;
  if (expression === 'panic' || expression === 'surprised') {
    ctx.beginPath();
    ctx.arc(ex - 16, -24, 11, Math.PI + 0.3, -0.3);
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(ex + 16, -24, 11, Math.PI + 0.3, -0.3);
    ctx.stroke();
  } else if (expression === 'frown') {
    ctx.beginPath();
    ctx.moveTo(ex - 26, -24); ctx.lineTo(ex - 6, -18);
    ctx.moveTo(ex + 26, -24); ctx.lineTo(ex + 6, -18);
    ctx.stroke();
  } else if (expression === 'smug') {
    ctx.beginPath();
    ctx.moveTo(ex - 26, -22); ctx.lineTo(ex - 6, -22);
    ctx.moveTo(ex + 6, -26); ctx.lineTo(ex + 26, -20);
    ctx.stroke();
  }

  // Mouth
  ctx.lineWidth = 5.5;
  if (mouthState === 'talk') {
    ctx.beginPath();
    ctx.ellipse(ex, 22, 13, 16, 0, 0, Math.PI * 2);
    ctx.fill();
  } else if (mouthState === 'surprised') {
    ctx.beginPath();
    ctx.ellipse(ex, 22, 11, 14, 0, 0, Math.PI * 2);
    ctx.stroke();
  } else if (mouthState === 'smile') {
    ctx.beginPath();
    ctx.arc(ex, 14, 18, 0.25, Math.PI - 0.25);
    ctx.stroke();
  } else if (mouthState === 'frown') {
    ctx.beginPath();
    ctx.arc(ex, 34, 16, Math.PI + 0.35, -0.35);
    ctx.stroke();
  } else {
    ctx.beginPath();
    ctx.moveTo(ex - 14, 22); ctx.lineTo(ex + 14, 22);
    ctx.stroke();
  }
  ctx.restore();
}

const audioSpec = {
  voicePath: __VOICE_PATH__,
  bgm: plan.bgm,
  bgmGain: 0.11,
  cues: plan.scenes
    .filter(s => s.sfx && s.sfx !== 'none')
    .map(s => ({ time: s.start + 0.05, sfx: s.sfx, gain: 0.28 })),
};

await renderCodeAnimation({
  width: 1080,
  height: 1920,
  fps: 30,
  duration: plan.duration,
  audioSpec,
  outputMp4Path: __OUT_MP4__,
  drawFrame: async (ctx, t, f, W, H) => {
    const scene = sceneAt(t);
    const pal = PALETTES[scene.palette] || PALETTES.warm_paper;
    const localT = Math.max(0, t - scene.start);
    const speaking = isSpeakingAt(t);
    const blink = (t % 3.2) > 3.07;

    let cam = { zoom: 1, panX: 0, panY: 0, shakeX: 0, shakeY: 0 };
    if (scene.camera === 'push_in') {
      cam.zoom = lerp(1.0, 1.13, seg(localT, 0, Math.max(0.8, scene.end - scene.start), 'outCubic'));
      cam.panY = -45;
    } else if (scene.camera === 'shake') {
      const decay = Math.max(0, 1 - localT / 0.8);
      cam.shakeX = Math.sin(t * 48) * 16 * decay;
      cam.shakeY = Math.cos(t * 43) * 12 * decay;
      cam.zoom = 1.07;
    } else if (scene.camera === 'wide') {
      cam.zoom = 0.94;
    } else if (scene.camera === 'tilt_dramatic') {
      cam.zoom = 1.15;
      cam.panX = 25;
      cam.panY = -70;
    }

    withParallax(ctx, W, H, cam, 1.0, () => {
      drawBackground(ctx, W, H, scene, pal, t);

      const scale = 1.78;
      const mainX = scene.second_character ? 375 : 535;
      const footY = 1230;
      const rig = getPoseRig(scene.pose, t, localT, mainX, footY, scale);
      const mouthState = speaking && (Math.floor(t * 14) % 2 === 0)
        ? 'talk'
        : (scene.expression === 'panic' ? 'surprised' : scene.expression === 'smug' ? 'smile' : scene.expression);

      const limbCol = pal.dark ? '#F8FAFC' : '#181716';
      const headR = 72;
      const headOffsetY = -222 * scale;
      drawPuppet(ctx, {
        x: mainX,
        footY,
        headCircleRadius: 0,
        headOffsetY,
        shoulderY: -168 * scale,
        shoulderSpread: 6,
        hipSpread: 8,
        legUpper: 46 * scale,
        legLower: 46 * scale,
        armUpper: 48 * scale,
        armLower: 46 * scale,
        limbColor: limbCol,
        limbWidth: 11,
        handStyle: 'round',
        handRadius: 15,
        headTilt: rig.headTilt,
        facing: rig.facing,
        walkPhase: rig.walkPhase,
        leftHand: rig.leftHand,
        rightHand: rig.rightHand,
        bodyDrawer: (c, bx, baseHipY, shY) => {
          c.save();
          c.strokeStyle = limbCol;
          c.lineWidth = 11;
          c.lineCap = 'round';
          c.beginPath(); c.moveTo(bx, baseHipY); c.lineTo(bx, shY - 24); c.stroke();
          c.restore();
        },
      });
      const bob = rig.walkPhase !== null ? Math.abs(Math.sin(rig.walkPhase)) * 5 : 0;
      drawExpressiveFace(ctx, mainX, footY + headOffsetY - bob, headR, rig.headTilt, rig.facing, blink, mouthState, scene.expression);

      // Prop placement near hand/desk or floating above head for idea_bulb
      if (scene.prop && scene.prop !== 'none') {
        const propX = scene.prop === 'idea_bulb'
          ? mainX + 105
          : scene.prop === 'laptop'
            ? mainX + 190
            : rig.rightHand.x + 38;
        const propY = scene.prop === 'idea_bulb'
          ? footY + headOffsetY - 125
          : scene.prop === 'laptop'
            ? footY - 195
            : rig.rightHand.y - 12;
        drawProp(ctx, scene.prop, propX, propY, pal, t);
      }

      // Optional second stickman character on right
      if (scene.second_character) {
        const rx = 770;
        const s2 = scale * 0.94;
        const rHeadOffset = -222 * s2;
        const rRig = getPoseRig('stand', t + 1.1, localT, rx, footY, s2);
        const rCol = pal.accent;
        drawPuppet(ctx, {
          x: rx,
          footY,
          headCircleRadius: 0,
          headOffsetY: rHeadOffset,
          shoulderY: -168 * s2,
          shoulderSpread: 6,
          hipSpread: 8,
          legUpper: 46 * s2,
          legLower: 46 * s2,
          armUpper: 48 * s2,
          armLower: 46 * s2,
          limbColor: rCol,
          limbWidth: 10,
          handStyle: 'round',
          handRadius: 14,
          headTilt: -rRig.headTilt,
          facing: -1,
          leftHand: { x: rx - 105, y: footY - 150 * s2 + Math.sin(t * 5) * 14, bend: 1 },
          rightHand: { x: rx + 75, y: footY - 105 * s2, bend: -1 },
          bodyDrawer: (c, bx, baseHipY, shY) => {
            c.save();
            c.strokeStyle = rCol;
            c.lineWidth = 10;
            c.lineCap = 'round';
            c.beginPath(); c.moveTo(bx, baseHipY); c.lineTo(bx, shY - 22); c.stroke();
            c.restore();
          },
        });
        drawExpressiveFace(
          ctx,
          rx,
          footY + rHeadOffset,
          68,
          -rRig.headTilt,
          -1,
          (t + 1.4) % 3.4 > 3.25,
          speaking ? 'surprised' : 'calm',
          'surprised'
        );
      }

      drawFX(ctx, scene.fx, mainX, footY, t, localT, W, H, pal);
    });

    // Top hook / comic banner (stays in Shorts safe top margin y=145..260)
    const bannerText = t < 3.0 ? plan.hook_headline : (scene.banner || '');
    if (bannerText) {
      ctx.save();
      ctx.font = '700 48px ArchivoBlack';
      const tw = ctx.measureText(bannerText).width;
      const bw = Math.min(920, tw + 74);
      const bx = (W - bw) / 2;
      const by = 155;
      ctx.fillStyle = pal.accent;
      ctx.strokeStyle = '#111111';
      ctx.lineWidth = 6;
      ctx.beginPath(); ctx.roundRect(bx, by, bw, 86, 20); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#FFFFFF';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(bannerText, W / 2, by + 44, bw - 36);
      ctx.restore();
    }
  },
});
"""


def render_stickman_video_via_director(
    run_dir: Path,
    plan: dict[str, Any],
    timed_scenes: list[dict[str, Any]],
    total_duration: float,
    voice_path: Path,
    ass_path: Path,
) -> Path:
    print("[3/4] Rendering 9:16 (1080x1920) animated stickman video via stickman_director...")
    render_plan_path = run_dir / "scene_plan.json"
    raw_mp4 = run_dir / "raw_stickman.mp4"
    final_mp4 = run_dir / "final_stickman_short.mp4"

    render_payload = {
        **plan,
        "duration": total_duration,
        "scenes": timed_scenes,
    }
    render_plan_path.write_text(json.dumps(render_payload, indent=2, ensure_ascii=False), encoding="utf-8")

    render_mjs = run_dir / "render_scene.mjs"
    js_code = (
        RENDER_SCRIPT_TEMPLATE
        .replace("__SKILL_ROOT__", json.dumps(str(SKILL_ROOT)))
        .replace("__PLAN_PATH__", json.dumps(str(render_plan_path)))
        .replace("__WORDS_PATH__", json.dumps(str(run_dir / "words.json")))
        .replace("__VOICE_PATH__", json.dumps(str(voice_path)))
        .replace("__OUT_MP4__", json.dumps(str(raw_mp4)))
    )
    render_mjs.write_text(js_code, encoding="utf-8")

    run_cmd(["node", str(render_mjs)], cwd=SKILL_ROOT)

    print("[4/4] Burning bold high-contrast captions onto 1080x1920 video via FFmpeg...")
    rel_fonts = os.path.relpath(FONTS_DIR, run_dir).replace("\\", "/")
    run_cmd(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", raw_mp4.name,
            "-vf", f"ass={ass_path.name}:fontsdir={rel_fonts}",
            "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "copy",
            "-movflags", "+faststart",
            final_mp4.name,
        ],
        cwd=run_dir,
    )
    return final_mp4


def build_mock_run_data() -> tuple[dict[str, Any], float, list[dict[str, Any]]]:
    plan = sanitize_plan({
        "title": "My Brain at 3AM Be Like #Shorts",
        "description": "Every single night without fail.",
        "hashtags": ["#Shorts", "#Stickman", "#Comedy", "#Relatable", "#3AM"],
        "hook_headline": "MY BRAIN AT 3AM",
        "bgm": "bgm-monkeys-spinning-monkeys",
        "scenes": [
            {
                "spoken_segment": "Why does my brain wait until three a.m. to remember embarrassing moments?",
                "setting": "bedroom",
                "palette": "midnight_blue",
                "pose": "panic",
                "expression": "surprised",
                "prop": "alarm",
                "second_character": False,
                "camera": "push_in",
                "fx": "sweat",
                "sfx": "boing",
                "banner": "3:00 AM",
            },
            {
                "spoken_segment": "All day long it is completely silent, then boom, instant regret.",
                "setting": "bedroom",
                "palette": "chaos_red",
                "pose": "facepalm",
                "expression": "frown",
                "prop": "idea_bulb",
                "second_character": True,
                "camera": "shake",
                "fx": "impact",
                "sfx": "rimshot",
                "banner": "INSTANT REGRET",
            },
        ],
    })
    words = fallback_proportional_words(plan["script"], 5.2)
    return plan, 5.2, words


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a 9:16 comedy stickman YouTube Short.")
    parser.add_argument("--topic", type=str, default=None, help="Optional comedy topic or premise.")
    parser.add_argument("--voice-id", type=str, default=DEFAULT_VOICE_ID, help="ElevenLabs voice ID.")
    parser.add_argument("--gemini-key", type=str, default=DEFAULT_GEMINI_KEY, help="Gemini API key.")
    parser.add_argument("--eleven-key", type=str, default=DEFAULT_ELEVEN_KEY, help="ElevenLabs API key.")
    parser.add_argument("--no-upload", action="store_true", help="Render locally without uploading to YouTube.")
    parser.add_argument("--mock-test", action="store_true", help="Offline pipeline smoke test without paid API calls.")
    args = parser.parse_args()
    topic = (args.topic or os.environ.get("STICKMAN_TOPIC") or "").strip() or None

    ensure_stickman_director_ready()

    run_id = datetime.now().strftime("short_%Y%m%d_%H%M%S")
    if args.mock_test:
        run_id = f"mock_{run_id}"
    run_dir = OUTPUT_BASE / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    voice_path = run_dir / "voiceover.mp3"

    if args.mock_test:
        print("[Mock Test] Running offline smoke test (no Gemini/ElevenLabs API credits used)...")
        plan, duration, words = build_mock_run_data()
        run_cmd([
            "ffmpeg", "-y", "-v", "error",
            "-f", "lavfi", "-i", f"sine=frequency=440:duration={duration}",
            "-af", "volume=0.04",
            "-c:a", "libmp3lame", "-q:a", "4",
            str(voice_path),
        ])
    else:
        plan = generate_comedy_script_plan(args.gemini_key, topic)
        duration, words = generate_voiceover_and_words(
            args.eleven_key, args.voice_id, plan["script"], voice_path
        )

    timed_scenes, total_duration = align_scenes_to_words(plan["scenes"], words, duration)
    captions_json, srt_path, ass_path = build_subtitles(run_dir, words)

    meta_path = run_dir / "metadata.json"
    meta_path.write_text(
        json.dumps(
            {
                "channel": CHANNEL_NAME,
                "topic": plan.get("topic"),
                "title": plan["title"],
                "description": plan["description"],
                "hashtags": plan["hashtags"],
                "bgm": plan["bgm"],
                "duration_seconds": total_duration,
                "script": plan["script"],
                "scenes": timed_scenes,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    final_mp4 = render_stickman_video_via_director(
        run_dir, plan, timed_scenes, total_duration, voice_path, ass_path
    )

    if not args.mock_test and plan.get("topic"):
        record_used_topic(plan["topic"], plan["title"])

    print("\n=== STICKMAN SHORT COMPLETE ===")
    print(f"Title       : {plan['title']}")
    print(f"Hashtags    : {' '.join(plan['hashtags'])}")
    print(f"Final Video : {final_mp4}")
    print(f"Subtitles   : {srt_path} | {ass_path} | {captions_json}")
    print(f"Metadata    : {meta_path}")

    if not args.mock_test and not args.no_upload:
        print("\n[5/5] Uploading rendered stickman Short to YouTube via upload_youtube.py...")
        os.chdir(ROOT_DIR)
        tags = [h.lstrip("#") for h in plan["hashtags"] if h.lstrip("#")]
        upload_short(
            video_file=str(final_mp4),
            title=plan["title"],
            description=plan["description"],
            tags=tags,
        )
    elif args.no_upload:
        print("\n[5/5] Skipping YouTube upload (--no-upload specified).")


if __name__ == "__main__":
    main()
