"""Character Agent — character extraction, sheet management, and consistency.

Responsible for:
- Extracting character descriptions from story beats
- Building and maintaining character sheets
- Injecting character context into image generation prompts
"""

import json
import logging
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)


CHARACTER_EXTRACTION_PROMPT = """You are DreamFrame's Character Agent — an expert at visual character design.

Analyze the following story beats and extract EVERY character mentioned.
For each character, create a detailed visual description that an AI image
generator can use to draw them CONSISTENTLY across multiple panels.

Return JSON:
{{
  "characters": [
    {{
      "name": "Character name or descriptor (e.g. 'The Detective', 'Maya')",
      "age_range": "approximate age (e.g. 'mid-30s', 'elderly', 'young child')",
      "gender": "visual gender presentation",
      "build": "body type (e.g. 'tall and lean', 'muscular', 'petite')",
      "hair": "hair style, length, and color",
      "face": "key facial features (e.g. 'sharp jawline, tired eyes, stubble')",
      "clothing": "detailed outfit description",
      "distinguishing": "unique features (scars, tattoos, accessories, glasses, etc.)",
      "color_palette": "dominant colors associated with this character"
    }}
  ]
}}

Be EXTREMELY specific. The goal is that if you give this description to
10 different artists, they would all draw roughly the same person.
"""


class CharacterSheet:
    """Maintains and evolves character descriptions across a story session."""

    def __init__(self):
        self._characters: dict[str, dict] = {}
        self._generation_count: int = 0

    @property
    def is_empty(self) -> bool:
        return len(self._characters) == 0

    def add_characters(self, characters: list[dict]) -> None:
        """Merge new character data into the sheet."""
        for char in characters:
            name = char.get("name", "Unknown")
            if name in self._characters:
                # Merge — keep existing details, add new ones
                existing = self._characters[name]
                for key, val in char.items():
                    if val and (key not in existing or not existing[key]):
                        existing[key] = val
            else:
                self._characters[name] = char
        self._generation_count += 1

    def get_prompt_injection(self) -> str:
        """Format the character sheet for injection into image generation prompts."""
        if self.is_empty:
            return ""

        lines = [
            "## CHARACTER CONSISTENCY — CRITICAL",
            "You MUST draw these characters EXACTLY as described. ",
            "Do NOT change their appearance between panels.\n",
        ]

        for name, details in self._characters.items():
            lines.append(f"### {name}")
            for key, val in details.items():
                if key != "name" and val:
                    label = key.replace("_", " ").title()
                    lines.append(f"- {label}: {val}")
            lines.append("")

        return "\n".join(lines)

    def to_dict(self) -> dict:
        return {
            "characters": list(self._characters.values()),
            "generation_count": self._generation_count,
        }

    def get_context_summary(self) -> str:
        """Get a brief summary for story context."""
        if self.is_empty:
            return "No established characters yet."
        names = list(self._characters.keys())
        return f"Established characters: {', '.join(names)}"


async def extract_characters(
    client: genai.Client,
    story_beats: list[dict],
) -> list[dict]:
    """Extract detailed character descriptions from story beats."""
    beats_text = "\n".join(
        f"Panel {b.get('panel', '?')}: {b.get('caption', '')} "
        f"Scene: {b.get('scene_description', '')} "
        f"Dialogue: {b.get('dialogue', 'none')}"
        for b in story_beats
    )

    response = await client.aio.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"Extract characters from these story beats:\n\n{beats_text}",
        config=types.GenerateContentConfig(
            system_instruction=CHARACTER_EXTRACTION_PROMPT,
            response_mime_type="application/json",
            temperature=0.4,
            max_output_tokens=2048,
        ),
    )

    text = response.text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()

    try:
        data = json.loads(text)
        return data.get("characters", [])
    except json.JSONDecodeError:
        logger.error("Character extraction returned invalid JSON: %s", text[:200])
        return []
