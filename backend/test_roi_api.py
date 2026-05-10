from __future__ import annotations

import uuid
from datetime import datetime, timezone

import pytest
import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import FaceDetection, Session


async def _seed_session(db: AsyncSession, session_id: str) -> None:
    s = Session(id=session_id)
    db.add(s)
    await db.flush()


async def _seed_detection(db: AsyncSession, session_id: str) -> FaceDetection:
    det = FaceDetection(
        id=str(uuid.uuid4()),
        session_id=session_id,
        frame_number=1,
        timestamp=datetime.now(timezone.utc),
        x_min=0.1,
        y_min=0.1,
        x_max=0.5,
        y_max=0.5,
        px_x_min=64,
        px_y_min=48,
        px_x_max=320,
        px_y_max=240,
        confidence=0.95,
        frame_width=640,
        frame_height=480,
    )
    db.add(det)
    await db.flush()
    return det


@pytest.mark.asyncio
async def test_health_ok(client: AsyncClient):
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_roi_empty_session(client: AsyncClient):
    resp = await client.get("/api/roi?session_id=nonexistent-session")
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 0
    assert body["items"] == []


@pytest.mark.asyncio
async def test_roi_returns_data(client: AsyncClient, db_session: AsyncSession):
    session_id = str(uuid.uuid4())
    await _seed_session(db_session, session_id)
    for _ in range(3):
        await _seed_detection(db_session, session_id)
    await db_session.commit()

    resp = await client.get(f"/api/roi?session_id={session_id}")
    assert resp.status_code == 200
    assert resp.json()["total"] == 3


@pytest.mark.asyncio
async def test_roi_by_id_found(client: AsyncClient, db_session: AsyncSession):
    session_id = str(uuid.uuid4())
    await _seed_session(db_session, session_id)
    det = await _seed_detection(db_session, session_id)
    await db_session.commit()

    resp = await client.get(f"/api/roi/{det.id}")
    assert resp.status_code == 200
    assert abs(resp.json()["confidence"] - 0.95) < 1e-6


@pytest.mark.asyncio
async def test_roi_by_id_not_found(client: AsyncClient):
    resp = await client.get("/api/roi/00000000-0000-0000-0000-000000000000")
    assert resp.status_code == 404
