#!/usr/bin/env bash
set -euo pipefail

ROOT="/home/msv/New-Copy1/DebuggingProject"
BACKEND_DIR="$ROOT/backend/agent"
FRONTEND_DIR="$ROOT/frontend"
BACKEND_LOG="/tmp/api_server.log"
FRONTEND_LOG="/tmp/newcopy1-frontend.log"

# Stop everything first (cleans ports, DB locks, orphans)
bash "$ROOT/stop_all.sh"

sleep 1

# Start backend
cd "$BACKEND_DIR"
nohup python "$BACKEND_DIR/api.py" > "$BACKEND_LOG" 2>&1 &
echo "Backend started (PID $!)"

# Start frontend
nohup npm --prefix "$FRONTEND_DIR" run dev -- --host 0.0.0.0 --port 5173 > "$FRONTEND_LOG" 2>&1 &
echo "Frontend started (PID $!)"

sleep 2

# Verify
if ss -tlnp | grep -q ':8000 '; then
  echo "Backend:  http://127.0.0.1:8000/health  ✓"
else
  echo "WARNING: Backend not listening on port 8000!"
fi

if ss -tlnp | grep -q ':5173 '; then
  echo "Frontend: http://127.0.0.1:5173/  ✓"
else
  echo "WARNING: Frontend not listening on port 5173!"
fi

echo "Logs: $BACKEND_LOG and $FRONTEND_LOG"
