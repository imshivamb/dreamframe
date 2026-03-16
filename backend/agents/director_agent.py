"""Director Agent — root orchestrator for the DreamFrame agentic pipeline.

Orchestrates:
  Story Agent → Character Agent → Panel Agent → Style Agent → Narrator Agent

The Director manages the session state and routes tasks to sub-agents,
streaming results back via SSE as they complete.
"""

import json
import logging
import os
from typing import AsyncGenerator

from google import genai

from agents.story_agent import plan_story_beats, plan_story_beats_from_image, generate_branch_options
from agents.character_agent import CharacterSheet, extract_characters
from agents.panel_agent import generate_panel, regenerate_panel, refine_panel
from agents.style_agent import detect_mood, get_mood_theme, get_ambient_sound
from agents.narrator_agent import narrate_panels_streamed
from prompts import STYLE_PRESETS

logger = logging.getLogger(__name__)


def _get_client() -> genai.Client:
    """Create a GenAI client from environment."""
    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GOOGLE_API_KEY or GEMINI_API_KEY is required.")
    return genai.Client(api_key=api_key)


class StorySession:
    """Maintains state across a multi-page story generation session."""

    def __init__(self):
        self.character_sheet = CharacterSheet()
        self.pages: list[dict] = []
        self.title: str = ""
        self.style: str = "noir"
        self.mood: str = "mysterious"
        self.context_summary: str = ""

    def add_page(self, page_data: dict) -> None:
        self.pages.append(page_data)
        # Build running context summary
        captions = [
            b.get("caption", "")
            for b in page_data.get("beats", [])
            if b.get("caption")
        ]
        self.context_summary += " ".join(captions) + " "

    def get_full_context(self) -> str:
        return (
            f"Title: {self.title}\n"
            f"Style: {self.style}\n"
            f"Mood: {self.mood}\n"
            f"Characters: {self.character_sheet.get_context_summary()}\n"
            f"Story so far: {self.context_summary[:2000]}"
        )


# In-memory session store (keyed by session_id or simple counter)
_sessions: dict[str, StorySession] = {}


def get_or_create_session(session_id: str | None = None) -> tuple[str, StorySession]:
    """Get an existing session or create a new one."""
    if session_id and session_id in _sessions:
        return session_id, _sessions[session_id]
    import uuid
    new_id = str(uuid.uuid4())[:8]
    session = StorySession()
    _sessions[new_id] = session
    return new_id, session


