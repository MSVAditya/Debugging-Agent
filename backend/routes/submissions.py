"""Submission routes."""

import time
from typing import Optional, Dict

from fastapi import APIRouter, Depends

import database as db
from schemas import SubmissionCompatRequest
from auth import get_current_user, require_user

router = APIRouter()


@router.post("/api/submissions")
def create_submission_compat(payload: SubmissionCompatRequest,
                             user: Optional[Dict] = Depends(get_current_user)):
    user_id = user["id"] if user else None
    sid = db.create_submission(
        user_id=user_id, problem_id=payload.problem_id,
        code=payload.code, language=payload.language, status="recorded"
    )
    if payload.problem_id:
        db.increment_problem_subs(payload.problem_id)
    return {"submission_id": sid, "status": "recorded"}


@router.get("/api/submissions")
def get_submissions_list(user: Optional[Dict] = Depends(get_current_user)):
    """Get submissions — if user is a student, return only their own.
    If instructor or no auth, return all."""
    if user and user["role"] == "student":
        rows = db.get_submissions_with_results(user_id=user["id"])
    else:
        rows = db.get_submissions_with_results()

    return {"submissions": [
        {
            "id": r["id"],
            "problem_id": r.get("problem_id"),
            "student": r.get("student_name", "Unknown"),
            "student_email": r.get("student_email", ""),
            "problem": r.get("problem_title") or r.get("problem_desc") or "Custom Debug",
            "lang": r.get("language") or r.get("problem_lang", ""),
            "status": "verified" if r.get("tests_passed") else ("rejected" if r.get("fixed_code") else r.get("status", "pending")),
            "conf": r.get("confidence", 0),
            "att": r.get("result_attempts", 0),
            "date": time.strftime("%b %d, %H:%M", time.localtime(r.get("created_at", time.time()))),
            "code": r.get("code", ""),
            "fixed_code": r.get("fixed_code", ""),
            "explanation": r.get("explanation", ""),
            "root_cause": r.get("root_cause", ""),
            "concept_learned": r.get("concept_learned", ""),
        }
        for r in rows
    ]}


@router.get("/api/my-history")
def get_my_history(user: Dict = Depends(require_user)):
    """Get current user's submission history with results."""
    rows = db.get_submissions_with_results(user_id=user["id"])
    return {"submissions": [
        {
            "id": r["id"],
            "problem": r.get("problem_title") or r.get("problem_desc") or "Custom Debug",
            "lang": r.get("language") or r.get("problem_lang", ""),
            "status": "verified" if r.get("tests_passed") else ("rejected" if r.get("fixed_code") else r.get("status", "pending")),
            "conf": r.get("confidence", 0),
            "att": r.get("result_attempts", 0),
            "date": time.strftime("%b %d, %H:%M", time.localtime(r.get("created_at", time.time()))),
            "code": r.get("code", ""),
            "fixed_code": r.get("fixed_code", ""),
            "explanation": r.get("explanation", ""),
            "concept_learned": r.get("concept_learned", ""),
        }
        for r in rows
    ]}
