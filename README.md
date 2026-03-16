# DreamFrame — Your Stories, Fully Illustrated

> The AI-powered graphic novel studio in your browser. Transform your raw ideas, voice, or photos into stunning, cohesive graphic novels instantly using an army of AI agents. (Built for the **Gemini Live Agent Challenge**)

DreamFrame transforms your story ideas into stunning graphic novel pages. Describe your narrative via text or voice, pick an art style, and watch panels generate in real-time — powered by Gemini's native interleaved text + image output.

---

## ✨ What It Does

1. **You describe a story** — type, speak via voice narration, or upload a photo to start.
2. **Choose an art style** — Manga, Noir, Watercolor, Western, Pop Art, or Fantasy.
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
```

**Data flow:** User prompt/image/voice → FastAPI Director Agent → Sub-Agents → Gemini APIs → SSE stream (interleaved JSON text + base64 images + PCM audio) → React renders panels and plays audio progressively.

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | Vite + React 18 + TypeScript |
| **Styling** | Vanilla CSS with design tokens (no Tailwind) |
| **Voice** | Web Speech API (browser-native) |
| **Backend** | Python 3.12 + FastAPI + Async Generators |
| **AI** | Google GenAI SDK (`google-genai`) |
| **Image Model** | `gemini-2.0-flash-preview-image-generation` |
| **Voice Model** | `gemini-2.0-flash-exp` (Realtime Audio) |

---

## 🚀 Getting Started

### Prerequisites
- **Node.js** 18+ and **npm**
- **Python** 3.12+
- A **Google AI API key** ([get one here](https://aistudio.google.com/apikey))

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
- Type a story prompt, upload a starting photo, or use the 🎤 Voice Narrate input tab.
- Select an art style
- Click **"Create Story"** or **"Generate Now"**
- Watch panels stream in!

---

## 🎨 Design Philosophy

DreamFrame follows a strict internal design system to ensure a premium, cinematic feel:

- **"Cinematic Dark Studio"** theme — dark, atmospheric, panels pop like spotlights.
- **Dynamic layout** — clean, multi-pane UI that adapts beautifully to different storytelling phases.
- **Glassmorphism touches** — blurred backdrops for hovering UI elements without overwhelming the content.
- **4-font typography** hierarchy: Playfair Display, Bangers, Comic Neue, and the sleek geometric sans-serif **Outfit**.
- **Cinematic animations** — subtle opacity scaling and native smooth scrolling.

---

## 📄 License

MIT
