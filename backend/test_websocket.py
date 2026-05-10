from __future__ import annotations

import base64
import json
import uuid

import pytest
from httpx import AsyncClient
from httpx_ws import aconnect_ws


@pytest.mark.asyncio
async def test_ws_connects(client: AsyncClient):
    session_id = str(uuid.uuid4())
    async with aconnect_ws(f"/ws/stream/{session_id}", client) as ws:
        assert ws is not None


@pytest.mark.asyncio
async def test_ws_returns_processed_frame(client: AsyncClient, sample_frame_b64: str):
    session_id = str(uuid.uuid4())
    async with aconnect_ws(f"/ws/stream/{session_id}", client) as ws:
        await ws.send_bytes(sample_frame_b64.encode())
        msg = await ws.receive_text()
        data = json.loads(msg)
        assert "processed_frame" in data


@pytest.mark.asyncio
async def test_ws_returns_roi_key(client: AsyncClient, sample_frame_b64: str):
    session_id = str(uuid.uuid4())
    async with aconnect_ws(f"/ws/stream/{session_id}", client) as ws:
        await ws.send_bytes(sample_frame_b64.encode())
        msg = await ws.receive_text()
        data = json.loads(msg)
        assert "roi" in data


@pytest.mark.asyncio
async def test_ws_session_id_in_response(client: AsyncClient, sample_frame_b64: str):
    session_id = str(uuid.uuid4())
    async with aconnect_ws(f"/ws/stream/{session_id}", client) as ws:
        await ws.send_bytes(sample_frame_b64.encode())
        msg = await ws.receive_text()
        data = json.loads(msg)
        assert data["session_id"] == session_id


@pytest.mark.asyncio
async def test_ws_oversized_frame(client: AsyncClient):
    session_id = str(uuid.uuid4())
    oversized = base64.b64encode(b"x" * (3 * 1024 * 1024)).decode()
    async with aconnect_ws(f"/ws/stream/{session_id}", client) as ws:
        await ws.send_bytes(oversized.encode())
        with pytest.raises(Exception):
            await ws.receive_text()
