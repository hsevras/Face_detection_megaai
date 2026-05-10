# Face Detection System

Real-time face detection over WebSocket with MediaPipe, FastAPI, React, and PostgreSQL. Detection results are annotated with a bounding box, streamed back to the browser, and persisted to a database.

![Architecture](architecture.png)

---

## Quick Start

```bash
# 1. Clone and enter the repo
git clone <repo-url> && cd face-detection-system

# 2. Create your .env from the template
cp .env.example .env

# 3. Build and start all services
docker compose up --build
```

Open **http://localhost** in your browser, click **START STREAM**, and allow webcam access.

> First build takes 2–4 minutes (MediaPipe + NumPy compile). Subsequent builds are cached.

---

## Services

| Service  | URL                              | Description                    |
|----------|----------------------------------|--------------------------------|
| Frontend | http://localhost                 | React UI — dual canvas + table |
| Backend  | http://localhost:8000            | FastAPI (proxied via Nginx)    |
| API Docs | http://localhost:8000/docs       | Swagger / OpenAPI              |
| Health   | http://localhost:8000/health     | DB connectivity check          |

---

## API Endpoints

### Health
| Method | Path      | Description            |
|--------|-----------|------------------------|
| GET    | `/health` | Returns `{status, db}` |

### WebSocket
| Protocol | Path                        | Description                    |
|----------|-----------------------------|--------------------------------|
| WS       | `/ws/stream/{session_id}`   | Send JPEG frames, receive ROI  |

**Send:** raw bytes of a base64-encoded JPEG (max 2 MB)  
**Receive:** JSON `{ session_id, frame_number, processed_frame, roi, face_detected }`

### ROI Data
| Method | Path                                | Description              |
|--------|-------------------------------------|--------------------------|
| GET    | `/api/roi`                          | List detections for session |
| GET    | `/api/roi/{roi_id}`                 | Single detection by ID   |
| GET    | `/api/roi/session/{session_id}/stats` | Session statistics     |

**Query params for `/api/roi`:** `session_id`, `limit` (1–100, default 20), `offset`, `order` (asc/desc)

### Video
| Method | Path                          | Description               |
|--------|-------------------------------|---------------------------|
| GET    | `/api/video/stream/{session_id}` | MJPEG stream (multipart) |

---

## Architecture

```
Browser
  │  getUserMedia() → 640×480 frames at 15fps
  │  WebSocket (ws://localhost/ws/stream/{uuid})
  ▼
Nginx (port 80)
  ├── /ws  → backend:8000   [Upgrade: websocket]
  ├── /api → backend:8000   [REST proxy]
  └── /    → React SPA      [static files]
  ▼
FastAPI / Uvicorn (port 8000)
  ├── WS handler → base64 decode → PIL Image
  │              → MediaPipe FaceDetection (thread pool)
  │              → PIL ImageDraw rectangle (green box)
  │              → JPEG encode → base64 → WS response
  │              → frame_store (in-memory, latest frame)
  │              → PostgreSQL insert (async via asyncpg)
  ├── GET /api/roi   → SQLAlchemy async query → JSON
  ├── GET /api/video → StreamingResponse MJPEG
  └── GET /health   → SELECT 1 → ok / 503
  ▼
PostgreSQL 15 (internal port 5432)
  ├── sessions        (id, started_at, ended_at, frame_count)
  └── face_detections (id, session_id, frame coords, confidence, …)
```

---

## Development (without Docker)

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Requires a running PostgreSQL. Override DATABASE_URL:
export DATABASE_URL=postgresql+asyncpg://facedetect:facedetect@localhost:5432/facedetect
export ALLOWED_ORIGINS=http://localhost:5173

uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev   # starts at http://localhost:5173
```

Vite's dev-server proxies `/api` and `/ws` to `localhost:8000`.

---

## Running Tests

```bash
cd backend
pip install -r requirements.txt pytest pytest-asyncio httpx aiosqlite
pytest tests/ -v --asyncio-mode=auto
```

Tests use an in-memory SQLite database. No Docker required.

---

## Troubleshooting

| Symptom | Likely cause | Fix |
|---------|-------------|-----|
| Backend keeps restarting | DB not healthy yet | Wait ~30s; check `docker compose logs db` |
| "Camera access denied" in UI | Browser blocked webcam | Click the camera icon in address bar, allow, reload |
| WebSocket drops immediately | Nginx missing Upgrade headers | Ensure `nginx.conf` has `proxy_set_header Upgrade $http_upgrade` |
| `/health` returns 503 | DB connection lost | `docker compose restart db backend` |
| Blank right canvas | No face in frame / backend error | Check `docker compose logs backend`; ensure MediaPipe installed |
| Slow first detection | MediaPipe model loading on first call | Normal — model initialises once at startup |

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | *(required)* | asyncpg connection string |
| `ALLOWED_ORIGINS` | *(required)* | Comma-separated CORS origins |
| `MEDIAPIPE_MIN_DETECTION_CONFIDENCE` | `0.5` | Detection threshold (0–1) |
| `MAX_FRAME_SIZE_BYTES` | `2097152` | 2 MB per WebSocket frame |

---

## Project Structure

```
.
├── docker-compose.yml
├── .env.example
├── .gitignore
├── README.md
├── architecture.png
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── alembic/
│   │   └── versions/0001_initial_schema.py
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── api/         (health, websocket, video, roi)
│   │   ├── core/        (exceptions)
│   │   ├── db/          (database, models, crud)
│   │   ├── schemas/     (roi, websocket)
│   │   └── services/    (face_detector, roi_drawer, frame_store)
│   └── tests/
│       ├── conftest.py
│       ├── fixtures/face.jpg
│       ├── test_face_detector.py
│       ├── test_roi_api.py
│       └── test_websocket.py
└── frontend/
    ├── Dockerfile
    ├── nginx.conf
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── App.jsx
        ├── index.css
        ├── main.jsx
        ├── components/  (VideoDisplay, ROIOverlay, ROIDataTable, StatusBar)
        ├── hooks/       (useVideoStream)
        └── services/    (api)
```
