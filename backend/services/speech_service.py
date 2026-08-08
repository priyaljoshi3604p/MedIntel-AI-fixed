"""Audio understanding (patient voice notes describing symptoms, etc.).

Uses Gemini's native audio understanding rather than a separate
speech-to-text engine, so no extra system packages (ffmpeg, portaudio) are
required for this to work out of the box.
"""
import mimetypes

from services.gemini_service import ask_gemini_with_media

_AUDIO_PROMPT = (
    "This audio is a patient describing their symptoms. Transcribe it, then "
    "on a new line starting with 'Summary:' give a one-sentence neutral "
    "summary of the symptoms mentioned."
)

_MIME_OVERRIDES = {
    ".wav": "audio/wav",
    ".mp3": "audio/mp3",
    ".m4a": "audio/mp4",
    ".ogg": "audio/ogg",
    ".webm": "audio/webm",
}


def transcribe_audio(audio_path: str) -> str:
    try:
        with open(audio_path, "rb") as f:
            data = f.read()
    except OSError as e:
        return f"Could not read audio file: {e}"

    ext = "." + audio_path.rsplit(".", 1)[-1].lower() if "." in audio_path else ""
    mime_type = _MIME_OVERRIDES.get(ext) or mimetypes.guess_type(audio_path)[0] or "audio/wav"
    return ask_gemini_with_media(_AUDIO_PROMPT, data, mime_type)
