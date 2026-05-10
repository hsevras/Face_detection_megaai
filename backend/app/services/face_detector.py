from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import mediapipe as mp
import numpy as np
from PIL import Image

from app.config import settings

_mp_face_detection = mp.solutions.face_detection

import threading
_local = threading.local()

def _get_detector() -> _mp_face_detection.FaceDetection:
    if not hasattr(_local, "detector"):
        _local.detector = _mp_face_detection.FaceDetection(
            model_selection=0,
            min_detection_confidence=settings.MEDIAPIPE_MIN_DETECTION_CONFIDENCE,
        )
    return _local.detector


@dataclass
class DetectionResult:
    # Normalized (0–1) bounding box
    x_min: float
    y_min: float
    x_max: float
    y_max: float
    confidence: float
    # Pixel-space bounding box
    px_x_min: int
    px_y_min: int
    px_x_max: int
    px_y_max: int

    def to_dict(self) -> dict:
        return {
            "x_min": self.x_min,
            "y_min": self.y_min,
            "x_max": self.x_max,
            "y_max": self.y_max,
            "confidence": self.confidence,
            "px_x_min": self.px_x_min,
            "px_y_min": self.px_y_min,
            "px_x_max": self.px_x_max,
            "px_y_max": self.px_y_max,
        }


def detect(pil_image: Image.Image) -> Optional[DetectionResult]:
    detector = _get_detector()
    rgb_array = np.array(pil_image.convert("RGB"))
    width, height = pil_image.size

    results = detector.process(rgb_array)

    if not results.detections:
        return None

    detection = results.detections[0]
    bbox = detection.location_data.relative_bounding_box
    score = detection.score[0]

    x_min = max(0.0, bbox.xmin)
    y_min = max(0.0, bbox.ymin)
    x_max = min(1.0, bbox.xmin + bbox.width)
    y_max = min(1.0, bbox.ymin + bbox.height)

    return DetectionResult(
        x_min=x_min,
        y_min=y_min,
        x_max=x_max,
        y_max=y_max,
        confidence=float(score),
        px_x_min=int(x_min * width),
        px_y_min=int(y_min * height),
        px_x_max=int(x_max * width),
        px_y_max=int(y_max * height),
    )
