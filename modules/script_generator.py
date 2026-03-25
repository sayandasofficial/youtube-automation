from __future__ import annotations

# TODO: Migrate from google.generativeai to google.genai (deprecated)

import os
import random
from dataclasses import dataclass

import google.generativeai as genai
from dotenv import load_dotenv

from config import settings

load_dotenv()


@dataclass(frozen=True)
class StoryPackage:
    creature: str
    prompt_name: str
    full_script: str
    subtitle_lines: list[str]
    scene_prompts: list[str]


def _candidate_model_names() -> list[str]:
    configured_model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash").strip()
    candidate_models: list[str] = []

    try:
        for model in genai.list_models():
            supported_methods = getattr(model, "supported_generation_methods", []) or []
            if "generateContent" not in supported_methods:
                continue
            model_name = getattr(model, "name", "").replace("models/", "")
            if "flash" not in model_name:
                continue
            if model_name and model_name not in candidate_models:
                candidate_models.append(model_name)
    except Exception as exc:  # noqa: BLE001
        print(f"Gemini model discovery failed: {exc}")

    prioritized_models = [
        configured_model,
        "gemini-2.0-flash",
        "gemini-2.0-flash-001",
        "gemini-2.0-flash-lite",
        "gemini-2.0-flash-lite-001",
        *candidate_models,
    ]

    unique_models: list[str] = []
    for model_name in prioritized_models:
        if model_name and model_name not in unique_models:
            unique_models.append(model_name)
    return unique_models


def _generate_gemini_text(prompt: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not set")

    genai.configure(api_key=api_key)
    last_error: Exception | None = None
    error_messages: list[str] = []

    for model_name in _candidate_model_names():
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt)
            response_text = getattr(response, "text", "") or ""
            if response_text.strip():
                return response_text
            raise ValueError(f"{model_name} returned an empty response")
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            error_messages.append(f"{model_name}: {exc}")

    if last_error is not None:
        raise ValueError(" | ".join(error_messages))
    raise ValueError("No Gemini model could generate a usable response")


def _build_scene_prompts(
    prompt_name: str,
    origin: str,
    habitat: str,
    first_sign: str,
    appearance: str,
    danger: str,
    twist: str,
    scene_count: int,
) -> list[str]:
    prompt_pool = [
        f"{prompt_name} legend in {origin}, eerie {habitat}, midnight fog, cinematic shadows, empty frame, {settings.IMAGE_STYLE_SUFFIX}",
        f"first sign of {prompt_name}, {first_sign}, dark forest trail, suspense, ultra detailed, {settings.IMAGE_STYLE_SUFFIX}",
        f"{prompt_name} reveal, {appearance}, staring from darkness, hyper realistic vertical composition, {settings.IMAGE_STYLE_SUFFIX}",
        f"terrified witness running from {prompt_name}, visualizing: {danger}, moonlit environment, intense horror, {settings.IMAGE_STYLE_SUFFIX}",
        f"aftermath scene, abandoned clue, ominous silence, twist: {twist}, atmospheric dread, {settings.IMAGE_STYLE_SUFFIX}",
        f"final warning scene, silhouette of {prompt_name} behind a human figure, nightmare realism, {settings.IMAGE_STYLE_SUFFIX}",
    ]
    return prompt_pool[:scene_count]


def _clean_script_lines(script_text: str) -> list[str]:
    cleaned_lines = []
    for raw_line in script_text.splitlines():
        line = " ".join(raw_line.strip().split())
        if not line:
            continue
        line = line.lstrip("-*#0123456789. ").strip()
        if line.lower().startswith(("rules:", "style:")):
            continue
        if line.startswith(("`", '"')) and line.endswith(("`", '"')) and len(line) > 1:
            line = line[1:-1].strip()
        if line.startswith("*") and line.endswith("*") and len(line) > 1:
            line = line[1:-1].strip()
        line = line.replace("•", "").replace("*", "").replace("_", "").strip()
        if line:
            cleaned_lines.append(line)
    return cleaned_lines


def _build_template_story_package(
    creature: dict[str, str],
    scene_count: int,
) -> StoryPackage:
    habitat = random.choice(settings.HABITATS)
    first_sign = random.choice(settings.FIRST_SIGNS)
    appearance = random.choice(settings.APPEARANCE_TRAITS)
    danger = random.choice(settings.DANGERS)
    aftermath = random.choice(settings.AFTERMATHS)
    twist = random.choice(settings.TWISTS)
    warning = random.choice(settings.WARNINGS)
    opening = random.choice(settings.OPENINGS).format(creature=creature["name"])
    ending = random.choice(settings.ENDINGS)

    subtitle_lines = [
        opening,
        f"कहते हैं, {creature['origin']} की पुरानी कहानियों में इसका जिक्र डर के साथ होता है।",
        f"ये अक्सर {habitat} के आसपास महसूस होता है।",
        f"सबसे पहले सुनाई देती है {first_sign}।",
        f"फिर अंधेरे में दिखता है {appearance}।",
        f"लोग मानते हैं कि {danger}।",
        f"जो इसके पीछे गया, उसे बस {aftermath} मिला।",
        f"कुछ गवाहों ने कहा, उनकी सांस अचानक बर्फ जैसी ठंडी हो गई।",
        f"सबसे खतरनाक बात ये है कि {twist}।",
        f"अगर कभी {warning}, तो वहीं रुक जाना।",
        ending,
    ]

    scene_prompts = _build_scene_prompts(
        prompt_name=creature["prompt_name"],
        origin=creature["origin"],
        habitat=habitat,
        first_sign=first_sign,
        appearance=appearance,
        danger=danger,
        twist=twist,
        scene_count=scene_count,
    )

    return StoryPackage(
        creature=creature["name"],
        prompt_name=creature["prompt_name"],
        full_script="\n".join(subtitle_lines),
        subtitle_lines=subtitle_lines,
        scene_prompts=scene_prompts,
    )


