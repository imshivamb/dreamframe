# DreamFrame v2 — Agentic Architecture Implementation Plan

## Core Principle
Every feature is its own **agent**. The backend uses **Google ADK** (`google-adk`) for multi-agent orchestration. The **Gemini Live API** powers real-time voice interaction. The UI is world-class — cinematic, dark, and alive.

---

## Agent Architecture

```
                    ┌─────────────────────┐
                    │   Director Agent     │  ← Root orchestrator
                    │   (ADK parent)       │
                    └──────────┬──────────┘
                               │
          ┌────────────────────┼────────────────────┐
          │                    │                    │
    ┌─────▼──────┐    ┌───────▼────────┐   ┌──────▼──────┐
    │  Story      │    │  Character     │   │  Panel      │
    │  Agent      │    │  Agent         │   │  Agent      │
    │             │    │                │   │             │
    │ • Narrative  │    │ • Extract      │   │ • Generate  │
    │ • Structure  │    │ • Maintain     │   │ • Edit      │
    │ • Branching  │    │ • Sheet mgmt  │   │ • Refine    │
    └─────────────┘    └────────────────┘   └─────────────┘

    ┌─────────────┐    ┌────────────────┐
    │  Narrator   │    │  Style         │
    │  Agent      │    │  Agent         │
    │             │    │                │
    │ • Live API  │    │ • Art style    │
    │ • TTS       │    │ • Mood detect  │
    │ • Voice in  │    │ • UI theming   │
    └─────────────┘    └────────────────┘
```

### Agent Descriptions

| Agent | Role | Gemini Model | Key Capability |
|---|---|---|---|
| **Director** | Root orchestrator. Routes tasks to sub-agents, maintains story state. | ADK orchestrator | Decides which agent to call, manages session |
| **Story Agent** | Breaks prompts into panel-worthy story beats. Generates branching options. | gemini-2.5-flash | Narrative structure, continuation, branches |
| **Character Agent** | Extracts character descriptions from generated text, builds/maintains character sheets for consistency. | gemini-2.5-flash | Text analysis, character tracking |
| **Panel Agent** | Generates panel images using interleaved output. Handles regeneration and refinement. | gemini-2.0-flash-preview-image-generation | Image generation, image editing |
| **Narrator Agent** | Uses Gemini Live API for real-time voice streaming. Narrates panels aloud, processes voice input. | gemini-2.5-flash-native-audio | Live API bidirectional audio |
| **Style Agent** | Manages art style prompts and detects story mood for UI theming. | gemini-2.5-flash | Style consistency, mood classification |

---

## Tech Stack Update

| Component | Old | New |
|---|---|---|
| Backend framework | FastAPI only | FastAPI + **Google ADK** |
| Agent orchestration | None | ADK multi-agent hierarchy |
| Voice I/O | Web Speech API only | **Gemini Live API** + Web Speech API |
| Audio streaming | None | WebSocket (Live API) → browser |
| Image generation | Single `generate_content` call | Panel Agent with character context |
| Dependencies | `google-genai` | `google-genai` + `google-adk` |

---

## Proposed Changes

### Backend — Agentic Layer

#### [NEW] `backend/agents/__init__.py`
Package init for agent modules.

#### [NEW] `backend/agents/director_agent.py`
Root ADK agent that orchestrates the full pipeline:
- Receives user request (text/voice/image)
- Calls Story Agent to plan narrative beats
- Calls Character Agent to extract/inject character descriptions
- Calls Panel Agent for each panel (with character context)
- Calls Narrator Agent for audio narration
- Calls Style Agent for mood detection
- Streams all results via SSE

#### [NEW] `backend/agents/story_agent.py`
Sub-agent for narrative planning:
- Takes user prompt → breaks into N panel story beats
- Each beat has: caption, dialogue, scene description, panel type
- Generates 3 branching continuation options after page complete
- Maintains story context for multi-page continuation

#### [NEW] `backend/agents/character_agent.py`
Sub-agent for character consistency:
- Parses generated text for character descriptions
- Builds structured character sheet: name, appearance, clothing, features
- Injects character sheet into Panel Agent's system prompt
- Updates sheet as new details emerge

