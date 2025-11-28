# OCR Extraction & Verification Toolkit

Medium-complexity reference implementation that demonstrates how to:

1. Extract text and structured fields from scanned PDFs or images through Microsoft TrOCR (printed/handwritten) with an EasyOCR fallback for non-Latin languages.
2. Auto-fill application forms with the extracted fields.
3. Verify submitted form data against the OCR results with per-field confidence, status, and capture quality scoring.
4. Provide a lightweight web demo plus detailed documentation for architecture, APIs, and test guidance.

## Quick start

```powershell
cd D:\OCR
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000
```

Serve the static frontend (any HTTP server works, e.g. `npx serve frontend`) and point it to `http://localhost:8000`.

> **Note:** PDF conversion requires [Poppler](https://github.com/oschwartz10612/poppler-windows/releases/) on Windows. Update the `PATH` or set the `POPPLER_PATH` environment variable if `pdf2image` cannot find `pdftoppm`.

## Repository structure

- `backend/` – FastAPI app, OCR/verification/quality services.
- `frontend/` – Static demo showcasing both APIs.
- `docs/` – Architecture, API reference, workflow, and test scenarios.
- `samples/` – Place provided registration-form images or MOSIP documents here for local testing.
- `tests/` – Example HTTP requests + sample payloads.

## Deliverables & next steps

- **Source code:** this repository.
- **Demo video:** record the frontend interacting with both endpoints (placeholder to be produced).
- **Presentation deck:** summarize architecture, demo flow, MOSIP integration ideas (placeholder).
- **Documentation:** see `docs/` folder for detailed workflows and API specs.

Suggested enhancements:

- Persist OCR output to a database and integrate MOSIP pre-registration APIs.
- Highlight bounding boxes with low confidence in the UI.
- Introduce queue-based processing for batch uploads.
- Extend the parser dictionaries for additional document templates.

