from __future__ import annotations

from PIL import Image, ImageDraw

from app.services.face_detector import DetectionResult


def draw(image: Image.Image, result: DetectionResult) -> Image.Image:
    annotated = image.copy()
    canvas = ImageDraw.Draw(annotated)
    canvas.rectangle(
        [(result.px_x_min, result.px_y_min), (result.px_x_max, result.px_y_max)],
        outline=(0, 255, 0),
        width=3,
    )
    return annotated
