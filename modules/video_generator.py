from __future__ import annotations

import os
import random
from pathlib import Path

from moviepy import (
    AudioFileClip,
    CompositeAudioClip,
    ColorClip,
    CompositeVideoClip,
    ImageClip,
    TextClip,
    afx,
    concatenate_videoclips,
)

from config import settings


MIN_SCENE_DURATION = 2.5
MAX_SCENE_DURATION = 4.0
SUBTITLE_COLOR_VARIANTS = [
    "white",
    "#ffd166",
    "#ff8fab",
    "#ff6b6b",
]
SUBTITLE_Y_POSITIONS = [
    int(settings.VIDEO_HEIGHT * 0.52),
    int(settings.VIDEO_HEIGHT * 0.34),
    settings.VIDEO_HEIGHT - settings.SUBTITLE_MARGIN_BOTTOM,
]


def _resolve_subtitle_font() -> str:
    for font_path in settings.SUBTITLE_FONT_CANDIDATES:
        if font_path.exists():
            return str(font_path)
    raise FileNotFoundError(
        "No compatible Devanagari subtitle font found. "
        "Install Noto Sans Devanagari or place a font in assets/."
    )


def _build_scene_durations(scene_count: int, total_duration: float) -> list[float]:
    raw_durations = [
        random.uniform(MIN_SCENE_DURATION, MAX_SCENE_DURATION)
        for _ in range(scene_count)
    ]
    scale = total_duration / max(sum(raw_durations), 0.001)
    return [duration * scale for duration in raw_durations]


def _build_scene_clip(image_path: Path, duration: float, index: int) -> CompositeVideoClip:
    base_clip = ImageClip(str(image_path)).with_duration(duration)
    base_scale = max(
        settings.VIDEO_WIDTH / base_clip.w,
        settings.VIDEO_HEIGHT / base_clip.h,
    )
    zoom_strength = random.uniform(0.06, 0.14)

    animated_clip = (
        base_clip.resized(
            lambda t: base_scale * (1 + zoom_strength * (t / max(duration, 0.001)))
        )
        .with_position("center")
        .with_duration(duration)
    )

    background = ColorClip(
        size=settings.VIDEO_SIZE,
        color=(0, 0, 0),
        duration=duration,
    )

    return CompositeVideoClip(
        [background, animated_clip],
        size=settings.VIDEO_SIZE,
    ).with_duration(duration)


def _build_subtitle_clips(
    subtitle_lines: list[str],
    total_duration: float,
) -> list[TextClip]:
    font_path = _resolve_subtitle_font()
    subtitle_clips: list[TextClip] = []
    cleaned_lines = [line.strip() for line in subtitle_lines if line.strip()]
    if not cleaned_lines:
        return subtitle_clips

    weights: list[float] = []
    for line in cleaned_lines:
        char_weight = max(len(line), 12)
        punctuation_bonus = sum(line.count(mark) for mark in ("।", ".", "?", "!", ","))
        weights.append(char_weight + (punctuation_bonus * 4))

    total_weight = max(sum(weights), 1)
    segment_durations = [
        (weight / total_weight) * total_duration
        for weight in weights
    ]

    current_start = 0.0

    for index, (line, segment_duration) in enumerate(zip(cleaned_lines, segment_durations)):
        color = SUBTITLE_COLOR_VARIANTS[index % len(SUBTITLE_COLOR_VARIANTS)]
        if index < 3:
            y_position = SUBTITLE_Y_POSITIONS[0]
        elif index % 4 in {1, 2}:
            y_position = SUBTITLE_Y_POSITIONS[1]
        else:
            y_position = SUBTITLE_Y_POSITIONS[2]

        subtitle_clip = (
            TextClip(
                text=line,
                font=font_path,
                font_size=settings.SUBTITLE_FONT_SIZE,
                color=color,
                stroke_color=settings.SUBTITLE_STROKE_COLOR,
                stroke_width=settings.SUBTITLE_STROKE_WIDTH,
                method="caption",
                size=(settings.SUBTITLE_MAX_WIDTH, None),
                text_align="center",
            )
            .with_start(current_start)
            .with_duration(segment_duration)
            .with_position(
                (
                    "center",
                    y_position,
                )
            )
        )
        subtitle_clips.append(subtitle_clip)
        current_start += segment_duration

    return subtitle_clips


