"""Student management routes."""

from typing import Dict

from fastapi import APIRouter, HTTPException, Depends

import database as db
from schemas import StudentCompatCreateRequest
from auth import require_instructor

router = APIRouter()


@router.get("/api/students")
def get_students(_auth: Dict = Depends(require_instructor)):
    students = db.get_all_students()
    return {"students": [
        {
            "id": s["id"], "name": s["name"], "email": s["email"],
            "batch": s["batch"], "score": s["score"], "solved": s["solved"],
            "streak": s["streak"], "status": s["status"], "joined": s["joined"],
            "submissions": s["submissions_count"],
        }
        for s in students
    ]}


@router.put("/api/students/{student_id}/toggle-block")
def toggle_student_block_compat(student_id: int, user: Dict = Depends(require_instructor)):
    student = db.get_user_by_id(student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    new_status = "blocked" if student["status"] == "active" else "active"
    db.update_user_status(student_id, new_status)
    return {"id": student_id, "status": new_status}


@router.delete("/api/students/{student_id}")
def delete_student_compat(student_id: int, _auth: Dict = Depends(require_instructor)):
    user = db.get_user_by_id(student_id)
    if not user:
        raise HTTPException(status_code=404, detail="Student not found")
    db.delete_user(student_id)
    return {"deleted": True}


@router.post("/api/students")
def create_student_compat(payload: StudentCompatCreateRequest, _auth: Dict = Depends(require_instructor)):
    # Default password for new students created by instructor
    uid = db.create_user(name=payload.name, email=payload.email,
                         password="password", role="student", batch=payload.batch)
    user = db.get_user_by_id(uid)
    return {
        "id": user["id"], "name": user["name"], "email": user["email"],
        "batch": user["batch"], "status": user["status"],
    }