async def orchestrate_generation(
    prompt: str,
    style: str = "noir",
    num_panels: int = 4,
    session_id: str | None = None,
    continue_story: bool = False,
) -> AsyncGenerator[dict, None]:
    """Full agentic pipeline: Story → Character → Panel (×N) → Style → Narrator.

    Yields SSE events as each step completes:
      {"event": "session",    "data": {"session_id": "..."}}
      {"event": "planning",   "data": {"status": "Story Agent is planning..."}}
      {"event": "title",      "data": {"title": "...", "style": "...", "mood": "..."}}
      {"event": "mood",       "data": {"mood": "...", "theme": {...}}}
      {"event": "characters", "data": {"characters": [...]}}
      {"event": "caption",    "data": {"panel": N, "caption": "...", ...}}
      {"event": "panel",      "data": {"panel": N, "image_base64": "...", ...}}
      {"event": "audio",      "data": {"type": "audio_chunk", ...}}
      {"event": "complete",   "data": {"total_panels": N, "session_id": "..."}}
      {"event": "error",      "data": {"message": "..."}}
    """
    client = _get_client()
    sid, session = get_or_create_session(session_id)
    session.style = style

    yield {"event": "session", "data": {"session_id": sid}}

    try:
        # ─── Step 1: Story Agent — plan narrative beats ─────────────────
        yield {
            "event": "planning",
            "data": {"status": "Story Agent is crafting your narrative..."},
        }

        character_context = (
            session.character_sheet.get_prompt_injection()
            if not session.character_sheet.is_empty
            else None
        )
        previous_context = session.context_summary if continue_story else None

        start_panel = 1
        if continue_story and session.pages:
            start_panel = sum(len(page.get("beats", [])) for page in session.pages) + 1

        story = await plan_story_beats(
            client=client,
            prompt=prompt,
            style=style,
            num_panels=num_panels,
            start_panel=start_panel,
            character_sheet=character_context,
            previous_context=previous_context,
        )

        session.title = story.get("title", prompt[:60])
        session.mood = story.get("mood", "mysterious")
        beats = story.get("beats", [])

        # ─── Step 2: Character Agent — extract & track characters ───────
        yield {
            "event": "planning",
            "data": {"status": "Character Agent is building visual profiles..."},
        }

        # Use characters from Story Agent first
        story_chars = story.get("characters", [])
        if story_chars:
            session.character_sheet.add_characters(story_chars)

        # If this is the first page, do deep character extraction
        if len(session.pages) == 0 and beats:
            extracted = await extract_characters(client, beats)
            if extracted:
                session.character_sheet.add_characters(extracted)

        # ─── Step 3: Style Agent — detect mood ─────────────────────────
        mood = await detect_mood(client, prompt)
        session.mood = mood
        mood_theme = get_mood_theme(mood)

        yield {
            "event": "title",
            "data": {
                "title": session.title,
                "style": STYLE_PRESETS.get(style, STYLE_PRESETS["noir"])["label"],
                "mood": mood,
            },
        }
        yield {"event": "mood", "data": {"mood": mood, "theme": mood_theme}}

        if not session.character_sheet.is_empty:
            yield {
                "event": "characters",
                "data": session.character_sheet.to_dict(),
            }

        # ─── Step 4: Panel Agent — generate each panel ──────────────────
        character_injection = session.character_sheet.get_prompt_injection()
        generated_panels = []

        for beat in beats:
            # Send caption first
            yield {
                "event": "caption",
                "data": {
                    "panel": beat.get("panel", 1),
                    "type": beat.get("type", "standard"),
                    "caption": beat.get("caption", ""),
                    "dialogue": beat.get("dialogue"),
                    "scene_description": beat.get("scene_description", ""),
                    "ambient": get_ambient_sound(
                        beat.get("scene_description", "")
                    ),
                },
            }

            # Generate image
            panel_result = await generate_panel(
                client, beat, style, character_injection
            )

            yield {
                "event": "panel",
                "data": panel_result,
            }

            generated_panels.append({**beat, **panel_result})

        # ─── Step 5: Save page to session ───────────────────────────────
        session.add_page({"beats": beats, "panels": generated_panels})

        # ─── Step 6: Narrator Agent — generate audio (async) ────────────
        yield {
            "event": "narration_start",
            "data": {"status": "Narrator Agent is bringing your story to life..."},
        }

        async for audio_event in narrate_panels_streamed(
            generated_panels, style, mood
        ):
            yield {"event": "audio", "data": audio_event}

        # ─── Complete ───────────────────────────────────────────────────
        yield {
            "event": "complete",
            "data": {
                "total_panels": len(generated_panels),
                "session_id": sid,
                "mood": mood,
            },
        }

    except Exception as exc:
        logger.exception("Director Agent pipeline failed")
        yield {"event": "error", "data": {"message": str(exc)}}


