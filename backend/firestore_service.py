"""Firestore service for persisting DreamFrame stories."""

import logging
import os
from datetime import datetime, timezone
from typing import Optional
from uuid import uuid4

logger = logging.getLogger(__name__)

# Firestore client is lazily initialised so the app can start without
# Firestore credentials during local development.
_db = None


def _get_db():
    """Lazily initialise and return the Firestore client."""
    global _db
    if _db is None:
        try:
            from google.cloud import firestore
            _db = firestore.AsyncClient(
                project=os.getenv("GCP_PROJECT_ID"),
            )
        except Exception as exc:
            logger.warning("Firestore unavailable — stories will NOT be persisted: %s", exc)
            return None
    return _db


COLLECTION = "stories"


async def save_story(
    prompt: str,
    style: str,
    title: str,
    panels: list[dict],
) -> Optional[str]:
    """Save a generated story to Firestore.  Returns the story_id or None."""
    db = _get_db()
    if db is None:
        return None

    story_id = uuid4().hex[:12]
    doc = {
        "story_id": story_id,
        "title": title,
        "prompt": prompt,
        "style": style,
        "num_panels": len(panels),
        "panels": panels,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    try:
        await db.collection(COLLECTION).document(story_id).set(doc)
        logger.info("Saved story %s", story_id)
        return story_id
    except Exception as exc:
        logger.error("Failed to save story: %s", exc)
        return None


async def list_stories(limit: int = 20) -> list[dict]:
    """Return the most recent stories (metadata only, no images)."""
    db = _get_db()
    if db is None:
        return []

    try:
        query = (
            db.collection(COLLECTION)
            .order_by("created_at", direction="DESCENDING")
            .limit(limit)
        )
        docs = query.stream()
        results = []
        async for doc in docs:
            d = doc.to_dict()
            # Strip heavy base64 images from listing
            for panel in d.get("panels", []):
                panel.pop("image_base64", None)
            results.append(d)
        return results
    except Exception as exc:
        logger.error("Failed to list stories: %s", exc)
        return []


async def get_story(story_id: str) -> Optional[dict]:
    """Retrieve a single story by ID (including images)."""
    db = _get_db()
    if db is None:
        return None

    try:
        doc = await db.collection(COLLECTION).document(story_id).get()
        if doc.exists:
            return doc.to_dict()
        return None
    except Exception as exc:
        logger.error("Failed to get story %s: %s", story_id, exc)
        return None
