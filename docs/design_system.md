# DreamFrame — Design System & AI Build Instructions

> This document is the **single source of truth** for every visual and code decision in DreamFrame. Reference this before writing ANY CSS, component, or layout code.

---

## 1. Design Philosophy

### What We ARE Building
DreamFrame should feel like a product from **a boutique creative studio** — the kind of app a senior designer at Pentagram would use. It has opinion, restraint, and confidence. Every pixel has a reason.

### The 5 Commandments
1. **Restraint over decoration.** One beautiful animation > ten flashy ones. White space is a feature.
2. **Contrast creates drama.** Dark backgrounds make content pop. Use brightness deliberately — the comic panels are the stars, the UI is the stage.
3. **Typography carries emotion.** Font choice is 50% of the personality. Use type hierarchy aggressively.
4. **Motion tells a story.** Animations should feel like page-turns in a book, not bouncing CSS demos.
5. **Details prove craftsmanship.** Subtle border radiuses, consistent spacing, intentional shadows — these separate "beautiful" from "pretty."

---

## 2. Anti-Patterns — What Makes a UI Look "AI-Generated"

> [!CAUTION]
> **NEVER do the following. These are telltale signs of generic AI output.**

| ❌ AI-Generic Pattern | ✅ DreamFrame Alternative |
|---|---|
| Purple-to-blue gradient everywhere | Restrained use of one accent gradient, most surfaces are flat dark |
| Perfectly rounded corners on everything (16px) | Mixed radii: 4px for small elements, 8px for cards, 12px for panels, 0px for comic frames |
| Overly saturated neon colors | Muted, sophisticated tones with ONE electric accent |
| Symmetric padding everywhere | Intentionally asymmetric — more bottom padding, tighter horizontal |
| Glassmorphism on every single element | Glass effect ONLY on the input sidebar — nowhere else |
| Gratuitous blur/glow effects | Glow ONLY on the generate button and active voice input |
| Generic sans-serif for everything | Strong typographic hierarchy with 4 distinct fonts |
| Cards with identical shadows | Varied elevation — panels have NO shadow, sidebar has subtle shadow, modals have dramatic shadow |
| Rainbow of colors | Strict 2-accent palette: indigo + warm coral. Everything else is grayscale |
| Centered everything | Left-aligned text in UI, centered only for story titles and panel captions |
| Flat, lifeless dark mode | Dark mode with DEPTH — layered surfaces at different brightness levels |
| Icon-heavy UI | Minimal icons — let typography and layout do the work |
| Hover effects on everything | Hover effects only on interactive elements. Panels lift, buttons glow, nothing else. |

---

## 3. Color System — The Real Palette

**Philosophy:** The app is a dark theater. The comic panels are the lit stage. The UI is the audience seating — dark, unobtrusive, elegant.

### Backgrounds (4 Depth Layers)
```css
--bg-void:      hsl(240, 15%, 3%);   /* #08080D — deepest layer, behind everything */
--bg-base:      hsl(240, 12%, 6%);   /* #0E0E15 — main app background */
--bg-raised:    hsl(240, 10%, 9%);   /* #141420 — sidebar, cards */
--bg-elevated:  hsl(240, 8%, 13%);   /* #1F1F2B — inputs, dropdowns, tooltips */
```

### Accent Colors (Exactly 2 + Gold)
```css
--accent-indigo:     hsl(245, 58%, 51%);  /* #5B4CC4 — NOT generic purple. Deeper, richer. */
--accent-indigo-dim: hsl(245, 40%, 35%);  /* Muted version for borders, subtle elements */
--accent-coral:      hsl(4, 85%, 65%);    /* #E85D5D — warm, NOT neon red */
--accent-gold:       hsl(45, 100%, 50%);  /* #FFC800 — sparingly, only for "premium" moments */
```

### Text (4 Levels)
```css
--text-bright:    hsl(0, 0%, 95%);    /* #F2F2F2 — headings, important text ONLY */
--text-primary:   hsl(240, 5%, 80%);  /* #CBCBD0 — body text, descriptions */
--text-secondary: hsl(240, 5%, 50%);  /* #7B7B82 — labels, timestamps, hints */
--text-ghost:     hsl(240, 5%, 30%);  /* #4A4A4F — disabled text, placeholders */
```

### Borders & Dividers
```css
--border-subtle:  hsl(240, 8%, 15%);  /* Almost invisible, structural only */
--border-default: hsl(240, 8%, 20%);  /* Standard borders */
--border-active:  var(--accent-indigo-dim);  /* Focused/active states */
```

