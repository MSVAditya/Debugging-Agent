# DebugMentor

AI-powered educational debugging platform that helps students learn to debug code through intelligent feedback and guided problem-solving.

## What Is DebugMentor?

DebugMentor is a full-stack web application where students submit buggy code and receive AI-generated fixes with explanations. An instructor dashboard provides student management, problem creation, and performance tracking. The AI debugging agent uses a 3-step pipeline (Analyze -> Fix -> Verify) powered by large language models and Docker-sandboxed code execution.

## Architecture

```
  Browser (React SPA)         FastAPI Server            AI Agent Pipeline
  ==================         ==============            ==================
                                                       
  +----------------+         +-------------+           +----------------+
  | Code Editor    |  /api/* | Auth (JWT)  |           | Analysis Agent |
  | (CodeMirror 6) +-------->| Routes      +---------->| (Error classify)|
  |                |         | Database    |           +-------+--------+
  | Theme Toggle   |         | (SQLite)    |                   |
  | (Dark/Light)   |         +-------------+           +-------v--------+
  |                |                                   | Debugging Agent|
  | Role-based UI  |                                   | (LLM fix gen)  |
  | Student /      |                                   +-------+--------+
  | Instructor     |                                           |
  +----------------+                                   +-------v--------+
       Port 5173                Port 8000              | Verification   |
                                                       | (Docker sandbox)|
                                                       +----------------+
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 19 + Vite, CodeMirror 6, inline styles |
| Backend | Python, FastAPI, Uvicorn |
| Database | SQLite (WAL mode) |
| Authentication | JWT (HS256) + bcrypt password hashing |
| AI (Primary) | Groq API (llama-3.3-70b-versatile) |
| AI (Fallback) | Gemini (gemini-2.5-flash), NVIDIA (kimi-k2.5) |
| Code Execution | Docker containers (Python, Java, C, C++) |
| Data Validation | Pydantic v2 |

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- Docker (optional, for sandboxed execution)
- Groq API key (get from https://console.groq.com/)

### Setup

```bash
# 1. Backend
cd backend
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your GROQ_API_KEY

# 2. Frontend
cd frontend
npm install

# 3. Start everything
cd ..
./start_all.sh
```

### Access
- **Frontend**: http://localhost:5173
- **API**: http://localhost:8000
- **Health**: http://localhost:8000/health

### Default Accounts
| Email | Password | Role |
|-------|----------|------|
| instructor@pvp.edu | password | Instructor |
| student@pvp.edu | password | Student |

## Features

### For Students
- **Custom Debugger**: Submit any code with your own test cases for AI-powered debugging
- **Problem Set**: Browse 14 predefined problems across Python, Java, C, C++
- **Guided Debugging**: Receive fixed code, root cause analysis, and educational concepts
- **Submission History**: Track all past submissions and fixes
- **Profile**: View stats (score, problems solved, streak)

### For Instructors
- **Dashboard**: Overview of platform activity
- **Student Management**: Create, block/unblock, delete student accounts
- **Problem Management**: Create and edit coding problems with test cases
- **Performance Tracker**: Monitor student performance and progress
- **All Submissions**: View every submission across all students

### AI Debugging Pipeline
- **3-step process**: Analyze error -> Generate fix (LLM) -> Verify fix (Docker)
- **Few-shot learning**: 35+ categorized examples for high-quality fixes
- **Multi-language**: Python, Java, C, C++
- **SmartComparator**: 4 comparison strategies for test output matching
- **Auto-retry**: Decision engine retries with different approaches if fix fails

### Security
- bcrypt password hashing (12 rounds, per-user salt)
- JWT tokens with 24h expiry and auto-refresh
- Role-based access control (backend-enforced)
- Docker sandboxes for code execution isolation
- Blocked user system with login-time enforcement

## Project Structure

```
DebuggingProject/
  README.md              # This file
  start_all.sh           # Start backend + frontend
  stop_all.sh            # Stop all services
  docs/                  # Documentation
    architecture.md      # System architecture and data flow
    api-reference.md     # All API endpoints
    database-schema.md   # Database tables and relationships
    agent-pipeline.md    # AI debugging agent details
    authentication.md    # Auth and security
    deployment.md        # Setup and deployment guide
    development.md       # Developer guide and conventions
  backend/               # FastAPI backend (see backend/README.md)
  frontend/              # React frontend (see frontend/README.md)
```

## Documentation

| Document | Description |
|----------|-------------|
| [Architecture](docs/architecture.md) | System design, component diagram, data flow |
| [API Reference](docs/api-reference.md) | All 25+ REST endpoints with examples |
| [Database Schema](docs/database-schema.md) | All tables, columns, relationships |
| [Agent Pipeline](docs/agent-pipeline.md) | AI debugging agent internals |
| [Authentication](docs/authentication.md) | JWT, bcrypt, role-based access |
| [Deployment](docs/deployment.md) | Setup, configuration, troubleshooting |
| [Development](docs/development.md) | Code conventions, project structure |
| [Backend README](backend/README.md) | Backend-specific details |
| [Frontend README](frontend/README.md) | Frontend-specific details |

## Environment Variables

Key configuration in `backend/.env`:

| Variable | Required | Description |
|----------|----------|-------------|
| GROQ_API_KEY | Yes | Groq API key for AI debugging |
| GEMINI_API_KEY | No | Google Gemini fallback |
| NVIDIA_API_KEY | No | NVIDIA fallback |
| LLM_PROVIDER | No | Default: `groq` |
| USE_DOCKER_SANDBOX | No | Default: `true` |
| JWT_SECRET | Recommended | JWT signing secret |

See `backend/.env.example` for the full list.

## License

Educational project -- PVP Siddhartha Institute of Technology.
