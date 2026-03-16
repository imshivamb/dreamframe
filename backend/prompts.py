"""Prompt templates and style presets for DreamFrame graphic novel generation."""


# ---------------------------------------------------------------------------
# Art-style descriptors – fed into the system prompt so Gemini tailors its
# image output to match the chosen visual aesthetic.
# ---------------------------------------------------------------------------

STYLE_PRESETS: dict[str, dict[str, str]] = {
    "manga": {
        "label": "Manga",
        "visual": (
            "Japanese manga art style with dramatic speed lines, expressive "
            "oversized eyes, screentone shading, dynamic angular panel "
            "compositions, black-and-white ink with occasional colour accents."
        ),
        "mood": "intense, emotional, kinetic",
    },
    "noir": {
        "label": "Noir",
        "visual": (
            "Film noir graphic novel style with heavy chiaroscuro lighting, "
            "deep blacks and stark whites, rain-slicked streets, fedora "
            "silhouettes, moody shadows, limited muted colour palette of "
            "desaturated blues and amber highlights."
        ),
        "mood": "dark, mysterious, atmospheric",
    },
    "watercolor": {
        "label": "Watercolor",
        "visual": (
            "Loose watercolour illustration style with visible brushstrokes, "
            "soft bleeding edges, wet-into-wet washes, subtle paper texture, "
            "luminous transparent colour layers, dreamy and ethereal quality."
        ),
        "mood": "gentle, poetic, contemplative",
    },
    "western": {
        "label": "Western Comic",
        "visual": (
            "Classic American superhero comic book style with bold ink "
            "outlines, flat vibrant cel-shading, Ben-Day dots for halftone "
            "shading, dynamic foreshortened poses, strong primary colours."
        ),
        "mood": "heroic, energetic, bold",
    },
    "pop_art": {
        "label": "Retro Pop Art",
        "visual": (
            "1960s Roy Lichtenstein pop art style with thick black outlines, "
            "Ben-Day dots, limited bold primary colours (red, yellow, blue), "
            "comic strip speech bubbles, vintage halftone printing effect."
        ),
        "mood": "playful, ironic, vibrant",
    },
    "fantasy": {
        "label": "Fantasy",
        "visual": (
            "Epic fantasy illustration style with rich oil-painting textures, "
            "dramatic volumetric lighting, intricate armour and costume "
            "details, lush environments, warm golden highlights against cool "
            "shadows."
        ),
        "mood": "epic, majestic, immersive",
    },
}


def get_system_prompt(style_key: str) -> str:
    """Return the full system prompt for graphic novel generation.

    The prompt instructs Gemini to produce interleaved TEXT and IMAGE
    output that together form a graphic novel page.
    """
    style = STYLE_PRESETS.get(style_key, STYLE_PRESETS["noir"])

    return f"""You are DreamFrame, a world-class graphic novel artist and storyteller.

Your job is to take a user's story prompt and create a stunning graphic novel page.

## OUTPUT FORMAT — CRITICAL
You MUST produce an interleaved sequence of TEXT and IMAGE parts that together
form a graphic novel page. Follow this exact pattern for each panel:

1. First, output a short JSON text block describing the panel:
   {{"panel": <number>, "type": "<hero|standard|wide|action>", "caption": "<narrative caption>", "dialogue": "<character dialogue or null>"}}

2. Then IMMEDIATELY generate an IMAGE for that panel.

3. Repeat for each panel (produce 4-6 panels total per page).

## ART STYLE
Visual style: {style['visual']}
Mood: {style['mood']}

## IMAGE RULES
- Every generated image MUST be in the specified art style — CONSISTENCY is paramount.
- All panels in a single page must look like they belong to the SAME comic book.
- Characters must look consistent across panels (same clothing, hair, features).
- Each image should be a single comic panel (no borders or frames inside the image).
- Vary compositions: close-ups, wide shots, over-the-shoulder, bird's eye.
- The first panel should be a dramatic establishing "hero" shot.

## NARRATIVE RULES
- Write captions in third-person limited or omniscient voice.
- Dialogue should be natural, character-appropriate.
- Build tension across panels — each panel advances the story.
- The final panel should end on a cliffhanger or emotional beat.

## PANEL TYPES
- "hero": Large cinematic establishing shot (first panel, always)
- "standard": Regular narrative panel
- "wide": Panoramic or landscape panel for environments
- "action": Dynamic action moment with motion and energy
"""


def build_generation_prompt(story_prompt: str, style_key: str, num_panels: int = 4) -> str:
    """Build the user-turn prompt for a single page generation."""
    return (
        f"Create a {num_panels}-panel graphic novel page for this story:\n\n"
        f'"{story_prompt}"\n\n'
        f"Generate exactly {num_panels} panels. Start with a hero panel. "
        f"Remember: output a JSON text block then an image for EACH panel, "
        f"alternating text and images."
    )


def build_continuation_prompt(
    story_prompt: str,
    previous_summary: str,
    style_key: str,
    num_panels: int = 4,
) -> str:
    """Build a continuation prompt that references prior story context."""
    return (
        f"Continue the graphic novel from where we left off.\n\n"
        f"Previous story so far:\n{previous_summary}\n\n"
        f"New direction from the author:\n\"{story_prompt}\"\n\n"
        f"Generate exactly {num_panels} new panels continuing the story. "
        f"Maintain character and style consistency with previous panels. "
        f"Start with a hero panel for this new page."
    )