#### [NEW] `backend/agents/panel_agent.py`
Sub-agent for image generation:
- Generates individual panels with character context injected
- Supports regeneration (same caption, new image)
- Supports refinement (send existing image + edit instruction)
- Camera angle control (close-up, wide, bird's eye, dramatic low)

#### [NEW] `backend/agents/narrator_agent.py`
Sub-agent using Gemini Live API:
- Opens WebSocket session with Gemini Live API
- Converts panel captions/dialogue to spoken narration
- Processes incoming voice audio from user → transcribes
- Streams audio chunks back to frontend via WebSocket

#### [NEW] `backend/agents/style_agent.py`
Sub-agent for style/mood:
- Classifies story mood: dark, whimsical, tense, epic, romantic, etc.
- Returns mood data for frontend UI theming
- Maintains style consistency across panels

#### [MODIFY] `backend/main.py`
- Add WebSocket endpoint `/ws/narrate` for Live API audio streaming
- Add REST endpoints: `/api/regenerate-panel`, `/api/refine-panel`, `/api/continue-options`
- Wire all endpoints to Director Agent instead of raw `gemini_service.py`

#### [MODIFY] `backend/requirements.txt`
Add `google-adk` and `websockets` dependencies.

#### [MODIFY] `backend/models.py`
Add new request/response models for panel editing, branching, character sheets.

---

### Frontend — World-Class UI

#### [NEW] `frontend/src/hooks/useVoiceNarration.ts`
- Continuous Web Speech API for voice input
- Sentence boundary detection via punctuation + pause timing
- Auto-triggers panel generation every 2-3 sentences
- State: transcript, sentences[], isListening, currentSentence

#### [NEW] `frontend/src/hooks/useNarrationAudio.ts`
- WebSocket connection to `/ws/narrate`
- Receives PCM audio chunks from Gemini Live API
- Converts to playable format via AudioContext/AudioWorklet
- Plays AI narration aloud as panels appear

#### [NEW] `frontend/src/hooks/useMoodTheme.ts`
- Receives mood from backend (returned with each generation)
- Shifts CSS custom properties: `--mood-hue`, `--mood-saturation`
- Smooth 1s transition between moods

#### [NEW] `frontend/src/components/PanelEditor.tsx`
- Click a panel → overlay slides up
- Options: Regenerate, Refine (text input), Camera Angle (dropdown), Edit Caption
- Calls `/api/regenerate-panel` or `/api/refine-panel`

#### [NEW] `frontend/src/components/NarrationTimeline.tsx`
- Visual timeline showing voice transcript → panel mapping
- Waveform visualization while recording
- "Narrate" mode toggle in sidebar

#### [NEW] `frontend/src/styles/components/PanelEditor.css`
#### [NEW] `frontend/src/styles/components/NarrationTimeline.css`
#### [NEW] `frontend/src/styles/components/MoodOverlay.css`

#### [MODIFY] `frontend/src/components/StoryInput.tsx`
- Add "Narrate" mode toggle (text vs voice-first UX)
- Pass voice narration state to parent

#### [MODIFY] `frontend/src/components/ComicPanel.tsx`
- Add click handler → opens PanelEditor
- Add subtle Ken Burns motion animation (CSS)
- Add panel audio play indicator

#### [MODIFY] `frontend/src/App.tsx`
- Integrate mood theme hook
- Add PanelEditor overlay
- Add narration audio hook
- Add WebSocket connection management

#### [MODIFY] `frontend/src/styles/index.css`
- Add mood CSS custom properties with transitions
- Add motion panel animation presets

---

## API Endpoints (Final)

| Method | Path | Purpose | Agent |
|---|---|---|---|
| POST | `/api/generate` | Full page generation (SSE) | Director → Story → Character → Panel |
| POST | `/api/regenerate-panel` | Regenerate single panel | Panel Agent |
| POST | `/api/refine-panel` | Edit panel with text instruction | Panel Agent |
| POST | `/api/continue-options` | Get 3 story branch options | Story Agent |
| WS | `/ws/narrate` | Bidirectional audio streaming | Narrator Agent (Live API) |
| GET | `/api/styles` | List art styles | Static |
| GET | `/api/stories` | List saved stories | Firestore |
| GET | `/api/health` | Health check | Static |

---

## Verification Plan

### Must Pass
1. `npm install` + `npm run dev` → frontend builds clean
2. Backend starts with `python main.py`
3. `/api/generate` streams panels via SSE
4. Character descriptions persist across panels in same story
5. Panel click → editor overlay → regenerate works
6. Voice narration → panels generate progressively
7. WebSocket `/ws/narrate` → AI narrates story aloud
8. Mood tag shifts CSS variables
9. Deploy to Cloud Run succeeds

### Demo Video Script (4 min)
1. Open DreamFrame → dark cinematic empty state
2. Click 🎙️ → narrate a noir story → panels appear live (jaw drop)
3. AI narrates back the story aloud (Gemini Live API audio)
4. Character consistency across all panels
5. Click panel → change camera angle → refine with "add rain"
6. Notice UI shifted to cooler noir mood tones
7. Show 3 branch options → pick one → next page
8. Show architecture diagram (5 agents)
9. Show Cloud Run deployment
