# DebugMentor Backend

FastAPI backend for the DebugMentor educational debugging platform. Provides REST API endpoints for authentication, problem management, code execution, AI-powered debugging, and student/instructor workflows.

## Tech Stack

- **Framework**: FastAPI + Uvicorn
- **Database**: SQLite (WAL mode, built-in `sqlite3`)
- **Authentication**: JWT (HS256, 24h expiry) with bcrypt password hashing (12 rounds)
- **AI Agents**: LLM-powered debugging via Groq (primary), Gemini, NVIDIA (fallback chain)
- **Code Execution**: Docker sandboxed containers (Python, Java, C, C++)
- **Data Validation**: Pydantic v2

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env with your API keys (at minimum: GROQ_API_KEY)

# Run the server
python api.py
# Server starts on http://0.0.0.0:8000
```

## Project Structure

```
backend/
  api.py                  # FastAPI entrypoint, mounts all routers
  auth.py                 # JWT token creation/validation, auth dependencies
  config.py               # Pydantic settings (LLM keys, Docker config, CORS)
  database.py             # SQLite data layer (654 lines), bcrypt hashing
  models.py               # Pydantic models + enums (Language, ErrorType, JobStatus)
  schemas.py              # API request/response schemas
  execution.py            # Direct code execution helpers
  seed_data.py            # Database seeder (14 problems)
  debugmentor.db          # SQLite database file
  .env                    # Environment variables (API keys, config)
  .env.example            # Template for .env

  routes/
    auth_routes.py        # Login, register, password reset, JWT refresh
    profile.py            # User profile CRUD, password change
    problems.py           # Problem CRUD (instructor-only writes)
    students.py           # Student management, block/unblock
    submissions.py        # Submission listing and creation
    debug.py              # Main debugging endpoints (predefined + custom AI)
    tests.py              # Test runner endpoint
    health.py             # Health check and status

  agent/                  # AI debugging agent module
    debugging_agent.py    # Core LLM fix generation (1975 lines, few-shot learning)
    verification_agent.py # Docker sandbox test execution (1322 lines)
    analysis_agent.py     # Static code analysis
    decision_engine.py    # Retry/terminate decision logic
    sandbox.py            # Multi-language Docker sandbox
    orchestrator.py       # Agent pipeline coordinator
    terminal_orchestrator.py  # Terminal-based orchestrator (used by /api/debug-ai)
    cli.py                # Standalone CLI interface
    output_formatter.py   # Clean output formatting
    input_parser.py       # Input format parsing
    agents.py             # High-level agent interface
    utils.py              # SmartComparator, utilities
    decision_models.py    # Decision dataclasses
    demos/                # Demo problems (Python, Java, C, C++)
    docker/               # Dockerfiles for sandbox images
```

## Database Schema

6 tables in `debugmentor.db`:

| Table | Purpose |
|-------|---------|
| `users` | User accounts (student/instructor), bcrypt password hashes, stats |
| `problems` | Coding problems with test cases, hints, buggy code |
| `submissions` | Code submissions linked to users and problems |
| `results` | Debug results (fixed code, explanation, test results, confidence) |
| `reset_codes` | Password reset codes (email-based) |
| `sqlite_sequence` | Auto-increment tracking |

## API Endpoints

### Authentication
| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/api/auth/login` | None | Email + password login, returns JWT |
| POST | `/api/register` | None | Register new student account |
| POST | `/api/auth/refresh` | User | Issue fresh JWT token |
| GET | `/api/auth/me` | User | Current user info (session restore) |
| POST | `/api/auth/forgot-password` | None | Generate password reset code |
| POST | `/api/auth/reset-password` | None | Reset password with code |

### Profile
| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/api/profile` | User | Get profile data |
| PUT | `/api/profile` | User | Update name/email, change password |

### Problems
| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/api/problems` | None | List all problems |
| GET | `/api/problems/{id}` | None | Get single problem |
| POST | `/api/problems` | Instructor | Create problem |
| PUT | `/api/problems/{id}` | Instructor | Update problem |
| DELETE | `/api/problems/{id}` | Instructor | Delete problem |

### Students (Instructor Only)
| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/api/students` | Instructor | List all students with stats |
| POST | `/api/students` | Instructor | Create student account |
| PUT | `/api/students/{id}/toggle-block` | Instructor | Block/unblock student |
| DELETE | `/api/students/{id}` | Instructor | Delete student |

### Debugging
| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/api/debug` | Optional | Predefined problem debug (lookup + execute + AI fix) |
| POST | `/api/debug-ai` | Optional | Custom code debug (user-provided problem + tests) |
| POST | `/api/run-tests` | None | Run test cases against code in Docker sandbox |

### Submissions
| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/api/submissions` | Optional | Record a submission |
| GET | `/api/submissions` | Optional | List submissions (role-filtered) |
| GET | `/api/my-history` | User | User's submission history with results |

### Health
| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/` | None | API name and version |
| GET | `/health` | None | Health check |
| GET | `/api/status` | None | Detailed status (DB, Docker, AI availability) |

## AI Debugging Pipeline

The agent uses a 3-step pipeline: **Analyze -> Fix -> Verify**

1. **Analysis Agent** -- Static analysis to classify error type (syntax, logic, runtime, edge case) and identify suspicious lines
2. **Debugging Agent** -- LLM-powered fix generation using enhanced few-shot examples with reasoning chains. Supports Groq (`llama-3.3-70b-versatile`), Gemini (`gemini-2.5-flash`), and NVIDIA (`moonshotai/kimi-k2.5`)
3. **Verification Agent** -- Executes fixed code in Docker sandbox against test cases. Uses SmartComparator with 4 strategies: exact match, whitespace-normalized, numeric tolerance, prompt-prefix match

The **Decision Engine** decides whether to retry or terminate based on confidence trends, error repetition, and test pass rates.

## Authentication System

- **Password hashing**: bcrypt with 12 rounds (per-user random salt)
- **Legacy support**: SHA-256 hashes auto-migrate to bcrypt on login
- **JWT tokens**: HS256, 24-hour expiry, auto-refresh every 5 minutes from frontend
- **Role enforcement**: Backend validates role on every protected endpoint
- **Blocked users**: Rejected at login with 403 before JWT is issued

## Environment Variables

See `.env.example` for the full list. Key variables:

| Variable | Required | Description |
|----------|----------|-------------|
| `GROQ_API_KEY` | Yes (for AI debug) | Groq API key |
| `GEMINI_API_KEY` | Optional | Gemini fallback API key |
| `NVIDIA_API_KEY` | Optional | NVIDIA fallback API key |
| `JWT_SECRET` | Recommended | JWT signing secret (has default) |
| `LLM_PROVIDER` | No | Default LLM: `groq`, `gemini`, or `nvidia` |
| `USE_DOCKER_SANDBOX` | No | Enable Docker execution (default: true) |

## Docker Sandbox Setup

Build sandbox images for secure code execution:

```bash
# Python sandbox
docker build -t debugging-agent-python ./agent/docker/python

# Java sandbox
docker build -t debugging-agent-java ./agent/docker/java

# C/C++ sandbox
docker build -t agentic-debugger-cpp-sandbox ./agent/docker/cpp
```

## CLI Agent

The debugging agent also works as a standalone terminal tool:

```bash
cd agent
python cli.py --question demos/python/demo2/question.txt \
              --code demos/python/demo2/buggycode.py \
              --tests demos/python/demo2/testcases.json \
              --verbose
```

See `ai_debugger_commands.txt` (project root) and `cmd.txt` for more CLI examples.
