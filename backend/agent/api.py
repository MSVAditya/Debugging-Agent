import os
import sys
import asyncio
import subprocess
import tempfile
import json
import hashlib
import time
import re
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import jwt

# Import database layer
import database as db

# Import AI debugging components
try:
    from terminal_orchestrator import TerminalOrchestrator
    from models import Language, TestCaseInput
    from sandbox import MultiLanguageDockerSandbox, SandboxResult
    AI_AVAILABLE = True
    print("🤖 AI debugging agents loaded successfully")
except ImportError as e:
    AI_AVAILABLE = False
    print(f"⚠️ AI debugging agents not available: {e}")
    print("   Falling back to basic debugging")

# Initialize database on startup
db.init_db()

app = FastAPI(title="DebugMentor API", version="3.0.0", description="AI-powered educational debugging platform")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ═══════════════════════════════════════════════════════════════
#  Request / Response models
# ═══════════════════════════════════════════════════════════════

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


# ═══════════════════════════════════════════════════════════════
#  JWT Auth
# ═══════════════════════════════════════════════════════════════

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


# ═══════════════════════════════════════════════════════════════
#  Auth: current-user endpoint (session restore)
# ═══════════════════════════════════════════════════════════════

@app.get("/api/auth/me")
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


# ═══════════════════════════════════════════════════════════════
#  Profile endpoints
# ═══════════════════════════════════════════════════════════════

@app.get("/api/profile")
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

@app.put("/api/profile")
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


# ═══════════════════════════════════════════════════════════════
#  Code execution helpers (unchanged from original)
# ═══════════════════════════════════════════════════════════════

def _norm_lang(language: str) -> str:
    v = (language or "").strip().lower()
    if v in ("c++", "cpp"):
        return "cpp"
    return v or "python"


# ── Language-mismatch heuristic ──────────────────────────────
_LANG_SIGNATURES = {
    "python": {
        "positive": [r'\bdef\s+\w+\s*\(', r'\bimport\s+\w+', r'\bfrom\s+\w+\s+import',
                     r'\bprint\s*\(', r':\s*$'],
        "negative": [r'#include\s*[<"]', r'\bint\s+main\s*\(', r'\bpublic\s+class\b',
                     r'\bSystem\.out', r'\bscanf\s*\(', r'\bprintf\s*\(', r'\bcin\s*>>',
                     r'\bcout\s*<<', r'#include\s*<\w+\.h>',  r'\bvoid\s+\w+\s*\(.*\)\s*\{'],
    },
    "java": {
        "positive": [r'\bpublic\s+class\b', r'\bSystem\.out', r'\bimport\s+java\.'],
        "negative": [r'#include\s*[<"]', r'\bdef\s+\w+\s*\(', r'\bprintf\s*\(', r'\bscanf\s*\('],
    },
    "c": {
        "positive": [r'#include\s*<\w+\.h>', r'\bprintf\s*\(', r'\bscanf\s*\(', r'\bint\s+main\s*\('],
        "negative": [r'\bdef\s+\w+\s*\(', r'\bprint\s*\(', r'\bimport\s+\w+', r'\bcout\s*<<',
                     r'\bcin\s*>>', r'\bpublic\s+class\b', r'\bSystem\.out'],
    },
    "cpp": {
        "positive": [r'#include\s*<\w+>', r'\bcout\s*<<', r'\bcin\s*>>', r'\busing\s+namespace\s+std',
                     r'#include\s*<iostream>'],
        "negative": [r'\bdef\s+\w+\s*\(', r'\bprint\s*\(', r'\bimport\s+\w+',
                     r'\bpublic\s+class\b', r'\bSystem\.out'],
    },
}

_LANG_DISPLAY = {"python": "Python", "java": "Java", "c": "C", "cpp": "C++"}


