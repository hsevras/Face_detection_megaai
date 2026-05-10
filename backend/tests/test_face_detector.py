from __future__ import annotations

import sys

import pytest
from PIL import Image

from app.services import face_detector
from app.services.face_detector import detect


def test_detect_with_face(sample_frame_b64):
    import base64
    import io

    image_bytes = base64.b64decode(sample_frame_b64)
    pil_image = Image.open(io.BytesIO(image_bytes))
    result = detect(pil_image)

    assert result is not None
    assert 0.0 <= result.x_min <= 1.0
    assert 0.0 <= result.y_min <= 1.0
    assert 0.0 <= result.x_max <= 1.0
    assert 0.0 <= result.y_max <= 1.0


def test_detect_without_face():
    blank = Image.new("RGB", (640, 480), color=(255, 255, 255))
    result = detect(blank)
    assert result is None


def test_pixel_coords_consistent(sample_frame_b64):
    import base64
    import io

    image_bytes = base64.b64decode(sample_frame_b64)
    pil_image = Image.open(io.BytesIO(image_bytes))
    result = detect(pil_image)

    if result is not None:
        assert result.px_x_max - result.px_x_min > 0
        assert result.px_y_max - result.px_y_min > 0


def test_no_cv2_import():
    # Ensure importing face_detector does not pull in cv2
    import importlib
    import app.services.face_detector  # noqa: F401

    assert "cv2" not in sys.modules
