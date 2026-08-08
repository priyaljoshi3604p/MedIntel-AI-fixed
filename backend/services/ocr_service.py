"""Text extraction from images (e.g. photographed lab reports, prescriptions).

Primary path: Gemini vision (works out of the box, no system dependency).
Optional fallback: pytesseract, used only if it and the `tesseract` binary
are already installed on the host - never required.
"""
import mimetypes

from services.gemini_service import ask_gemini_with_media
from utils.logger import get_logger

logger = get_logger(__name__)

_OCR_PROMPT = (
    "Extract all readable text from this image exactly as written, preserving "
    "line breaks and structure as best you can. If it looks like a medical "
    "document (lab report, prescription, discharge summary), keep field "
    "labels and values together. Return only the extracted text, no commentary."
)


def extract_text(image_path: str) -> str:
    text = _extract_with_gemini(image_path)
    if text and not text.startswith("Gemini Error") and not text.startswith("Gemini is not configured"):
        return text

    fallback = _extract_with_tesseract(image_path)
    if fallback:
        return fallback

    return text  # return whatever Gemini said, even if it was an error/empty


def _extract_with_gemini(image_path: str) -> str:
    try:
        with open(image_path, "rb") as f:
            data = f.read()
    except OSError as e:
        return f"Could not read image file: {e}"
    mime_type = mimetypes.guess_type(image_path)[0] or "image/jpeg"
    return ask_gemini_with_media(_OCR_PROMPT, data, mime_type)


def _extract_with_tesseract(image_path: str) -> str:
    try:
        import pytesseract
        from PIL import Image
    except ImportError:
        return ""
    try:
        return pytesseract.image_to_string(Image.open(image_path)).strip()
    except Exception as e:  # pragma: no cover - depends on host binary
        logger.info("pytesseract fallback unavailable: %s", e)
        return ""
