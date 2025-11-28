# Architectural Overview

## High-level flow

1. **Upload** – A scanned PDF/image is uploaded via the FastAPI endpoints or demo UI.
2. **Document preparation** – `DocumentLoader` normalizes PDFs into PIL images (per page) or directly loads images.
3. **Quality scoring** – Each page is assessed for blur + lighting (Laplacian variance + brightness) to warn users before verification.
4. **OCR processing**
   - English: Microsoft TrOCR (`microsoft/trocr-base-printed` / `-handwritten`).
   - Non-Latin fallback: EasyOCR (`hi`, `ar`, etc.).
5. **Field parsing** – Heuristic parser maps textual labels (e.g., `Email Id`, `Phone number`) into canonical keys.
6. **Verification** – Submitted data is compared with OCR output via RapidFuzz partial ratios, producing confidence + status per field.
7. **Frontend consumption** – The static demo calls both APIs, visualising extraction, quality, and verification outcomes.

```
[PDF/Image] → DocumentLoader → QualityService
                   ↓
             OCRService (TrOCR/EasyOCR)
                   ↓
        Structured fields + text cache
                   ↓
        VerificationService (RapidFuzz)
                   ↓
           API response / Frontend
```

## Components

| Component | Responsibility |
| --- | --- |
| `backend/app.py` | FastAPI routes (`/api/ocr/extract`, `/api/ocr/verify`, `/health`). |
| `DocumentLoader` | PDF/image normalization, multi-page support. |
| `OCRService` | TrOCR/EasyOCR execution + heuristic field extraction. |
| `QualityService` | Blur & lighting scoring (capture quality hints). |
| `VerificationService` | Field-by-field similarity scoring + status classification. |
| `frontend/` | Demo UI (upload, JSON editing, results viewer). |

## Data flow structure

1. Multipart request (document + metadata) is accepted.
2. Routes call services in order: loader → quality → OCR → parser.
3. Responses include:
   - `document`: filename, page count, language/model hints.
   - `quality`: per-page scores.
   - `fields`: canonical field dictionary.
   - `page_text` + `full_text`.
   - `verification`: optional block with per-field confidence when `/verify` is used.

## Integration touchpoints

- **MOSIP Pre-registration** – once verification passes, POST the structured fields to Pre-Reg API before scheduling appointments.
- **MOSIP Registration Client** – embed these APIs inside the workstation workflow to reduce manual entry; use `verification.comparisons` for operator overrides.
- **Android Registration Client** – reuse the REST endpoints, but enable offline caching for the models.
- **Capture quality** – feed `quality` scores into MOSIP's capture quality UI to prompt re-capture when blur is detected.

## Deployment notes

- Package as a Docker image with GPU support for faster TrOCR inference.
- Use background workers (Celery/RQ) for batch ingestion.
- Cache model weights on disk to avoid repeated downloads (first run fetches from Hugging Face).

