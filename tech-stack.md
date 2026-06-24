# DebugMentor -- Tech Stack

## Overview

DebugMentor is a full-stack AI-powered educational debugging platform. Students submit buggy code and receive AI-generated fixes with explanations. An instructor dashboard provides student management, problem creation, and performance tracking.

---

## Frontend

| Technology | Version | Purpose |
|------------|---------|---------|
| React | 19.2 | UI framework (SPA) |
| Vite | 5.4 | Build tool and dev server |
| CodeMirror 6 | 6.x | In-browser code editor |
| @codemirror/lang-python | 6.2 | Python syntax highlighting |
| @codemirror/lang-java | 6.0 | Java syntax highlighting |
| @codemirror/lang-cpp | 6.0 | C/C++ syntax highlighting |
| @codemirror/lang-javascript | 6.2 | JavaScript syntax highlighting |
| @codemirror/theme-one-dark | 6.1 | Dark theme for code editor |
| ESLint | 9.39 | Linting (with react-hooks and react-refresh plugins) |
| @vitejs/plugin-react | 4.7 | React support for Vite |

- **Language**: JavaScript (JSX)
- **Styling**: Inline styles (no CSS framework)
- **Module system**: ES Modules
- **Dev server**: Vite with API proxy to backend (`/api` -> `localhost:8000`)
- **Port**: 5173

---

## Backend

| Technology | Version | Purpose |
|------------|---------|---------|
| Python | 3.10+ | Server-side language |
| FastAPI | 0.115.0 | Web framework (REST API) |
| Uvicorn | 0.30.0 | ASGI server |
| Pydantic | 2.5.0 | Request/response validation |
| pydantic-settings | 2.1.0 | Configuration management |
| PyJWT | 2.8.0 | JWT token generation and verification |
| bcrypt | 4.2.0 | Password hashing (12 rounds, per-user salt) |
| requests | 2.31.0 | HTTP client for LLM API calls |
| python-dotenv | 1.0.0 | Environment variable loading |
| docker | 7.0.0 | Docker SDK for sandboxed code execution |
| Click | 8.1.0 | CLI interface for terminal agent |
| Rich | 13.0.0 | Terminal output formatting |

- **Port**: 8000
- **Architecture**: Modular route-based (`routes/` directory with separate modules for auth, debug, problems, students, submissions, etc.)

---

## Database

| Technology | Details |
|------------|---------|
| Engine | SQLite (Python built-in `sqlite3`) |
| Journal mode | WAL (Write-Ahead Logging) |
| ORM | None (raw SQL with parameterized queries) |
| File | `backend/debugmentor.db` |

**Tables**: `users`, `problems`, `submissions`, `results`, `reset_codes`

---

## Authentication & Security

| Component | Technology |
|-----------|-----------|
| Token format | JWT (HS256) via PyJWT |
| Token expiry | 24 hours with auto-refresh |
| Password hashing | bcrypt (12 rounds, per-user salt) |
| Legacy support | SHA-256 with auto-migration to bcrypt on login |
| Authorization | Role-based access control (student / instructor), backend-enforced |
| User management | Block/unblock system with login-time enforcement |

---

## AI / LLM Integration

The AI debugging agent uses a 3-step pipeline: **Analyze -> Fix -> Verify**.

| Provider | Model | Role |
|----------|-------|------|
| Groq | llama-3.3-70b-versatile | Primary LLM |
| Google Gemini | gemini-2.5-flash | Fallback LLM |
| NVIDIA | moonshotai/kimi-k2.5 | Fallback LLM |

- **API communication**: Raw HTTP requests via `requests` library (no SDK wrappers)
- **Provider selection**: Configurable via `LLM_PROVIDER` env var (`groq`, `gemini`, `nvidia`)
- **Few-shot learning**: 35+ categorized examples for high-quality fixes
- **Decision engine**: Confidence-based retry logic with automatic fallback between providers
- **SmartComparator**: 4 comparison strategies for test output matching

---

## Code Execution & Sandboxing

| Component | Details |
|-----------|---------|
| Runtime | Docker containers via Docker SDK for Python |
| Supported languages | Python, Java, C, C++ |
| Resource limits | 512 MB memory, 1.5 CPU cores, 60s timeout |
| Max output | 10 MB |
| Images | Separate Docker images per language (`agentic-debugger-python-sandbox`, `agentic-debugger-java-sandbox`, `agentic-debugger-cpp-sandbox`) |
| Fallback | Direct execution when Docker is unavailable (configurable) |

---

## CLI Agent

A standalone terminal interface for running the debugging pipeline from the command line.

| Technology | Purpose |
|------------|---------|
| Click 8.1 | CLI argument parsing |
| Rich 13.0 | Formatted terminal output |

Usage: `python agent/cli.py --question Q.txt --code CODE.py --tests TESTS.json --verbose`

---

## Configuration & Environment

| Mechanism | Details |
|-----------|---------|
| Env file | `backend/.env` (loaded via python-dotenv) |
| Settings class | `pydantic-settings` `BaseSettings` with `.env` integration and `@lru_cache` |
| CORS | Configurable allowed origins (defaults to `localhost:5173`) |

Key environment variables: `GROQ_API_KEY`, `GEMINI_API_KEY`, `NVIDIA_API_KEY`, `LLM_PROVIDER`, `USE_DOCKER_SANDBOX`, `JWT_SECRET`

---

## DevOps & Scripts

| File | Purpose |
|------|---------|
| `start_all.sh` | Starts backend (Uvicorn) and frontend (Vite) with health checks |
| `stop_all.sh` | Stops all running services |
| `run_debugger.sh` | Interactive CLI launcher for demo debugging sessions |

---

## Supported Languages (for debugging)

The platform supports debugging code in these languages:

- Python
- Java
- C
- C++

---

## Project Structure

```
DebuggingProject/
  backend/
    api.py                  # FastAPI app entry point
    config.py               # Settings (pydantic-settings)
    database.py             # SQLite layer (raw SQL)
    auth.py                 # JWT + bcrypt auth
    models.py               # Data models
    schemas.py              # Pydantic schemas
    routes/                 # API route modules
    agent/                  # AI debugging pipeline
      analysis_agent.py     # Step 1: Error analysis
      debugging_agent.py    # Step 2: LLM fix generation
      verification_agent.py # Step 3: Docker-sandboxed verification
      orchestrator.py       # Pipeline orchestrator
      decision_engine.py    # Retry/fallback logic
      sandbox.py            # Docker execution
      cli.py                # Terminal interface
  frontend/
    src/
      App.jsx               # Root component
      pages/                # Page components
      components/           # Reusable UI components
      api/                  # API client
      config/               # Frontend config
      styles/               # Style utilities
    vite.config.js          # Vite config with API proxy
  docs/                     # Architecture and reference docs
  start_all.sh              # Launch script
```