def _build_ai_prompt(creature: dict[str, str]) -> str:
    return (
        f"Write a 60 to 90 second Hindi YouTube Shorts script about {creature['name']}.\n\n"
        "Rules:\n"
        "* Strong hook at start\n"
        "* One sentence per line\n"
        "* Structure the script like this:\n"
        "  Hook: 1-2 lines\n"
        "  Story: 2-3 lines\n"
        "  Facts: 2-3 lines\n"
        "  Suspense Build: 2-3 lines\n"
        "  Open Question: 1-2 lines\n"
        "* Include 2-3 real or believable facts such as location, sightings, folklore, or history\n"
        f"* Mention that this legend is associated with {creature['origin']}\n"
        "* Build suspense gradually\n"
        "* Use emotional and cinematic tone\n"
        "* Do not reveal the full truth\n"
        "* End with a question\n\n"
        "Style:\n"
        "* Dark\n"
        "* Mysterious\n"
        "* Fear-inducing\n\n"
        "Use pure spoken Hindi suitable for natural narration and voice-over.\n"
        "Write in simple, fluent Hindi that sounds natural when spoken aloud.\n"
        "Avoid Hinglish, slang in English, headings, and difficult literary wording.\n"
        "Prefer short spoken lines over formal written prose.\n"
        "Make the facts feel grounded, but keep the overall story suspenseful.\n"
        "Return only the script lines, one sentence per line, with no title, labels, bullets, or extra formatting."
    )


def _generate_ai_script(creature: dict[str, str]) -> list[str]:
    response_text = _generate_gemini_text(_build_ai_prompt(creature))
    cleaned_lines = _clean_script_lines(response_text)
    if len(cleaned_lines) < 6:
        raise ValueError("Gemini did not return enough usable script lines")
    return cleaned_lines


def generate_title_and_tags(creature: str) -> tuple[str, list[str]]:
    prompt = (
        f"Create a viral YouTube Shorts title about {creature}.\n"
        "Use Hindi + Hinglish.\n"
        "Add emojis.\n"
        "Also generate 6 hashtags.\n\n"
        "Return exactly in this format:\n"
        "TITLE: <title>\n"
        "HASHTAGS: <space separated hashtags>"
    )

    try:
        response_text = _generate_gemini_text(prompt)
        lines = [line.strip() for line in response_text.splitlines() if line.strip()]
        title = ""
        hashtags: list[str] = []

        for line in lines:
            upper_line = line.upper()
            if upper_line.startswith("TITLE:"):
                title = line.split(":", 1)[1].strip()
            elif upper_line.startswith("HASHTAGS:"):
                hashtags = [
                    tag if tag.startswith("#") else f"#{tag}"
                    for tag in line.split(":", 1)[1].split()
                    if tag.strip()
                ]

        if not title:
            title = lines[0].strip() if lines else ""
        if not hashtags:
            hashtags = [word for word in response_text.split() if word.startswith("#")]

        hashtags = hashtags[:6]
        if not title or len(hashtags) < 3:
            raise ValueError("Gemini returned incomplete title or hashtags")

        return title, hashtags
    except Exception as exc:  # noqa: BLE001
        print(f"Gemini title generation failed: {exc}")
        return f"{creature} Mystery 😱 #shorts", ["#shorts", "#horror", "#mystery"]


def generate_story_package(scene_count: int | None = None) -> StoryPackage:
    chosen_scene_count = scene_count or random.randint(
        settings.MIN_SCENE_COUNT,
        settings.MAX_SCENE_COUNT,
    )
    chosen_scene_count = max(
        settings.MIN_SCENE_COUNT,
        min(settings.MAX_SCENE_COUNT, chosen_scene_count),
    )

    creature = random.choice(settings.CREATURES)
    fallback_package = _build_template_story_package(creature, chosen_scene_count)

    try:
        subtitle_lines = _generate_ai_script(creature)
        return StoryPackage(
            creature=creature["name"],
            prompt_name=creature["prompt_name"],
            full_script="\n".join(subtitle_lines),
            subtitle_lines=subtitle_lines,
            scene_prompts=fallback_package.scene_prompts,
        )
    except Exception as exc:  # noqa: BLE001
        print(f"Gemini script generation failed: {exc}")
        return fallback_package
