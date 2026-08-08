"""File upload endpoint.

Fixes vs. the original version:
- The old UPLOAD_FOLDER was a relative path resolved against whatever
  directory the process happened to be started from, and every file was
  dumped flat into it with the raw client filename (path-traversal risk,
  silent overwrite risk, no size/type limits).
- Now: files are validated by extension and size, renamed to a random id
  (original name preserved separately), routed into images/pdfs/audio
  subfolders, and recorded in the database so /api/analyze can look them
  up by id instead of trusting a client-supplied path.
"""
import os

from fastapi import APIRouter, UploadFile, File, HTTPException

from database.db import save_upload
from models.schemas import UploadResponse
from utils.constants import ALLOWED_EXTENSIONS, MAX_UPLOAD_SIZE_BYTES
from utils.helpers import classify_upload, new_id, now_iso, safe_filename

router = APIRouter()

UPLOAD_ROOT = os.getenv("UPLOAD_DIR", "uploads")
for sub in ("images", "pdfs", "audio", "temp"):
    os.makedirs(os.path.join(UPLOAD_ROOT, sub), exist_ok=True)


@router.post("/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...)):
    filename = safe_filename(file.filename or "upload")
    ext = os.path.splitext(filename)[1].lower()

    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Allowed: {sorted(ALLOWED_EXTENSIONS)}",
        )

    contents = await file.read()
    if len(contents) > MAX_UPLOAD_SIZE_BYTES:
        raise HTTPException(status_code=413, detail="File exceeds maximum upload size.")
    if not contents:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    category = classify_upload(filename)
    upload_id = new_id("up_")
    stored_name = f"{upload_id}_{filename}"
    stored_path = os.path.join(UPLOAD_ROOT, category, stored_name)

    with open(stored_path, "wb") as buffer:
        buffer.write(contents)

    save_upload(
        upload_id=upload_id,
        created_at=now_iso(),
        original_name=filename,
        stored_path=stored_path,
        category=category,
    )

    return UploadResponse(
        upload_id=upload_id,
        filename=filename,
        category=category,
        message="File uploaded successfully",
    )