def _detect_lang_mismatch(code: str, declared_lang: str) -> Optional[str]:
    """Return a human-readable error string if the code clearly doesn't match
    the declared language, or None if it looks OK (or ambiguous)."""
    norm = _norm_lang(declared_lang)
    sigs = _LANG_SIGNATURES.get(norm)
    if not sigs:
        return None

    neg_hits = sum(1 for pat in sigs["negative"] if re.search(pat, code, re.MULTILINE))
    pos_hits = sum(1 for pat in sigs["positive"] if re.search(pat, code, re.MULTILINE))

    # Strong mismatch: multiple negative signals and negatives clearly dominate positives
    if neg_hits >= 2 and neg_hits > pos_hits * 2:
        # Try to guess what the code actually is
        guessed = None
        for lang_key, lang_sigs in _LANG_SIGNATURES.items():
            if lang_key == norm:
                continue
            hits = sum(1 for pat in lang_sigs["positive"] if re.search(pat, code, re.MULTILINE))
            if hits >= 2:
                guessed = lang_key
                break
        expected_name = _LANG_DISPLAY.get(norm, declared_lang)
        if guessed:
            guessed_name = _LANG_DISPLAY.get(guessed, guessed)
            return (f"Language mismatch: This problem requires {expected_name} code, "
                    f"but your submission appears to be {guessed_name}. "
                    f"Please submit {expected_name} code.")
        return (f"Language mismatch: This problem requires {expected_name} code, "
                f"but your submission doesn't appear to be valid {expected_name}. "
                f"Please check your code.")


def _problem_to_frontend(problem: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "id": problem.get("id"),
        "title": problem.get("title", "Untitled Problem"),
        "lang": problem.get("lang", "Python"),
        "diff": problem.get("diff", "Easy"),
        "subs": problem.get("subs", 0),
        "fixRate": problem.get("fixRate", problem.get("fix_rate", 0)),
        "timeLimit": problem.get("timeLimit", problem.get("time_limit", 30)),
        "desc": problem.get("desc", ""),
        "hints": problem.get("hints", []),
        "buggy": problem.get("buggy_code", problem.get("buggy", "")),
        "testCases": problem.get("test_cases", []),
        "tags": problem.get("tags", []),
        "constraints": problem.get("constraints", ""),
    }


def execute_python_code(code: str, test_cases: List[Dict], function_name: str) -> ExecutionResult:
    """Execute Python code with test cases"""
    try:
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.write("\n\n")
            f.write("# Test execution\n")
            f.write("import sys\n")
            f.write("import json\n")
            f.write("results = []\n")

            for i, test_case in enumerate(test_cases):
                test_input = test_case["input"]
                expected = test_case["expected_output"]

                f.write(f"try:\n")
                if function_name == "binary_search":
                    f.write(f"    arr, target = {test_input}\n")
                    f.write(f"    result = {function_name}(arr, target)\n")
                else:
                    f.write(f"    result = {function_name}({test_input})\n")

                f.write(f"    expected = {expected}\n")
                f.write(f"    passed = str(result) == str(expected)\n")
                f.write(f"    results.append({{'test': {i+1}, 'input': '{test_input}', 'expected': '{expected}', 'got': str(result), 'passed': passed}})\n")
                f.write(f"except Exception as e:\n")
                f.write(f"    results.append({{'test': {i+1}, 'input': '{test_input}', 'expected': '{expected}', 'got': str(e), 'passed': False}})\n")

            f.write("print(json.dumps(results))\n")
            temp_file = f.name

        result = subprocess.run([sys.executable, temp_file],
                               capture_output=True, text=True, timeout=10)
        os.unlink(temp_file)

        return ExecutionResult(
            success=result.returncode == 0,
            output=result.stdout,
            error=result.stderr,
            exit_code=result.returncode
        )

    except subprocess.TimeoutExpired:
        return ExecutionResult(success=False, error="Code execution timed out", exit_code=1)
    except Exception as e:
        return ExecutionResult(success=False, error=str(e), exit_code=1)


def execute_c_code(code: str, test_cases: List[Dict]) -> ExecutionResult:
    """Execute C code with test cases"""
    try:
        with tempfile.NamedTemporaryFile(mode='w', suffix='.c', delete=False) as f:
            f.write(code)
            source_file = f.name

        exe_file = source_file.replace('.c', '')
        compile_result = subprocess.run(['gcc', source_file, '-o', exe_file],
                                       capture_output=True, text=True)

        if compile_result.returncode != 0:
            os.unlink(source_file)
            return ExecutionResult(
                success=False,
                error=f"Compilation error: {compile_result.stderr}",
                exit_code=compile_result.returncode
            )

        all_output = []
        for test_case in test_cases:
            test_input = test_case["input"]
            result = subprocess.run([exe_file], input=test_input,
                                   capture_output=True, text=True, timeout=5)
            all_output.append(result.stdout.strip())

        os.unlink(source_file)
        os.unlink(exe_file)

        return ExecutionResult(success=True, output="\n".join(all_output), error="", exit_code=0)

    except Exception as e:
        return ExecutionResult(success=False, error=str(e), exit_code=1)


