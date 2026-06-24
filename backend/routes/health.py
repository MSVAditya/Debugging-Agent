"""Health and status routes."""

from fastapi import APIRouter

from agent.agents import AI_AVAILABLE

router = APIRouter()


@router.get("/")
def root():
    return {"message": "DebugMentor API v3.0", "status": "running"}

@router.get("/health")
def health():
    return {"status": "healthy", "version": "3.0.0"}

@router.get("/api/status")
def get_status():
    return {
        "api": "online",
        "database": "sqlite",
        "execution_engines": {
            "python": "online",
            "c": "online",
            "cpp": "online",
            "java": "online (ai-agent)"
        },
        "ai_agent": "online" if AI_AVAILABLE else "offline",
        "ai_capabilities": {
            "terminal_orchestrator": AI_AVAILABLE,
            "llm_providers": ["groq", "gemini", "nvidia"] if AI_AVAILABLE else [],
            "docker_sandbox": True
        } if AI_AVAILABLE else {},
        "test_runner": "online"
    }
