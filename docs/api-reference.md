# API Reference

Complete reference for all DebugMentor REST API endpoints. Base URL: `http://localhost:8000`

## Authentication

### POST /api/auth/login
Authenticate a user with email and password.

**Request Body:**
```json
{
  "email": "student@pvp.edu",
  "password": "password"
}
```

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "role": "student",
  "name": "Student Name",
  "email": "student@pvp.edu",
  "id": 1
}
```

**Errors:**
- `401` -- Invalid email or password
- `403` -- Account is blocked

---

### POST /api/register
Register a new student account.

**Request Body:**
```json
{
  "name": "New Student",
  "email": "newstudent@pvp.edu",
  "password": "securepassword",
  "batch": "2024"
}
```

**Response (200):**
```json
{
  "message": "Registration successful",
  "user": { "id": 26, "name": "New Student", "email": "newstudent@pvp.edu" }
}
```

**Errors:**
- `400` -- Email already registered
- `400` -- Missing required fields

---

### POST /api/auth/refresh
Issue a fresh JWT token (requires valid existing token).

**Headers:** `Authorization: Bearer <token>`

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs..."
}
```

---

### GET /api/auth/me
Get current authenticated user info (used for session restore on page reload).

**Headers:** `Authorization: Bearer <token>`

**Response (200):**
```json
{
  "id": 1,
  "name": "Student Name",
  "email": "student@pvp.edu",
  "role": "student",
  "status": "active"
}
```

---

### POST /api/auth/forgot-password
Generate a password reset code (code is logged to server console).

**Request Body:**
```json
{
  "email": "student@pvp.edu"
}
```

**Response (200):**
```json
{
  "message": "If the email exists, a reset code has been generated"
}
```

---

### POST /api/auth/reset-password
Reset password using a reset code.

**Request Body:**
```json
{
  "code": "123456",
  "password": "newpassword"
}
```

---

## Profile

### GET /api/profile
Get full profile data for the authenticated user.

**Headers:** `Authorization: Bearer <token>`

**Response (200):**
```json
{
  "id": 1,
  "name": "Student Name",
  "email": "student@pvp.edu",
  "role": "student",
  "batch": "2024",
  "score": 30,
  "solved": 3,
  "streak": 2,
  "submissions_count": 15,
  "joined": "2026-03-01",
  "last_active_date": "2026-03-11"
}
```

---

