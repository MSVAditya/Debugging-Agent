# DEBUGMENTOR: CHAPTERS 3 & 4 (REWRITTEN)
## System Architecture and Implementation Details

---

# 3. SYSTEM ARCHITECTURE

## 3.1 ARCHITECTURAL OVERVIEW

DebugMentor follows a modular, multi-tiered architecture comprising frontend, backend, database, and code execution layers. The system implements a client-server model with a sophisticated AI debugging pipeline orchestrating the core functionality.

### 3.1.1 Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                         CLIENT TIER (Browser)                       │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐ │
│  │  React 19.2 SPA                                              │ │
│  │  - Student Portal (Code Editor, Problem Library, History)   │ │
│  │  - Instructor Dashboard (Student Mgmt, Problem Mgmt, Stats)  │ │
│  │  - CodeMirror 6 Editor (Python, Java, C, C++)              │ │
│  │  - JWT-based Authentication                                │ │
│  └──────────────────────┬───────────────────────────────────────┘ │
│                         │ HTTP/CORS                                │
└─────────────────────────┼────────────────────────────────────────────┘
                          │
┌─────────────────────────┼────────────────────────────────────────────┐
│                 API TIER (FastAPI Server)                            │
│                                                                      │
│  ┌──────────────────────▼────────────────────────────────────────┐ │
│  │  FastAPI 0.115.0 (Port 8000)                                 │ │
│  │                                                               │ │
│  │  ┌──────────────────────────────────────────────────────┐   │ │
│  │  │ Route Modules (8 modules, 25+ endpoints)             │   │ │
│  │  │ - auth_routes.py (Login, Register, JWT Refresh)      │   │ │
│  │  │ - debug.py (Core Debugging Endpoint)                 │   │ │
│  │  │ - problems.py (Problem CRUD)                         │   │ │
│  │  │ - students.py (Student Account Management)           │   │ │
│  │  │ - submissions.py (Submission History)                │   │ │
│  │  │ - profile.py (User Profile & Stats)                  │   │ │
│  │  │ - tests.py (Test Execution)                          │   │ │
│  │  │ - health.py (Health Checks)                          │   │ │
│  │  └──────────────────────────────────────────────────────┘   │ │
│  │                                                               │ │
│  │  ┌──────────────────────────────────────────────────────┐   │ │
│  │  │ AI Debugging Pipeline Orchestrator                   │   │ │
│  │  │ - Analyze Error → Generate Fix → Verify Fix          │   │ │
│  │  │ - Retry Logic (Max 3 attempts)                       │   │ │
│  │  │ - Confidence-based Decision Making                   │   │ │
│  │  └──────────────────────────────────────────────────────┘   │ │
│  └──────┬────────────────────────┬──────────────────────┬────────┘ │
│         │                        │                      │           │
└─────────┼────────────────────────┼──────────────────────┼───────────┘
          │                        │                      │
     ┌────▼──────────┐      ┌──────▼───────────┐   ┌─────▼────────┐
     │ Database      │      │ LLM Providers    │   │ Code         │
     │ (SQLite)      │      │ (Groq→Gemini    │   │ Sandbox      │
     │               │      │  →NVIDIA)       │   │ (Docker)     │
     └───────────────┘      └──────────────────┘   └──────────────┘
