from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://facedetect:facedetect@db:5432/facedetect"
    ALLOWED_ORIGINS: list[str] = ["http://localhost", "http://localhost:80"]
    MEDIAPIPE_MIN_DETECTION_CONFIDENCE: float = 0.5
    MAX_FRAME_SIZE_BYTES: int = 2_097_152

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
