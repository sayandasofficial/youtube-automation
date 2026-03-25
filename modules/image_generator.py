from __future__ import annotations

import os
import random
from io import BytesIO
from pathlib import Path

import requests
from duckduckgo_search import DDGS
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

from config import settings
from modules.script_generator import StoryPackage


MIN_IMAGES = 10
MAX_IMAGES = 20
MAX_RESULTS_PER_QUERY = 20
REQUEST_TIMEOUT = 10
MIN_DOWNLOAD_SIZE = 10_000
DEFAULT_TOPIC = "mysterious creature"
DEFAULT_LINE = "अंधेरे में कुछ तुम्हें देख रहा है।"
WIKIMEDIA_API_URL = "https://commons.wikimedia.org/w/api.php"
BAD_KEYWORDS = [
    "cartoon",
    "anime",
    "drawing",
    "illustration",
    "fanart",
    "logo",
    "icon",
    "meme",
    "poster",
]


def clean_prompt(prompt: str) -> str:
    return " ".join(str(prompt).replace("\x00", " ").split()).strip()


def _prepare_output_dir() -> None:
    settings.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for file_name in os.listdir(settings.OUTPUT_DIR):
        if file_name.endswith(".jpg") and (file_name.startswith("scene_") or file_name.startswith("extra_")):
            os.remove(settings.OUTPUT_DIR / file_name)


def _extract_context(topic: str | StoryPackage) -> tuple[str, list[str]]:
    if isinstance(topic, StoryPackage):
        resolved_topic = clean_prompt(topic.prompt_name or topic.creature) or DEFAULT_TOPIC
        subtitle_lines = [
            clean_prompt(line)
            for line in topic.subtitle_lines
            if clean_prompt(line)
        ]
        return resolved_topic, subtitle_lines or [DEFAULT_LINE]

    return clean_prompt(str(topic)) or DEFAULT_TOPIC, [DEFAULT_LINE]


