"""
DebugMentor API  --  slim entrypoint
All route logic lives in routes/*.py; helpers in auth.py, schemas.py,
execution.py, agents.py.
"""

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import database as db

# ── Route modules ────────────────────────────────────────────
from routes.health import router as health_router
from routes.auth_routes import router as auth_router
from routes.profile import router as profile_router
from routes.problems import router as problems_router
from routes.students import router as students_router
from routes.submissions import router as submissions_router
from routes.debug import router as debug_router
from routes.tests import router as tests_router

# ── Initialise database ─────────────────────────────────────
db.init_db()

# ── Create application ──────────────────────────────────────
app = FastAPI(
    title="DebugMentor API",
    version="3.0.0",
    description="AI-powered educational debugging platform",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Mount routers ────────────────────────────────────────────
app.include_router(health_router)
app.include_router(auth_router)
app.include_router(profile_router)
app.include_router(problems_router)
app.include_router(students_router)
app.include_router(submissions_router)
app.include_router(debug_router)
app.include_router(tests_router)

# ── Run ──────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Starting DebugMentor API server on http://localhost:8000")
    print("Execution-first debugging workflow enabled")
    uvicorn.run(app, host="0.0.0.0", port=8000)
