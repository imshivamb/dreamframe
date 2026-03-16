/**
 * useStoryStream — v2 hook for the agentic generation pipeline.
 *
 * Handles all SSE events from the Director Agent:
 *   session, planning, title, mood, characters, caption, panel,
 *   narration_start, audio, complete, saved, error
 */

import { useCallback, useRef, useState } from "react";
import { streamStoryGeneration, streamStoryFromImage } from "../services/api";
import type {
    PanelData,
    MoodTheme,
    CharacterData,
    GenerationPhase,
} from "../types";

interface StoryStreamState {
    panels: PanelData[];
    title: string;
    mood: string;
    moodTheme: MoodTheme | null;
    characters: CharacterData[];
    sessionId: string | null;
    phase: GenerationPhase;
    agentStatus: string;
    error: string | null;
    storyId: string | null;
}

const INITIAL_STATE: StoryStreamState = {
    panels: [],
    title: "",
    mood: "mysterious",
    moodTheme: null,
    characters: [],
    sessionId: null,
    phase: "idle",
    agentStatus: "",
    error: null,
    storyId: null,
};

export function useStoryStream() {
    const [state, setState] = useState<StoryStreamState>(INITIAL_STATE);
    const abortRef = useRef<AbortController | null>(null);

    const generate = useCallback(
        async (
            prompt: string,
            style: string,
            numPanels: number,
            sessionId?: string | null,
            continueStory?: boolean,
        ) => {
            // Cancel any in-flight request
            abortRef.current?.abort();
            const controller = new AbortController();
            abortRef.current = controller;

            setState((prev) => ({
                ...INITIAL_STATE,
                sessionId: sessionId ?? prev.sessionId,
                characters: prev.characters,
                phase: "planning",
                agentStatus: "Initializing agents...",
            }));

            try {
                await streamStoryGeneration(
                    prompt,
                    style,
                    numPanels,
                    sessionId ?? null,
                    continueStory ?? false,
                    (event, data) => {
                        setState((prev) => {
                            switch (event) {
                                case "session":
                                    return {
                                        ...prev,
                                        sessionId: (data as { session_id: string }).session_id,
                                    };

                                case "planning":
                                    return {
                                        ...prev,
                                        phase: "planning",
                                        agentStatus: (data as { status: string }).status,
                                    };

                                case "title":
                                    return {
                                        ...prev,
                                        title: (data as { title: string }).title,
                                        mood: (data as { mood?: string }).mood ?? prev.mood,
                                    };

                                case "mood":
                                    return {
                                        ...prev,
                                        mood: (data as { mood: string }).mood,
                                        moodTheme: (data as { theme: MoodTheme }).theme,
                                    };

                                case "characters":
                                    return {
                                        ...prev,
                                        characters: (
                                            data as { characters: CharacterData[] }
                                        ).characters,
                                    };

                                case "caption": {
                                    const captionData = data as unknown as PanelData;
                                    const existing = prev.panels.find(
                                        (p) => p.panel === captionData.panel,
                                    );
                                    if (existing) return prev;
                                    return {
                                        ...prev,
                                        phase: "generating",
                                        agentStatus: `Panel Agent: generating panel ${captionData.panel}...`,
                                        panels: [...prev.panels, { ...captionData, image_base64: null }],
                                    };
                                }

                                case "panel": {
                                    const panelData = data as unknown as PanelData;
                                    return {
                                        ...prev,
                                        panels: prev.panels.map((p) =>
                                            p.panel === panelData.panel
                                                ? { ...p, image_base64: panelData.image_base64 }
                                                : p,
                                        ),
                                    };
                                }

                                case "narration_start":
                                    return {
                                        ...prev,
                                        phase: "narrating",
                                        agentStatus: (data as { status: string }).status,
                                    };

                                case "complete":
                                    return {
                                        ...prev,
                                        phase: "complete",
                                        agentStatus: "",
                                    };

                                case "saved":
                                    return {
                                        ...prev,
                                        storyId: (data as { story_id: string }).story_id,
                                    };

                                case "error":
                                    return {
                                        ...prev,
                                        phase: "error",
                                        error: (data as { message: string }).message,
                                        agentStatus: "",
                                    };

                                default:
                                    return prev;
                            }
                        });
                    },
                    controller.signal,
                );
            } catch (err) {
                if ((err as Error).name !== "AbortError") {
                    setState((prev) => ({
                        ...prev,
                        phase: "error",
                        error: (err as Error).message,
                    }));
                }
            }
        },
        [],
    );

    const generateFromImage = useCallback(
        async (
            imageB64: string,
            prompt: string,
            style: string,
            numPanels: number,
        ) => {
            abortRef.current?.abort();
            const controller = new AbortController();
            abortRef.current = controller;

            setState((prev) => ({
                ...INITIAL_STATE,
                phase: "planning",
                agentStatus: "Initializing vision agents...",
            }));

            try {
                await streamStoryFromImage(
                    imageB64,
                    prompt,
                    style,
                    numPanels,
                    (event, data) => {
                        setState((prev) => {
                            switch (event) {
                                case "session":
                                    return {
                                        ...prev,
                                        sessionId: (data as { session_id: string }).session_id,
                                    };
                                case "planning":
                                    return {
                                        ...prev,
                                        phase: "planning",
                                        agentStatus: (data as { status: string }).status,
                                    };
                                case "title":
                                    return {
                                        ...prev,
                                        title: (data as { title: string }).title,
                                        mood: (data as { mood?: string }).mood ?? prev.mood,
                                    };
                                case "mood":
                                    return {
                                        ...prev,
                                        mood: (data as { mood: string }).mood,
                                        moodTheme: (data as { theme: MoodTheme }).theme,
                                    };
                                case "characters":
                                    return {
                                        ...prev,
                                        characters: (
                                            data as { characters: CharacterData[] }
                                        ).characters,
                                    };
                                case "caption": {
                                    const captionData = data as unknown as PanelData;
                                    const existing = prev.panels.find(
                                        (p) => p.panel === captionData.panel,
                                    );
                                    if (existing) return prev;
                                    return {
                                        ...prev,
                                        phase: "generating",
                                        agentStatus: `Panel Agent: generating panel ${captionData.panel}...`,
                                        panels: [...prev.panels, { ...captionData, image_base64: null }],
                                    };
                                }
                                case "panel": {
                                    const panelData = data as unknown as PanelData;
                                    return {
                                        ...prev,
                                        panels: prev.panels.map((p) =>
                                            p.panel === panelData.panel
                                                ? { ...p, image_base64: panelData.image_base64 }
                                                : p,
                                        ),
                                    };
                                }
                                case "narration_start":
                                    return {
                                        ...prev,
                                        phase: "narrating",
                                        agentStatus: (data as { status: string }).status,
                                    };
                                case "complete":
                                    return { ...prev, phase: "complete", agentStatus: "" };
                                case "saved":
                                    return { ...prev, storyId: (data as { story_id: string }).story_id };
                                case "error":
                                    return { ...prev, phase: "error", error: (data as { message: string }).message, agentStatus: "" };
                                default:
                                    return prev;
                            }
                        });
                    },
                    controller.signal,
                );
            } catch (err) {
                if ((err as Error).name !== "AbortError") {
                    setState((prev) => ({
                        ...prev,
                        phase: "error",
                        error: (err as Error).message,
                    }));
                }
            }
        },
        [],
    );

    const cancel = useCallback(() => {
        abortRef.current?.abort();
        setState((prev) => ({
            ...prev,
            phase: prev.panels.length ? "complete" : "idle",
            agentStatus: "",
        }));
    }, []);

    const reset = useCallback(() => {
        abortRef.current?.abort();
        setState(INITIAL_STATE);
    }, []);

    const updatePanel = useCallback((panelNum: number, updates: Partial<PanelData>) => {
        setState((prev) => ({
            ...prev,
            panels: prev.panels.map((p) =>
                p.panel === panelNum ? { ...p, ...updates } : p,
            ),
        }));
    }, []);

    return { ...state, generate, generateFromImage, cancel, reset, updatePanel };
}
