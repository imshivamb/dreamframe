"""DreamFrame API v2 — Agentic backend with multi-agent orchestration.

Architecture:
  Director Agent (orchestrator)
  ├── Story Agent     — narrative planning, branching
  ├── Character Agent — character extraction, consistency
  ├── Panel Agent     — image generation, editing, refinement
  ├── Narrator Agent  — Gemini Live API audio narration
  └── Style Agent     — mood detection, art style management
"""

import json
import logging
import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from sse_starlette.sse import EventSourceResponse

from agents.director_agent import (
    orchestrate_generation,
    orchestrate_generation_from_image,
    handle_regenerate_panel,
    handle_refine_panel,
    handle_continue_options,
)
from agents.narrator_agent import narrate_panels_streamed, transcribe_audio
from models import (
    HealthResponse,
    StoryRequest,
    GenerateFromImageRequest,
    RegeneratePanelRequest,
    RefinePanelRequest,
    ContinueOptionsRequest,
)
from prompts import STYLE_PRESETS
from firestore_service import save_story

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# ── FastAPI app ──────────────────────────────────────────────────────────────

app = FastAPI(
    title="DreamFrame API v2",
    description=(
        "AI-powered graphic novel generation with multi-agent orchestration. "
        "Each feature (story, characters, panels, narration, style) is "
        "managed by a specialized agent."
    ),
    version="2.0.0",
)

# CORS
ALLOWED_ORIGINS = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173,http://localhost:3000,http://localhost:8080",
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Health check ─────────────────────────────────────────────────────────────

@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """Health endpoint — shows multi-agent architecture."""
    return HealthResponse()


# ── Style presets ────────────────────────────────────────────────────────────

@app.get("/api/styles")
async def get_styles():
    """Return available art styles."""
    return {
        key: {"label": val["label"], "mood": val["mood"]}
        for key, val in STYLE_PRESETS.items()
    }


# ── Story generation (Agentic SSE pipeline) ─────────────────────────────────

@app.post("/api/generate")
async def generate_story(request: StoryRequest):
    """Generate a graphic novel page via the full agentic pipeline.

    The Director Agent orchestrates: Story → Character → Panel → Style → Narrator.
    Results stream via SSE with these event types:

    - ``session``   — session ID for panel editing and continuation
    - ``planning``  — agent status updates
    - ``title``     — story title, style, mood
    - ``mood``      — mood theme data for adaptive UI
    - ``characters``— extracted character descriptions
    - ``caption``   — panel narrative text
    - ``panel``     — panel image (base64)
    - ``audio``     — narration audio chunk
    - ``complete``  — generation finished
    - ``error``     — something went wrong
    """

    async def event_generator():
        collected_panels = []
        story_title = request.prompt[:80]
        session_id = None

        async for event in orchestrate_generation(
            prompt=request.prompt,
            style=request.style.value,
            num_panels=request.num_panels,
            session_id=request.session_id,
            continue_story=request.continue_story,
        ):
            event_type = event["event"]
            data = event["data"]

            if event_type == "session":
                session_id = data.get("session_id")

            if event_type == "title":
                story_title = data.get("title", story_title)

            if event_type == "panel":
                collected_panels.append(data)

            yield {
                "event": event_type,
                "data": json.dumps(data),
            }

            # On completion, persist to Firestore
            if event_type == "complete":
                story_id = await save_story(
                    prompt=request.prompt,
                    style=request.style.value,
                    title=story_title,
                    panels=collected_panels,
                )
                if story_id:
                    yield {
                        "event": "saved",
                        "data": json.dumps({"story_id": story_id}),
                    }

    return EventSourceResponse(event_generator())