def _load_font(font_size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for font_path in settings.SUBTITLE_FONT_CANDIDATES:
        if font_path.exists():
            try:
                return ImageFont.truetype(str(font_path), font_size)
            except OSError:
                continue
    return ImageFont.load_default()


def _create_gradient_background(width: int, height: int) -> Image.Image:
    top_color = (6, 3, 8)
    bottom_color = (92, 10, 14)
    image = Image.new("RGB", (width, height), top_color)
    pixels = image.load()

    for y in range(height):
        blend = y / max(height - 1, 1)
        r = int(top_color[0] * (1 - blend) + bottom_color[0] * blend)
        g = int(top_color[1] * (1 - blend) + bottom_color[1] * blend)
        b = int(top_color[2] * (1 - blend) + bottom_color[2] * blend)
        for x in range(width):
            pixels[x, y] = (r, g, b)

    return image


def _wrap_text(
    text: str,
    draw: ImageDraw.ImageDraw,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    max_width: int,
) -> str:
    words = text.split()
    if not words:
        return DEFAULT_LINE

    lines: list[str] = []
    current_line = words[0]

    for word in words[1:]:
        candidate = f"{current_line} {word}"
        bbox = draw.textbbox((0, 0), candidate, font=font)
        if bbox[2] - bbox[0] <= max_width:
            current_line = candidate
        else:
            lines.append(current_line)
            current_line = word

    lines.append(current_line)
    return "\n".join(lines[:4])


def _render_topic_fallback(output_path: Path, topic: str, line: str, index: int) -> Path:
    base = _create_gradient_background(*settings.VIDEO_SIZE)
    width, height = base.size

    overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    overlay_draw = ImageDraw.Draw(overlay)
    for _ in range(10):
        ellipse_width = random.randint(200, 520)
        ellipse_height = random.randint(140, 420)
        x0 = random.randint(-120, width - 40)
        y0 = random.randint(100, height - 100)
        overlay_draw.ellipse(
            (x0, y0, x0 + ellipse_width, y0 + ellipse_height),
            fill=(120, 0, 0, random.randint(12, 34)),
        )

    overlay = overlay.filter(ImageFilter.GaussianBlur(radius=34))
    image = Image.alpha_composite(base.convert("RGBA"), overlay)

    font = _load_font(66)
    draw = ImageDraw.Draw(image)
    caption = _wrap_text(line or topic or DEFAULT_LINE, draw, font, int(width * 0.8))
    topic_label = clean_prompt(topic).upper()
    label_font = _load_font(42)

    text_layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
    text_draw = ImageDraw.Draw(text_layer)
    bbox = draw.multiline_textbbox((0, 0), caption, font=font, spacing=16)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (width - text_width) // 2
    y = int(height * 0.6) - text_height

    for dx, dy in [(-4, 4), (4, 4), (0, 5)]:
        text_draw.multiline_text(
            (x + dx, y + dy),
            caption,
            font=font,
            fill=(0, 0, 0, 190),
            spacing=16,
            align="center",
        )
    text_draw.multiline_text(
        (x, y),
        caption,
        font=font,
        fill=(255, 255, 255, 255),
        spacing=16,
        align="center",
    )
    text_draw.text(
        (56, 70 + (index % 4) * 12),
        topic_label[:32],
        font=label_font,
        fill=(255, 180, 180, 220),
    )

    final_image = Image.alpha_composite(image, text_layer).convert("RGB")
    final_image.save(output_path, format="JPEG", quality=95)
    return output_path


def _build_queries(topic: str) -> list[str]:
    return [
        f"{topic} creature real photo",
        f"{topic} cryptid sighting",
        f"{topic} mysterious creature evidence",
        f"{topic} folklore realistic image",
        f"{topic} documentary photo",
    ]


def _build_wikimedia_queries(topic: str) -> list[str]:
    simplified_queries = [
        topic,
        f"{topic} folklore",
        f"{topic} monster",
        f"{topic} creature",
        f"{topic} legend",
    ]

    deduped_queries: list[str] = []
    seen_queries: set[str] = set()
    for query in simplified_queries:
        cleaned_query = clean_prompt(query)
        if cleaned_query and cleaned_query not in seen_queries:
            deduped_queries.append(cleaned_query)
            seen_queries.add(cleaned_query)

    return deduped_queries


def is_valid_url(url: str) -> bool:
    lowered_url = url.lower()
    return not any(word in lowered_url for word in BAD_KEYWORDS)


def _fetch_image_urls(queries: list[str]) -> list[str]:
    image_urls: list[str] = []
    seen_urls: set[str] = set()

    try:
        with DDGS() as ddgs:
            for query in queries:
                results = ddgs.images(query, max_results=MAX_RESULTS_PER_QUERY)
                for result in results:
                    url = result.get("image")
                    if not url or url in seen_urls or not is_valid_url(url):
                        continue
                    image_urls.append(url)
                    seen_urls.add(url)
    except Exception as exc:  # noqa: BLE001
        print(f"DuckDuckGo image search failed: {exc}")

    return image_urls


def _fetch_wikimedia_urls(queries: list[str]) -> list[str]:
    image_urls: list[str] = []
    seen_urls: set[str] = set()

    for query in queries:
        try:
            response = requests.get(
                WIKIMEDIA_API_URL,
                params={
                    "action": "query",
                    "generator": "search",
                    "gsrsearch": query,
                    "gsrnamespace": 6,
                    "gsrlimit": 15,
                    "prop": "imageinfo",
                    "iiprop": "url",
                    "iiurlwidth": settings.VIDEO_WIDTH,
                    "format": "json",
                },
                timeout=REQUEST_TIMEOUT,
                headers={"User-Agent": "youtube-automation/1.0"},
            )
            response.raise_for_status()
            pages = response.json().get("query", {}).get("pages", {})
            for page in pages.values():
                image_info = (page.get("imageinfo") or [{}])[0]
                url = image_info.get("thumburl") or image_info.get("url")
                if not url or url in seen_urls or not is_valid_url(url):
                    continue
                image_urls.append(url)
                seen_urls.add(url)
        except Exception as exc:  # noqa: BLE001
            print(f"Wikimedia image search failed for '{query}': {exc}")

    return image_urls


def _normalize_image(image_bytes: bytes) -> bytes | None:
    if len(image_bytes) < MIN_DOWNLOAD_SIZE:
        return None

    try:
        with Image.open(BytesIO(image_bytes)) as image:
            image.verify()
        with Image.open(BytesIO(image_bytes)) as image:
            image = ImageOps.exif_transpose(image).convert("RGB")
            image = ImageOps.fit(
                image,
                settings.VIDEO_SIZE,
                method=Image.Resampling.LANCZOS,
                centering=(0.5, 0.5),
            )
            buffer = BytesIO()
            image.save(buffer, format="JPEG", quality=95)
            return buffer.getvalue()
    except Exception:
        return None


def _download_from_urls(image_urls: list[str], start_index: int, limit: int) -> list[Path]:
    image_paths: list[Path] = []

    for url in image_urls:
        if len(image_paths) >= limit:
            break

        try:
            response = requests.get(
                url,
                timeout=REQUEST_TIMEOUT,
                headers={"User-Agent": "youtube-automation/1.0"},
            )
            response.raise_for_status()

            normalized_bytes = _normalize_image(response.content)
            if not normalized_bytes:
                print(f"Skipping unusable image bytes from: {url}")
                continue

            file_path = settings.OUTPUT_DIR / f"scene_{start_index + len(image_paths)}.jpg"
            file_path.write_bytes(normalized_bytes)
            image_paths.append(file_path)
        except Exception as exc:  # noqa: BLE001
            print(f"Image download failed for {url}: {exc}")
            continue

    return image_paths


def _create_cinematic_variant(source_path: Path, destination_path: Path, seed: int) -> Path:
    rng = random.Random(seed)
    with Image.open(source_path) as image:
        image = image.convert("RGB")
        zoom = rng.uniform(1.04, 1.14)
        crop_width = int(image.width / zoom)
        crop_height = int(image.height / zoom)
        max_left = max(image.width - crop_width, 1)
        max_top = max(image.height - crop_height, 1)
        left = rng.randint(0, max_left - 1)
        top = rng.randint(0, max_top - 1)
        image = image.crop((left, top, left + crop_width, top + crop_height))
        image = ImageOps.fit(
            image,
            settings.VIDEO_SIZE,
            method=Image.Resampling.LANCZOS,
            centering=(0.5, 0.5),
        )
        if rng.random() > 0.6:
            image = ImageOps.mirror(image)
        image = image.filter(ImageFilter.GaussianBlur(radius=rng.uniform(0.0, 0.4)))
        image.save(destination_path, format="JPEG", quality=95)
    return destination_path


def _expand_with_variants(existing_images: list[Path], target_count: int) -> list[Path]:
    expanded_images = list(existing_images)
    next_index = len(expanded_images) + 1

    while expanded_images and len(expanded_images) < target_count:
        source_path = existing_images[(next_index - 1) % len(existing_images)]
        destination_path = settings.OUTPUT_DIR / f"scene_{next_index}.jpg"
        _create_cinematic_variant(source_path, destination_path, seed=next_index * 97)
        expanded_images.append(destination_path)
        next_index += 1

    return expanded_images


def generate_images(topic: str | StoryPackage) -> list[Path]:
    _prepare_output_dir()

    resolved_topic, subtitle_lines = _extract_context(topic)
    print(f"Fetching images for {resolved_topic}")

    image_paths: list[Path] = []
    ddg_queries = _build_queries(resolved_topic)
    wikimedia_queries = _build_wikimedia_queries(resolved_topic)

    initial_urls = _fetch_image_urls(ddg_queries)
    if not initial_urls:
        print("DuckDuckGo returned no usable images, trying Wikimedia Commons...")
        initial_urls = _fetch_wikimedia_urls(wikimedia_queries)
    image_paths.extend(
        _download_from_urls(
            image_urls=initial_urls,
            start_index=1,
            limit=MAX_IMAGES,
        )
    )

    if len(image_paths) < MIN_IMAGES:
        print("Retrying with broader query...")
        extra_query = f"{resolved_topic} dark forest night"
        extra_urls = _fetch_image_urls([extra_query])
        if not extra_urls:
            print("Broader DuckDuckGo query returned no usable images, trying Wikimedia Commons...")
            extra_urls = _fetch_wikimedia_urls(wikimedia_queries)
        image_paths.extend(
            _download_from_urls(
                image_urls=extra_urls,
                start_index=len(image_paths) + 1,
                limit=MIN_IMAGES - len(image_paths),
            )
        )

    if len(image_paths) < MIN_IMAGES and image_paths:
        print("Not enough real images, creating cinematic variants from downloaded images...")
        image_paths = _expand_with_variants(image_paths, MIN_IMAGES)

    while len(image_paths) < MIN_IMAGES:
        output_path = settings.OUTPUT_DIR / f"scene_{len(image_paths) + 1}.jpg"
        fallback_line = subtitle_lines[len(image_paths) % len(subtitle_lines)]
        image_paths.append(
            _render_topic_fallback(
                output_path,
                resolved_topic,
                fallback_line,
                len(image_paths) + 1,
            )
        )

    random.shuffle(image_paths)
    print(f"Downloaded {len(image_paths)} images")
    return image_paths[:MAX_IMAGES]
