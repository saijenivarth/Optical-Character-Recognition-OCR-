# Test Scenarios & Sample Data

| ID | Scenario | Steps | Expected result |
| --- | --- | --- | --- |
| T1 | Printed form extraction | Upload `samples/ananya_form.png` via `/api/ocr/extract`. | Fields populated with name/age/gender/address/email/phone; quality scores between 0.6–1.0. |
| T2 | Handwritten note extraction | Upload Abigail handwritten note with `model_variant=handwritten`. | Non-empty fields (`first name`, `address line1`, etc.) extracted; `page_text` contains full content. |
| T3 | Verification success | Use API 2 with matching JSON (name, phone). | `overall_confidence >= 0.9`, all statuses `match`. |
| T4 | Verification mismatch | Modify one field (e.g., `phone`). | That field flagged as `review`/`mismatch`; others remain `match`. |
| T5 | Multi-page PDF | Upload any 2-page PDF. | `pages`=2, `quality` array length 2, `page_text` length 2. |
| T6 | Hindi language fallback | Upload Hindi sample with `language_hint=hi`. | EasyOCR path is used, response `language=hi`. |

## HTTP collection

- `tests/requests.http` contains ready-to-run VS Code REST Client samples with placeholder paths.
- `tests/sample_payload.json` stores example form data for verification.

## Test data guidance

1. Save provided registration images inside `samples/`.
2. For PDFs, ensure at least 150 DPI scanning.
3. For MOSIP validation, craft JSON payloads with canonical keys (`name`, `gender`, `dob`, etc.).

