from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class ROIItem(BaseModel):
    id: str
    session_id: str
    frame_number: int
    timestamp: datetime
    x_min: float
    y_min: float
    x_max: float
    y_max: float
    px_x_min: int
    px_y_min: int
    px_x_max: int
    px_y_max: int
    confidence: float
    frame_width: int
    frame_height: int
    created_at: datetime

    model_config = {"from_attributes": True}


class ROIListResponse(BaseModel):
    total: int
    items: list[ROIItem]


class SessionStats(BaseModel):
    session_id: str
    frame_count: int
    detection_count: int
    avg_confidence: Optional[float]
    duration_seconds: Optional[float]
