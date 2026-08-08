"""Small shared helper functions used across the backend."""
import os
import re
import uuid
from datetime import datetime, timezone

from utils.constants import (
    ALLOWED_IMAGE_EXT, ALLOWED_PDF_EXT, ALLOWED_AUDIO_EXT,
)


def now_iso() -> str:
    """Current UTC timestamp as an ISO-8601 string."""
    return datetime.now(timezone.utc).isoformat()


def new_id(prefix: str = "") -> str:
    """Generate a short unique id, optionally prefixed (e.g. 'rpt_...')."""
    token = uuid.uuid4().hex[:12]
    return f"{prefix}{token}" if prefix else token


def safe_filename(filename: str) -> str:
    """Strip path separators and unsafe characters from an uploaded filename."""
    filename = os.path.basename(filename or "file")
    filename = re.sub(r"[^A-Za-z0-9_.\-]", "_", filename)
    return filename or "file"


def classify_upload(filename: str) -> str:
    """Return 'images' | 'pdfs' | 'audio' | 'temp' based on file extension."""
    ext = os.path.splitext(filename)[1].lower()
    if ext in ALLOWED_IMAGE_EXT:
        return "images"
    if ext in ALLOWED_PDF_EXT:
        return "pdfs"
    if ext in ALLOWED_AUDIO_EXT:
        return "audio"
    return "temp"


def clamp(value, low, high):
    try:
        return max(low, min(high, value))
    except TypeError:
        return value


def load_prompt(name: str) -> str:
    """Load a prompt template from backend/prompts/<name>.txt."""
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    path = os.path.join(here, "prompts", f"{name}.txt")
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return ""
