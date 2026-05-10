from __future__ import annotations

from typing import Optional

from pydantic import BaseModel


class WSFrameIn(BaseModel):
    frame: str          # base64-encoded JPEG
    session_id: str


class WSFrameOut(BaseModel):
    session_id: str
    frame_number: int
    processed_frame: Optional[str]   # base64-encoded JPEG with ROI drawn
    roi: Optional[dict]              # None when no face detected
    face_detected: bool
