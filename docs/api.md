# API Reference

## 1. OCR Extraction API

- **URL:** `POST /api/ocr/extract`
- **Content-Type:** `multipart/form-data`
- **Parameters**
  - `document` (file, required) – PDF/Image.
  - `language_hint` (string, default `en`) – ISO code passed to OCR service.
  - `model_variant` (string, default `printed`) – `printed` or `handwritten` for TrOCR.
- **Response**

```json
{
  "document": {
    "filename": "form.png",
    "pages": 1,
    "language_hint": "en",
    "model_variant": "printed"
  },
  "quality": [
    {
      "blur_score": 0.82,
      "lighting_score": 0.61,
      "overall_quality": 0.74
    }
  ],
  "language": "en",
  "model_variant": "printed",
  "pages": 1,
  "full_text": "Registration Form ...",
  "page_text": ["Registration Form ..."],
  "fields": {
    "name": "Ananya Sharma",
    "age": "29",
    "gender": "Female",
    "address": "123, MG Road, Bengaluru, Karnataka - 560001",
    "email": "ananya.sharma@example.com",
    "phone": "+91-9876543210"
  }
}
```

## 2. Verification API

- **URL:** `POST /api/ocr/verify`
- **Content-Type:** `multipart/form-data`
- **Parameters**
  - `document` (file, required).
  - `submitted_data` (string, required) – JSON object with fields captured from the digital form.
  - `language_hint`, `model_variant` – same as extraction.
- **Response**

```json
{
  "...": "... base extraction payload ...",
  "verification": {
    "overall_confidence": 0.93,
    "comparisons": [
      {
        "field": "name",
        "submitted": "Ananya Sharma",
        "extracted": "Ananya Sharma",
        "confidence": 0.99,
        "status": "match"
      },
      {
        "field": "phone",
        "submitted": "+91-9876543211",
        "extracted": "+91-9876543210",
        "confidence": 0.86,
        "status": "review"
      }
    ]
  }
}
```

`status` thresholds:

- `match` ≥ 0.90
- `review` ≥ 0.70 & < 0.90
- `mismatch` < 0.70

## Sample HTTPie / curl

```bash
http --form POST :8000/api/ocr/extract \
  document@samples/ananya_form.png \
  language_hint=en \
  model_variant=printed
```

```bash
http --form POST :8000/api/ocr/verify \
  document@samples/ananya_form.png \
  submitted_data='{"name":"Ananya Sharma","phone":"+91-9876543210"}'
```

## Error responses

| Status | Reason |
| --- | --- |
| `400` | Unsupported file format, invalid JSON, or missing parameters. |
| `422` | FastAPI validation failure. |
| `500` | Unexpected OCR/model errors (check logs). |

## Extensibility hooks

- Extend `OCRService.FIELD_ALIASES` to support more form templates.
- Replace `VerificationService._string_similarity` with MOSIP-certified matchers or integrate with MOSIP ID policy engines.
- Implement persistence (e.g., PostgreSQL) by storing the full OCR payload + verification block for audits.

