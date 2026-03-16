"""Story Agent — narrative planning, story beats, and branching options.

Responsible for:
- Breaking user prompts into panel-worthy story beats
- Generating branching continuation options
- Maintaining narrative context across pages
"""

import json
import logging
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)


STORY_PLANNING_PROMPT = """You are DreamFrame's Story Agent — a master narrative planner.

Your job: take a user's story idea and break it into exactly {num_panels} panel-worthy story beats
for a graphic novel page.

## OUTPUT FORMAT — JSON ONLY
Return a JSON object with this structure:
{{
  "title": "Story title (short, evocative)",
  "mood": "one of: dark, whimsical, tense, epic, romantic, melancholic, action, mysterious",
  "beats": [
    {{
      "panel": {start_panel},
      "type": "hero|standard|wide|action",
      "caption": "Third-person narrative caption (1-2 sentences)",
      "dialogue": "Character dialogue or null",
      "scene_description": "Detailed visual description of what to draw",
      "camera": "establishing|close-up|wide|over-shoulder|birds-eye|low-angle"
    }}
  ],
  "characters": [
    {{
      "name": "Character name or descriptor",
      "appearance": "Detailed physical description: hair, build, clothing, distinguishing features"
    }}
  ]
}}

## RULES
- Panel {start_panel} MUST be type "hero" with camera "establishing"
- The final panel should end on a cliffhanger or emotional beat
- Build tension across panels — each beat advances the story
- Extract ALL characters mentioned and describe their appearance in detail
- Captions should be in third-person limited or omniscient voice
- Dialogue should be natural and character-appropriate
- Scene descriptions must be detailed enough to generate consistent images
- BE SURE TO COUNT YOUR PANELS STARTING FROM {start_panel}. This is critical so we don't overwrite existing panels.
"""

BRANCHING_PROMPT = """Based on this story so far, generate exactly 3 possible story continuations.

Story context:
{context}

Return JSON:
{{
  "branches": [
    {{
      "id": 1,
      "title": "Short title (5-8 words)",
      "description": "2-3 sentence description of where this branch goes",
      "mood": "dark|whimsical|tense|epic|romantic|melancholic|action|mysterious",
      "hook": "One-line dramatic hook to entice the reader"
    }}
  ]
}}

RULES:
- Each branch should take the story in a meaningfully different direction
- Include variety: one safe choice, one risky choice, one unexpected twist
- Hooks should be compelling and specific, not generic
"""


async def plan_story_beats(
    client: genai.Client,
    prompt: str,
    style: str,
    num_panels: int = 4,
    start_panel: int = 1,
    character_sheet: str | None = None,
    previous_context: str | None = None,
) -> dict:
    """Break a user prompt into structured story beats for panel generation.

    Returns a dict with title, mood, beats[], and characters[].
    """
    system = STORY_PLANNING_PROMPT.format(num_panels=num_panels, start_panel=start_panel)

    user_msg = f'Create {num_panels} story beats for this narrative:\n\n"{prompt}"'

    if character_sheet:
        user_msg += (
            f"\n\nIMPORTANT — Maintain these existing characters:\n{character_sheet}"
        )

    if previous_context:
        user_msg += f"\n\nPrevious story context:\n{previous_context}"

    user_msg += f"\n\nArt style: {style}. Tailor scene descriptions to match."

    response = await client.aio.models.generate_content(
        model="gemini-2.5-flash",
        contents=user_msg,
        config=types.GenerateContentConfig(
            system_instruction=system,
            response_mime_type="application/json",
            temperature=0.9,
            max_output_tokens=4096,
        ),
    )

    text = response.text.strip()
    # Strip markdown code fences if present
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        logger.error("Story Agent returned invalid JSON: %s", text[:200])
        # Fallback: single beat using raw prompt
        return {
            "title": prompt[:60],
            "mood": "mysterious",
            "beats": [
                {
                    "panel": start_panel + i,
                    "type": "hero" if i == 0 else "standard",
                    "caption": prompt if i == 0 else "The story continues...",
                    "dialogue": None,
                    "scene_description": prompt,
                    "camera": "establishing" if i == 0 else "standard",
                }
                for i in range(num_panels)
            ],
            "characters": [],
        }


IMAGE_STORY_PROMPT = """You are DreamFrame's Story Agent.
Analyze the provided image. Use it as the FIRST PANEL (the "hero" establishing shot) of a {num_panels}-panel graphic novel page.
Then, invent the REST of the story spanning the remaining {num_panels_minus_1} panels.

## OUTPUT FORMAT — JSON ONLY
Return a JSON object:
{{
  "title": "Story title",
  "mood": "one of: dark, whimsical, tense, epic, romantic, melancholic, action, mysterious",
  "beats": [
    {{
      "panel": 1,
      "type": "hero",
      "caption": "Caption describing the uploaded image scene",
      "dialogue": null,
      "scene_description": "Detailed visual description of the uploaded image",
      "camera": "establishing"
    }},
    // ... panels 2 through N continuing the story ...
  ],
  "characters": [
    {{
      "name": "Main character from the image",
      "appearance": "Extract the character's exact physical appearance from the image"
    }}
  ]
}}
"""

async def plan_story_beats_from_image(
    client: genai.Client,
    image_b64: str,
    prompt: str | None,
    style: str,
    num_panels: int = 4,
) -> dict:
    """Analyze an uploaded image and build a story around it."""
    import base64
    system = IMAGE_STORY_PROMPT.format(
        num_panels=num_panels, num_panels_minus_1=num_panels - 1
    )

    user_msg = "Analyze this image and build a story around it."
    if prompt:
        user_msg += f'\n\nThe user provided this narrative direction: "{prompt}"'
    user_msg += f"\n\nThe art style is: {style}."

    raw_b64 = image_b64.split("base64,")[1] if "base64," in image_b64 else image_b64
    image_bytes = base64.b64decode(raw_b64)

    response = await client.aio.models.generate_content(
        model="gemini-2.5-flash",
        contents=[
            types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg"),
            types.Part.from_text(user_msg),
        ],
        config=types.GenerateContentConfig(
            system_instruction=system,
            response_mime_type="application/json",
            temperature=0.8,
            max_output_tokens=4096,
        ),
    )

    text = response.text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        logger.error("Story Agent returned invalid JSON for image beat: %s", text[:200])
        return {
            "title": "A Visual Story",
            "mood": "mysterious",
            "beats": [
                {
                    "panel": 1,
                    "type": "hero",
                    "caption": "The journey begins.",
                    "dialogue": None,
                    "scene_description": "A mysterious scene.",
                    "camera": "establishing",
                }
            ],
            "characters": [],
        }


async def generate_branch_options(
    client: genai.Client,
    story_context: str,
) -> dict:
    """Generate 3 branching story continuation options."""
    user_msg = BRANCHING_PROMPT.format(context=story_context)

    response = await client.aio.models.generate_content(
        model="gemini-2.5-flash",
        contents=user_msg,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=1.0,
            max_output_tokens=2048,
        ),
    )

    text = response.text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        logger.error("Branch generation failed: %s", text[:200])
        return {
            "branches": [
                {
                    "id": 1,
                    "title": "Continue the journey",
                    "description": "The story picks up where it left off.",
                    "mood": "mysterious",
                    "hook": "But what awaits around the corner?",
                },
            ]
        }