### Panel-Specific (Comic Frames)
```css
--panel-frame:    hsl(0, 0%, 10%);    /* Dark frame border for comic panels */
--panel-gutter:   hsl(240, 12%, 6%);  /* The gap color between panels */
--panel-shadow:   0 2px 20px rgba(0, 0, 0, 0.6);  /* Deep shadow for panel depth */
```

---

## 4. Typography Rules

### Hierarchy (Strict)
```css
/* Display — Story titles on the canvas */
.display { font-family: 'Playfair Display', serif; font-weight: 700; font-size: 2.5rem; letter-spacing: -0.02em; }

/* Comic — Panel captions, onomatopoeia */
.comic-title { font-family: 'Bangers', cursive; font-size: 1.5rem; letter-spacing: 0.05em; text-transform: uppercase; }

/* Dialogue — Speech bubble text */
.dialogue { font-family: 'Comic Neue', cursive; font-weight: 700; font-size: 0.95rem; line-height: 1.3; }

/* UI Body — Interface text */
.body { font-family: 'Inter', sans-serif; font-weight: 400; font-size: 0.875rem; line-height: 1.5; }

/* UI Label — Small labels, hints */
.label { font-family: 'Inter', sans-serif; font-weight: 500; font-size: 0.75rem; letter-spacing: 0.06em; text-transform: uppercase; }
```

### Rules
- **NEVER** use Bangers for UI elements. It's reserved for comic content ONLY.
- **NEVER** use more than 2 font weights of Inter (400, 500). Avoid bold for UI text.
- Headlines use `letter-spacing: -0.02em` (tighter). Labels use `0.06em` (wider).
- Line height: display = 1.1, body = 1.5, dialogue = 1.3. No exceptions.

---

## 5. Spacing System

**Base unit: 4px.** All spacing is a multiple of 4.

```css
--space-1: 4px;    /* Tight internal gaps */
--space-2: 8px;    /* Between related items */
--space-3: 12px;   /* Component internal padding */
--space-4: 16px;   /* Standard component padding */
--space-5: 20px;   /* Between sections */
--space-6: 24px;   /* Section padding */
--space-8: 32px;   /* Major section gaps */
--space-10: 40px;  /* Page-level sections */
--space-16: 64px;  /* Hero/canvas margins */
```

### Rules
- **Sidebar padding:** `--space-6` (24px) on all sides
- **Panel gutter:** `--space-1` (4px) — tight, like a real comic book
- **Button padding:** `--space-3` vertical, `--space-6` horizontal
- **Card padding:** `--space-5` (20px) — NOT 16px, slightly more generous

---

## 6. Component Rules

### Generate Button
```
- Background: linear-gradient(135deg, var(--accent-indigo), hsl(265, 58%, 51%))
- Border: none
- Border-radius: 8px (NOT fully rounded — that's generic)
- Padding: 14px 32px
- Font: Inter 500, 0.875rem, uppercase, letter-spacing 0.08em
- Hover: box-shadow grows (0 0 0 3px var(--accent-indigo-dim))
- Active: slight scale(0.98), shadow shrinks
- Disabled: opacity 0.4, no hover effects
- Loading: text becomes "Generating..." with a subtle pulse on the shadow
```

### Comic Panel Frame
```
- Border: 2.5px solid var(--panel-frame)
- Border-radius: 2px (NOT rounded — comic panels have sharp edges)
- Overflow: hidden (image bleeds to edges)
- Box-shadow: var(--panel-shadow)
- Hover: translateY(-3px), shadow deepens, border-color lightens slightly
- Transition: transform 0.25s ease, box-shadow 0.25s ease
```

### Text Input / Textarea
```
- Background: var(--bg-elevated)
- Border: 1px solid var(--border-subtle)
- Border-radius: 6px
- Padding: 14px 16px
- Font: Inter 400, 0.875rem
- Color: var(--text-primary)
- Placeholder: var(--text-ghost), italic
- Focus: border-color transitions to var(--accent-indigo-dim), subtle glow
- NO outline — use border transition as the focus indicator
```

### Sidebar (Input Panel)
```
- Position: fixed left, full height
- Width: 380px (desktop), full-width bottom drawer (mobile)
- Background: var(--bg-raised) with backdrop-filter: blur(16px) and 85% opacity
- Border-right: 1px solid var(--border-subtle)
- Internal layout: flexbox column, gap: var(--space-5)
- Slight left gradient overlay for depth
```

