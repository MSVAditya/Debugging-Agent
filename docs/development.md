# Development Guide

## Project Structure

```
DebuggingProject/
  README.md                      # Project overview
  start_all.sh                   # Start backend + frontend
  stop_all.sh                    # Stop all services
  ai_debugger_commands.txt       # CLI agent command reference
  docs/                          # Documentation
    architecture.md
    api-reference.md
    database-schema.md
    agent-pipeline.md
    authentication.md
    deployment.md
    development.md               # (this file)

  backend/
    api.py                       # FastAPI entrypoint (mounts 8 routers)
    auth.py                      # JWT auth dependencies
    config.py                    # Pydantic settings (.env loading)
    database.py                  # SQLite data layer (654 lines)
    models.py                    # Pydantic models + enums
    schemas.py                   # API request/response schemas
    execution.py                 # Direct code execution helpers
    seed_data.py                 # Database seeder (14 problems)
    requirements.txt             # Python dependencies
    .env                         # Environment variables (gitignored)
    .env.example                 # Template for .env
    debugmentor.db               # SQLite database

    routes/                      # API route modules
      auth_routes.py             # Authentication endpoints
      profile.py                 # Profile CRUD
      problems.py                # Problem CRUD
      students.py                # Student management
      submissions.py             # Submission listing
      debug.py                   # Debugging endpoints (345 lines)
      tests.py                   # Test runner
      health.py                  # Health check

    agent/                       # AI debugging agent
      debugging_agent.py         # LLM fix generation (1975 lines)
      verification_agent.py      # Docker test execution (1322 lines)
      analysis_agent.py          # Static analysis
      decision_engine.py         # Retry/terminate logic
      sandbox.py                 # Docker sandbox
      orchestrator.py            # Agent pipeline coordinator
      terminal_orchestrator.py   # Terminal-based orchestrator
      cli.py                     # Standalone CLI
      output_formatter.py        # Output formatting
      input_parser.py            # Input parsing
      agents.py                  # High-level interface
      utils.py                   # SmartComparator
      decision_models.py         # Decision dataclasses
      demos/                     # Demo problems
      docker/                    # Dockerfiles for sandboxes

  frontend/
    vite.config.js               # Vite config (proxy, dev server)
    package.json                 # Node dependencies
    src/
      main.jsx                   # Entry point
      App.jsx                    # Root SPA component (118 lines)
      index.css                  # Global CSS
      api/client.js              # API client with JWT handling
      config/
        theme.js                 # Dark/Light theme objects, fonts
        constants.js             # Languages, nav items, pipeline stages
      components/
        CodeEditor.jsx           # CodeMirror 6 editor
        DebugEngine.jsx          # Debug pipeline visualization
        DragHandle.jsx           # Resizable panel drag handle
        Logo.jsx                 # App logo
        layout/                  # Sidebar, Topbar
        ui/                      # Btn, Input, Modal, Table, etc.
      pages/
        auth/                    # Login, Register, Forgot, Reset
        student/                 # CustomDebug, Problems, History, Profile
        instructor/              # Dashboard, Students, Problems, Performance
```

## Coding Conventions

### Backend (Python)

- **No ORM**: Direct `sqlite3` with parameterized queries
- **Auth**: FastAPI dependencies (`get_current_user`, `require_user`, `require_instructor`)
- **Imports within `backend/`**: Bare names (e.g., `from database import get_user`)
- **Imports within `agent/`**: Agent-to-agent uses `agent.` prefix; agent-to-backend uses bare names (CWD is `backend/`)
- **Language handling**: Always use `_norm_lang()` to normalize language strings (`"c++"/"C++"` -> `"cpp"`)
- **Language enum**: `Language.PYTHON="python"`, `Language.JAVA="java"`, `Language.C="c"`, `Language.CPP="cpp"` -- `"c++"` is NOT valid

### Frontend (React/JSX)

- **One component per file**: Standard React practice
- **Styling**: Inline `style={{}}` props using theme objects (no CSS-in-JS, no Tailwind)
- **Theme access**: `T` is the active theme, `T.id === "dark"` for conditional styling
- **Fonts**: `F.disp` (Barlow Condensed), `F.body` (DM Sans), `F.mono` (JetBrains Mono)
- **API calls**: Via `api.get()`, `api.post()`, `api.put()`, `api.del()` from `client.js`
- **No TypeScript**: Plain JSX

### Problem Content

- **Starter code**: Skeleton only (function signature + TODO comments + placeholder return)
- **Not buggy implementations**: Problems do NOT contain actual buggy logic for students to fix
- **AI-generated fixes**: No comments (inline or full-line) in the fixed code returned by the AI

## Running in Development

### Backend
```bash
cd backend
python api.py
# Auto-reloads are NOT configured -- restart manually after changes
```

### Frontend
```bash
cd frontend
npx vite --host 0.0.0.0 --port 5173
# Vite HMR provides instant hot reload
```

### Frontend Build
```bash
cd frontend
npx vite build --mode development
```

## Key Design Decisions

1. **SQLite over PostgreSQL**: Simplicity, zero config, single-file database. Sufficient for educational use (20-50 concurrent users).

2. **Inline styles over CSS framework**: Full theme control, no class name conflicts, theme object makes dark/light switching trivial.

3. **Raw HTTP for LLM APIs**: Using `requests.post()` directly instead of SDK packages (`groq`, `google-generativeai`). Reduces dependencies, provides more control over request/response handling.

4. **bcrypt over Argon2**: Widely supported, well-tested, available via pip. 12 rounds provides good security/performance balance.

5. **Docker sandboxes**: Security-critical -- students submit arbitrary code. Memory/CPU/time limits prevent resource exhaustion. Falls back to direct execution for development convenience.

6. **Comment stripping from AI fixes**: Educational philosophy -- students should read clean code and understand the fix from the explanation, not from inline comments.

7. **SmartComparator without substring matching**: Removed to prevent false positives. Only exact, whitespace-normalized, numeric tolerance, and prompt-prefix matches are accepted.
