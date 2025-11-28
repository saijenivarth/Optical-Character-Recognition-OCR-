from __future__ import annotations

from typing import Dict, List

from rapidfuzz import fuzz


class VerificationService:
    """Compare submitted form data against OCR results."""

    def verify(
        self, submitted: Dict[str, str], extracted: Dict[str, str]
    ) -> Dict[str, object]:
        comparisons: List[Dict[str, object]] = []
        for key, submitted_value in submitted.items():
            extracted_value = extracted.get(key) or self._find_fallback(key, extracted)
            score = (
                self._string_similarity(submitted_value, extracted_value)
                if extracted_value
                else 0.0
            )
            comparisons.append(
                {
                    "field": key,
                    "submitted": submitted_value,
                    "extracted": extracted_value,
                    "confidence": round(score, 3),
                    "status": self._status_from_score(score),
                }
            )

        overall = (
            sum(item["confidence"] for item in comparisons) / len(comparisons)
            if comparisons
            else 0.0
        )

        return {
            "overall_confidence": round(overall, 3),
            "comparisons": comparisons,
        }

    @staticmethod
    def _string_similarity(a: str, b: str) -> float:
        if not a or not b:
            return 0.0
        return fuzz.partial_ratio(a.lower(), b.lower()) / 100.0

    @staticmethod
    def _status_from_score(score: float) -> str:
        if score >= 0.9:
            return "match"
        if score >= 0.7:
            return "review"
        return "mismatch"

    @staticmethod
    def _find_fallback(key: str, extracted: Dict[str, str]) -> str | None:
        lower_key = key.lower()
        for candidate_key, value in extracted.items():
            if candidate_key.lower() == lower_key:
                return value
        return None

