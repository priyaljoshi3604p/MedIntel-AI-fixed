"""Image understanding for medical photos (rashes, wounds, scans, charts...).

Uses Gemini's multimodal vision support. No local computer-vision model is
bundled, since that would require large model weights this project doesn't
ship with.
"""
import mimetypes

from services.gemini_service import ask_gemini_with_media
from utils.helpers import load_prompt

_VISION_PROMPT = load_prompt("vision_prompt") or (
    "Describe visible findings in this medical image in neutral clinical "
    "language. Do not provide a definitive diagnosis."
)


def analyze_image(image_path: str) -> str:
    try:
        with open(image_path, "rb") as f:
            data = f.read()
    except OSError as e:
        return f"Could not read image file: {e}"

    mime_type = mimetypes.guess_type(image_path)[0] or "image/jpeg"
    return ask_gemini_with_media(_VISION_PROMPT, data, mime_type)