```

### 3.1.2 Core Components

**1. Frontend Layer (React 19.2 + Vite 5.4)**
- Single-page application deployed on port 5173
- CodeMirror 6 integration for syntax-highlighted code editing
- Dark/light theme support
- JWT token management with automatic refresh (24-hour expiry)
- Role-based UI rendering (Student vs Instructor)

**2. API Layer (FastAPI 0.115.0)**
- RESTful API on port 8000 with Uvicorn ASGI server
- Pydantic schemas for request/response validation
- Role-based access control via JWT token inspection
- OpenAPI/Swagger documentation auto-generated
- CORS enforcement for security

**3. Database Layer (SQLite 3.x)**
- 6 normalized tables: users, problems, submissions, results, reset_codes, sqlite_sequence
- WAL (Write-Ahead Logging) mode for concurrent read access
- Bcrypt password hashing with per-user salt
- Transaction support for data consistency

**4. Execution Layer (Docker Containers)**
- Isolated sandbox environments for untrusted code execution
- Language-specific images: Python 3.11, Java (OpenJDK 17), GCC/Clang for C/C++
- Resource limits: 512MB RAM, 1.5 CPU cores, 60-second timeout
- Prevents system compromise from malicious code

**5. AI Intelligence Layer**
- Multi-step pipeline: Analysis → Debugging → Verification
- Integration with external LLM providers (Groq primary, Gemini/NVIDIA fallback)
- Few-shot learning with 35+ categorized code examples
- Confidence-based retry mechanism

## 3.2 AI DEBUGGING PIPELINE

The core innovation of DebugMentor is a three-stage AI pipeline that provides intelligent code fixing:

### 3.2.1 Analysis Agent

**Purpose**: Classify errors and extract diagnostic information

**Input**: Buggy code, error message/stack trace, programming language

**Processing**:
- **Error Classification**: Categorizes errors into: syntax_error, runtime_error, logic_error, edge_case_error
- **Pattern Matching**: Compares error messages against known patterns (SyntaxError, NameError, IndexError, ZeroDivisionError, TypeError, etc.)
- **Line Extraction**: Identifies the line number containing the error from stack traces
- **Context Extraction**: Isolates 3 lines before and after the error for analysis
- **Severity Assessment**: Rates errors as critical, major, or minor
- **Suggestion Generation**: Provides initial debugging suggestions based on error category

**Output**: ErrorAnalysis object containing error type, category, affected code, severity, and actionable suggestions

**File Location**: `backend/agent/analysis_agent.py`

### 3.2.2 Debugging Agent

**Purpose**: Generate code fixes using LLM with contextual explanations

**Input**: ErrorAnalysis, buggy code, test cases, problem description

**Processing**:

1. **Few-Shot Example Selection**
   - Database of 35+ categorized examples (syntax, runtime, logic, type errors)
   - Organized by language (Python, Java, C, C++), complexity, and domain
   - Algorithm selects 5-7 most semantically similar examples to current error
   - Examples arranged in pedagogical order (simple to complex)

2. **Prompt Construction**
   - System message: "You are an expert debugging assistant..."
   - Error context: error type, stack trace, affected code
   - Test cases: provided inputs and expected outputs
   - Few-shot examples: curated fixes with explanations
   - Structured format for deterministic parsing

3. **LLM Invocation** (Provider Fallback Chain)
   - **Primary**: Groq (llama-3.3-70b-versatile)
     - Configuration: temperature=0.2, max_tokens=2000, top_p=0.95
     - Latency: ~200ms, excellent code generation
   - **Fallback 1**: Google Gemini (gemini-2.5-flash)
     - Superior reasoning, broader knowledge base
   - **Fallback 2**: NVIDIA (moonshotai/kimi-k2.5)
     - Specialized technical task handling

4. **Response Parsing**
   - Extracts fixed code from markdown code blocks
   - Parses explanation sections for root cause analysis
   - Calculates confidence score (0.0-1.0) based on:
     - Model self-reported confidence
     - Syntactic validity of generated code
     - Semantic plausibility assessment
     - Test case compatibility

5. **Output Formatting**
   - Fixed code with preserved indentation
   - Root cause explanation (what was wrong)
   - Prevention strategy (how to avoid in future)
   - Confidence percentage for transparency

**Output**: Dict with fixed_code, explanation, root_cause, prevention_strategy, confidence_score

**File Location**: `backend/agent/debugging_agent.py` (~1975 lines)

### 3.2.3 Verification Agent

**Purpose**: Validate generated fixes in isolated Docker containers

**Input**: Fixed code, test cases, programming language

**Processing**:

1. **Docker Container Setup**
   - Spins up language-specific sandbox container
   - Language detection: Python 3.11, Java 17, C/C++ with GCC/Clang
   - Mounts code and test runner inside container
   - Enforces resource limits (512MB memory, 1.5 cores, 60-second timeout)

2. **Code Execution**
   - Executes fixed code against all provided test cases
   - Captures standard output, standard error, and exit codes
   - Monitors execution for timeouts or resource exhaustion
   - Records actual output and execution status

3. **Output Comparison** (SmartComparator - 4 strategies)
   - **Exact Match**: Character-by-character comparison
   - **Normalized**: Whitespace-agnostic (trim, collapse spaces, newlines)
   - **Float Tolerance**: Allows ±0.01 deviation for floating-point results
   - **Semantic**: Tokenizes output for structure-based matching
   - Selects appropriate strategy based on test case type

4. **Result Reporting**
   - Test pass/fail status for each test case
   - Actual vs expected output (with differences highlighted)
   - Execution time and resource usage
   - Error messages if execution failed

**Output**: Dict with passed_count, failed_count, test_results, execution_status

**File Location**: `backend/agent/verification_agent.py` (~1322 lines)

### 3.2.4 Decision Engine & Retry Logic

**Purpose**: Orchestrate pipeline and determine success/retry/failure

**Input**: Analysis result, generated fix, verification result

**Decision Logic**:
- **If verification succeeds**: Return fix to student (pipeline ends)
- **If verification fails AND confidence ≥ 0.7**: Retry with alternative approach
- **If verification fails AND confidence < 0.7**: Mark as incomplete (suggest manual review)
- **Retry constraint**: Maximum 3 attempts per submission
- **Fallback attempt**: Switch to next LLM provider if previous failed

**State Management**:
- Tracks attempt count (max 3)
- Records decisions made at each stage
- Maintains context for subsequent retry attempts
- Generates transparency report of decision rationale

**Output**: Final result (SUCCESS/INCOMPLETE/FAILED) with full audit trail

**File Location**: `backend/agent/decision_engine.py`

### 3.2.5 Pipeline Orchestrator

**Purpose**: Coordinate the entire three-stage pipeline

**Workflow**:
```
Input (Code + Tests)
        ↓
