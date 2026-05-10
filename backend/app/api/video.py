from __future__ import annotations

import asyncio

from fastapi import APIRouter
from fastapi.responses import JSONResponse, StreamingResponse

from app.services import frame_store

router = APIRouter(prefix="/api/video", tags=["video"])


async def _mjpeg_generator(session_id: str):
    while True:
        frame_bytes = await frame_store.get(session_id)
        if frame_bytes:
            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n"
                + frame_bytes
                + b"\r\n"
            )
        await asyncio.sleep(0.033)


@router.get("/stream/{session_id}")
async def video_stream(session_id: str):
    frame_bytes = await frame_store.get(session_id)
    if frame_bytes is None:
        return JSONResponse(
            status_code=404,
            content={"detail": f"No frames available for session {session_id}"},
        )
    return StreamingResponse(
        _mjpeg_generator(session_id),
        media_type="multipart/x-mixed-replace; boundary=frame",
    )
