from __future__ import annotations

import asyncio
import base64
import io
import json

from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.db import crud
from app.db.database import get_db
from app.services import face_detector, frame_store
from app.services import roi_drawer
from PIL import Image

router = APIRouter(tags=["websocket"])


@router.websocket("/ws/stream/{session_id}")
async def websocket_stream(
    websocket: WebSocket,
    session_id: str,
    db: AsyncSession = Depends(get_db),
):
    await websocket.accept()
    await crud.upsert_session(db, session_id)
    await db.commit()

    frame_count = 0

    try:
        while True:
            message = await websocket.receive()
            if "bytes" in message and message["bytes"] is not None:
                raw_bytes = message["bytes"]
            elif "text" in message and message["text"] is not None:
                data = message["text"]
                if "," in data:
                    data = data.split(",", 1)[1]
                raw_bytes = base64.b64decode(data)
            else:
                continue



            if len(raw_bytes) > settings.MAX_FRAME_SIZE_BYTES:
                await websocket.close(code=1009)
                return

            try:
                image_bytes = raw_bytes
            except base64.binascii.Error:
                await websocket.close(code=1003)
                return

            frame_count += 1
            try:
                pil_image = Image.open(io.BytesIO(image_bytes))
                pil_image.load()
            except Exception:
                await websocket.close(code=1003)
                return


            result = await asyncio.to_thread(face_detector.detect, pil_image)

            if result is not None:
                annotated = roi_drawer.draw(pil_image, result)
            else:
                annotated = pil_image

            buf = io.BytesIO()
            annotated.save(buf, format="JPEG")
            processed_bytes = buf.getvalue()

            await frame_store.put(session_id, processed_bytes)

            processed_b64 = base64.b64encode(processed_bytes).decode("utf-8")

            roi_dict = result.to_dict() if result is not None else None
            if roi_dict is not None:
                roi_dict["face_detected"] = True

            response = {
                "session_id": session_id,
                "frame_number": frame_count,
                "processed_frame": processed_b64,
                "roi": roi_dict,
                "face_detected": result is not None,
            }

            if result is not None:
                await crud.save_detection(
                    db,
                    session_id=session_id,
                    frame_number=frame_count,
                    result=result,
                    frame_size=pil_image.size,
                )
                await db.commit()

            await websocket.send_text(json.dumps(response))

    except WebSocketDisconnect:
        print("Client disconnected")

    except RuntimeError:
        print("WebSocket already closed")

    finally:
        await crud.close_session(db, session_id, frame_count)
        await db.commit()