Authentication & Validation
        ↓
Execute Code (Initial Test Run)
        ↓
All tests pass? → YES → Return success to student
        ↓ NO
Attempt count = 0
        ↓
LOOP (up to 3 attempts):
        ↓
Analysis Agent: Classify error
        ↓
Debugging Agent: Generate fix (via LLM)
        ↓
Verification Agent: Test fix in sandbox
        ↓
Decision Engine: Check confidence & retry logic
        ↓
Fix valid? → YES → Return to student
        ↓ NO
Increment attempt count
        ↓
All tests pass OR attempt ≥ 3? → YES → Exit loop
        ↓ NO
Store Result in Database
        ↓
Format Response (Fixed code + Explanation + Status)
        ↓
Return to Client
```

**File Location**: `backend/agent/orchestrator.py`

## 3.3 DATA FLOW

### 3.3.1 Complete Data Flow Example: Student Submission

```
[Student's Browser]
  ↓
  ├─ Code: "def factorial(n): return n * factorial(n-1)"
  ├─ Language: "python"
  ├─ Test Cases: [{"input": "factorial(3)", "expected": "6"}]
  ├─ Question: "Fix factorial function"
  │
  ├─ POST /api/debug/custom
  │
[FastAPI Backend]
  ↓
  ├─ Pydantic Validation (Schema check)
  ├─ JWT Authentication (Token verification)
  ├─ User Authorization (Role check)
  ├─ Request Parsing
  │
  ├─ Database Insert: Create Submission Record
  │  └─ Stores: code, language, timestamp, student_id
  │
  ├─ Code Execution (Initial Run)
  │  └─ Docker: python /tmp/code.py
  │  └─ Output: RecursionError: maximum recursion depth exceeded
  │
  ├─ AI Pipeline Start
  │
  ├─ [STEP 1: Analysis Agent]
  │  ├─ Parse error: "RecursionError"
  │  ├─ Classify: runtime_error → infinite_recursion
  │  ├─ Extract context:
  │  │  └─ Affected code: def factorial(n): return n * factorial(n-1)
  │  ├─ Severity: critical
  │  └─ Suggestion: Add base case to recursion
  │
  ├─ [STEP 2: Debugging Agent]
  │  ├─ Select examples: 5 similar recursion errors
  │  ├─ Build prompt with error context + examples
  │  ├─ Call Groq API (llama-3.3-70b)
  │  ├─ LLM Response:
  │  │  ```python
  │  │  def factorial(n):
  │  │      if n <= 1:
  │  │          return 1
  │  │      return n * factorial(n-1)
  │  │  ```
  │  │  Explanation: Missing base case. Recursion must terminate.
  │  ├─ Confidence: 0.92 (high confidence)
  │  └─ Output: fixed_code, explanation, confidence
  │
  ├─ [STEP 3: Verification Agent]
  │  ├─ Create Docker container (Python 3.11)
  │  ├─ Copy fixed code
  │  ├─ Run test: factorial(3)
  │  ├─ Execution: Returns 6
  │  ├─ Compare: Expected 6 vs Actual 6
  │  ├─ Result: PASS
  │  └─ Output: verification_status=SUCCESS, test_results=[{pass: true}]
  │
  ├─ [Decision Engine]
  │  ├─ Verification succeeded? YES
  │  ├─ Action: Return fix to student
  │  └─ Pipeline ends (1 attempt used)
  │
  ├─ Database Update: Store Result Record
  │  └─ Stores: fixed_code, explanation, verification_status=SUCCESS, confidence=0.92
  │
  ├─ User Stats Update
  │  ├─ Increment: problems_solved
  │  ├─ Update: current_streak
  │  └─ Calculate: success_rate
  │
  ├─ Format Response JSON:
  │  {
  │    "status": "success",
  │    "submission_id": "uuid-123",
  │    "error_type": "infinite_recursion",
  │    "fixed_code": "def factorial(n):\n    if n <= 1:\n        return 1\n    return n * factorial(n-1)",
  │    "explanation": "Missing base case causes infinite recursion...",
  │    "verification": {
  │      "passed": 1,
  │      "failed": 0,
  │      "tests": [{"input": "factorial(3)", "actual": "6", "expected": "6", "status": "PASS"}]
  │    },
  │    "confidence": 0.92,
  │    "attempt": 1
  │  }
  │
[Student's Browser]
  ↓
  └─ Display Result: Fixed code, explanation, test results
```

## 3.4 MODULE INTERACTIONS

### 3.4.1 Component Dependency Matrix

| Component | Depends On | Used By |
|-----------|-----------|---------|
| **Frontend (React)** | FastAPI Backend | Users (Students/Instructors) |
| **API Routes** | Database, Auth, Agent Pipeline | Frontend, External APIs |
| **Database** | None | API Routes, Agent Pipeline |
| **Auth Module** | Database (users table) | All Protected Routes |
| **Analysis Agent** | None (Pure logic) | Decision Engine, Orchestrator |
| **Debugging Agent** | LLM APIs (Groq/Gemini/NVIDIA) | Decision Engine, Orchestrator |
| **Verification Agent** | Docker SDK | Decision Engine, Orchestrator |
| **Decision Engine** | Analysis/Debugging/Verification results | Orchestrator |
| **Orchestrator** | All Agent modules, Database | API /debug endpoints |
| **Docker Sandbox** | None (External) | Verification Agent |

### 3.4.2 Communication Patterns

**Synchronous Communication**:
- Frontend ↔ Backend: HTTP/REST (request/response)
- Backend ↔ Database: SQL queries (synchronous)
- Backend ↔ Docker SDK: Method calls (blocking operations)

**Asynchronous Communication**:
- Backend ↔ LLM APIs: HTTP requests with streaming
- Orchestrator manages concurrent retries via Python asyncio

**Error Handling & Fallback**:
- LLM Provider unavailable → Switch to fallback provider (Groq → Gemini → NVIDIA)
- Database connection error → Retry with exponential backoff
- Docker execution timeout → Mark as incomplete, suggest manual review
- Network error → Return error message to frontend

---

# 4. SYSTEM IMPLEMENTATION DETAILS

## 4.1 TECHNOLOGY STACK

### 4.1.1 Frontend Technologies

| Technology | Version | Purpose |
|-----------|---------|---------|
| **React** | 19.2 | Component-based UI framework |
| **Vite** | 5.4 | Build tool and dev server |
| **CodeMirror** | 6.x | Browser-based code editor |
| **ESLint** | 9.39 | JavaScript linting |
| **Node.js** | 18+ | Runtime for frontend build tools |

**Key Libraries**:
- `@codemirror/react`: React integration for CodeMirror
- `@codemirror/lang-python`, `@codemirror/lang-java`, `@codemirror/lang-cpp`: Language support

### 4.1.2 Backend Technologies

| Technology | Version | Purpose |
|-----------|---------|---------|
| **Python** | 3.10+ | Server-side programming language |
| **FastAPI** | 0.115.0 | Modern REST API framework |
| **Uvicorn** | 0.30.0 | ASGI server |
| **Pydantic** | 2.5.0 | Data validation and schemas |
| **SQLite** | 3.x | Lightweight, embedded database |
| **Docker SDK** | 7.0.0 | Container orchestration |
| **PyJWT** | 2.8.0 | JSON Web Token handling |
| **bcrypt** | 4.2.0 | Password hashing |
| **requests** | 2.31.0 | HTTP client for LLM APIs |
| **Click** | 8.1.0 | CLI framework |
| **Rich** | 13.0.0 | Terminal output formatting |

### 4.1.3 External Services

| Service | Model | Purpose |
|---------|-------|---------|
| **Groq** | llama-3.3-70b-versatile | Primary LLM for fix generation |
| **Google Gemini** | gemini-2.5-flash | Fallback LLM provider |
| **NVIDIA** | moonshotai/kimi-k2.5 | Secondary fallback LLM |

### 4.1.4 Code Execution Environments

| Language | Container Base | Compiler/Interpreter | Limits |
|----------|----------------|----------------------|--------|
| **Python** | Python 3.11 | Python 3.11 | 512MB RAM, 1.5 CPU, 60s timeout |
| **Java** | OpenJDK 17 | OpenJDK 17 | 512MB RAM, 1.5 CPU, 60s timeout |
| **C** | Ubuntu 22.04 | GCC 11 | 512MB RAM, 1.5 CPU, 60s timeout |
| **C++** | Ubuntu 22.04 | GCC/Clang 14 | 512MB RAM, 1.5 CPU, 60s timeout |

## 4.2 BACKEND IMPLEMENTATION

### 4.2.1 Project Structure

```
backend/
├── api.py                      # FastAPI application entrypoint
├── config.py                   # Configuration management & environment variables
├── database.py                 # SQLite interface & ORM-like functions
├── auth.py                     # JWT token generation/validation, password hashing
├── models.py                   # Pydantic data models
├── schemas.py                  # Request/response schema definitions
├── execution.py                # Code execution wrapper & Docker interface
├── routes/
│   ├── auth_routes.py         # Authentication endpoints (login, register, refresh)
│   ├── debug.py               # Main debugging endpoints (custom + problem-based)
│   ├── problems.py            # Problem management (CRUD operations)
│   ├── students.py            # Student account management (create, block, delete)
│   ├── submissions.py         # Submission history and tracking
│   ├── profile.py             # User profile and statistics
│   ├── tests.py               # Test runner endpoints
│   └── health.py              # Health check endpoints
├── agent/
│   ├── orchestrator.py        # Pipeline coordinator (main entry point)
│   ├── analysis_agent.py      # Error classification and analysis
│   ├── debugging_agent.py     # LLM fix generation (1975 lines)
│   ├── verification_agent.py  # Docker execution and test validation (1322 lines)
│   ├── decision_engine.py     # Retry logic and confidence-based decisions
│   ├── sandbox.py             # Docker container management
│   ├── cli.py                 # Terminal/command-line interface
│   └── utils.py               # Helper functions and utilities
├── requirements.txt            # Python package dependencies
└── .env                        # Environment variables (API keys, database path)
```

### 4.2.2 Key API Endpoints

| Endpoint | Method | Purpose | Auth |
|----------|--------|---------|------|
| `/api/auth/register` | POST | User registration | None |
| `/api/auth/login` | POST | User authentication | None |
| `/api/auth/refresh` | POST | JWT token refresh | JWT |
| `/api/debug/custom` | POST | Custom debugging with any code | JWT |
| `/api/debug/problem/{problem_id}` | POST | Debug predefined problem | JWT |
| `/api/problems` | GET | List all problems | JWT |
| `/api/problems` | POST | Create new problem | JWT (Instructor) |
| `/api/problems/{id}` | PUT | Update problem | JWT (Instructor) |
| `/api/problems/{id}` | DELETE | Delete problem | JWT (Instructor) |
| `/api/students` | GET | List all students | JWT (Instructor) |
| `/api/students` | POST | Create student account | JWT (Instructor) |
| `/api/students/{id}/block` | PUT | Block student login | JWT (Instructor) |
| `/api/students/{id}/unblock` | PUT | Unblock student | JWT (Instructor) |
| `/api/students/{id}` | DELETE | Delete student | JWT (Instructor) |
| `/api/submissions` | GET | Get submission history | JWT |
| `/api/submissions/{id}` | GET | Get specific submission | JWT |
| `/api/profile` | GET | Get user profile | JWT |
| `/api/stats` | GET | Get user statistics | JWT |

### 4.2.3 Database Schema

**Users Table**:
```sql
CREATE TABLE users (
    id TEXT PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    full_name TEXT,
    role TEXT CHECK(role IN ('student', 'instructor')),
    is_blocked INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    problems_solved INTEGER DEFAULT 0,
    current_streak INTEGER DEFAULT 0,
    total_submissions INTEGER DEFAULT 0,
    success_rate REAL DEFAULT 0.0
);
```

**Problems Table**:
```sql
CREATE TABLE problems (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    difficulty TEXT CHECK(difficulty IN ('easy', 'medium', 'hard')),
    category TEXT,
    language TEXT DEFAULT 'python',
    created_by TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(created_by) REFERENCES users(id)
);
```

**Submissions Table**:
```sql
CREATE TABLE submissions (
    id TEXT PRIMARY KEY,
    student_id TEXT NOT NULL,
    problem_id TEXT,
    code TEXT NOT NULL,
    language TEXT NOT NULL,
    test_cases TEXT,
    submission_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(student_id) REFERENCES users(id),
    FOREIGN KEY(problem_id) REFERENCES problems(id)
);
```

**Results Table**:
```sql
CREATE TABLE results (
    id TEXT PRIMARY KEY,
    submission_id TEXT NOT NULL,
    error_type TEXT,
    error_message TEXT,
    fixed_code TEXT,
    explanation TEXT,
    confidence_score REAL,
    verification_status TEXT CHECK(verification_status IN ('success', 'incomplete', 'failed')),
    attempt_count INTEGER,
    execution_time_ms INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(submission_id) REFERENCES submissions(id)
);
```

### 4.2.4 Authentication & Security

**JWT Token Structure**:
- **Header**: `{"alg": "HS256", "typ": "JWT"}`
- **Payload**: `{"sub": user_id, "role": role, "exp": expiration_timestamp, "iat": issued_at}`
- **Signature**: HMAC-SHA256 with secret key
- **Expiration**: 24 hours from issuance
- **Refresh**: Auto-refresh mechanism in frontend (refresh 1 hour before expiry)

**Password Security**:
- Algorithm: bcrypt with 12 salt rounds
- Per-user salt generation
- Legacy SHA-256 passwords auto-migrated to bcrypt on first login
- Passwords hashed before database storage

**Access Control**:
- Backend middleware validates JWT on all protected routes
- Role checking: Students cannot access `/api/students` endpoints
- User blocking enforced at login time
- CORS policy restricts frontend origin

### 4.2.5 Code Execution Sandbox

**Docker Integration**:
```python
# Execution pseudocode
def execute_code_in_sandbox(code: str, language: str, 
                            test_cases: List[Dict]) -> ExecutionResult:
    
    # Select container image based on language
    image = get_image_for_language(language)
    
    # Create temporary container
    container = docker_client.containers.run(
        image=image,
        command=build_command(code, test_cases),
        mem_limit='512m',
        cpus='1.5',
        timeout=60,
        remove=True,
        volumes={temp_dir: {'bind': '/tmp/work', 'mode': 'rw'}}
    )
    
    # Capture output
    stdout, stderr = container.wait()
    output = container.logs()
    
    # Parse output against test cases
    result = compare_output(output, test_cases)
    
    return result
```

**Security Features**:
- Isolated filesystem (no host access)
- No network access
- Resource limits prevent DoS
- Timeout prevents infinite loops
- Automatic cleanup

## 4.3 FRONTEND IMPLEMENTATION

### 4.3.1 Component Structure

```
App.js
├── Navbar (role-based display)
├── AuthContext (JWT token management)
├── Routes
│   ├── StudentPortal (role='student')
│   │   ├── ProblemList (Browse all problems)
│   │   ├── CodeEditor (CodeMirror integration)
│   │   ├── TestCaseInput (User-provided tests)
│   │   ├── SubmissionHistory (Past submissions)
│   │   ├── Profile (User stats)
│   │   └── Results (Display fixes + explanations)
│   │
│   ├── InstructorDashboard (role='instructor')
│   │   ├── StudentManagement (Create, block, delete)
│   │   ├── ProblemManagement (CRUD problems)
│   │   ├── SubmissionMonitor (All submissions)
│   │   └── Analytics (Performance reports)
│   │
│   ├── LoginPage
│   ├── RegisterPage
│   └── NotFound
```

### 4.3.2 State Management

**Authentication State**:
- JWT token stored in localStorage
- User role and ID stored in React Context
- Auto-refresh 1 hour before expiry
- Logout clears token and context

**Submission State**:
- Code content (in CodeMirror)
- Test cases (user-defined or predefined)
- Submission result (while processing, show spinner)
- Error messages (display to user)

**Theme State**:
- Light/Dark mode toggle
- Persisted in localStorage
- Applied globally via CSS variables

### 4.3.3 Key Features

**CodeMirror Integration**:
- Real-time syntax highlighting (Python, Java, C, C++)
- Tab completion and indentation
- Line numbering and bracket matching
- Error line highlighting
- Custom theme (light/dark)

**Test Case Management**:
- Predefined test cases (for problem-based debugging)
- Custom test cases (for free-form debugging)
- Visual test result display (PASS/FAIL with colors)
- Test output comparison view

**Results Display**:
- Fixed code in syntax-highlighted block
- Root cause explanation in readable format
- Confidence percentage badge
- Pass/fail status for each test
- Execution time and resource usage
- Attempt counter

## 4.4 DEVELOPMENT TOOLS & WORKFLOW

### 4.4.1 Environment Setup

```bash
# Backend setup
python3 -m venv venv
source venv/bin/activate
pip install -r backend/requirements.txt

# Frontend setup
npm install --prefix frontend

# Environment variables
cp .env.example .env
# Edit .env with API keys (Groq, Gemini, NVIDIA)
```

### 4.4.2 Running the Application

```bash
# Terminal 1: Backend (FastAPI)
cd backend
python -m uvicorn api:app --reload --port 8000

# Terminal 2: Frontend (Vite dev server)
cd frontend
npm run dev

# Terminal 3: Docker setup (for code execution)
docker pull python:3.11
docker pull openjdk:17
docker pull gcc:11
```

### 4.4.3 Testing & Debugging

| Tool | Purpose |
|------|---------|
| **Postman** | Test API endpoints manually |
| **VSCode Debugger** | Python backend debugging |
| **React DevTools** | Frontend component inspection |
| **SQLite Browser** | View database schema and data |
| **Docker Desktop** | Container management and logs |
| **Git** | Version control |

### 4.4.4 Deployment Considerations

**Backend Deployment**:
- Use production ASGI server (Gunicorn + Uvicorn workers)
- Set environment variables for API keys and secrets
- Enable HTTPS/SSL certificates
- Configure CORS for production frontend domain
- Set up database backups
- Monitor logs and error rates

**Frontend Deployment**:
- Build: `npm run build` → creates optimized dist/ folder
- Deploy to static hosting (Vercel, Netlify, S3 + CloudFront)
- Update API endpoint configuration for production
- Enable gzip compression
- Cache static assets with long expiry

**Database**:
- Back up SQLite database regularly
- Consider migration to PostgreSQL for production
- Enable WAL mode for concurrent access
- Monitor disk usage

**Code Sandbox**:
- Pre-pull Docker images for faster execution
- Monitor Docker daemon health
- Set resource quotas per container
- Log container execution events

---

**End of Chapters 3 & 4**
