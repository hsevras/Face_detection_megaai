# Architecture Diagram

## Mermaid Source

```mermaid
graph TB
    subgraph Browser["🌐 Browser (localhost:80)"]
        CAM["Webcam\ngetUserMedia()"]
        UI["React UI\nDual Canvas"]
        WS_CLIENT["WebSocket Client\nsessionId = UUID v4"]
        TABLE["ROI Data Table\npoll /api/roi every 2s"]
    end

    subgraph Nginx["⚙ Nginx (port 80)"]
        STATIC["Serve /usr/share/nginx/html\n(React SPA)"]
        PROXY_WS["location /ws\nUpgrade: websocket\nproxy → backend:8000"]
        PROXY_API["location /api\nproxy → backend:8000"]
    end

    subgraph Backend["🐍 FastAPI + Uvicorn (port 8000)"]
        WS_HANDLER["WS /ws/stream/{session_id}"]
        ROI_API["GET /api/roi\nGET /api/roi/{id}\nGET /api/roi/session/{id}/stats"]
        VIDEO_API["GET /api/video/stream/{id}\nStreamingResponse MJPEG"]
        HEALTH["GET /health\nSELECT 1"]

        subgraph Services["Services"]
            DETECTOR["face_detector.py\nMediaPipe FaceDetection\nasyncio.to_thread()"]
            DRAWER["roi_drawer.py\nPIL ImageDraw.rectangle()"]
            FRAME_STORE["frame_store.py\nIn-memory dict\nasyncio.Lock + TTL"]
        end

        subgraph DB_LAYER["DB Layer"]
            CRUD["crud.py\nupsert_session\nsave_detection\nclose_session\nget_detections\nget_session_stats"]
        end
    end

    subgraph Database["🐘 PostgreSQL 15 (port 5432 internal)"]
        SESSIONS["sessions\n(id, started_at, ended_at, frame_count)"]
        DETECTIONS["face_detections\n(id, session_id, frame coords, confidence)"]
    end

    CAM -->|"15fps JPEG frames"| WS_CLIENT
    WS_CLIENT -->|"ws://localhost/ws/stream/{uuid}\nbinary: base64 JPEG"| PROXY_WS
    PROXY_WS --> WS_HANDLER

    WS_HANDLER -->|"PIL Image"| DETECTOR
    DETECTOR -->|"DetectionResult"| DRAWER
    DRAWER -->|"annotated PIL Image"| FRAME_STORE
    WS_HANDLER -->|"JSON response\n{processed_frame, roi}"| WS_CLIENT
    WS_CLIENT --> UI

    WS_HANDLER --> CRUD
    CRUD --> SESSIONS
    CRUD --> DETECTIONS

    TABLE -->|"GET /api/roi?session_id=..."| PROXY_API
    PROXY_API --> ROI_API
    ROI_API --> CRUD

    VIDEO_API --> FRAME_STORE

    style Browser fill:#0d1117,stroke:#30363d,color:#c9d1d9
    style Nginx fill:#161b22,stroke:#30363d,color:#c9d1d9
    style Backend fill:#0d1117,stroke:#30363d,color:#c9d1d9
    style Database fill:#161b22,stroke:#30363d,color:#c9d1d9
    style Services fill:#1c2128,stroke:#30363d,color:#c9d1d9
    style DB_LAYER fill:#1c2128,stroke:#30363d,color:#c9d1d9
```

## Architecture Description (PNG-Ready Layout)

```
┌─────────────────────────────────────────────────────────────────────┐
│                         BROWSER (localhost)                         │
│                                                                     │
│  ┌─────────────┐    ┌─────────────────────────────────────────┐    │
│  │   Webcam    │───▶│   React UI (Vite build, served by Nginx)│    │
│  │getUserMedia │    │  ┌───────────────┐  ┌────────────────┐  │    │
│  └─────────────┘    │  │ Left Canvas   │  │ Right Canvas   │  │    │
│                     │  │  Live Feed    │  │ Face Detection │  │    │
│                     │  │  (RAF loop)   │  │ + SVG ROI rect │  │    │
│                     │  └───────────────┘  └────────────────┘  │    │
│                     │  ┌─────────────────────────────────────┐ │    │
│                     │  │   ROI Data Table (polls every 2s)   │ │    │
│                     │  └─────────────────────────────────────┘ │    │
│                     └────────────┬────────────────┬────────────┘    │
│                                  │ WebSocket       │ REST            │
└──────────────────────────────────│─────────────────│─────────────────┘
                                   │                 │
┌──────────────────────────────────▼─────────────────▼─────────────────┐
│                     NGINX (port 80)                                    │
│                                                                        │
│   /          → serve /usr/share/nginx/html (React SPA)                │
│   /ws/...    → proxy_pass backend:8000  [Upgrade: websocket]           │
│   /api/...   → proxy_pass backend:8000  [HTTP/1.1]                    │
│   /health    → proxy_pass backend:8000                                 │
└──────────────────────┬─────────────────────────────────────────────────┘
                       │
┌──────────────────────▼─────────────────────────────────────────────────┐
│                     FASTAPI + UVICORN (port 8000)                      │
│                                                                         │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  WebSocket Handler  /ws/stream/{session_id}                    │    │
│  │   1. Accept + upsert session in DB                             │    │
│  │   2. Receive binary frame (validate ≤ 2MB)                     │    │
│  │   3. base64 decode → PIL Image                                 │    │
│  │   4. asyncio.to_thread → MediaPipe FaceDetection               │    │
│  │   5. PIL ImageDraw.rectangle (green #00ff00, width=3)          │    │
│  │   6. JPEG encode → frame_store.put() + DB insert               │    │
│  │   7. JSON response → WebSocket send                            │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                                                         │
│  ┌──────────────┐  ┌─────────────────┐  ┌──────────────────────────┐  │
│  │ GET /api/roi │  │GET /api/video/  │  │      GET /health         │  │
│  │ (3 routes)   │  │stream/{id}      │  │   SELECT 1 → ok/503      │  │
│  │ crud.py only │  │MJPEG streaming  │  │                          │  │
│  └──────┬───────┘  └────────┬────────┘  └──────────────────────────┘  │
│         │                   │                                           │
│  ┌──────▼───────┐   ┌───────▼────────┐                                │
│  │   crud.py    │   │  frame_store   │                                │
│  │ (async ORM)  │   │ (in-memory     │                                │
│  │              │   │  dict + Lock)  │                                │
│  └──────┬───────┘   └────────────────┘                                │
└─────────│───────────────────────────────────────────────────────────────┘
          │  asyncpg
┌─────────▼───────────────────────────────────────────────────────────────┐
│                  POSTGRESQL 15 (internal port 5432)                     │
│                                                                          │
│   sessions          face_detections                                      │
│   ──────────────    ─────────────────────────────────────────────────   │
│   id  VARCHAR(36)   id UUID (gen_random_uuid)                            │
│   started_at        session_id → sessions(id) CASCADE                   │
│   ended_at          frame_number, timestamp                              │
│   frame_count       x_min/y_min/x_max/y_max (float, normalised)         │
│   created_at        px_* (int, pixel coords)                            │
│                     confidence, frame_width, frame_height               │
│                     INDEX on session_id, INDEX on timestamp DESC        │
└──────────────────────────────────────────────────────────────────────────┘

Data flows:
  ──▶  WebSocket frame (base64 JPEG, 15fps)
  ──▶  Processed frame JSON response
  ──▶  REST polling (ROI table, every 2s)
  ──▶  DB writes (asyncpg, per detection)
```
