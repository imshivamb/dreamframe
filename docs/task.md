# DreamFrame — Hackathon Task Checklist

> **Deadline:** March 16, 2026 @ 5:00 PM PT (March 17 @ 5:30 AM IST)  
> **Category:** Creative Storyteller | **Solo Developer**

---

## Phase 0: Setup (Day 1 Evening — March 12-13)
- [/] Finalize idea, create implementation plan, design UI vision
- [ ] Set up Google Cloud project + enable APIs + get API key
- [ ] Init project structure (`backend/` + `frontend/`)
- [ ] Init Git repo (public GitHub)
- [ ] Test Gemini interleaved output (basic SDK call)

## Phase 1: Backend Core (Day 1 Night — March 13)
- [ ] `gemini_service.py` — interleaved text+image generation
- [ ] `prompts.py` — graphic novel prompt engineering + style presets
- [ ] `models.py` — Pydantic request/response schemas
- [ ] `main.py` — FastAPI app with SSE streaming endpoint
- [ ] End-to-end test: prompt → interleaved panels via SSE

## Phase 2: Frontend — Award-Winning UI (Day 2 — March 14)
- [ ] Vite + React + TypeScript project setup
- [ ] **Design system** — CSS tokens, color palette, fonts, base styles
- [ ] **Comic panel layout** — dynamic grid (NOT uniform), varied panel sizes
- [ ] **Panel component** — image display with caption overlays, speech bubbles
- [ ] **Story input** — glass-morphism sidebar, textarea, generate button with glow
- [ ] **Style selector** — visual art style cards with previews
- [ ] **SSE streaming** — `useStoryStream` hook, progressive panel rendering
- [ ] **Loading states** — skeleton panels with shimmer animation
- [ ] **Micro-animations** — panel entrance, typewriter text, hover lifts
- [ ] **Responsive design** — mobile-first, 2-col mobile / 3-col desktop
- [ ] **Voice input** — Web Speech API with waveform visualizer
- [ ] Connect frontend ↔ backend, end-to-end flow

## Phase 3: Polish & Deploy (Day 3 — March 15)
- [ ] Story saving/loading (Firestore integration)
- [ ] Export story as downloadable image
- [ ] UI bug fixes + visual polish pass
- [ ] Dockerize backend
- [ ] Deploy backend to Cloud Run
- [ ] Deploy frontend (Firebase Hosting or Cloud Run)
- [ ] Create `deploy.sh` automation script (+0.2 bonus)
- [ ] Test production deployment end-to-end

## Phase 4: Submission Materials (Day 4 — March 16)
- [ ] Architecture diagram (Mermaid or draw.io)
- [ ] README.md with step-by-step spin-up instructions
- [ ] Record GCP deployment proof video
- [ ] Record demo video (≤ 4 min) + upload to YouTube
- [ ] Write blog post on dev.to or Medium (+0.6 bonus)
- [ ] Fill out Devpost submission form + submit

## Bonus Points
- [ ] Blog post (+0.6 pts max)
- [ ] Automated deployment script (+0.2 pts)
- [ ] GDG membership link (+0.2 pts) — check eligibility