def execute_cpp_code(code: str, test_cases: List[Dict]) -> ExecutionResult:
    """Execute C++ code with test cases using g++"""
    try:
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cpp', delete=False) as f:
            f.write(code)
            source_file = f.name

        exe_file = source_file.replace('.cpp', '')
        compile_result = subprocess.run(
            ['g++', source_file, '-o', exe_file, '-std=c++17'],
            capture_output=True, text=True
        )

        if compile_result.returncode != 0:
            os.unlink(source_file)
            return ExecutionResult(
                success=False,
                error=f"Compilation error: {compile_result.stderr}",
                exit_code=compile_result.returncode
            )

        all_output = []
        for test_case in test_cases:
            test_input = test_case.get("input", "")
            result = subprocess.run([exe_file], input=test_input,
                                   capture_output=True, text=True, timeout=5)
            if result.returncode != 0:
                all_output.append(result.stderr.strip() or f"Runtime error (exit code {result.returncode})")
            else:
                all_output.append(result.stdout.strip())

        os.unlink(source_file)
        if os.path.exists(exe_file):
            os.unlink(exe_file)

        return ExecutionResult(success=True, output="\n".join(all_output), error="", exit_code=0)

    except Exception as e:
        return ExecutionResult(success=False, error=str(e), exit_code=1)


# ═══════════════════════════════════════════════════════════════
#  AI Debugging agents (unchanged from original)
# ═══════════════════════════════════════════════════════════════

def ai_debug_agent_advanced(code: str, language: str, problem_desc: str, test_cases: List[Dict], error_info: str = "") -> Dict:
    """Advanced AI debugging using TerminalOrchestrator"""
    if not AI_AVAILABLE:
        return ai_debug_agent_basic(code, language, error_info, {})

    try:
        print(f"🤖 Advanced AI Agent activated for {language} code")
        from terminal_orchestrator import TerminalOrchestrator

        orchestrator = TerminalOrchestrator(
            max_attempts=3, use_docker=True, primary_llm='groq', verbose=True
        )

        formatted_test_cases = []
        for tc in test_cases:
            formatted_test_cases.append({
                'input': tc.get('input', ''),
                'expected_output': tc.get('expected_output', ''),
                'name': tc.get('description', f"test_{len(formatted_test_cases)+1}")
            })

        parsed_input = {
            'code': code,
            'language': _norm_lang(language),
            'question': problem_desc,
            'test_cases': formatted_test_cases
        }

        result = orchestrator.run_debug(parsed_input)

        if result.get('success', False):
            return {
                "fixed_code": result.get('fixed_code', code),
                "explanation": result.get('explanation', 'AI debugging completed successfully'),
                "confidence": 90,
                "attempts": result.get('attempts', 0),
                "test_results": result.get('test_results', [])
            }
        else:
            print("⚠️ AI debugging failed, falling back to basic rules")
            return ai_debug_agent_basic(code, language, error_info, {})

    except Exception as e:
        print(f"❌ Error in advanced AI debugging: {e}")
        return ai_debug_agent_basic(code, language, error_info, {})


def ai_debug_agent_basic(code: str, language: str, error_info: str, problem_context: Dict) -> Dict:
    """Improved basic rule-based debugging agent — fallback when AI is not available"""
    print(f"🔧 Basic Agent activated for {language} code with error: {error_info}")

    # ── Binary search fix pattern ──
    if language.lower() == "python":
        if "binary_search" in code.lower() and ("infinite" in error_info.lower() or "timeout" in error_info.lower() or "left = mid" in code):
            fixed_code = code.replace("left = mid", "left = mid + 1").replace("right = mid", "right = mid - 1")
            return {
                "fixed_code": fixed_code,
                "explanation": "Fixed infinite loop in binary search: Changed `left = mid` to `left = mid + 1` and `right = mid` to `right = mid - 1` to ensure the search window always shrinks.",
                "confidence": 95,
                "attempts": 1
            }

    # ── Generic fallback with better diagnostics ──
    diagnostics = []
    if error_info:
        diagnostics.append(f"Error: {error_info}")
    if "NameError" in (error_info or ""):
        diagnostics.append("A function or variable name is not defined. Check spelling and that all functions are defined before being called.")
    if "TypeError" in (error_info or ""):
        diagnostics.append("A function was called with wrong argument types or wrong number of arguments.")
    if "IndexError" in (error_info or ""):
        diagnostics.append("An array/list index is out of range. Check your loop bounds.")
    if "SyntaxError" in (error_info or ""):
        diagnostics.append("There is a syntax error in your code. Check for missing colons, brackets, or incorrect indentation.")

    explanation = "The AI agent could not automatically fix this code. "
    if diagnostics:
        explanation += "Diagnostics:\n" + "\n".join(f"- {d}" for d in diagnostics)
    else:
        explanation += f"The {language} code produced errors during execution. Review the error message in 'Root Cause' and check your logic."

    return {
        "fixed_code": code,
        "explanation": explanation,
        "confidence": 30,
        "attempts": 1,
        "root_cause": error_info or "Unknown error during execution."
    }


