from __future__ import annotations

from typing import Dict

import cv2
import numpy as np
from PIL import Image


class QualityService:
    """Provide simple capture quality scores (blur + brightness)."""

    def score(self, image: Image.Image) -> Dict[str, float]:
        np_image = np.array(image.convert("L"))
        laplacian_var = cv2.Laplacian(np_image, cv2.CV_64F).var()
        blur_score = min(laplacian_var / 1000.0, 1.0)

        brightness = np.mean(np.array(image.convert("L"))) / 255.0
        lighting_score = max(min(brightness, 1.0), 0.0)

        overall = max(
            min((blur_score * 0.6 + lighting_score * 0.4), 1.0),
            0.0,
        )

        return {
            "blur_score": round(float(blur_score), 3),
            "lighting_score": round(float(lighting_score), 3),
            "overall_quality": round(float(overall), 3),
        }

