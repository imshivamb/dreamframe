/**
 * useVoiceNarration — continuous voice input with sentence detection.
 *
 * Uses Web Speech API in continuous mode and auto-triggers panel generation
 * when natural sentence boundaries are detected (punctuation or pauses).
 */

import { useCallback, useEffect, useRef, useState } from "react";

interface VoiceNarrationState {
    isListening: boolean;
    transcript: string;
    sentences: string[];
    currentSentence: string;
    isSpeechSupported: boolean;
}

interface UseVoiceNarrationOptions {
    /** How many sentences to accumulate before triggering generation */
    sentencesPerTrigger?: number;
    /** Called when enough sentences accumulate */
    onTrigger?: (sentences: string[]) => void;
}

export function useVoiceNarration(options: UseVoiceNarrationOptions = {}) {
    const { sentencesPerTrigger = 2, onTrigger } = options;

    const [state, setState] = useState<VoiceNarrationState>({
        isListening: false,
        transcript: "",
        sentences: [],
        currentSentence: "",
        isSpeechSupported:
            typeof window !== "undefined" &&
            ("SpeechRecognition" in window || "webkitSpeechRecognition" in window),
    });

    const recognitionRef = useRef<SpeechRecognition | null>(null);
    const pendingSentencesRef = useRef<string[]>([]);
    const triggerCallbackRef = useRef(onTrigger);
    triggerCallbackRef.current = onTrigger;

    // Initialize speech recognition
    useEffect(() => {
        if (!state.isSpeechSupported) return;

        const SpeechRecognition =
            (window as unknown as { SpeechRecognition?: typeof window.SpeechRecognition }).SpeechRecognition ??
            (window as unknown as { webkitSpeechRecognition?: typeof window.SpeechRecognition }).webkitSpeechRecognition;

        if (!SpeechRecognition) return;

        const recognition = new SpeechRecognition();
        recognition.continuous = true;
        recognition.interimResults = true;
        recognition.lang = "en-US";


        recognition.onresult = (event: any) => {
            let interim = "";
            let final = "";

            for (let i = (event.resultIndex ?? 0); i < event.results.length; i++) {
                const result = event.results[i];
                if (result.isFinal) {
                    final += result[0].transcript;
                } else {
                    interim += result[0].transcript;
                }
            }

            if (final) {
                // Split into sentences by punctuation
                const newSentences = final
                    .split(/(?<=[.!?])\s+/)
                    .map((s) => s.trim())
                    .filter(Boolean);

                setState((prev) => {
                    const allSentences = [...prev.sentences, ...newSentences];
                    return {
                        ...prev,
                        transcript: prev.transcript + " " + final,
                        sentences: allSentences,
                        currentSentence: "",
                    };
                });

                // Track pending sentences for trigger
                pendingSentencesRef.current.push(...newSentences);
                if (pendingSentencesRef.current.length >= sentencesPerTrigger) {
                    const batch = pendingSentencesRef.current.splice(0);
                    triggerCallbackRef.current?.(batch);
                }
            }

            setState((prev) => ({ ...prev, currentSentence: interim }));
        };

        recognition.onerror = (event: any) => {
            if (event.error !== "no-speech") {
                console.error("Speech recognition error:", event.error);
            }
        };

        recognition.onend = () => {
            // Restart if still meant to be listening
            setState((prev) => {
                if (prev.isListening) {
                    try {
                        recognition.start();
                    } catch { /* already started */ }
                }
                return prev;
            });
        };

        recognitionRef.current = recognition;

        return () => {
            recognition.stop();
        };
    }, [state.isSpeechSupported, sentencesPerTrigger]);

    const startListening = useCallback(() => {
        if (!recognitionRef.current) return;
        try {
            recognitionRef.current.start();
            setState((prev) => ({ ...prev, isListening: true }));
        } catch { /* already started */ }
    }, []);

    const stopListening = useCallback(() => {
        recognitionRef.current?.stop();
        setState((prev) => ({ ...prev, isListening: false }));

        // Flush remaining sentences
        if (pendingSentencesRef.current.length > 0) {
            const batch = pendingSentencesRef.current.splice(0);
            triggerCallbackRef.current?.(batch);
        }
    }, []);

    const resetTranscript = useCallback(() => {
        pendingSentencesRef.current = [];
        setState((prev) => ({
            ...prev,
            transcript: "",
            sentences: [],
            currentSentence: "",
        }));
    }, []);

    return {
        ...state,
        startListening,
        stopListening,
        resetTranscript,
    };
}
