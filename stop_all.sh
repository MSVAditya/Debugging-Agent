#!/usr/bin/env bash
set -euo pipefail

echo "Stopping DebugMentor services..."

# Kill anything on backend port 8000
fuser -k 8000/tcp 2>/dev/null || true

# Kill anything on frontend port 5173
fuser -k 5173/tcp 2>/dev/null || true

# Kill by process name patterns (catches orphans)
pkill -f "python.*api\.py" || true
pkill -f "vite" || true
pkill -f "esbuild.*service" || true

sleep 1

# Clean up SQLite WAL/SHM lock files if present
DB="/home/msv/New-Copy1/DebuggingProject/backend/agent/debugmentor.db"
rm -f "${DB}-shm" "${DB}-wal" 2>/dev/null || true

# Verify ports are free
if ss -tlnp | grep -q ':8000 '; then
  echo "WARNING: Port 8000 still in use!"
else
  echo "Backend (port 8000): stopped"
fi

if ss -tlnp | grep -q ':5173 '; then
  echo "WARNING: Port 5173 still in use!"
else
  echo "Frontend (port 5173): stopped"
fi

echo "All DebugMentor services stopped."
