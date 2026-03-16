/* ── API service — DreamFrame v2 ── */

import type { PanelData, CameraAngle } from "../types";

const API_BASE = import.meta.env.VITE_API_URL ?? "";

/**
 * Stream story generation via SSE.
 * The Director Agent orchestrates: Story → Character → Panel → Style → Narrator.
 *
 * Emits events: session, planning, title, mood, characters, caption, panel,
 *               narration_start, audio, complete, saved, error.
 */
export async function streamStoryGeneration(
    prompt: string,
    style: string,
    numPanels: number,
    sessionId: string | null,
    continueStory: boolean,
    onEvent: (event: string, data: Record<string, unknown>) => void,
    signal?: AbortSignal,
): Promise<void> {
    const response = await fetch(`${API_BASE}/api/generate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            prompt,
            style,
            num_panels: numPanels,
            session_id: sessionId,
            continue_story: continueStory,
        }),
        signal,
    });

    if (!response.ok) {
        throw new Error(`API error: ${response.status}`);
    }

    const reader = response.body?.getReader();
    if (!reader) throw new Error("No response body");

    const decoder = new TextDecoder();
    let buffer = "";
    let currentEvent = "message";

    while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });

        const lines = buffer.split("\n");
        buffer = lines.pop() ?? "";

        for (const line of lines) {
            if (line.startsWith("event:")) {
                currentEvent = line.slice(6).trim();
            } else if (line.startsWith("data:")) {
                const rawData = line.slice(5).trim();
                if (rawData) {
                    try {
                        const data = JSON.parse(rawData);
                        onEvent(currentEvent, data);
                    } catch {
                        // skip malformed
                    }
                }
            }
        }
    }
}

/**
 * Stream story generation seeded from an image via SSE.
 */
export async function streamStoryFromImage(
    imageB64: string,
    prompt: string,
    style: string,
    numPanels: number,
    onEvent: (event: string, data: Record<string, unknown>) => void,
    signal?: AbortSignal,
): Promise<void> {
    const response = await fetch(`${API_BASE}/api/generate-from-image`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            image_b64: imageB64,
            prompt,
            style,
            num_panels: numPanels,
        }),
        signal,
    });

    if (!response.ok) {
        throw new Error(`API error: ${response.status}`);
    }

    const reader = response.body?.getReader();
    if (!reader) throw new Error("No response body");

    const decoder = new TextDecoder();
    let buffer = "";
    let currentEvent = "message";

    while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });

        const lines = buffer.split("\n");
        buffer = lines.pop() ?? "";

        for (const line of lines) {
            if (line.startsWith("event:")) {
                currentEvent = line.slice(6).trim();
            } else if (line.startsWith("data:")) {
                const rawData = line.slice(5).trim();
                if (rawData) {
                    try {
                        const data = JSON.parse(rawData);
                        onEvent(currentEvent, data);
                    } catch {
                        // skip malformed
                    }
                }
            }
        }
    }
}

/**
 * Regenerate a single panel with an optional camera angle override.
 */
export async function regeneratePanel(
    sessionId: string,
    panelNum: number,
    camera?: CameraAngle,
): Promise<PanelData> {
    const res = await fetch(`${API_BASE}/api/regenerate-panel`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            session_id: sessionId,
            panel_num: panelNum,
            camera: camera ?? null,
        }),
    });
    if (!res.ok) throw new Error(`Regenerate failed: ${res.status}`);
    return res.json();
}

/**
 * Refine an existing panel with a text instruction.
 * Sends the current image back to Gemini with an edit command.
 */
export async function refinePanel(
    sessionId: string,
    panelNum: number,
    currentImageB64: string,
    instruction: string,
): Promise<{ image_base64: string }> {
    const res = await fetch(`${API_BASE}/api/refine-panel`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            session_id: sessionId,
            panel_num: panelNum,
            current_image_b64: currentImageB64,
            instruction,
        }),
    });
    if (!res.ok) throw new Error(`Refine failed: ${res.status}`);
    return res.json();
}

/**
 * Get 3 branching story continuation options.
 */
export async function getContinueOptions(
    sessionId: string,
): Promise<{ branches: Array<{ id: number; title: string; description: string; mood: string; hook: string }> }> {
    const res = await fetch(`${API_BASE}/api/continue-options`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: sessionId }),
    });
    if (!res.ok) throw new Error(`Continue options failed: ${res.status}`);
    return res.json();
}

/**
 * Create a WebSocket connection for narration audio.
 */
export function createNarrationSocket(): WebSocket {
    const wsBase = API_BASE.replace(/^http/, "ws") || `ws://localhost:8000`;
    return new WebSocket(`${wsBase}/ws/narrate`);
}
