"""Configuration and settings for the agentic debugger."""

import os
from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """App settings loaded from environment variables."""

    # API
    api_title: str = "Agentic Debugger"
    api_version: str = "1.0.0"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_workers: int = 4

    # Database
    database_url: str = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/agentic_debugger")
    db_url: str = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/agentic_debugger")
    db_echo: bool = False

    # Redis / Celery
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    celery_broker: str = os.getenv("CELERY_BROKER", "redis://localhost:6379/0")
    celery_backend: str = os.getenv("CELERY_BACKEND", "redis://localhost:6379/1")

    # LLM / Gemini
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    gemini_temperature: float = 0.7

    # Groq API Configuration
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    groq_model: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    groq_temperature: float = 0.7

    # NVIDIA API Configuration (Kimi 2.5)
    nvidia_api_key: str = os.getenv("NVIDIA_API_KEY", "")
    nvidia_model: str = os.getenv("NVIDIA_MODEL", "moonshotai/kimi-k2.5")
    nvidia_temperature: float = 0.2
    nvidia_base_url: str = "https://integrate.api.nvidia.com/v1"

    # LLM Provider Selection
    llm_provider: str = os.getenv("LLM_PROVIDER", "groq")  # Options: "nvidia", "gemini", "groq"

    # Docker Sandbox Configuration
    sandbox_timeout: int = int(os.getenv("SANDBOX_TIMEOUT", "60"))  # Increased for complex assignments
    sandbox_memory_limit: str = os.getenv("SANDBOX_MEMORY_LIMIT", "512m")  # Higher memory limit
    sandbox_cpu_limit: float = float(os.getenv("SANDBOX_CPU_LIMIT", "1.5"))  # 1.5 CPU cores
    sandbox_max_output_size: int = int(os.getenv("SANDBOX_MAX_OUTPUT_SIZE", "10485760"))  # 10MB
    use_docker_sandbox: bool = os.getenv("USE_DOCKER_SANDBOX", "true").lower() == "true"  # Enabled by default
    docker_sandbox_image: str = os.getenv("DOCKER_SANDBOX_IMAGE", "agentic-debugger-python-sandbox:latest")
    
    # Multi-language Docker Images  
    docker_python_image: str = os.getenv("DOCKER_PYTHON_IMAGE", "agentic-debugger-python-sandbox:latest")
    docker_java_image: str = os.getenv("DOCKER_JAVA_IMAGE", "agentic-debugger-java-sandbox:latest")
    docker_cpp_image: str = os.getenv("DOCKER_CPP_IMAGE", "agentic-debugger-cpp-sandbox:latest")
    docker_c_image: str = os.getenv("DOCKER_C_IMAGE", "agentic-debugger-cpp-sandbox:latest")
    
    # Compile timeouts
    java_compile_timeout: int = int(os.getenv("JAVA_COMPILE_TIMEOUT", "30"))
    cpp_compile_timeout: int = int(os.getenv("CPP_COMPILE_TIMEOUT", "30"))
    c_compile_timeout: int = int(os.getenv("C_COMPILE_TIMEOUT", "30"))
    
    # Multi-language support
    enable_multi_language: bool = os.getenv("ENABLE_MULTI_LANGUAGE", "true").lower() == "true"
    supported_languages: str = os.getenv("SUPPORTED_LANGUAGES", "python,java,c,cpp")
    default_language: str = os.getenv("DEFAULT_LANGUAGE", "python")
    
    # Legacy sandbox settings (deprecated - kept for backward compatibility)
    sandbox_memory_limit_mb: int = 512
    sandbox_cpu_limit_old: int = 1

    # Agent config
    agent_max_attempts: int = 1  # Reduced to 1 to complete faster with smart fallbacks
    few_shot_top_k: int = 5
    
    # Agent Decision Engine Configuration
    confidence_threshold: float = 0.5
    max_lines_threshold: int = 5
    confidence_decline_threshold: float = 0.2
    
    # Terminal Agent Configuration (from .env)
    use_docker: bool = True
    docker_timeout: int = 60
    max_attempts: int = 5
    fallback_to_direct_execution: bool = True
    save_output_files: bool = True
    debug_mode: bool = False
    
    # Frontend URLs (for CORS)
    allowed_origins: str = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173,http://100.84.196.56:5173")

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
