/**
 * useMoodTheme — applies mood-based CSS custom properties for adaptive UI.
 *
 * Smoothly transitions the app's visual atmosphere based on the story's mood.
 */

import { useEffect, useRef } from "react";
import type { MoodTheme } from "../types";

export function useMoodTheme(theme: MoodTheme | null) {
    const prevThemeRef = useRef<MoodTheme | null>(null);

    useEffect(() => {
        if (!theme) return;
        if (
            prevThemeRef.current &&
            prevThemeRef.current.hue === theme.hue &&
            prevThemeRef.current.saturation === theme.saturation
        ) {
            return;
        }
        prevThemeRef.current = theme;

        const root = document.documentElement;

        // Apply mood variables — CSS transitions handle the smooth shift
        root.style.setProperty("--mood-hue", theme.hue);
        root.style.setProperty("--mood-saturation", theme.saturation);
        root.style.setProperty("--mood-accent", theme.accent);
        root.style.setProperty("--mood-shadow-depth", theme.shadow);

        // Add mood transition class
        root.classList.add("mood-transitioning");
        const timer = setTimeout(() => {
            root.classList.remove("mood-transitioning");
        }, 1200);

        return () => clearTimeout(timer);
    }, [theme]);
}
