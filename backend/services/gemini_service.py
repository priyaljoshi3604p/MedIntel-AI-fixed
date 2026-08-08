"""Wrapper around the Google Gemini API used by every agent that needs
generative reasoning, vision understanding, or audio understanding.

Fixed vs. the original version:
- No longer raises at import time when GEMINI_API_KEY is missing (that used
  to crash the whole backend on startup). Instead every call fails soft and
  returns a clear message, so the rest of the app keeps working.
- Adds vision (image) and audio input support, reused by ocr_service,
  vision_service and speech_service instead of duplicating client setup.
"""
import os
from dotenv import load_dotenv

from utils.constants import GEMINI_MODEL_TEXT
from utils.logger import get_logger

load_dotenv()
logger = get_logger(__name__)

_api_key = os.getenv("GEMINI_API_KEY")
_client = None
_init_error = None

if _api_key:
    try:
        from google import genai
        _client = genai.Client(api_key=_api_key)
    except Exception as exc:  # pragma: no cover - defensive
        _init_error = str(exc)
        logger.error("Failed to initialize Gemini client: %s", exc)
else:
    _init_error = "GEMINI_API_KEY not set in environment (.env)"
    logger.warning(_init_error)


def is_configured() -> bool:
    return _client is not None


def ask_gemini(prompt: str, system_instruction: str = None) -> str:
    """Send a plain text prompt to Gemini and return the text response."""
    if not _client:
        return f"Gemini is not configured: {_init_error}"
    try:
        config = {"system_instruction": system_instruction} if system_instruction else None
        response = _client.models.generate_content(
            model=GEMINI_MODEL_TEXT,
            contents=prompt,
            config=config,
        )
        return (response.text or "").strip()
    except Exception as e:
        logger.error("Gemini text request failed: %s", e)
        return f"Gemini Error: {e}"


def ask_gemini_with_media(prompt: str, media_bytes: bytes, mime_type: str) -> str:
    """Send a prompt plus one inline media blob (image or audio) to Gemini."""
    if not _client:
        return f"Gemini is not configured: {_init_error}"
    try:
        from google.genai import types
        response = _client.models.generate_content(
            model=GEMINI_MODEL_TEXT,
            contents=[
                types.Part.from_bytes(data=media_bytes, mime_type=mime_type),
                prompt,
            ],
        )
        return (response.text or "").strip()
    except Exception as e:
        logger.error("Gemini media request failed: %s", e)
        return f"Gemini Error: {e}"