def _resolve_background_sound() -> Path | None:
    for sound_path in settings.BACKGROUND_SOUND_CANDIDATES:
        if os.path.exists(sound_path):
            return sound_path
    return None


def _build_final_audio(voice_audio: AudioFileClip, total_duration: float) -> tuple[CompositeAudioClip, list[AudioFileClip]]:
    managed_audio_clips: list[AudioFileClip] = []
    background_sound_path = _resolve_background_sound()
    boosted_voice = voice_audio.with_effects([afx.MultiplyVolume(2.2)])
    managed_audio_clips.append(boosted_voice)

    if background_sound_path is None:
        print("Video: background suspense audio not found, continuing with voice only")
        return CompositeAudioClip([boosted_voice]), managed_audio_clips

    try:
        background_audio = AudioFileClip(str(background_sound_path))
        managed_audio_clips.append(background_audio)

        background_start = 8.0 if background_audio.duration > 20 else 0.0
        trimmed_background = background_audio.subclipped(
            background_start,
            background_audio.duration,
        )
        managed_audio_clips.append(trimmed_background)

        looped_background = trimmed_background.with_effects(
            [afx.AudioLoop(duration=total_duration)]
        ).subclipped(0, total_duration)
        managed_audio_clips.append(looped_background)

        base_background = looped_background.with_effects([afx.MultiplyVolume(0.14)])
        mid_background = looped_background.with_effects(
            [afx.MultiplyVolume(0.22, start_time=total_duration * 0.28, end_time=total_duration * 0.72)]
        )
        managed_audio_clips.extend([base_background, mid_background])

        final_audio = CompositeAudioClip([boosted_voice, base_background, mid_background])
        return final_audio, managed_audio_clips
    except Exception as exc:  # noqa: BLE001
        print(f"Video: background suspense audio failed to load: {exc}")
        return CompositeAudioClip([boosted_voice]), managed_audio_clips


def create_short_video(
    image_paths: list[Path],
    audio_path: Path,
    subtitle_lines: list[str],
    output_path: Path | None = None,
) -> Path:
    if not image_paths:
        raise ValueError("At least one image is required to create the video.")

    destination = output_path or settings.VIDEO_OUTPUT_PATH
    destination.parent.mkdir(parents=True, exist_ok=True)

    audio_clip = AudioFileClip(str(audio_path))
    managed_audio_clips: list = []
    scene_clips: list[CompositeVideoClip] = []
    subtitle_clips: list[TextClip] = []
    final_clip: CompositeVideoClip | None = None
    final_audio: CompositeAudioClip | None = None

    try:
        audio_duration = min(audio_clip.duration, settings.MAX_VIDEO_DURATION)
        trimmed_audio = audio_clip.subclipped(0, audio_duration)
        managed_audio_clips.append(trimmed_audio)
        scene_durations = _build_scene_durations(len(image_paths), audio_duration)

        for index, (image_path, duration) in enumerate(zip(image_paths, scene_durations), start=1):
            scene_clips.append(_build_scene_clip(image_path, duration, index))

        base_video = concatenate_videoclips(scene_clips, method="compose")
        subtitle_clips = _build_subtitle_clips(subtitle_lines, audio_duration)
        final_audio, extra_audio_clips = _build_final_audio(trimmed_audio, audio_duration)
        managed_audio_clips.extend(extra_audio_clips)
        final_clip = CompositeVideoClip(
            [base_video, *subtitle_clips],
            size=settings.VIDEO_SIZE,
        ).with_audio(final_audio)

        final_clip.write_videofile(
            str(destination),
            fps=settings.VIDEO_FPS,
            codec="libx264",
            audio_codec="aac",
            preset="medium",
            ffmpeg_params=["-pix_fmt", "yuv420p"],
        )
        return destination
    finally:
        if final_clip is not None:
            final_clip.close()
        if final_audio is not None:
            final_audio.close()
        for clip in subtitle_clips:
            clip.close()
        for clip in scene_clips:
            clip.close()
        for clip in managed_audio_clips:
            clip.close()
        audio_clip.close()