# ═══════════════════════════════════════════════════════════════
#  Health / Root
# ═══════════════════════════════════════════════════════════════

@app.get("/")
def root():
    return {"message": "DebugMentor API v3.0", "status": "running"}

@app.get("/health")
def health():
    return {"status": "healthy", "version": "3.0.0"}


# ═══════════════════════════════════════════════════════════════
#  Auth endpoints  (now backed by SQLite)
# ═══════════════════════════════════════════════════════════════

@app.post("/api/auth/login")
def auth_login(payload: LoginRequest):
    """Authenticate user and return JWT access token."""
    user = db.get_user_by_email(payload.email)
    if not user or not db.verify_password(payload.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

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


@app.post("/api/auth/forgot-password")
def auth_forgot_password(payload: ForgotPasswordRequest):
    """Send a password reset code (simulated for demo)."""
    user = db.get_user_by_email(payload.email)
    if not user:
        return {"message": "If an account exists with that email, a reset code has been sent."}

    reset_code = hashlib.md5(f"{payload.email}{time.time()}".encode()).hexdigest()[:6].upper()
    db.store_reset_code(payload.email, reset_code)
    print(f"[Auth] Password reset code for {payload.email}: {reset_code}")

    return {"message": "If an account exists with that email, a reset code has been sent."}


@app.post("/api/auth/reset-password")
def auth_reset_password(payload: ResetPasswordRequest):
    """Reset password using a code."""
    found_email = db.get_reset_code(payload.code)
    if not found_email:
        raise HTTPException(status_code=400, detail="Invalid or expired reset code")

    db.update_user_password(found_email, payload.password)
    db.delete_reset_code(found_email)

    return {"message": "Password has been reset successfully."}


# ═══════════════════════════════════════════════════════════════
#  Problems  (now backed by SQLite)
# ═══════════════════════════════════════════════════════════════

@app.get("/api/problems")
def get_problems():
    problems = db.get_all_problems()
    return {"problems": [_problem_to_frontend(p) for p in problems]}


@app.get("/api/problems/{problem_id}")
def get_problem(problem_id: int):
    p = db.get_problem_by_id(problem_id)
    if not p:
        raise HTTPException(status_code=404, detail="Problem not found")
    return {"problem": _problem_to_frontend(p)}


@app.post("/api/problems")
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


@app.put("/api/problems/{problem_id}")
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


@app.delete("/api/problems/{problem_id}")
def delete_problem_compat(problem_id: int, user: Dict = Depends(require_instructor)):
    p = db.get_problem_by_id(problem_id)
    if not p:
        raise HTTPException(status_code=404, detail="Problem not found")
    db.delete_problem(problem_id)
    return {"deleted": True}


# ═══════════════════════════════════════════════════════════════
#  Students  (now backed by SQLite)
# ═══════════════════════════════════════════════════════════════

@app.get("/api/students")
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


@app.put("/api/students/{student_id}/toggle-block")
def toggle_student_block_compat(student_id: int, user: Dict = Depends(require_instructor)):
    student = db.get_user_by_id(student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    new_status = "blocked" if student["status"] == "active" else "active"
    db.update_user_status(student_id, new_status)
    return {"id": student_id, "status": new_status}


@app.delete("/api/students/{student_id}")
def delete_student_compat(student_id: int, _auth: Dict = Depends(require_instructor)):
    user = db.get_user_by_id(student_id)
    if not user:
        raise HTTPException(status_code=404, detail="Student not found")
    db.delete_user(student_id)
    return {"deleted": True}


@app.post("/api/students")
def create_student_compat(payload: StudentCompatCreateRequest, _auth: Dict = Depends(require_instructor)):
    # Default password for new students created by instructor
    uid = db.create_user(name=payload.name, email=payload.email,
                         password="password", role="student", batch=payload.batch)
    user = db.get_user_by_id(uid)
    return {
        "id": user["id"], "name": user["name"], "email": user["email"],
        "batch": user["batch"], "status": user["status"],
    }


# ═══════════════════════════════════════════════════════════════
#  Submissions  (now backed by SQLite)
# ═══════════════════════════════════════════════════════════════

@app.post("/api/submissions")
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


@app.get("/api/submissions")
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
        }
        for r in rows
    ]}