### PUT /api/profile
Update profile (name, email) and/or change password.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "name": "Updated Name",
  "email": "newemail@pvp.edu",
  "current_password": "oldpassword",
  "new_password": "newpassword"
}
```

All fields are optional. Password change requires both `current_password` and `new_password`.

---

## Problems

### GET /api/problems
List all problems.

**Response (200):**
```json
[
  {
    "id": 1,
    "title": "Two Sum",
    "lang": "Python",
    "diff": "Easy",
    "subs": 42,
    "fix_rate": 75,
    "time_limit": 30,
    "desc": "Given an array of integers...",
    "hints": ["Think about hash maps"],
    "testCases": [{"input": "[2,7,11,15] 9", "expected_output": "[0,1]"}],
    "buggy_code": "def two_sum(nums, target):\n    # TODO: implement\n    pass"
  }
]
```

---

### GET /api/problems/{id}
Get a single problem by ID.

---

### POST /api/problems
Create a new problem (instructor only).

**Headers:** `Authorization: Bearer <token>` (instructor role required)

**Request Body:**
```json
{
  "title": "Binary Search",
  "desc": "Implement binary search...",
  "lang": "Python",
  "diff": "Easy",
  "mins": 30,
  "constraints": "Array is sorted",
  "buggy": "def binary_search(arr, target):\n    # TODO\n    pass",
  "testCases": [{"input": "[1,2,3,4,5] 3", "expected_output": "2"}],
  "hints": ["Use two pointers"]
}
```

---

### PUT /api/problems/{id}
Update an existing problem (instructor only).

---

### DELETE /api/problems/{id}
Delete a problem (instructor only).

---

## Students (Instructor Only)

### GET /api/students
List all students with stats.

**Headers:** `Authorization: Bearer <token>` (instructor role required)

**Response (200):**
```json
[
  {
    "id": 1,
    "name": "Student Name",
    "email": "student@pvp.edu",
    "batch": "2024",
    "status": "active",
    "score": 30,
    "solved": 3,
    "submissions_count": 15
  }
]
```

---

### POST /api/students
Create a student account (default password: "password").

**Request Body:**
```json
{
  "name": "New Student",
  "email": "new@pvp.edu",
  "batch": "2024"
}
```

---

### PUT /api/students/{id}/toggle-block
Toggle a student's status between active and blocked.

---

### DELETE /api/students/{id}
Delete a student account.

---

## Debugging

### POST /api/debug
Debug code against a predefined problem. Looks up the problem's test cases, executes the code, and optionally invokes AI debugging.

**Request Body:**
```json
{
  "problem_id": 1,
  "code": "def two_sum(nums, target):\n    for i in range(len(nums)):\n        for j in range(i+1, len(nums)):\n            if nums[i] + nums[j] == target:\n                return [i, j]",
  "language": "python",
  "use_ai": true
}
```

**Response (200):**
```json
{
  "success": true,
  "tests_passed": 5,
  "test_results": [
    {"name": "test_1", "passed": true, "stdout": "[0, 1]", "execution_time": 0.05}
  ],
  "fixed_code": "def two_sum(nums, target):\n    ...",
  "explanation": "The original code had an off-by-one error...",
  "root_cause": "logic_error",
  "concept_learned": "Hash map lookup for O(n) two-sum solution",
  "confidence": 95,
  "agent_used": true,
  "attempts": 1
}
```

---

### POST /api/debug-ai
Debug custom/arbitrary code with AI. User provides their own problem description and test cases.

**Request Body:**
```json
{
  "code": "def factorial(n):\n    if n == 0:\n        return 1\n    return n * factorial(n + 1)",
  "language": "python",
  "problem_desc": "Fix the infinite recursion in factorial function",
  "test_cases": [
    {"input": "5", "expected_output": "120"},
    {"input": "0", "expected_output": "1"}
  ],
  "use_ai": true
}
```

**Response:** Same format as `/api/debug`.

---

### POST /api/run-tests
Run test cases against code in Docker sandbox (no AI, just execution).

**Request Body:**
```json
{
  "code": "def add(a, b):\n    return a + b",
  "language": "python",
  "test_cases": [
    {"input": "2 3", "expected_output": "5"}
  ]
}
```

**Response (200):**
```json
{
  "success": true,
  "results": [
    {
      "name": "test_1",
      "passed": true,
      "actual_output": "5",
      "expected_output": "5",
      "execution_time": 0.12
    }
  ]
}
```

---

## Submissions

### POST /api/submissions
Record a code submission.

**Request Body:**
```json
{
  "problem_id": 1,
  "code": "def solution(): ...",
  "language": "python"
}
```

---

### GET /api/submissions
List submissions. Students see only their own; instructors see all.

**Headers:** `Authorization: Bearer <token>`

---

### GET /api/my-history
Get the authenticated user's submission history with associated results.

**Headers:** `Authorization: Bearer <token>`

**Response (200):**
```json
[
  {
    "id": 42,
    "problem_id": 1,
    "problem_title": "Two Sum",
    "code": "def two_sum(...): ...",
    "language": "Python",
    "status": "completed",
    "created_at": 1741680000.0,
    "fixed_code": "...",
    "explanation": "...",
    "tests_passed": 5,
    "confidence": 95
  }
]
```

---

## Health & Status

### GET /
Root endpoint -- returns API name and version.

### GET /health
Health check.
```json
{ "status": "healthy" }
```

### GET /api/status
Detailed status including database, Docker, and AI agent availability.
```json
{
  "api": "running",
  "database": "connected",
  "docker": "available",
  "ai_agent": "available",
  "llm_provider": "groq"
}
```
