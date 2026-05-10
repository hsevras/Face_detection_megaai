from __future__ import annotations

import asyncio
import time
from typing import Optional

_store: dict[str, tuple[bytes, float]] = {}   # session_id → (frame_bytes, timestamp)
_lock = asyncio.Lock()

TTL_SECONDS = 5.0


async def put(session_id: str, frame_bytes: bytes) -> None:
    async with _lock:
        _store[session_id] = (frame_bytes, time.monotonic())
        await _purge()


async def get(session_id: str) -> Optional[bytes]:
    async with _lock:
        entry = _store.get(session_id)
        if entry is None:
            return None
        frame_bytes, ts = entry
        if time.monotonic() - ts > TTL_SECONDS:
            del _store[session_id]
            return None
        return frame_bytes


async def _purge() -> None:
    now = time.monotonic()
    expired = [k for k, (_, ts) in _store.items() if now - ts > TTL_SECONDS]
    for k in expired:
        del _store[k]
