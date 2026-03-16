"""Panel Agent — image generation, regeneration, and refinement.

Responsible for:
- Generating individual panel images with character context
- Regenerating panels with different interpretations
- Refining existing panels with text instructions
- Camera angle control
"""

import base64
import logging
from google import genai
from google.genai import types

from prompts import STYLE_PRESETS

logger = logging.getLogger(__name__)

CAMERA_PROMPTS = {
    "establishing": "wide establishing shot showing the full scene and environment",
    "close-up": "extreme close-up on the character's face showing emotion and detail",
    "wide": "panoramic wide shot capturing the full landscape or environment",
    "over-shoulder": "over-the-shoulder shot from behind one character looking at another",
    "birds-eye": "bird's eye view looking straight down at the scene from above",
    "low-angle": "dramatic low angle shot looking up at the character, making them appear powerful",
    "dutch-angle": "tilted Dutch angle creating tension and unease",
}


def _build_panel_prompt(
    beat: dict,
    style_key: str,
    character_injection: str = "",
    camera_override: str | None = None,
) -> str:
    """Build the prompt for a single panel generation."""
    style = STYLE_PRESETS.get(style_key, STYLE_PRESETS["noir"])
    camera = camera_override or beat.get("camera", "standard")
    camera_desc = CAMERA_PROMPTS.get(camera, "standard composition")

    prompt_parts = [
        f"Generate a SINGLE graphic novel panel image.",
        f"\nArt style: {style['visual']}",
        f"Mood: {style['mood']}",
        f"\nScene: {beat.get('scene_description', beat.get('caption', ''))}",
        f"\nCamera angle: {camera_desc}",
        f"\nPanel type: {beat.get('type', 'standard')}",
    ]

    if beat.get("dialogue"):
        prompt_parts.append(
            f"\nCharacter is saying: \"{beat['dialogue']}\" "
            f"— show appropriate facial expression and body language."
        )

    if character_injection:
        prompt_parts.append(f"\n{character_injection}")

    prompt_parts.extend([
        "\nIMPORTANT RULES:",
        "- Generate ONE image only — a single comic panel.",
        "- Do NOT include panel borders, speech bubbles, or text in the image.",
        "- The image must match the specified art style EXACTLY.",
        "- Fill the entire image with the scene — no empty borders.",
    ])

    return "\n".join(prompt_parts)


async def generate_panel(
    client: genai.Client,
    beat: dict,
    style_key: str,
    character_injection: str = "",
    camera_override: str | None = None,
) -> dict:
    """Generate a single panel image from a story beat.

    Returns: {"panel": N, "image_base64": "data:image/png;base64,...", "caption": "...", ...}
    """
    prompt = _build_panel_prompt(beat, style_key, character_injection, camera_override)

    response = await client.aio.models.generate_content(
        model="gemini-3-pro-image-preview",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_modalities=["IMAGE"],
            temperature=0.8,
            max_output_tokens=4096,
        ),
    )

    image_b64 = None
    for part in response.candidates[0].content.parts:
        if part.inline_data is not None:
            raw = base64.b64encode(part.inline_data.data).decode("utf-8")
            mime = part.inline_data.mime_type or "image/png"
            image_b64 = f"data:{mime};base64,{raw}"
            break

    if not image_b64:
        logger.error("Panel Agent: no image generated for panel %s", beat.get("panel"))

    return {
        "panel": beat.get("panel", 1),
        "type": beat.get("type", "standard"),
        "caption": beat.get("caption", ""),
        "dialogue": beat.get("dialogue"),
        "image_base64": image_b64,
        "scene_description": beat.get("scene_description", ""),
    }


async def regenerate_panel(
    client: genai.Client,
    beat: dict,
    style_key: str,
    character_injection: str = "",
    camera: str | None = None,
) -> dict:
    """Regenerate a panel with the same story beat but a new interpretation."""
    # Same as generate but with higher temperature for variation
    prompt = _build_panel_prompt(beat, style_key, character_injection, camera)
    prompt += "\n\nGenerate a DIFFERENT interpretation of this scene than before."

    response = await client.aio.models.generate_content(
        model="gemini-3-pro-image-preview",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_modalities=["IMAGE"],
            temperature=1.0,
            max_output_tokens=4096,
        ),
    )

    image_b64 = None
    for part in response.candidates[0].content.parts:
        if part.inline_data is not None:
            raw = base64.b64encode(part.inline_data.data).decode("utf-8")
            mime = part.inline_data.mime_type or "image/png"
            image_b64 = f"data:{mime};base64,{raw}"
            break

    return {
        "panel": beat.get("panel", 1),
        "type": beat.get("type", "standard"),
        "caption": beat.get("caption", ""),
        "dialogue": beat.get("dialogue"),
        "image_base64": image_b64,
    }


async def refine_panel(
    client: genai.Client,
    current_image_b64: str,
    instruction: str,
    style_key: str,
) -> dict | None:
    """Refine an existing panel image using a text instruction.

    Uses Gemini's image editing capability: sends current image + edit instruction.
    """
    style = STYLE_PRESETS.get(style_key, STYLE_PRESETS["noir"])

    # Strip the data URL prefix to get raw base64
    raw_b64 = current_image_b64
    if "base64," in raw_b64:
        raw_b64 = raw_b64.split("base64,")[1]

    image_bytes = base64.b64decode(raw_b64)

    try:
        response = await client.aio.models.generate_content(
            model="gemini-3-pro-image-preview",
            contents=[
                types.Part.from_bytes(data=image_bytes, mime_type="image/png"),
                types.Part.from_text(
                    f"Edit this graphic novel panel: {instruction}. "
                    f"Maintain the {style['visual']} art style. "
                    f"Keep the same characters and composition, only modify as instructed."
                ),
            ],
            config=types.GenerateContentConfig(
                response_modalities=["IMAGE"],
                temperature=0.6,
                max_output_tokens=4096,
            ),
        )

        for part in response.candidates[0].content.parts:
            if part.inline_data is not None:
                raw = base64.b64encode(part.inline_data.data).decode("utf-8")
                mime = part.inline_data.mime_type or "image/png"
                return {"image_base64": f"data:{mime};base64,{raw}"}

    except Exception as exc:
        logger.exception("Panel refinement failed: %s", exc)

    return None
