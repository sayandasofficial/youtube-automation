from __future__ import annotations

import asyncio
import re
from pathlib import Path

import edge_tts

from config import settings


LATIN_WORD_RE = re.compile(r"\b[A-Za-z][A-Za-z0-9_-]*\b")


def _remove_roman_words(text: str) -> str:
    return " ".join(LATIN_WORD_RE.sub(" ", text).split())


def _normalize_hindi_line(line: str) -> str:
    cleaned = " ".join(line.strip().split())
    cleaned = cleaned.replace("...", " ").replace("..", " ")
    cleaned = cleaned.replace(":", " ").replace(";", " ")
    cleaned = cleaned.replace("(", " ").replace(")", " ")
    cleaned = cleaned.replace("[", " ").replace("]", " ")
    cleaned = cleaned.replace('"', "").replace("`", "")
    cleaned = _remove_roman_words(cleaned)
    cleaned = " ".join(cleaned.split())
    if cleaned and cleaned[-1] not in "।?!":
        cleaned = f"{cleaned}।"
    return cleaned


def _format_script_for_tts(script_text: str) -> str:
    lines = [line.strip() for line in script_text.splitlines() if line.strip()]
    normalized_lines = [_normalize_hindi_line(line) for line in lines]
    return " ".join(line for line in normalized_lines if line)


async def _synthesize(script_text: str, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    formatted_text = _format_script_for_tts(script_text)
    last_error: Exception | None = None

    for voice in (settings.TTS_PRIMARY_VOICE, settings.TTS_FALLBACK_VOICE):
        try:
            print(f"TTS: trying voice {voice}")
            communicate = edge_tts.Communicate(
                text=formatted_text,
                voice=voice,
                rate=settings.TTS_RATE,
                pitch=settings.TTS_PITCH,
                volume=settings.TTS_VOLUME,
            )
            await communicate.save(str(output_path))
            print(f"TTS: generated voiceover with {voice}")
            return output_path
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            print(f"TTS: voice {voice} failed: {exc}")

    if last_error is not None:
        raise last_error
    return output_path


def generate_voice(script_text: str, output_path: Path | None = None) -> Path:
    target_path = output_path or settings.VOICE_OUTPUT_PATH
    cleaned_text = "\n".join(
        line.strip() for line in script_text.splitlines() if line.strip()
    )
    return asyncio.run(_synthesize(cleaned_text, target_path))