async def orchestrate_generation_from_image(
    image_b64: str,
    prompt: str | None,
    style: str = "noir",
    num_panels: int = 4,
    session_id: str | None = None,
) -> AsyncGenerator[dict, None]:
    """Similar to orchestrate_generation but seeds the story using an uploaded image.
    The uploaded image becomes Panel 1.
    """
    client = _get_client()
    sid, session = get_or_create_session(session_id)
    session.style = style

    yield {"event": "session", "data": {"session_id": sid}}

    try:
        # Step 1: Story Agent builds beats from the image
        yield {
            "event": "planning",
            "data": {"status": "Story Agent is interpreting your image..."},
        }

        story = await plan_story_beats_from_image(
            client, image_b64, prompt, style, num_panels
        )

        session.title = story.get("title", prompt[:60] if prompt else "A Visual Story")
        session.mood = story.get("mood", "mysterious")
        beats = story.get("beats", [])

        # Step 2: Character extraction
        yield {
            "event": "planning",
            "data": {"status": "Character Agent is profiling the subject..."},
        }
        story_chars = story.get("characters", [])
        if story_chars:
            session.character_sheet.add_characters(story_chars)
        
        # Standard mood detection and UI themes
        mood = session.mood
        mood_theme = get_mood_theme(mood)

        yield {
            "event": "title",
            "data": {
                "title": session.title,
                "style": STYLE_PRESETS.get(style, STYLE_PRESETS["noir"])["label"],
                "mood": mood,
            },
        }
        yield {"event": "mood", "data": {"mood": mood, "theme": mood_theme}}

        if not session.character_sheet.is_empty:
            yield {
                "event": "characters",
                "data": session.character_sheet.to_dict(),
            }

        character_injection = session.character_sheet.get_prompt_injection()
        generated_panels = []

        # Ensure image_b64 has standard data URL formatting if not already
        first_panel_b64 = image_b64
        if not first_panel_b64.startswith("data:"):
            first_panel_b64 = f"data:image/jpeg;base64,{first_panel_b64}"

        for i, beat in enumerate(beats):
            yield {
                "event": "caption",
                "data": {
                    "panel": beat.get("panel", i + 1),
                    "type": beat.get("type", "standard"),
                    "caption": beat.get("caption", ""),
                    "dialogue": beat.get("dialogue"),
                    "scene_description": beat.get("scene_description", ""),
                    "ambient": get_ambient_sound(beat.get("scene_description", "")),
                },
            }

            if i == 0:
                # First panel uses the uploaded image
                panel_result = {
                    "panel": 1,
                    "type": "hero",
                    "caption": beat.get("caption", ""),
                    "dialogue": beat.get("dialogue"),
                    "image_base64": first_panel_b64,
                    "scene_description": beat.get("scene_description", ""),
                }
            else:
                # Subsequent panels are generated standardly
                panel_result = await generate_panel(
                    client, beat, style, character_injection
                )

            yield {
                "event": "panel",
                "data": panel_result,
            }
            generated_panels.append({**beat, **panel_result})

        session.add_page({"beats": beats, "panels": generated_panels})

        yield {
            "event": "narration_start",
            "data": {"status": "Narrator Agent is bringing your story to life..."},
        }

        async for audio_event in narrate_panels_streamed(generated_panels, style, mood):
            yield {"event": "audio", "data": audio_event}

        yield {
            "event": "complete",
            "data": {
                "total_panels": len(generated_panels),
                "session_id": sid,
                "mood": mood,
            },
        }

    except Exception as exc:
        logger.exception("Director Agent pipeline failed")
        yield {"event": "error", "data": {"message": str(exc)}}


async def handle_regenerate_panel(
    session_id: str,
    panel_num: int,
    camera: str | None = None,
) -> dict:
    """Regenerate a specific panel using the stored session context."""
    client = _get_client()

    if session_id not in _sessions:
        return {"error": "Session not found"}

    session = _sessions[session_id]

    # Find the beat for this panel
    beat = None
    for page in session.pages:
        for b in page.get("beats", []):
            if b.get("panel") == panel_num:
                beat = b
                break

    if not beat:
        return {"error": f"Panel {panel_num} not found in session"}

    character_injection = session.character_sheet.get_prompt_injection()
    result = await regenerate_panel(
        client, beat, session.style, character_injection, camera
    )
    return result


async def handle_refine_panel(
    session_id: str,
    panel_num: int,
    current_image_b64: str,
    instruction: str,
) -> dict | None:
    """Refine a panel using an edit instruction."""
    client = _get_client()

    if session_id not in _sessions:
        return {"error": "Session not found"}

    session = _sessions[session_id]
    return await refine_panel(client, current_image_b64, instruction, session.style)


async def handle_continue_options(session_id: str) -> dict:
    """Generate 3 branching story continuation options."""
    client = _get_client()

    if session_id not in _sessions:
        return {"error": "Session not found"}

    session = _sessions[session_id]
    context = session.get_full_context()
    return await generate_branch_options(client, context)
