# DreamFrame — Your Stories, Illustrated

> AI-powered graphic novel creator for the **Gemini Live Agent Challenge** (Creative Storyteller Category)

DreamFrame transforms your story ideas into stunning graphic novel pages. Describe your narrative via text or voice, pick an art style, and watch panels generate in real-time — powered by Gemini's native interleaved text + image output.

---

## ✨ What It Does

1. **You describe a story** — type, speak via voice narration, or upload a photo to start.
2. **Choose an art style** — Manga, Noir, Watercolor, Western Comic, Pop Art, or Fantasy.
3. **Hit "Create Story"** — The Director Agent coordinates a team of specialized AI agents.
4. **Experience it live** — Panels, captions, and ambient audio stream in progressively via SSE.
5. **Interactive reading** — Refine panels, branch the story, or read in Cinematic Mode.

No drawing skills needed. No prompts to engineer. Just tell your story.

---

## 🏗️ Architecture

```mermaid
graph TD
    User([User]) -->|Text, Voice, or Photo| Frontend(React + Vite)
    Frontend -->|POST /api/generate<br/>or /generate-from-image| DirectorAgent{Director Agent}
    
    subgraph Multi-Agent Backend (FastAPI + google-genai)
        DirectorAgent -->|1. Plan beats| StoryAgent(Story Agent<br/>Gemini 2.5)
        DirectorAgent -->|2. Extract| CharacterAgent(Character Agent<br/>Gemini 2.5)
        DirectorAgent -->|3. Mood| StyleAgent(Style Agent)
        DirectorAgent -->|4. Generate| PanelAgent(Panel Agent<br/>Gemini 2.0 Image)
        DirectorAgent -->|5. Speak| NarratorAgent(Narrator Agent<br/>Gemini Live API)
    end
    
    DirectorAgent -.->|SSE Stream (Panels, Audio, Status)| Frontend
    DirectorAgent -->|Save Document| DB[(Firestore)]
```

**Data flow:** User prompt/image/voice → FastAPI Director Agent → Sub-Agents → Gemini APIs → SSE stream (interleaved JSON text + base64 images + PCM audio) → React renders panels and plays audio progressively.

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | Vite + React 18 + TypeScript |
| **Styling** | Vanilla CSS with design tokens (no Tailwind) |
| **Voice** | Web Speech API (browser-native) |
| **Backend** | Python 3.12 + FastAPI + SSE |
| **AI** | Google GenAI SDK (`google-genai`) |
| **Model** | `gemini-2.0-flash-preview-image-generation` |
| **Database** | Google Cloud Firestore |
| **Hosting** | Google Cloud Run |
| **Deploy** | Docker + automated `deploy.sh` |

---

## 📁 Project Structure

```
dreamframe/
├── backend/
│   ├── main.py              # FastAPI app + SSE endpoints
│   ├── gemini_service.py    # Gemini interleaved output integration
│   ├── prompts.py           # Style presets + prompt engineering
│   ├── models.py            # Pydantic request/response schemas
│   ├── firestore_service.py # Story persistence (Firestore)
│   ├── requirements.txt     # Python dependencies
│   ├── Dockerfile           # Cloud Run container
│   └── .env.example         # Environment variable template
├── frontend/
│   ├── index.html           # Entry point + Google Fonts
│   ├── package.json         # Node dependencies
│   ├── vite.config.ts       # Vite + API proxy config
│   ├── tsconfig.json        # TypeScript config
│   └── src/
│       ├── main.tsx          # React entry
│       ├── App.tsx           # Root layout
│       ├── types.ts          # Shared TypeScript types
│       ├── components/
│       │   ├── Header.tsx        # App branding
│       │   ├── StoryInput.tsx    # Sidebar: text, voice, style, generate
│       │   ├── StyleSelector.tsx # Art style card picker
│       │   ├── ComicPanel.tsx    # Single panel with typewriter captions
│       │   └── ComicPage.tsx     # Dynamic grid layout
│       ├── hooks/
│       │   └── useStoryStream.ts # SSE stream state management
│       ├── services/
│       │   └── api.ts            # Backend API client
│       └── styles/
│           ├── index.css         # Design system tokens + reset
│           ├── animations.css    # All @keyframes
│           └── components/       # One CSS file per component
├── docs/
│   ├── implementation_plan.md
│   ├── design_system.md
│   └── task.md
├── deploy.sh                # Automated Cloud Run deployment
└── .gitignore
```

---

## 🚀 Getting Started

### Prerequisites
- **Node.js** 18+ and **npm**
- **Python** 3.12+
- A **Google AI API key** ([get one here](https://aistudio.google.com/apikey))
- (Optional) **Google Cloud** project for Firestore + Cloud Run deployment

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/dreamframe.git
cd dreamframe
```

### 2. Set up the backend
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
# Edit .env and set your GOOGLE_API_KEY
```

### 3. Start the backend
```bash
python main.py
# Server starts at http://localhost:8000
```

### 4. Set up and start the frontend
```bash
cd frontend
npm install
npm run dev
# App opens at http://localhost:5173
```

### 5. Use the app
- Open `http://localhost:5173` in your browser
- Type a story prompt (or use the 🎤 voice input)
- Select an art style
- Click **"Create Story"**
- Watch panels stream in!

---

## ☁️ Deploy to Google Cloud

```bash
# One command deployment:
./deploy.sh YOUR_GCP_PROJECT_ID us-central1

# Then set your API key:
gcloud run services update dreamframe-api \
  --region=us-central1 \
  --set-env-vars=GOOGLE_API_KEY=your-key
```

The `deploy.sh` script handles: Artifact Registry repo creation, Docker build + push, and Cloud Run deployment.

---

## 🎨 Design Philosophy

DreamFrame follows a strict design system documented in `docs/design_system.md`:

- **"Cinematic Dark Studio"** theme — dark, atmospheric, panels pop like spotlights
- **4 depth layers** of background colors for visual hierarchy
- **Strictly 2 accent colors** (indigo + coral) + gold for premium moments
- **4-font typography** hierarchy: Playfair Display, Bangers, Comic Neue, Inter
- **Cinematic animations** — no bounce/elastic, subtle scale, 120ms stagger
- **Anti-AI-generic** patterns — no neon gradients, no uniform corners, no glassmorphism everywhere

---

## 📄 License

MIT
