"""Profile routes."""

from typing import Dict

from fastapi import APIRouter, HTTPException, Depends

import database as db
from auth import require_user

router = APIRouter()


@router.get("/api/profile")
def get_profile(user: Dict = Depends(require_user)):
    """Return full profile data for the authenticated user."""
    full = db.get_user_by_id(user["id"])
    if not full:
        raise HTTPException(status_code=404, detail="User not found")
    return {
        "user_id": full["id"],
        "name": full.get("name", ""),
        "email": full.get("email", ""),
        "role": full.get("role", "student"),
        "batch": full.get("batch", ""),
        "score": full.get("score", 0),
        "solved": full.get("solved", 0),
        "streak": full.get("streak", 0),
        "joined": full.get("joined", ""),
        "submissions_count": full.get("submissions_count", 0),
        "status": full.get("status", "active"),
    }

@router.put("/api/profile")
def update_profile(body: dict, user: Dict = Depends(require_user)):
    """Update profile fields (name, email) and optionally change password."""
    errors = []

    # ── Profile fields ──
    new_name = body.get("name")
    new_email = body.get("email")
    if new_name is not None or new_email is not None:
        result = db.update_user_profile(user["id"], name=new_name, email=new_email)
        if result.get("error"):
            errors.append(result["error"])

    # ── Password change ──
    current_pw = body.get("current_password")
    new_pw = body.get("new_password")
    if current_pw and new_pw:
        full = db.get_user_by_id(user["id"])
        if not full or not db.verify_password(current_pw, full["password_hash"]):
            errors.append("Current password is incorrect")
        elif len(new_pw) < 4:
            errors.append("New password must be at least 4 characters")
        else:
            # Migrate old hash if verifying current password against legacy SHA-256
            db.migrate_password_if_needed(user["id"], current_pw, full["password_hash"])
            db.update_user_password(full["email"], new_pw)

    if errors:
        raise HTTPException(status_code=400, detail="; ".join(errors))

    # Return updated profile
    updated = db.get_user_by_id(user["id"])
    return {
        "ok": True,
        "user_id": updated["id"],
        "name": updated.get("name", ""),
        "email": updated.get("email", ""),
        "role": updated.get("role", "student"),
        "batch": updated.get("batch", ""),
        "score": updated.get("score", 0),
        "solved": updated.get("solved", 0),
        "streak": updated.get("streak", 0),
        "joined": updated.get("joined", ""),
        "submissions_count": updated.get("submissions_count", 0),
        "status": updated.get("status", "active"),
    }
