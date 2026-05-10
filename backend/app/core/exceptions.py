from fastapi import HTTPException


class FrameDecodingError(Exception):
    """Raised when a WebSocket frame cannot be base64-decoded."""
    pass


class SessionNotFoundError(HTTPException):
    """Raised when a session_id or roi_id does not exist in the database."""

    def __init__(self, detail: str = "Resource not found"):
        super().__init__(status_code=404, detail=detail)


class DatabaseError(Exception):
    """Raised when a database operation fails unexpectedly."""
    pass
