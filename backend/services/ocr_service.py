from __future__ import annotations

import re
from functools import lru_cache
from typing import Dict, Iterable, List, Optional

import numpy as np
import torch
from PIL import Image
from transformers import TrOCRProcessor, VisionEncoderDecoderModel

try:
    import easyocr
except ImportError:  # pragma: no cover - optional dependency
    easyocr = None


class OCRService:
    """Abstraction over TrOCR (printed + handwritten) and EasyOCR."""

    FIELD_ALIASES = {
        "name": {"name", "fullname", "applicantname", "firstname", "lastname"},
        "middle_name": {"middlename"},
        "age": {"age"},
        "gender": {"gender", "sex"},
        "address": {
            "address",
            "addressline",
            "addressline1",
            "addressline2",
            "address1",
            "address2",
        },
        "city": {"city", "town"},
        "state": {"state"},
        "country": {"country"},
        "pin_code": {"pincode", "pin", "zipcode", "zip"},
        "email": {"email", "emailid"},
        "phone": {"phone", "phonenumber", "mobile", "mobileNumber"},
        "dob": {"dateofbirth", "dob", "birthdate"},
    }

    def __init__(self) -> None:
        self._processor_cache: Dict[str, TrOCRProcessor] = {}
        self._model_cache: Dict[str, VisionEncoderDecoderModel] = {}
        self._easy_reader_cache: Dict[str, "easyocr.Reader"] = {}
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    def extract(
        self,
        pages: Iterable[Image.Image],
        language_hint: str = "en",
        model_variant: str = "printed",
    ) -> Dict[str, object]:
        """Run OCR and return full text + structured field guesses."""

        per_page_text = []
        for page in pages:
            if language_hint.lower() == "en":
                per_page_text.append(
                    self._run_trocr(page, variant=model_variant.lower())
                )
            else:
                per_page_text.append(
                    self._run_easyocr(page, languages=[language_hint, "en"])
                )

        full_text = "\n".join(per_page_text)
        structured_fields = self._extract_structured_fields(per_page_text)

        return {
            "language": language_hint,
            "model_variant": model_variant,
            "pages": len(per_page_text),
            "full_text": full_text,
            "page_text": per_page_text,
            "fields": structured_fields,
        }

    def _run_trocr(self, image: Image.Image, variant: str = "printed") -> str:
        variant = "handwritten" if "hand" in variant else "printed"
        model_id = (
            "microsoft/trocr-small-handwritten"
            if variant == "handwritten"
            else "microsoft/trocr-small-printed"
        )

        processor = self._get_processor(model_id)
        model = self._get_model(model_id)
        pixel_values = processor(images=image, return_tensors="pt").pixel_values.to(
            self.device
        )
        generated_ids = model.generate(pixel_values.to(self.device))
        text = processor.batch_decode(
            generated_ids, skip_special_tokens=True
        )[0].strip()
        return text

    def _run_easyocr(self, image: Image.Image, languages: List[str]) -> str:
        primary_lang = "-".join(sorted(set(languages)))
        reader = self._get_easy_reader(primary_lang, languages)
        results = reader.readtext(np.array(image))
        return "\n".join([r[1] for r in results])

    @lru_cache
    def _normalizer(self, value: str) -> str:
        return re.sub(r"[^a-z0-9]", "", value.lower())

    def _extract_structured_fields(self, pages_text: Iterable[str]) -> Dict[str, str]:
        field_map: Dict[str, str] = {}
        pending_label: Optional[str] = None
        alias_lookup = {
            alias: canonical
            for canonical, aliases in self.FIELD_ALIASES.items()
            for alias in aliases
        }

        for raw_line in "\n".join(pages_text).splitlines():
            line = raw_line.strip()
            if not line:
                continue

            if ":" in line:
                label, value = [part.strip() for part in line.split(":", 1)]
            elif "-" in line and self._normalizer(line.split("-", 1)[0]) in alias_lookup:
                label, value = [part.strip() for part in line.split("-", 1)]
            else:
                label, value = line, ""

            normalized = self._normalizer(label)
            canonical_key = alias_lookup.get(normalized)
            if canonical_key:
                if value:
                    field_map[canonical_key] = value
                    pending_label = None
                else:
                    pending_label = canonical_key
            elif pending_label and value:
                field_map[pending_label] = value
                pending_label = None
            elif pending_label and line and not value:
                field_map[pending_label] = line
                pending_label = None

        return field_map

    def _get_processor(self, model_id: str) -> TrOCRProcessor:
        if model_id not in self._processor_cache:
            self._processor_cache[model_id] = TrOCRProcessor.from_pretrained(model_id)
        return self._processor_cache[model_id]

    def _get_model(self, model_id: str) -> VisionEncoderDecoderModel:
        if model_id not in self._model_cache:
            model = VisionEncoderDecoderModel.from_pretrained(model_id)
            model.to(self.device)
            self._model_cache[model_id] = model
        return self._model_cache[model_id]

    def _get_easy_reader(
        self, cache_key: str, languages: List[str]
    ) -> "easyocr.Reader":
        if easyocr is None:
            raise RuntimeError(
                "easyocr is required for non-English extraction. "
                "Install it via `pip install easyocr`."
            )
        if cache_key not in self._easy_reader_cache:
            self._easy_reader_cache[cache_key] = easyocr.Reader(languages)
        return self._easy_reader_cache[cache_key]