@app.post("/api/generate-from-image")
async def generate_from_image(request: GenerateFromImageRequest):
    """Generate a story seeded from an uploaded image."""
    async def event_generator():
        collected_panels = []
        story_title = request.prompt[:80] if request.prompt else "A Visual Story"
        session_id = None

        async for event in orchestrate_generation_from_image(
            image_b64=request.image_b64,
            prompt=request.prompt,
            style=request.style.value,
            num_panels=request.num_panels,
            session_id=None,
        ):
            event_type = event["event"]
            data = event["data"]

            if event_type == "session":
                session_id = data.get("session_id")

            if event_type == "title":
                story_title = data.get("title", story_title)

            if event_type == "panel":
                collected_panels.append(data)

            yield {
                "event": event_type,
                "data": json.dumps(data),
            }

            if event_type == "complete":
                story_id = await save_story(
                    prompt=request.prompt or "Image Seeded Story",
                    style=request.style.value,
                    title=story_title,
                    panels=collected_panels,
                )
                if story_id:
                    yield {
                        "event": "saved",
                        "data": json.dumps({"story_id": story_id}),
                    }

    return EventSourceResponse(event_generator())


# ── Panel editing endpoints ──────────────────────────────────────────────────

@app.post("/api/regenerate-panel")
async def regenerate_panel_endpoint(request: RegeneratePanelRequest):
    """Regenerate a single panel with a new interpretation.

    Optionally specify a different camera angle.
    Uses the Panel Agent with stored session context and character sheet.
    """
    camera = request.camera.value if request.camera else None
    result = await handle_regenerate_panel(
        request.session_id, request.panel_num, camera
    )
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result


@app.post("/api/refine-panel")
async def refine_panel_endpoint(request: RefinePanelRequest):
    """Refine an existing panel using a text instruction.

    Sends the current image + edit instruction to Gemini for
    conversational image editing. E.g. 'make it darker', 'add rain'.
    """
    result = await handle_refine_panel(
        request.session_id,
        request.panel_num,
        request.current_image_b64,
        request.instruction,
    )
    if result is None:
        raise HTTPException(
            status_code=500,
            detail="Panel refinement failed. Try a different instruction.",
        )
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result


# ── Story branching ──────────────────────────────────────────────────────────

@app.post("/api/continue-options")
async def continue_options_endpoint(request: ContinueOptionsRequest):
    """Generate 3 branching story continuation options.

    Uses the Story Agent to propose different narrative directions
    based on the current story session context.
    """
    result = await handle_continue_options(request.session_id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result


# ── Narration WebSocket ─────────────────────────────────────────────────────

@app.websocket("/ws/narrate")
async def narrate_websocket(websocket: WebSocket):
    """WebSocket endpoint for real-time audio narration.

    Accepts JSON messages:
      {"action": "narrate", "panels": [...], "style": "...", "mood": "..."}
      {"action": "transcribe", "audio_b64": "...", "sample_rate": 16000}

    Streams back:
      {"type": "audio_chunk", "data": "...", "mime": "audio/pcm"}
      {"type": "narration_text", "panel": N, "text": "..."}
      {"type": "transcription", "text": "..."}
      {"type": "complete"}
    """
    await websocket.accept()
    logger.info("Narration WebSocket connected")

    try:
        while True:
            raw = await websocket.receive_text()
            message = json.loads(raw)
            action = message.get("action")

            if action == "narrate":
                panels = message.get("panels", [])
                style = message.get("style", "noir")
                mood = message.get("mood", "mysterious")

                async for event in narrate_panels_streamed(panels, style, mood):
                    await websocket.send_json(event)

            elif action == "transcribe":
                import base64
                audio_b64 = message.get("audio_b64", "")
                sample_rate = message.get("sample_rate", 16000)
                audio_bytes = base64.b64decode(audio_b64)

                text = await transcribe_audio(audio_bytes, sample_rate)
                await websocket.send_json({
                    "type": "transcription",
                    "text": text or "",
                })

    except WebSocketDisconnect:
        logger.info("Narration WebSocket disconnected")
    except Exception as exc:
        logger.exception("WebSocket error: %s", exc)


# ── Story history (unchanged) ───────────────────────────────────────────────

from firestore_service import list_stories, get_story

@app.get("/api/stories")
async def list_all_stories():
    stories = await list_stories()
    return {"stories": stories}

@app.get("/api/stories/{story_id}")
async def get_single_story(story_id: str):
    story = await get_story(story_id)
    if story is None:
        raise HTTPException(status_code=404, detail="Story not found")
    return story


# ── Run directly ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8000")),
        reload=True,
    )
