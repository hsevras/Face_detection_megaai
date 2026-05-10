from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import FaceDetection, Session
from app.services.face_detector import DetectionResult


async def upsert_session(db: AsyncSession, session_id: str) -> None:
    result = await db.get(Session, session_id)
    if result is None:
        session = Session(id=session_id)
        db.add(session)
        await db.flush()


async def save_detection(
    db: AsyncSession,
    session_id: str,
    frame_number: int,
    result: DetectionResult,
    frame_size: tuple[int, int],
) -> None:
    detection = FaceDetection(
        id=str(uuid.uuid4()),
        session_id=session_id,
        frame_number=frame_number,
        timestamp=datetime.now(timezone.utc),
        x_min=result.x_min,
        y_min=result.y_min,
        x_max=result.x_max,
        y_max=result.y_max,
        px_x_min=result.px_x_min,
        px_y_min=result.px_y_min,
        px_x_max=result.px_x_max,
        px_y_max=result.px_y_max,
        confidence=result.confidence,
        frame_width=frame_size[0],
        frame_height=frame_size[1],
    )
    db.add(detection)
    await db.flush()


async def close_session(db: AsyncSession, session_id: str, frame_count: int) -> None:
    session = await db.get(Session, session_id)
    if session:
        session.ended_at = datetime.now(timezone.utc)
        session.frame_count = frame_count
        await db.flush()


async def get_detections(
    db: AsyncSession,
    session_id: str,
    limit: int,
    offset: int,
    order: str,
) -> tuple[int, list[FaceDetection]]:
    count_stmt = select(func.count(FaceDetection.id)).where(
        FaceDetection.session_id == session_id
    )
    count_result = await db.execute(count_stmt)
    total = count_result.scalar_one()

    order_col = (
        FaceDetection.timestamp.asc() if order == "asc" else FaceDetection.timestamp.desc()
    )
    stmt = (
        select(FaceDetection)
        .where(FaceDetection.session_id == session_id)
        .order_by(order_col)
        .limit(limit)
        .offset(offset)
    )
    result = await db.execute(stmt)
    items = list(result.scalars().all())
    return total, items


async def get_detection_by_id(db: AsyncSession, roi_id: str) -> FaceDetection | None:
    return await db.get(FaceDetection, roi_id)


async def get_session_stats(db: AsyncSession, session_id: str) -> dict:
    session = await db.get(Session, session_id)

    count_stmt = select(func.count(), func.avg(FaceDetection.confidence)).where(
        FaceDetection.session_id == session_id
    )
    result = await db.execute(count_stmt)
    detection_count, avg_confidence = result.one()

    duration_seconds: float | None = None
    frame_count = 0
    if session:
        frame_count = session.frame_count
        if session.ended_at and session.started_at:
            delta = session.ended_at - session.started_at
            duration_seconds = delta.total_seconds()

    return {
        "session_id": session_id,
        "frame_count": frame_count,
        "detection_count": detection_count or 0,
        "avg_confidence": avg_confidence,
        "duration_seconds": duration_seconds,
    }
