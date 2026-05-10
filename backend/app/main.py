from __future__ import annotations

from contextlib import asynccontextmanager


from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.db.database import engine, Base


@asynccontextmanager
async def lifespan(app: FastAPI):

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # face_detector singleton is initialised at import time
    import app.services.face_detector  # noqa: F401

    yield

    await engine.dispose()


app = FastAPI(
    title="Face Detection ROI API",
    version="1.0.0",
    description="Real-time face detection via WebSocket with ROI persistence in PostgreSQL.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)

from app.api.health import router as health_router        # noqa: E402
from app.api.roi import router as roi_router              # noqa: E402
from app.api.video import router as video_router          # noqa: E402
from app.api.websocket import router as websocket_router  # noqa: E402

app.include_router(health_router)
app.include_router(websocket_router)
app.include_router(video_router)
app.include_router(roi_router)
