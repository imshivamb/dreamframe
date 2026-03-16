"""Core Gemini integration for interleaved text + image generation."""

import base64
import json
import logging
import os
from typing import AsyncGenerator

from google import genai
from google.genai import types

from prompts import (
    STYLE_PRESETS,
    build_continuation_prompt,
    build_generation_prompt,
    get_system_prompt,
)

logger = logging.getLogger(__name__)


def _get_client() -> genai.Client:
    """Create a GenAI client using the API key from environment."""
    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GOOGLE_API_KEY or GEMINI_API_KEY environment variable is required."
        )
    return genai.Client(api_key=api_key)


async def generate_novel_stream(
    prompt: str,
    style: str = "noir",
    num_panels: int = 4,
    continue_story: bool = False,
    previous_summary: str | None = None,
) -> AsyncGenerator[dict, None]:
    """Stream graphic novel panels from Gemini as interleaved text + images.

    Yields dictionaries with the following event types:
      - {"event": "title", "data": {"title": "..."}}
      - {"event": "panel", "data": {"panel": N, "type": "...", "image_base64": "..."}}
      - {"event": "caption", "data": {"panel": N, "caption": "...", "dialogue": "..."}}
      - {"event": "complete", "data": {"total_panels": N}}
      - {"event": "error", "data": {"message": "..."}}
    """
    client = _get_client()

    system_prompt = get_system_prompt(style)
    if continue_story and previous_summary:
        user_prompt = build_continuation_prompt(
            prompt, previous_summary, style, num_panels
        )
    else:
        user_prompt = build_generation_prompt(prompt, style, num_panels)

    # Yield a title event first
    style_label = STYLE_PRESETS.get(style, STYLE_PRESETS["noir"])["label"]
    yield {
        "event": "title",
        "data": {"title": prompt[:80], "style": style_label},
    }

    try:
        response = await client.aio.models.generate_content(
            model="gemini-3-pro-image-preview",
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                response_modalities=["TEXT", "IMAGE"],
                temperature=0.8,
                max_output_tokens=8192,
            ),
        )

        panel_count = 0

        for part in response.candidates[0].content.parts:
            if part.inline_data is not None:
                # IMAGE part ─ encode as base64 for the frontend
                panel_count += 1
                image_b64 = base64.b64encode(part.inline_data.data).decode("utf-8")
                mime = part.inline_data.mime_type or "image/png"
                yield {
                    "event": "panel",
                    "data": {
                        "panel": panel_count,
                        "image_base64": f"data:{mime};base64,{image_b64}",
                    },
                }
            elif part.text:
                # TEXT part ─ try to parse as panel JSON, fall back to raw text
                text = part.text.strip()
                try:
                    panel_data = json.loads(text)
                    yield {
                        "event": "caption",
                        "data": {
                            "panel": panel_data.get("panel", panel_count),
                            "type": panel_data.get("type", "standard"),
                            "caption": panel_data.get("caption", ""),
                            "dialogue": panel_data.get("dialogue"),
                            "description": panel_data.get("description", ""),
                        },
                    }
                except json.JSONDecodeError:
                    # Not structured JSON — treat as a narrative caption
                    yield {
                        "event": "caption",
                        "data": {
                            "panel": panel_count + 1,
                            "type": "standard",
                            "caption": text,
                            "dialogue": None,
                        },
                    }

        yield {
            "event": "complete",
            "data": {"total_panels": panel_count},
        }

    except Exception as exc:
        logger.exception("Gemini generation failed")
        yield {
            "event": "error",
            "data": {"message": str(exc)},
        }
