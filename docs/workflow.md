# Workflow, Installation & Integration Guide

## Installation

1. **Python environment**
   ```powershell
   cd D:\OCR
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. **Model weights**
   - First request automatically downloads TrOCR weights from Hugging Face (internet required once).
   - For offline deployments cache `~/.cache/huggingface`.
3. **PDF support**
   - Install Poppler and add `pdftoppm.exe` to `PATH`.
4. **Run**
   ```powershell
   uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000
   npx serve frontend
   ```

## Operational workflow

1. **Document intake** – Operators upload scans via UI or directly call `/api/ocr/extract`.
2. **Review OCR output** – UI surfaces `fields`, `quality`, and `page_text`. Operators can manually edit JSON if needed (partial mapping supported).
3. **Verification** – `/api/ocr/verify` compares operator-entered data with OCR fields; mismatches flagged as `review` or `mismatch`.
4. **Correction loop** – Operators adjust their digital form until all `status` values read `match`.
5. **Downstream integration** – Clean, verified payload is pushed to MOSIP Pre-registration, Registration Client, or other systems.

## MOSIP integration blueprint

1. **Pre-registration**
   - After successful verification (`overall_confidence >= 0.9`), call the MOSIP Pre-reg API (`/preregistration/v1/applications`) with the `fields` dictionary.
   - Map canonical fields to MOSIP schema (e.g., `name` → `fullName`, `pin_code` → `postalCode`).
2. **Registration Client**
   - Embed this FastAPI service locally; call `extract` immediately after document capture.
   - Display `quality` scores and highlight pages falling below 0.5.
3. **Android Client**
   - Package models using TorchScript or ONNX for mobile inference (future work).

## Installation guidance for teams

- Provide operators with a shared folder (`samples/`) containing known templates for calibration.
- Pre-run the server so model downloads are cached before an offline field visit.
- Keep `submitted_data` templates for each document type to accelerate verification.

## Manual correction support

- Operators can edit the JSON in the verification form (Step 2) before hitting "Verify".
- Enhance by adding a UI layer that lets users edit the `fields` dictionary and send the corrected payload back to `/verify`.

## Multi-page support

- `DocumentLoader` splits PDFs into per-page images. Responses include `page_text` arrays.
- To extend, persist each page's bounding boxes (future addition) and show overlays in the UI.

