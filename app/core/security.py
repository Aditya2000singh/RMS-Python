"""
app/core/security.py
─────────────────────
Simple API-key authentication via X-API-Key header.
Swap this for OAuth2 / JWT in production.
"""
from fastapi import Security, HTTPException, status
from fastapi.security.api_key import APIKeyHeader

from app.core.config import settings

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def require_api_key(key: str = Security(api_key_header)) -> str:
    """
    Dependency that validates the X-API-Key header.
    Raises 401 if missing or wrong.
    """
    if not key or key != settings.API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key. Pass X-API-Key header.",
        )
    return key
