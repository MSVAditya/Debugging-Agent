# Deployment Guide

How to set up, configure, and run the DebugMentor platform.

## Prerequisites

- Python 3.10+
- Node.js 18+ and npm
- Docker (for sandboxed code execution)
- At least one LLM API key (Groq recommended)

## Quick Start

```bash
# Clone/navigate to the project
cd /home/msv/DebuggingProject

# Start everything
./start_all.sh

# Stop everything
./stop_all.sh
```

The start script launches both backend (port 8000) and frontend (port 5173).

## Manual Setup

### 1. Backend

```bash
cd backend

# Install Python dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys

# Run the server
python api.py
# Server starts on http://0.0.0.0:8000
```

The database (`debugmentor.db`) is auto-created and seeded on first run.

### 2. Frontend

```bash
cd frontend

# Install Node dependencies
npm install

# Start dev server (accessible on LAN)
npx vite --host 0.0.0.0 --port 5173
```

The Vite dev server proxies `/api/*` requests to `http://localhost:8000`.

### 3. Docker Sandboxes (Optional but Recommended)

Build sandbox images for secure code execution:

```bash
cd backend/agent

# Python sandbox
docker build -t debugging-agent-python ./docker/python

# Java sandbox
docker build -t debugging-agent-java ./docker/java

# C/C++ sandbox
docker build -t agentic-debugger-cpp-sandbox ./docker/cpp
```

Without Docker, the system falls back to direct `subprocess` execution (less secure).

## Environment Variables

Create `backend/.env` from `backend/.env.example`:

```bash
# LLM API Keys (at least one required for AI debugging)
GROQ_API_KEY=your_groq_api_key_here          # Primary (Groq Console)
GEMINI_API_KEY=your_gemini_api_key_here       # Fallback (Google AI Studio)
NVIDIA_API_KEY=your_nvidia_api_key_here       # Fallback 2

# LLM Configuration
LLM_PROVIDER=groq                             # groq, gemini, or nvidia

# Docker Sandbox
USE_DOCKER_SANDBOX=true
SANDBOX_TIMEOUT=60
SANDBOX_MEMORY_LIMIT=512m
SANDBOX_CPU_LIMIT=1.5

# Agent Behavior
MAX_ATTEMPTS=5
FALLBACK_TO_DIRECT_EXECUTION=true
SAVE_OUTPUT_FILES=true

# Supported Languages
SUPPORTED_LANGUAGES=python,java,c,cpp

# Debug Mode
DEBUG_MODE=false
```

### JWT Secret (Optional)

Set `JWT_SECRET` environment variable for production. Default is `debugmentor-dev-secret-key-change-in-production`.

## Shell Scripts

### start_all.sh
1. Calls `stop_all.sh` to clean up
2. Starts backend: `nohup python api.py` (logs to `/tmp/api_server.log`)
3. Starts frontend: `nohup npx vite --host 0.0.0.0 --port 5173` (logs to `/tmp/frontend.log`)
4. Verifies both services are running

### stop_all.sh
1. Kills processes on ports 8000 and 5173 via `fuser -k`
2. Kills by process name: `python.*api.py`, `vite`, `esbuild`
3. Cleans up SQLite WAL/SHM lock files

## Accessing the Platform

- **Frontend**: `http://<server-ip>:5173/`
- **Backend API**: `http://<server-ip>:8000/`
- **Health check**: `http://<server-ip>:8000/health`
- **API status**: `http://<server-ip>:8000/api/status`

## Default Accounts

After initial seeding, two primary accounts exist:

| Email | Password | Role |
|-------|----------|------|
| `instructor@pvp.edu` | `password` | instructor |
| `student@pvp.edu` | `password` | student |

Change passwords after first login.

## Logs

- Backend: `/tmp/api_server.log`
- Frontend: `/tmp/frontend.log`

## Troubleshooting

### Backend won't start
```bash
# Check if port 8000 is in use
fuser 8000/tcp

# Kill and restart
fuser -k 8000/tcp
cd backend && nohup python api.py > /tmp/api_server.log 2>&1 &
```

### Frontend won't start
```bash
# Check if port 5173 is in use
fuser 5173/tcp

# Kill and restart
fuser -k 5173/tcp
cd frontend && nohup npx vite --host 0.0.0.0 --port 5173 > /tmp/frontend.log 2>&1 &
```

### Docker sandbox errors
```bash
# Check Docker is running
docker ps

# Rebuild images
cd backend/agent
docker build -t debugging-agent-python ./docker/python
docker build -t debugging-agent-java ./docker/java
docker build -t agentic-debugger-cpp-sandbox ./docker/cpp
```

### Database issues
```bash
# Check database exists
ls -la backend/debugmentor.db

# Clean WAL/SHM files
rm -f backend/debugmentor.db-wal backend/debugmentor.db-shm

# Database is auto-created and seeded on next backend start
```
