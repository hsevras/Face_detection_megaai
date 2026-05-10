from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import SessionNotFoundError
from app.db import crud
from app.db.database import get_db
from app.schemas.roi import ROIItem, ROIListResponse, SessionStats

router = APIRouter(prefix="/api/roi", tags=["roi"])


@router.get("", response_model=ROIListResponse)
async def list_roi(
    session_id: str,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    order: Literal["asc", "desc"] = Query(default="desc"),
    db: AsyncSession = Depends(get_db),
):
    total, items = await crud.get_detections(db, session_id, limit, offset, order)
    return ROIListResponse(total=total, items=[ROIItem.model_validate(i) for i in items])


@router.get("/session/{session_id}/stats", response_model=SessionStats)
async def session_stats(session_id: str, db: AsyncSession = Depends(get_db)):
    stats = await crud.get_session_stats(db, session_id)
    return SessionStats(**stats)


@router.get("/{roi_id}", response_model=ROIItem)
async def get_roi_by_id(roi_id: str, db: AsyncSession = Depends(get_db)):
    detection = await crud.get_detection_by_id(db, roi_id)
    if detection is None:
        raise SessionNotFoundError(detail=f"ROI {roi_id} not found")
    return ROIItem.model_validate(detection)