@app.get("/api/my-history")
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
        }
        for r in rows
    ]}


# ═══════════════════════════════════════════════════════════════
#  Run tests (improved)
# ═══════════════════════════════════════════════════════════════

@app.post("/api/run-tests")
def run_tests_compat(payload: RunTestsCompatRequest):
    tests = payload.test_cases or []
    if not tests and payload.problem_id:
        p = db.get_problem_by_id(payload.problem_id)
        if p:
            tests = p.get("test_cases", [])

    if not tests:
        return {"results": [{"passed": True, "input": "", "expected": "", "got": "No tests defined"}]}

    language = _norm_lang(payload.language or "python")
    code = payload.code

    # ── Language mismatch guard (for predefined problems) ────
    if payload.problem_id:
        prob = db.get_problem_by_id(payload.problem_id)
        if prob:
            problem_lang = _norm_lang(prob.get("lang", ""))
            if problem_lang:
                mismatch_err = _detect_lang_mismatch(code, problem_lang)
                if mismatch_err:
                    print(f"⚠️  run-tests: {mismatch_err}")
                    return {"results": [{"passed": False, "input": "", "expected": "",
                                         "got": mismatch_err}]}
                language = problem_lang  # use authoritative problem language

    # Detect if code reads stdin
    stdin_patterns = {
        "python": [r'input\s*\('],
        "java": [r'Scanner\s*\(', r'BufferedReader\s*\(', r'System\.in'],
        "c": [r'scanf\s*\(', r'gets\s*\(', r'fgets\s*\(', r'\bstdin\b'],
        "cpp": [r'cin\s*>>', r'getline\s*\(\s*cin'],
    }
    uses_stdin = False
    for pat in stdin_patterns.get(language, stdin_patterns.get("python", [])):
        if re.search(pat, code):
            uses_stdin = True
            break

    # Detect function name for Python function-style code
    fn_match = re.search(r'def\s+(\w+)\s*\(', code)
    fn_name = fn_match.group(1) if fn_match else None

    # Try Docker sandbox execution for all languages
    results = []
    try:
        sandbox = MultiLanguageDockerSandbox(timeout=30)
        for i, tc in enumerate(tests):
            inp = tc.get("input", "")
            expected = str(tc.get("expected") or tc.get("expected_output") or "")

            # Build execution code
            if uses_stdin:
                # Code reads from stdin — pipe input directly
                exec_code = code
                input_data = inp
                # Normalize space-separated single-line input into newline-separated
                # so each input()/scanf/cin call reads one value.
                # e.g. "5 2 4 6 8 10" → "5\n2\n4\n6\n8\n10"
                if input_data and '\n' not in input_data and ' ' in input_data:
                    input_data = input_data.replace(' ', '\n')
            elif fn_name and language == "python":
                # Python function-style: call the function and print result
                # Parse input args
                args = inp.strip()
                exec_code = code + f"\nprint({fn_name}({args}))"
                input_data = None
            else:
                # Direct execution (code already prints output)
                exec_code = code
                input_data = inp if inp else None

            sandbox_result = sandbox.execute_code(
                code=exec_code,
                language=language,
                input_data=input_data
            )

            got = sandbox_result.output.strip() if sandbox_result.success else (sandbox_result.error or "Runtime error")

            # If sandbox execution failed, test is automatically failed — never compare error text
            if not sandbox_result.success:
                passed = False
            else:
                # For compiled languages (C/C++/Java), the sandbox script outputs debug
                # lines like "=== Compiling ===" etc. Extract only program output after
                # the last "=== Running ..." marker.
                if language in ("c", "cpp", "java") and "=== Running " in got:
                    marker_idx = got.rfind("=== Running ")
                    after_marker = got[marker_idx:]
                    # Skip the marker line itself
                    newline_idx = after_marker.find("\n")
                    if newline_idx != -1:
                        got = after_marker[newline_idx + 1:].strip()
                    else:
                        got = ""
                # Use smart comparison (handles whitespace normalization, numeric tolerance)
                try:
                    from utils import SmartComparator
                    passed, _ = SmartComparator.compare_outputs(got, expected.strip())
                except ImportError:
                    passed = got == expected.strip()
            results.append({
                "passed": passed,
                "input": inp,
                "expected": expected,
                "got": got
            })
    except Exception as e:
        print(f"⚠️ Docker sandbox error in run-tests: {e}")
        # Fallback: try execute_python_code for Python
        if language == "python" and payload.problem_id:
            p = db.get_problem_by_id(payload.problem_id)
            if p:
                exec_result = execute_python_code(code, tests, p.get("function_name", "main"))
                if exec_result.success and exec_result.output:
                    try:
                        test_results = json.loads(exec_result.output)
                        return {"results": test_results}
                    except Exception:
                        pass
        # Final fallback
        for tc in tests:
            expected = tc.get("expected") or tc.get("expected_output") or ""
            inp = tc.get("input", "")
            results.append({"passed": False, "input": inp, "expected": expected, "got": f"Execution error: {str(e)}"})

    return {"results": results}


