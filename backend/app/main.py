from __future__ import annotations

import io
import logging
import os

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image, UnidentifiedImageError

from app.auth import optional_user_id, required_user_id
from app.history import delete_history, get_user_history, save_history
from app.model_ai import PicTruthAIDetector
from app.model_edit import PicTruthEditDetector

logger = logging.getLogger("pictruth")

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
ALLOWED_CONTENT_TYPES = {"image/png", "image/jpeg", "image/webp"}
DEFAULT_ORIGINS = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:5174,http://127.0.0.1:5174"
ALLOWED_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", DEFAULT_ORIGINS).split(",") if o.strip()]

app = FastAPI(title="PicTruth-CH Detector", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

print("[INFO] Loading AI detector...")
ai_detector = PicTruthAIDetector()
print("[INFO] Loading edit detector...")
edit_detector = PicTruthEditDetector()


async def _read_image(file: UploadFile) -> Image.Image:
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(status_code=415, detail="Unsupported file type. Use PNG, JPG or WebP.")

    content = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File too large. The limit is 10 MB.")

    try:
        img = Image.open(io.BytesIO(content))
        img.load()
        return img.convert("RGB")
    except (UnidentifiedImageError, OSError):
        raise HTTPException(status_code=400, detail="The file is not a readable image.")


async def _run_scan(detector, scan_type, labels, file, user_id):
    img = await _read_image(file)

    try:
        # Model inference is CPU-bound; keep it off the event loop.
        result = await run_in_threadpool(detector.predict, img)
    except RuntimeError as e:
        logger.error("Model unavailable: %s", e)
        raise HTTPException(status_code=503, detail="The detection model is unavailable right now.")

    ai_prob = result["proba_ai_generated"]
    real_prob = result["proba_real"]
    positive_label, negative_label = labels
    label = positive_label if ai_prob >= 0.5 else negative_label

    saved = False
    if user_id:
        try:
            save_history(
                user_id=user_id,
                file_name=file.filename or "image",
                scan_type=scan_type,
                ai_prob=ai_prob,
                real_prob=real_prob,
                result=label,
            )
            saved = True
        except Exception:
            # The scan result is still useful even if the history write fails.
            logger.exception("Failed to save history")

    return {
        "status": "ok",
        "model": detector.name,
        "ai_probability": ai_prob,
        "real_probability": real_prob,
        "label": label,
        "saved": saved,
    }


@app.post("/predict/ai")
async def predict_ai(
    file: UploadFile = File(...),
    user_id: str | None = Depends(optional_user_id),
):
    return await _run_scan(
        ai_detector, "ai", ("AI Generated", "Real Image"), file, user_id
    )


@app.post("/predict/edit")
async def predict_edit(
    file: UploadFile = File(...),
    user_id: str | None = Depends(optional_user_id),
):
    return await _run_scan(
        edit_detector, "edit", ("Edited Image", "Original Image"), file, user_id
    )


@app.get("/history")
def fetch_history(user_id: str = Depends(required_user_id)):
    return {"history": get_user_history(user_id)}


@app.delete("/history/{item_id}")
def delete_history_item(item_id: str, user_id: str = Depends(required_user_id)):
    if not delete_history(item_id, user_id):
        raise HTTPException(status_code=404, detail="History item not found")
    return {"status": "deleted", "id": item_id}


@app.get("/health")
def health():
    return {
        "status": "ok",
        "models": {
            "ai_detector": ai_detector.is_ready,
            "edit_detector": edit_detector.is_ready,
        },
    }
