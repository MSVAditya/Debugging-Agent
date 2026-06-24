# System Architecture

## Overview

DebugMentor is a full-stack educational debugging platform that helps students learn to debug code through AI-assisted feedback. The system consists of a React frontend, a FastAPI backend, a SQLite database, and a multi-agent AI debugging pipeline that executes code in Docker sandboxes.

## Architecture Diagram

```
                         +---------------------+
                         |    Web Browser       |
                         | (React SPA, Vite)    |
                         |   Port 5173          |
                         +---------+-----------+
                                   |
                            /api/* proxy
                                   |
                         +---------v-----------+
                         |   FastAPI Server     |
                         |   (Uvicorn)          |
                         |   Port 8000          |
                         +---------+-----------+
                                   |
              +--------------------+--------------------+
              |                    |                     |
    +---------v--------+  +-------v--------+  +---------v---------+
    |   SQLite DB      |  |  AI Agent      |  |  Docker Sandbox   |
    |  debugmentor.db  |  |  Pipeline      |  |  (Code Execution) |
    |                  |  |                |  |                   |
    | - users          |  | Analysis       |  | - Python image    |
    | - problems       |  | Debugging      |  | - Java image      |
    | - submissions    |  | Verification   |  | - C/C++ image     |
    | - results        |  | Decision       |  |                   |
    | - reset_codes    |  |                |  |                   |
    +------------------+  +-------+--------+  +-------------------+
                                  |
                     +------------+------------+
                     |            |             |
               +-----v---+ +-----v----+ +------v-----+
               |  Groq   | | Gemini   | |  NVIDIA    |
               |  LLM    | | LLM      | |  LLM       |
               | Primary | | Fallback | |  Fallback  |
               +---------+ +----------+ +------------+
```

## Component Responsibilities

### Frontend (React + Vite)
- Single-page application with role-based views
- Code editor (CodeMirror 6) with syntax highlighting
- Dark/light theme system via inline styles
- JWT-based auth with auto-refresh
- Debug pipeline visualization
- No CSS framework -- all styling via theme objects

### Backend (FastAPI + Uvicorn)
- REST API serving 25+ endpoints across 8 route modules
- JWT authentication with bcrypt password hashing
- SQLite database with WAL mode for concurrent reads
- Coordinates AI agent pipeline for code debugging
- Direct code execution fallback when Docker/AI unavailable

### AI Agent Pipeline
- **Analysis Agent**: Static code analysis, error classification
- **Debugging Agent**: LLM-powered fix generation with few-shot learning (35+ examples)
- **Verification Agent**: Docker sandbox test execution with SmartComparator
- **Decision Engine**: Retry/terminate logic based on confidence and error patterns
- **Orchestrator**: Coordinates the Analyze -> Fix -> Verify loop

### Docker Sandbox
- Isolated containers for secure code execution
- Per-language images: Python, Java, C/C++
- Resource limits: 512MB memory, 1.5 CPUs, 60s timeout
- Falls back to direct execution if Docker unavailable

### Database (SQLite)
- 6 tables: users, problems, submissions, results, reset_codes, sqlite_sequence
- WAL mode for concurrent read access
- Foreign keys enabled
- Bcrypt password hashes (migrated from SHA-256)

## Data Flow: Debug Request

### Predefined Problem (`POST /api/debug`)
```
1. Client sends code + problem_id + language
2. Backend looks up problem from DB (test cases, description)
3. Code executed locally or in Docker sandbox
4. Test results compared using SmartComparator
5. If tests fail and use_ai=True:
   a. TerminalOrchestrator created (max 3 attempts)
   b. Analysis Agent classifies error
   c. Debugging Agent generates fix via LLM
   d. Verification Agent tests fix in Docker sandbox
   e. Decision Engine: retry or accept
6. Submission + result saved to DB
7. User stats updated (score, solved count, streak)
8. Response: fixed_code, explanation, test_results, confidence
```

### Custom Code (`POST /api/debug-ai`)
```
1. Client sends code + language + problem_desc + test_cases
2. Submission saved to DB
3. TerminalOrchestrator.run_debug() called
4. Same agent pipeline as above
5. Comments stripped from AI-generated fix
6. Result saved to DB, stats updated
7. Response: fixed_code, explanation, test_results
```

## Security Model

| Layer | Mechanism |
|-------|-----------|
| Authentication | JWT (HS256, 24h expiry, auto-refresh) |
| Password Storage | bcrypt (12 rounds, per-user salt) |
| Authorization | Role-based (student/instructor) checked at endpoint level |
| Account Control | Block/unblock system with login-time check |
| Code Execution | Docker sandboxes with memory/CPU/time limits |
| CORS | Whitelist of allowed origins |
| Input Validation | Pydantic schemas on all API inputs |

## Technology Stack Summary

| Component | Technology | Version/Details |
|-----------|-----------|-----------------|
| Frontend | React | v19, Vite bundler |
| Code Editor | CodeMirror | v6, with language modes |
| Backend | FastAPI | v0.115+ |
| Server | Uvicorn | ASGI server |
| Database | SQLite | Built-in, WAL mode |
| Auth | JWT + bcrypt | PyJWT + bcrypt |
| AI (Primary) | Groq | llama-3.3-70b-versatile |
| AI (Fallback 1) | Gemini | gemini-2.5-flash |
| AI (Fallback 2) | NVIDIA | moonshotai/kimi-k2.5 |
| Sandbox | Docker | Per-language images |
| Validation | Pydantic | v2.5 |