# ═══════════════════════════════════════════════════════════════
#  Debug endpoints
# ═══════════════════════════════════════════════════════════════

@app.post("/api/debug")
async def debug_code(request: DebugRequest,
                     user: Optional[Dict] = Depends(get_current_user)):
    """
    Main debugging endpoint for predefined problems:
    1. Look up problem from database
    2. Execute/compile the code with problem test cases
    3. If errors, activate AI debugging agent
    4. Save submission + result to database
    """
    code = request.code
    language = request.language
    problem_id = request.problem_id

    # Find problem from database
    problem = None
    if problem_id:
        problem = db.get_problem_by_id(problem_id)

    if not problem:
        return DebugResult(
            success=False,
            execution_result=ExecutionResult(success=False, error="Problem not found. Use the Custom Debugger for arbitrary code."),
            agent_used=False
        )

    # ── Language mismatch guard ──────────────────────────────
    # Use the problem's authoritative language for the check
    problem_lang = problem.get("lang", language)
    mismatch_err = _detect_lang_mismatch(code, problem_lang)
    if mismatch_err:
        print(f"⚠️  {mismatch_err}")
        return DebugResult(
            success=False,
            execution_result=ExecutionResult(success=False, error=mismatch_err),
            agent_used=False,
            explanation=mismatch_err,
        )

    # Normalize language to match the problem's declared language
    language = problem_lang

    test_cases = problem.get("test_cases", [])
    function_name = problem.get("function_name", "main")

    print(f"🚀 Running {language} code for problem: {problem['title']}")

    # Save submission to database
    user_id = user["id"] if user else None
    submission_id = db.create_submission(
        user_id=user_id, problem_id=problem_id,
        code=code, language=language, status="pending"
    )
    db.increment_problem_subs(problem_id)

    # Step 1: Execute the code
    norm = _norm_lang(language)
    if norm == "python":
        execution_result = execute_python_code(code, test_cases, function_name)
    elif norm == "c":
        execution_result = execute_c_code(code, test_cases)
    elif norm == "cpp":
        execution_result = execute_cpp_code(code, test_cases)
    elif norm == "java":
        # Java local compilation not implemented — route to AI agent for debugging
        execution_result = ExecutionResult(
            success=False, error="Java local execution unavailable — routing to AI debugging agent.", exit_code=1
        )
    else:
        execution_result = ExecutionResult(
            success=False, error=f"Language {language} not yet supported for local execution. Trying AI agent...", exit_code=1
        )

    # Step 2: Parse test results
    test_results = []
    tests_passed = False

    if execution_result.success and execution_result.output:
        try:
            if norm == "python":
                test_results = json.loads(execution_result.output)
                tests_passed = all(t.get("passed", False) for t in test_results)
            else:
                outputs = execution_result.output.split('\n')
                for i, test_case in enumerate(test_cases):
                    expected = test_case["expected_output"]
                    got = outputs[i] if i < len(outputs) else ""
                    passed = got.strip() == expected.strip()
                    test_results.append({
                        "test": i+1, "input": test_case["input"],
                        "expected": expected, "got": got, "passed": passed
                    })
                tests_passed = all(t["passed"] for t in test_results)
        except Exception as e:
            test_results = [{"error": f"Failed to parse test results: {e}"}]

    # Step 3: If errors, activate AI debugging agent
    agent_result = None
    if not execution_result.success or not tests_passed:
        error_info = execution_result.error or "Test cases failed"
        print(f"❌ Errors detected. Activating AI debugging agent...")

        if request.use_ai and AI_AVAILABLE:
            agent_result = ai_debug_agent_advanced(
                code, language, problem.get("desc", ""), test_cases, error_info
            )
        else:
            agent_result = ai_debug_agent_basic(code, language, error_info, problem)
    else:
        print(f"✅ All tests passed! No debugging needed.")

    # Step 4: Save result to database
    result_status = "passed" if tests_passed else ("debugged" if agent_result else "failed")
    db.update_submission_status(submission_id, result_status)

    if user_id and tests_passed:
        db.update_user_stats(user_id, score_delta=10, solved_delta=1, submissions_delta=1)
    elif user_id:
        db.update_user_stats(user_id, submissions_delta=1)

    db.create_result(
        submission_id=submission_id,
        fixed_code=agent_result.get("fixed_code", "") if agent_result else "",
        explanation=agent_result.get("explanation", "") if agent_result else "All tests passed! Code is working correctly.",
        root_cause=agent_result.get("root_cause", execution_result.error or "") if agent_result else "",
        confidence=agent_result.get("confidence", 100) if agent_result else 100,
        tests_passed=tests_passed,
        test_results=test_results,
        attempts=agent_result.get("attempts", 0) if agent_result else 0,
        agent_used=agent_result is not None,
    )

    return DebugResult(
        success=execution_result.success,
        execution_result=execution_result,
        tests_passed=tests_passed,
        test_results=test_results,
        fixed_code=agent_result.get("fixed_code") if agent_result else None,
        explanation=agent_result.get("explanation") if agent_result else "All tests passed! Code is working correctly.",
        confidence=agent_result.get("confidence", 100) if agent_result else 100,
        agent_used=agent_result is not None,
        attempts=agent_result.get("attempts", 0) if agent_result else 0
    )


