"""JWT authentication helpers for DebugMentor API."""

import os
import time
from typing import Optional, Dict

from fastapi import HTTPException, Header
import jwt

import database as db


JWT_SECRET = os.getenv("JWT_SECRET", "debugmentor-dev-secret-key-change-in-production")
JWT_ALGORITHM = "HS256"
JWT_EXPIRY = 86400  # 24 hours


def get_current_user(authorization: Optional[str] = Header(None)) -> Optional[Dict]:
    """Decode and validate JWT token from Authorization header.
    Returns user dict if valid, None if no token provided.
    Raises 401 if token is invalid/expired."""
    if not authorization:
        return None
    # Accept "Bearer <token>" or just "<token>"
    token = authorization.replace("Bearer ", "").strip()
    if not token:
        return None
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user = db.get_user_by_email(payload.get("email", ""))
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


def require_user(authorization: Optional[str] = Header(None)) -> Dict:
    """Like get_current_user but raises 401 if no token."""
    user = get_current_user(authorization)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")
    return user


def require_instructor(authorization: Optional[str] = Header(None)) -> Dict:
    """Require authenticated user with instructor role."""
    user = require_user(authorization)
    if user.get("role") != "instructor":
        raise HTTPException(status_code=403, detail="Instructor access required")
    return user
