"""Problem CRUD routes."""

from typing import Dict

from fastapi import APIRouter, HTTPException, Depends

import database as db
from schemas import ProblemCompatRequest
from auth import require_instructor
from execution import _problem_to_frontend

router = APIRouter()


@router.get("/api/problems")
def get_problems():
    problems = db.get_all_problems()
    return {"problems": [_problem_to_frontend(p) for p in problems]}


@router.get("/api/problems/{problem_id}")
def get_problem(problem_id: int):
    p = db.get_problem_by_id(problem_id)
    if not p:
        raise HTTPException(status_code=404, detail="Problem not found")
    return {"problem": _problem_to_frontend(p)}


@router.post("/api/problems")
def create_problem_compat(payload: ProblemCompatRequest, user: Dict = Depends(require_instructor)):
    test_cases = [
        {"input": tc.get("input", ""), "expected_output": tc.get("expected") or tc.get("expected_output") or ""}
        for tc in (payload.testCases or [])
    ]
    pid = db.create_problem(
        title=payload.title, lang=payload.lang, diff=payload.diff,
        desc=payload.desc, hints=payload.hints or [],
        test_cases=test_cases, function_name="main",
        time_limit=payload.mins, buggy_code=payload.buggy
    )
    p = db.get_problem_by_id(pid)
    return _problem_to_frontend(p)


@router.put("/api/problems/{problem_id}")
def update_problem_compat(problem_id: int, payload: ProblemCompatRequest, user: Dict = Depends(require_instructor)):
    p = db.get_problem_by_id(problem_id)
    if not p:
        raise HTTPException(status_code=404, detail="Problem not found")
    test_cases = [
        {"input": tc.get("input", ""), "expected_output": tc.get("expected") or tc.get("expected_output") or ""}
        for tc in (payload.testCases or [])
    ]
    db.update_problem(problem_id, title=payload.title, lang=payload.lang,
                      diff=payload.diff, desc=payload.desc, hints=payload.hints or [],
                      test_cases=test_cases, time_limit=payload.mins,
                      buggy_code=payload.buggy)
    p = db.get_problem_by_id(problem_id)
    return _problem_to_frontend(p)


@router.delete("/api/problems/{problem_id}")
def delete_problem_compat(problem_id: int, user: Dict = Depends(require_instructor)):
    p = db.get_problem_by_id(problem_id)
    if not p:
        raise HTTPException(status_code=404, detail="Problem not found")
    db.delete_problem(problem_id)
    return {"deleted": True}