### Style Selector Cards
```
- Width: 88px, height: 110px
- Background: var(--bg-elevated)
- Border: 1.5px solid var(--border-subtle)
- Border-radius: 6px
- Image: 88x72px preview, cover fit, top-aligned
- Label: below image, Inter 500, 0.7rem, centered
- Selected state: border-color var(--accent-indigo), subtle glow
- Hover: border-color lightens
- Horizontal scroll container with scroll-snap
```

---

## 7. Animation Principles

### DO
- Use `cubic-bezier(0.16, 1, 0.3, 1)` for entrances (fast start, gentle settle)
- Use `ease` for hover states (simple, clean)
- Stagger panel entrances by 120ms each (not 50ms — that's too frantic)
- Typewriter text speed: 25ms per character for captions, 15ms for dialogue
- Keep total animation duration under 600ms for any single element

### DO NOT
- Do not use `bounce` or `elastic` easing — that's playful, we're cinematic
- Do not animate more than 3 properties simultaneously on one element
- Do not use infinite animations except on: loading spinner, voice waveform, generate button pulse
- Do not animate color changes — transition opacity instead
- Do not use transform: scale beyond 1.03 or below 0.97 — subtle only

### Key Animations
```css
/* Panel entrance — cinematic reveal */
@keyframes panelReveal {
  from { opacity: 0; transform: translateY(12px) scale(0.97); }
  to   { opacity: 1; transform: translateY(0) scale(1); }
}
/* Duration: 0.5s, easing: cubic-bezier(0.16, 1, 0.3, 1), stagger: 120ms */

/* Caption typewriter — text appearing */
/* Implemented in JS, not CSS — character by character with 25ms interval */

/* Generate button pulse — idle state hint */
@keyframes buttonGlow {
  0%, 100% { box-shadow: 0 0 0 0 rgba(91, 76, 196, 0); }
  50%      { box-shadow: 0 0 0 6px rgba(91, 76, 196, 0.15); }
}
/* Duration: 3s, easing: ease-in-out, infinite — ONLY when button is idle and enabled */
```

---

## 8. CSS Code Conventions

### Structure
```
frontend/src/styles/
├── index.css          /* Reset, tokens, globals, font imports */
├── components/        /* One CSS file per component */
│   ├── Header.css
│   ├── StoryInput.css
│   ├── ComicPanel.css
│   ├── ComicPage.css
│   ├── StyleSelector.css
│   └── LoadingSkeleton.css
└── animations.css     /* All @keyframes in one place */
```

### Rules
- **All colors via CSS custom properties** — never hardcode hex values in components
- **No !important** — ever
- **Mobile-first** — write mobile styles first, add desktop via `@media (min-width: 768px)`
- **BEM-like naming** — `.comic-panel`, `.comic-panel__image`, `.comic-panel--loading`
- **No Tailwind** — pure CSS for full control
- **Max selector specificity: 2 levels** — `.sidebar .input-field` is fine, `.sidebar .section .input-field label` is not
- **Component styles are scoped** — no global style leaks

### CSS Custom Properties Over Everything
```css
/* ✅ CORRECT */
.button { background: var(--accent-indigo); }

/* ❌ WRONG — never hardcode */
.button { background: #5B4CC4; }
```

---

## 9. React/TypeScript Conventions

- Functional components only, no class components
- Custom hooks in `hooks/` directory
- API calls in `services/` directory
- Types/interfaces in a `types.ts` file or co-located
- Component files: PascalCase (e.g., `ComicPanel.tsx`)
- Hooks: camelCase with `use` prefix (e.g., `useStoryStream.ts`)
- Keep components under 150 lines — extract sub-components if larger
- Use `React.memo` for pure display components like `ComicPanel`
- Event handlers: `handleX` naming (e.g., `handleGenerate`, `handleStyleChange`)

---

## 10. Content & Copy Guidelines

- **App tagline:** "Your stories, illustrated." (Short, confident, no buzzwords)
- **Generate button text:** "Create Story" (not "Generate" — too technical)
- **Loading text:** "Bringing your story to life..." (not "Loading..." or "Generating...")
- **Empty state:** "Describe your story above and watch it come alive panel by panel."
- **Error messages:** Friendly, specific. "We couldn't generate that scene. Try adding more detail to your description."
- **NO** use of: "AI-powered", "leveraging", "cutting-edge", "revolutionary" in the UI. These are hackathon-essay words, not product words.
