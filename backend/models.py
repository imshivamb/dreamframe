"""Pydantic models for DreamFrame API request/response schemas."""

from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class ArtStyle(str, Enum):
    """Available art styles for graphic novel generation."""
    MANGA = "manga"
    NOIR = "noir"
    WATERCOLOR = "watercolor"
    WESTERN = "western"
    POP_ART = "pop_art"
    FANTASY = "fantasy"


class CameraAngle(str, Enum):
    """Camera angles for panel generation."""
    ESTABLISHING = "establishing"
    CLOSE_UP = "close-up"
    WIDE = "wide"
    OVER_SHOULDER = "over-shoulder"
    BIRDS_EYE = "birds-eye"
    LOW_ANGLE = "low-angle"
    DUTCH_ANGLE = "dutch-angle"


class StoryRequest(BaseModel):
    """Request body for story generation."""
    prompt: str = Field(
        ...,
        min_length=10,
        max_length=2000,
        description="The story narrative to generate a graphic novel from.",
    )
    style: ArtStyle = Field(default=ArtStyle.NOIR)
    num_panels: int = Field(default=4, ge=2, le=6)
    session_id: Optional[str] = Field(
        default=None,
        description="Session ID for story continuation. Omit for new stories.",
    )
    continue_story: bool = Field(default=False)


class GenerateFromImageRequest(BaseModel):
    """Request body for generating a story from an initial image."""
    image_b64: str = Field(..., description="Base64-encoded uploaded image.")
    prompt: Optional[str] = Field(default=None, description="Optional extra prompt.")
    style: ArtStyle = Field(default=ArtStyle.NOIR)
    num_panels: int = Field(default=4, ge=2, le=6)



class RegeneratePanelRequest(BaseModel):
    """Request to regenerate a single panel."""
    session_id: str = Field(..., description="Story session ID")
    panel_num: int = Field(..., ge=1, le=6)
    camera: Optional[CameraAngle] = Field(
        default=None,
        description="Override camera angle for regeneration.",
    )


class RefinePanelRequest(BaseModel):
    """Request to refine an existing panel with a text instruction."""
    session_id: str = Field(..., description="Story session ID")
    panel_num: int = Field(..., ge=1, le=6)
    current_image_b64: str = Field(
        ...,
        description="Base64-encoded current panel image (with data URL prefix).",
    )
    instruction: str = Field(
        ...,
        min_length=3,
        max_length=500,
        description='Edit instruction, e.g. "make it darker" or "add rain".',
    )


class ContinueOptionsRequest(BaseModel):
    """Request branching story continuation options."""
    session_id: str = Field(..., description="Story session ID")


class PanelData(BaseModel):
    """A single panel in the graphic novel."""
    panel_number: int
    panel_type: str = Field(description="Type: 'hero', 'standard', 'wide', 'action'")
    caption: Optional[str] = None
    dialogue: Optional[str] = None
    image_base64: Optional[str] = None
    description: Optional[str] = None
    ambient: Optional[str] = None


class SSEEvent(BaseModel):
    """Server-Sent Event payload."""
    event: str
    data: dict


class StoryMetadata(BaseModel):
    """Metadata for a saved story."""
    story_id: str
    title: str
    prompt: str
    style: ArtStyle
    num_panels: int
    created_at: str
    panels: list[PanelData] = []


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = "ok"
    service: str = "dreamframe-api"
    version: str = "2.0.0"
    architecture: str = "multi-agent (ADK)"
