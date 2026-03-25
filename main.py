from __future__ import annotations

import logging
import shutil
from pathlib import Path

from config.settings import OUTPUT_DIR
from modules.image_generator import generate_images
from modules.script_generator import (
    StoryPackage,
    generate_story_package,
    generate_title_and_tags,
)
from modules.tts_generator import generate_voice
from modules.video_generator import create_short_video
from modules.youtube_uploader import upload_video


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

LOGGER = logging.getLogger(__name__)


def reset_output_dir() -> Path:
    if OUTPUT_DIR.exists():
        shutil.rmtree(OUTPUT_DIR)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    return OUTPUT_DIR


def run_pipeline() -> Path:
    reset_output_dir()

    LOGGER.info("Step 1/6: Generating story script")
    story: StoryPackage = generate_story_package()
    LOGGER.info("Script generated for topic: %s", story.creature)
    title, hashtags = generate_title_and_tags(story.creature)
    LOGGER.info("Generated title: %s", title)

    LOGGER.info("Step 2/6: Generating Hindi voiceover")
    voice_path = generate_voice(story.full_script)
    LOGGER.info("Voice generated: %s", voice_path)

    LOGGER.info("Step 3/6: Generating cinematic horror images")
    image_paths = generate_images(story)
    LOGGER.info("Images generated: %s", len(image_paths))

    LOGGER.info("Step 4/6 + 5/6: Building vertical video with subtitles")
    video_path = create_short_video(
        image_paths=image_paths,
        audio_path=voice_path,
        subtitle_lines=story.subtitle_lines,
    )
    LOGGER.info("Video created: %s", video_path)

    LOGGER.info("Step 6/6: Uploading final short")
    try:
        upload_video(video_path, title, hashtags)
    except Exception as exc:  # noqa: BLE001
        LOGGER.exception("Upload failed")
        print(f"Upload error: {exc}")

    LOGGER.info("Pipeline complete: %s", video_path)
    return video_path


if __name__ == "__main__":
    try:
        run_pipeline()
    except Exception as exc:  # noqa: BLE001
        LOGGER.exception("Pipeline failed")
        print(f"Pipeline error: {exc}")
