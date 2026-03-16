"""Style Agent — art style management and mood detection.

Responsible for:
- Managing art style prompts and consistency
- Detecting story mood for UI theming
- Providing mood data to frontend for adaptive UI
"""

import json
import logging
from google import genai
from google.genai import types

from prompts import STYLE_PRESETS

logger = logging.getLogger(__name__)

# Mood-to-CSS mapping for the frontend
MOOD_THEMES = {
    "dark": {"hue": "220", "saturation": "25%", "accent": "hsl(220,40%,45%)", "shadow": "0.9"},
    "mysterious": {"hue": "260", "saturation": "30%", "accent": "hsl(260,50%,50%)", "shadow": "0.85"},
    "tense": {"hue": "0", "saturation": "20%", "accent": "hsl(0,50%,45%)", "shadow": "0.9"},
    "epic": {"hue": "35", "saturation": "40%", "accent": "hsl(35,60%,50%)", "shadow": "0.7"},
    "romantic": {"hue": "330", "saturation": "35%", "accent": "hsl(330,50%,55%)", "shadow": "0.6"},
    "melancholic": {"hue": "210", "saturation": "15%", "accent": "hsl(210,30%,45%)", "shadow": "0.85"},
    "whimsical": {"hue": "170", "saturation": "40%", "accent": "hsl(170,50%,50%)", "shadow": "0.5"},
    "action": {"hue": "15", "saturation": "50%", "accent": "hsl(15,70%,50%)", "shadow": "0.75"},
}


def get_mood_theme(mood: str) -> dict:
    """Return CSS theme variables for a given mood."""
    return MOOD_THEMES.get(mood, MOOD_THEMES["mysterious"])


def get_style_config(style_key: str) -> dict:
    """Return the full style configuration for a given style key."""
    return STYLE_PRESETS.get(style_key, STYLE_PRESETS["noir"])


async def detect_mood(
    client: genai.Client,
    story_text: str,
) -> str:
    """Detect the dominant mood of a story for UI theming.

    Returns one of: dark, whimsical, tense, epic, romantic, melancholic, action, mysterious
    """
    try:
        response = await client.aio.models.generate_content(
            model="gemini-2.5-flash",
            contents=(
                f"Classify the dominant mood of this story in ONE WORD.\n\n"
                f'Story: "{story_text}"\n\n'
                f"Choose exactly one: dark, whimsical, tense, epic, romantic, "
                f"melancholic, action, mysterious.\n\n"
                f"Reply with ONLY the mood word, nothing else."
            ),
            config=types.GenerateContentConfig(
                temperature=0.2,
                max_output_tokens=10,
            ),
        )
        text = response.text or ""
        mood = text.strip().lower().rstrip(".")
        if mood in MOOD_THEMES:
            return mood
    except Exception as exc:
        logger.warning("Mood detection failed: %s", exc)

    return "mysterious"


def get_ambient_sound(scene_description: str) -> str:
    """Map a scene description to an ambient sound category.

    Returns one of: rain, wind, crowd, silence, action, forest, city, ocean
    """
    desc = scene_description.lower()

    if any(w in desc for w in ["rain", "storm", "puddle", "umbrella", "wet"]):
        return "rain"
    if any(w in desc for w in ["wind", "cliff", "desert", "mountain", "rooftop"]):
        return "wind"
    if any(w in desc for w in ["crowd", "market", "bar", "tavern", "café", "restaurant"]):
        return "crowd"
    if any(w in desc for w in ["forest", "tree", "jungle", "garden", "park"]):
        return "forest"
    if any(w in desc for w in ["city", "street", "alley", "neon", "traffic", "urban"]):
        return "city"
    if any(w in desc for w in ["ocean", "sea", "beach", "wave", "ship", "boat"]):
        return "ocean"
    if any(w in desc for w in ["fight", "battle", "explosion", "chase", "combat"]):
        return "action"

    return "silence"
