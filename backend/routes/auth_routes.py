"""Authentication routes."""

import hashlib
import time
from typing import Dict

from fastapi import APIRouter, HTTPException, Depends
import jwt

import database as db
from schemas import LoginRequest, ForgotPasswordRequest, ResetPasswordRequest, RegisterRequest
from auth import JWT_SECRET, JWT_ALGORITHM, JWT_EXPIRY, require_user

router = APIRouter()


@router.get("/api/auth/me")
def auth_me(user: Dict = Depends(require_user)):
    """Return current user info from JWT. Used to restore sessions on page reload."""
    if user.get("status") == "blocked":
        raise HTTPException(status_code=403, detail="Account is blocked")
    return {
        "user_id": user["id"],
        "name": user.get("name", ""),
        "email": user["email"],
        "role": user.get("role", "student"),
    }


@router.post("/api/auth/login")
def auth_login(payload: LoginRequest):
    """Authenticate user and return JWT access token."""
    user = db.get_user_by_email(payload.email)
    if not user or not db.verify_password(payload.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    if user.get("status") == "blocked":
        raise HTTPException(status_code=403, detail="Account is blocked")

    # Transparently migrate old SHA-256 hash to bcrypt
    db.migrate_password_if_needed(user["id"], payload.password, user["password_hash"])

    # Role comes from database, NOT from client request (fixes role escalation)
    role = user["role"]

    token_data = {
        "email": user["email"],
        "name": user["name"],
        "role": role,
        "user_id": user["id"],
        "exp": int(time.time()) + JWT_EXPIRY,
    }
    access_token = jwt.encode(token_data, JWT_SECRET, algorithm=JWT_ALGORITHM)

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "name": user["name"],
        "email": user["email"],
        "role": role,
        "user_id": user["id"],
    }


@router.post("/api/auth/forgot-password")
def auth_forgot_password(payload: ForgotPasswordRequest):
    """Send a password reset code (simulated for demo)."""
    user = db.get_user_by_email(payload.email)
    if not user:
        return {"message": "If an account exists with that email, a reset code has been sent."}

    reset_code = hashlib.md5(f"{payload.email}{time.time()}".encode()).hexdigest()[:6].upper()
    db.store_reset_code(payload.email, reset_code)
    print(f"[Auth] Password reset code for {payload.email}: {reset_code}")

    return {"message": "If an account exists with that email, a reset code has been sent."}


@router.post("/api/auth/reset-password")
def auth_reset_password(payload: ResetPasswordRequest):
    """Reset password using a code."""
    found_email = db.get_reset_code(payload.code)
    if not found_email:
        raise HTTPException(status_code=400, detail="Invalid or expired reset code")

    db.update_user_password(found_email, payload.password)
    db.delete_reset_code(found_email)

    return {"message": "Password has been reset successfully."}


@router.post("/api/auth/refresh")
def auth_refresh(user: Dict = Depends(require_user)):
    """Issue a fresh JWT token for an authenticated user.
    Called by the frontend before the current token expires."""
    token_data = {
        "email": user["email"],
        "name": user["name"],
        "role": user["role"],
        "user_id": user["id"],
        "exp": int(time.time()) + JWT_EXPIRY,
    }
    access_token = jwt.encode(token_data, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return {"access_token": access_token}


@router.post("/api/register")
def register(payload: RegisterRequest):
    """Register a new user."""
    # Check if email already exists
    existing_user = db.get_user_by_email(payload.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create user using the canonical database helper function
    user_id = db.create_user(
        name=payload.name,
        email=payload.email,
        password=payload.password,
        role="student",
        batch=payload.batch
    )
    
    return {"message": "Registration successful", "user_id": user_id}
