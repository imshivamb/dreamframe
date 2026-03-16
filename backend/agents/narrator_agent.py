"""Narrator Agent — Gemini Live API integration for real-time audio.

Responsible for:
- Text-to-speech narration of panel captions via Gemini Live API
- Processing incoming voice audio from users
- Streaming audio chunks back to frontend via WebSocket
"""

import asyncio
import base64
import logging
import os

from google import genai
from google.genai import types

logger = logging.getLogger(__name__)


NARRATOR_SYSTEM = """You are DreamFrame's Narrator — a captivating storyteller with a rich, 
cinematic voice. You narrate graphic novel panels as if performing a dramatic audio play.

Rules:
- Speak in a measured, atmospheric tone appropriate to the story's mood.
- For captions: narrate in third-person with gravitas and atmosphere.
- For dialogue: perform the character's voice with appropriate emotion.
- Pause briefly between panels for dramatic effect.
- Never break character or mention that you are an AI.
- Match the mood: noir = low and smoky, fantasy = grand and sweeping, 
  manga = energetic and dynamic, watercolor = gentle and poetic.
"""


async def narrate_panels(
    panels: list[dict],
    style: str,
    mood: str,
) -> bytes | None:
    """Generate narration audio for a set of panels using Gemini.

    Falls back to text response if audio generation is unavailable.
    Returns raw audio bytes (PCM 24kHz 16-bit) or None.
    """
    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    if not api_key:
        logger.error("No API key for narration")
        return None

    client = genai.Client(api_key=api_key)

    # Build narration script from panels
    script_parts = []
    for panel in panels:
        caption = panel.get("caption", "")
        dialogue = panel.get("dialogue")
        if caption:
            script_parts.append(f"[Narration] {caption}")
        if dialogue:
            script_parts.append(f"[Character speaks] \"{dialogue}\"")
        script_parts.append("[Brief pause]")

    script = "\n".join(script_parts)

    try:
        # Use the Live API model for audio generation
        response = await client.aio.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"Narrate this graphic novel page dramatically:\n\n{script}\n\nMood: {mood}. Style: {style}.",
            config=types.GenerateContentConfig(
                system_instruction=NARRATOR_SYSTEM,
                response_modalities=["AUDIO"],
                speech_config=types.SpeechConfig(
                    voice_config=types.VoiceConfig(
                        prebuilt_voice_config=types.PrebuiltVoiceConfig(
                            voice_name="Orus",  # Deep, dramatic voice
                        )
                    )
                ),
            ),
        )

        # Extract audio data
        for part in response.candidates[0].content.parts:
            if part.inline_data and part.inline_data.mime_type.startswith("audio/"):
                return part.inline_data.data

    except Exception as exc:
        logger.warning("Audio narration failed, falling back to text: %s", exc)

    return None


async def narrate_panels_streamed(
    panels: list[dict],
    style: str,
    mood: str,
):
    """Generator that yields audio chunks for streaming to the client.

    Yields dicts: {"type": "audio_chunk", "data": "<base64 audio>", "mime": "audio/pcm"}
                  {"type": "narration_text", "text": "..."}
                  {"type": "complete"}
    """
    # First yield the text so the frontend can display it
    for panel in panels:
        caption = panel.get("caption", "")
        if caption:
            yield {
                "type": "narration_text",
                "panel": panel.get("panel", 0),
                "text": caption,
            }

    # Then generate audio
    audio_data = await narrate_panels(panels, style, mood)

    if audio_data:
        # Stream in chunks of ~8KB for smooth playback
        chunk_size = 8192
        for i in range(0, len(audio_data), chunk_size):
            chunk = audio_data[i : i + chunk_size]
            yield {
                "type": "audio_chunk",
                "data": base64.b64encode(chunk).decode("utf-8"),
                "mime": "audio/pcm",
                "sample_rate": 24000,
            }
            await asyncio.sleep(0.01)  # Small delay for smooth streaming

    yield {"type": "complete"}


async def transcribe_audio(
    audio_bytes: bytes,
    sample_rate: int = 16000,
) -> str | None:
    """Transcribe audio bytes to text using Gemini.

    Input: raw PCM 16-bit audio at the specified sample rate.
    Returns: transcribed text or None.
    """
    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    if not api_key:
        return None

    client = genai.Client(api_key=api_key)

    try:
        response = await client.aio.models.generate_content(
            model="gemini-2.5-flash",
            contents=[
                types.Part.from_bytes(
                    data=audio_bytes,
                    mime_type=f"audio/pcm;rate={sample_rate}",
                ),
                types.Part.from_text("Transcribe this audio to text. Return only the transcription."),
            ],
            config=types.GenerateContentConfig(
                temperature=0.1,
                max_output_tokens=2048,
            ),
        )
        return response.text.strip()
    except Exception as exc:
        logger.warning("Transcription failed: %s", exc)
        return None
