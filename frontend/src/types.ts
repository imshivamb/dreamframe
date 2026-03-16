/* ── types.ts ── Shared TypeScript types for DreamFrame v2 ─── */

// ── Art Styles ──────────────────────────────────────────────

export interface StyleOption {
    key: string;
    label: string;
    mood: string;
    imageUrl: string;
}

export const ART_STYLES: StyleOption[] = [
    { key: "manga", label: "Manga", mood: "Intense & Kinetic", imageUrl: "https://images.unsplash.com/photo-1540959733332-eab4deabeeaf?w=200&h=200&fit=crop&auto=format" },
    { key: "noir", label: "Noir", mood: "Dark & Atmospheric", imageUrl: "https://images.unsplash.com/photo-1509347528160-9a9e33742cdb?w=200&h=200&fit=crop&auto=format" },
    { key: "watercolor", label: "Watercolor", mood: "Dreamy & Poetic", imageUrl: "https://images.unsplash.com/photo-1513364776144-60967b0f800f?w=200&h=200&fit=crop&auto=format" },
    { key: "western", label: "Western", mood: "Bold & Heroic", imageUrl: "https://images.unsplash.com/photo-1472806426350-603610d85659?w=200&h=200&fit=crop&auto=format" },
    { key: "pop_art", label: "Pop Art", mood: "Vibrant & Playful", imageUrl: "https://images.unsplash.com/photo-1543857778-c4a1a3e0b2eb?w=200&h=200&fit=crop&auto=format" },
    { key: "fantasy", label: "Fantasy", mood: "Epic & Majestic", imageUrl: "https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=200&h=200&fit=crop&auto=format" },
];

// ── Camera Angles ───────────────────────────────────────────

export type CameraAngle =
    | "establishing"
    | "close-up"
    | "wide"
    | "over-shoulder"
    | "birds-eye"
    | "low-angle"
    | "dutch-angle";

export interface CameraOption {
    value: CameraAngle;
    label: string;
}

export const CAMERA_OPTIONS: CameraOption[] = [
    { value: "establishing", label: "Establishing" },
    { value: "close-up", label: "Close-Up" },
    { value: "wide", label: "Wide Shot" },
    { value: "over-shoulder", label: "Over Shoulder" },
    { value: "birds-eye", label: "Bird's Eye" },
    { value: "low-angle", label: "Dramatic Low" },
    { value: "dutch-angle", label: "Dutch Angle" },
];

// ── Panel Data ──────────────────────────────────────────────

export interface PanelData {
    panel: number;
    type: "hero" | "standard" | "wide" | "action";
    caption: string;
    dialogue?: string | null;
    image_base64?: string | null;
    scene_description?: string;
    ambient?: string;
}

// ── Mood Theme ──────────────────────────────────────────────

export interface MoodTheme {
    hue: string;
    saturation: string;
    accent: string;
    shadow: string;
}

// ── SSE Events ──────────────────────────────────────────────

export type SSEEventType =
    | "session"
    | "planning"
    | "title"
    | "mood"
    | "characters"
    | "caption"
    | "panel"
    | "narration_start"
    | "audio"
    | "complete"
    | "saved"
    | "error";

export interface SSEEvent {
    event: SSEEventType;
    data: Record<string, unknown>;
}

// ── Story Branch ────────────────────────────────────────────

export interface StoryBranch {
    id: number;
    title: string;
    description: string;
    mood: string;
    hook: string;
}

// ── Character Data ──────────────────────────────────────────

export interface CharacterData {
    name: string;
    age_range?: string;
    gender?: string;
    build?: string;
    hair?: string;
    face?: string;
    clothing?: string;
    distinguishing?: string;
    color_palette?: string;
}

// ── Generation State ────────────────────────────────────────

export type GenerationPhase =
    | "idle"
    | "planning"
    | "generating"
    | "narrating"
    | "complete"
    | "error";
