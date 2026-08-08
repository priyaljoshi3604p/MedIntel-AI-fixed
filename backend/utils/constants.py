"""Application-wide constants for MedIntel-AI backend."""

# --- File upload settings ---
ALLOWED_IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}
ALLOWED_PDF_EXT = {".pdf"}
ALLOWED_AUDIO_EXT = {".wav", ".mp3", ".m4a", ".ogg", ".webm"}
ALLOWED_EXTENSIONS = ALLOWED_IMAGE_EXT | ALLOWED_PDF_EXT | ALLOWED_AUDIO_EXT

MAX_UPLOAD_SIZE_MB = 20
MAX_UPLOAD_SIZE_BYTES = MAX_UPLOAD_SIZE_MB * 1024 * 1024

# --- Vitals normal ranges (adult, general reference only) ---
VITALS_RANGES = {
    "temperature": {"low": 36.1, "high": 37.8, "unit": "C"},
    "heart_rate": {"low": 60, "high": 100, "unit": "bpm"},
    "oxygen_saturation": {"low": 95, "high": 100, "unit": "%"},
    "systolic": {"low": 90, "high": 130, "unit": "mmHg"},
    "diastolic": {"low": 60, "high": 85, "unit": "mmHg"},
}

# --- Triage levels ---
TRIAGE_LOW = "Low"
TRIAGE_MEDIUM = "Medium"
TRIAGE_HIGH = "High"
TRIAGE_EMERGENCY = "Emergency"

TRIAGE_LEVELS = [TRIAGE_LOW, TRIAGE_MEDIUM, TRIAGE_HIGH, TRIAGE_EMERGENCY]

# Keywords that should always escalate triage to Emergency regardless of score
EMERGENCY_SYMPTOM_KEYWORDS = [
    "chest pain", "can't breathe", "cannot breathe", "difficulty breathing",
    "severe bleeding", "unconscious", "unresponsive", "stroke", "seizure",
    "suicidal", "anaphylaxis", "not breathing", "severe allergic reaction",
]

DISCLAIMER = (
    "MedIntel-AI provides general, AI-generated informational support only. "
    "It is not a medical device and does not provide a diagnosis. Always consult "
    "a qualified healthcare professional for medical advice, and call your local "
    "emergency number immediately for a medical emergency."
)

GEMINI_MODEL_TEXT = "gemini-2.5-flash"
GEMINI_MODEL_VISION = "gemini-2.5-flash"
