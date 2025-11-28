from __future__ import annotations

import io
from dataclasses import dataclass
from typing import List

from pdf2image import convert_from_bytes
from PIL import Image


@dataclass
class LoadedDocument:
    """Container for prepared PIL images that can be fed to OCR."""

    pages: List[Image.Image]
    filename: str
    content_type: str | None = None


class DocumentLoader:
    """Utility helpers to convert uploads (PDF or image) into PIL images."""

    SUPPORTED_CONTENT_TYPES = {
        "application/pdf",
        "image/png",
        "image/jpeg",
        "image/jpg",
        "image/webp",
    }

    @staticmethod
    def _ensure_supported(content_type: str | None) -> None:
        if content_type is None:
            return
        if content_type.lower() not in DocumentLoader.SUPPORTED_CONTENT_TYPES:
            raise ValueError(f"Unsupported content type: {content_type}")

    @staticmethod
    def from_upload(
        filename: str,
        content: bytes,
        content_type: str | None = None,
        dpi: int = 220,
    ) -> LoadedDocument:
        """Return a LoadedDocument with PIL images for downstream OCR."""

        DocumentLoader._ensure_supported(content_type)
        suffix = (filename or "").lower()

        if suffix.endswith(".pdf") or (content_type and "pdf" in content_type):
            pages = convert_from_bytes(content, dpi=dpi)
        else:
            image = Image.open(io.BytesIO(content)).convert("RGB")
            pages = [image]

        return LoadedDocument(pages=pages, filename=filename, content_type=content_type)

