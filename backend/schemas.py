"""Pydantic request/response models for DebugMentor API."""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel


class DebugRequest(BaseModel):
    code: str
    language: str
    problem_id: Optional[int] = None
    use_ai: bool = True

class EnhancedDebugRequest(BaseModel):
    code: str
    language: str
    problem_desc: str = ""
    test_cases: List[Dict] = []
    use_ai: bool = True

class TestCase(BaseModel):
    input: str
    expected_output: str
    description: Optional[str] = None

class ExecutionResult(BaseModel):
    success: bool
    output: Optional[str] = None
    error: Optional[str] = None
    exit_code: int = 0
    execution_time: float = 0

class DebugResult(BaseModel):
    success: bool
    execution_result: ExecutionResult
    tests_passed: bool = False
    test_results: List[Dict] = []
    fixed_code: Optional[str] = None
    explanation: Optional[str] = None
    root_cause: Optional[str] = None
    concept_learned: Optional[str] = None
    confidence: int = 0
    agent_used: bool = False
    attempts: int = 0

class SubmissionCompatRequest(BaseModel):
    problem_id: Optional[int] = None
    code: str
    language: str

class RunTestsCompatRequest(BaseModel):
    code: str
    language: str
    test_cases: Optional[List[Dict[str, Any]]] = None
    problem_id: Optional[int] = None

class StudentCompatCreateRequest(BaseModel):
    name: str
    email: str
    batch: str = "CSE-A"

class ProblemCompatRequest(BaseModel):
    title: str
    desc: str
    lang: str = "Python"
    diff: str = "Easy"
    mins: int = 30
    constraints: str = ""
    buggy: str = ""
    testCases: Optional[List[Dict[str, Any]]] = None
    hints: Optional[List[str]] = None

class LoginRequest(BaseModel):
    email: str
    password: str
    role: str = "student"

class ForgotPasswordRequest(BaseModel):
    email: str

class ResetPasswordRequest(BaseModel):
    code: str
    password: str

class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str
    batch: str