@app.post("/api/debug-ai")
async def debug_code_ai(request: EnhancedDebugRequest,
                        user: Optional[Dict] = Depends(get_current_user)):
    """
    Enhanced AI debugging endpoint for custom / arbitrary code.
    Accepts problem_desc + test_cases from the user directly.
    Falls back to basic agent if AI is unavailable.
    """
    code = request.code
    language = request.language
    problem_desc = request.problem_desc or "Debug this code and fix any errors."
    test_cases = request.test_cases or []

    print(f"🤖 Custom debug request for {language} code ({len(test_cases)} test cases)")

    # Save submission to database
    user_id = user["id"] if user else None
    submission_id = db.create_submission(
        user_id=user_id, problem_id=None,
        code=code, language=language, status="pending",
        problem_desc=problem_desc
    )

    # ── Try AI debugging ──
    if AI_AVAILABLE:
        try:
            from terminal_orchestrator import TerminalOrchestrator

            orchestrator = TerminalOrchestrator(
                max_attempts=3, use_docker=True, primary_llm='groq', verbose=True
            )

            parsed_input = {
                'code': code,
                'language': _norm_lang(language),
                'question': problem_desc,
                'test_cases': test_cases
            }

            result = orchestrator.run_debug(parsed_input)

            success = result.get('success', False)
            fixed_code = result.get('fixed_code', '')
            explanation = result.get('explanation', '')
            test_results = result.get('test_results', [])
            attempts = result.get('attempts', 0)

            db.update_submission_status(submission_id, "passed" if success else "debugged")
            db.create_result(
                submission_id=submission_id,
                fixed_code=fixed_code, explanation=explanation,
                confidence=90 if success else 60,
                tests_passed=success, test_results=test_results,
                attempts=attempts, agent_used=True,
            )

            # Update user stats for custom debug submissions
            if user_id:
                if success:
                    db.update_user_stats(user_id, score_delta=10, solved_delta=1, submissions_delta=1)
                else:
                    db.update_user_stats(user_id, submissions_delta=1)

            return {
                "success": success,
                "fixed_code": fixed_code,
                "explanation": explanation,
                "root_cause": result.get('root_cause', ''),
                "concept_learned": result.get('concept_learned', ''),
                "test_results": test_results,
                "attempts": attempts,
                "execution_time": result.get('execution_time', 0),
                "confidence": 90 if success else 60,
                "agent_used": True,
                "execution_result": {"success": not bool(result.get('error')), "error": result.get('error', ''), "output": result.get('output', ''), "exit_code": 0, "execution_time": 0},
                "tests_passed": success,
            }

        except Exception as e:
            print(f"❌ AI debugging failed: {e}")
            # Fall through to basic agent

    # ── Fallback: basic agent ──
    # First try to actually run the code to get error info
    error_info = ""
    if language.lower() == "python" and test_cases:
        fn_match = re.search(r'def\s+(\w+)\s*\(', code)
        fn_name = fn_match.group(1) if fn_match else "main"
        exec_result = execute_python_code(code, test_cases, fn_name)
        error_info = exec_result.error or ""
        if exec_result.success and exec_result.output:
            try:
                test_results = json.loads(exec_result.output)
                all_pass = all(t.get("passed") for t in test_results)
                if all_pass:
                    db.update_submission_status(submission_id, "passed")
                    db.create_result(
                        submission_id=submission_id,
                        fixed_code="", explanation="All tests passed! Code is working correctly.",
                        confidence=100, tests_passed=True, test_results=test_results,
                        attempts=0, agent_used=False,
                    )
                    if user_id:
                        db.update_user_stats(user_id, score_delta=10, solved_delta=1, submissions_delta=1)
                    return {
                        "success": True, "fixed_code": "", "explanation": "All tests passed!",
                        "test_results": test_results, "attempts": 0, "execution_time": 0,
                        "confidence": 100, "agent_used": False,
                        "execution_result": {"success": True, "error": "", "output": exec_result.output, "exit_code": 0, "execution_time": 0},
                        "tests_passed": True,
                    }
            except Exception:
                pass
    elif language.lower() == "python":
        # No test cases — just try to run the code
        try:
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                f.write(code)
                temp_file = f.name
            run = subprocess.run([sys.executable, temp_file], capture_output=True, text=True, timeout=10)
            error_info = run.stderr or ""
            os.unlink(temp_file)
        except Exception as e:
            error_info = str(e)

    basic = ai_debug_agent_basic(code, language, error_info, {})

    db.update_submission_status(submission_id, "debugged")
    db.create_result(
        submission_id=submission_id,
        fixed_code=basic.get("fixed_code", ""),
        explanation=basic.get("explanation", ""),
        root_cause=basic.get("root_cause", error_info),
        confidence=basic.get("confidence", 30),
        tests_passed=False, attempts=1, agent_used=False,
    )

    # Update user stats for fallback path
    if user_id:
        db.update_user_stats(user_id, submissions_delta=1)

    return {
        "success": False,
        "fixed_code": basic.get("fixed_code", code),
        "explanation": basic.get("explanation", ""),
        "test_results": [],
        "attempts": 1,
        "execution_time": 0,
        "confidence": basic.get("confidence", 30),
        "agent_used": False,
        "execution_result": {"success": False, "error": error_info, "output": None, "exit_code": 1, "execution_time": 0},
        "tests_passed": False,
    }


# ═══════════════════════════════════════════════════════════════
#  Status
# ═══════════════════════════════════════════════════════════════

@app.get("/api/status")
def get_status():
    return {
        "api": "online",
        "database": "sqlite",
        "execution_engines": {
            "python": "online",
            "c": "online",
            "cpp": "online",
            "java": "online (ai-agent)"
        },
        "ai_agent": "online" if AI_AVAILABLE else "offline",
        "ai_capabilities": {
            "terminal_orchestrator": AI_AVAILABLE,
            "llm_providers": ["groq", "gemini", "nvidia"] if AI_AVAILABLE else [],
            "docker_sandbox": True
        } if AI_AVAILABLE else {},
        "test_runner": "online"
    }


if __name__ == "__main__":
    print("Starting DebugMentor API server on http://localhost:8000")
    print("🔧 Execution-first debugging workflow enabled")
    uvicorn.run(app, host="0.0.0.0", port=8000)
