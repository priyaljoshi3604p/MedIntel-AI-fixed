from fastapi import APIRouter

from services.gemini_service import is_configured

router = APIRouter()


@router.get("/health")
def health():
    return {
        "status": "Backend Running Successfully",
        "gemini_configured": is_configured(),
    }
