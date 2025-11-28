from __future__ import annotations

import json
from typing import Any, Dict

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from backend.services.document_loader import DocumentLoader
from backend.services.ocr_service import OCRService
from backend.services.quality_service import QualityService
from backend.services.verification_service import VerificationService

app = FastAPI(
    title="OCR Extraction & Verification APIs",
    description="Extract fields from scanned documents and verify against submissions.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ocr_service = OCRService()
verification_service = VerificationService()
quality_service = QualityService()


@app.post("/api/ocr/extract")
async def extract_text(
    document: UploadFile = File(...),
    language_hint: str = Form("en"),
    model_variant: str = Form("printed"),
) -> Dict[str, Any]:
    """OCR Extraction API endpoint."""

    content = await document.read()
    try:
        loaded = DocumentLoader.from_upload(
            filename=document.filename or "uploaded",
            content=content,
            content_type=document.content_type,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    ocr_payload = ocr_service.extract(
        pages=loaded.pages,
        language_hint=language_hint,
        model_variant=model_variant,
    )

    quality_scores = [
        quality_service.score(page) for page in loaded.pages
    ]

    return {
        "document": {
            "filename": loaded.filename,
            "pages": len(loaded.pages),
            "language_hint": language_hint,
            "model_variant": model_variant,
        },
        "quality": quality_scores,
        **ocr_payload,
    }


@app.post("/api/ocr/verify")
async def verify_document(
    document: UploadFile = File(...),
    submitted_data: str = Form(...),
    language_hint: str = Form("en"),
    model_variant: str = Form("printed"),
) -> Dict[str, Any]:
    """Compare provided form data with the OCR result."""

    try:
        parsed_data = json.loads(submitted_data)
    except json.JSONDecodeError as exc:
        raise HTTPException(
            status_code=400, detail="submitted_data must be valid JSON"
        ) from exc

    extract_response = await extract_text(document, language_hint, model_variant)
    comparisons = verification_service.verify(
        submitted=parsed_data, extracted=extract_response.get("fields", {})
    )

    extract_response["verification"] = comparisons
    return extract_response


@app.get("/health")
async def healthcheck() -> Dict[str, str]:
    return {"status": "ok"}

