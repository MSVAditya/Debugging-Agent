"""Data models for the agentic debugger."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, List, Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class ErrorType(str, Enum):
    """Classification of error types."""
    SYNTAX_ERROR = "syntax_error"
    RUNTIME_ERROR = "runtime_error"
    LOGIC_ERROR = "logic_error"
    EDGE_CASE_ERROR = "edge_case_error"
    UNKNOWN = "unknown"


class JobStatus(str, Enum):
    """Job execution status."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Language(str, Enum):
    """Supported programming languages."""
    PYTHON = "python"
    JAVASCRIPT = "javascript"
    JAVA = "java"
    C = "c"
    CPP = "cpp"


# ==================== Request/Response Models ====================

class TestCaseInput(BaseModel):
    """Test case provided by user."""
    name: str
    input: str = ""
    expected_output: str
    
    # Legacy field support for backward compatibility
    input_data: Optional[str] = None
    
    def __init__(self, **data):
        # Handle field mapping for backward compatibility
        if 'input_data' in data and 'input' not in data:
            data['input'] = data['input_data']
        super().__init__(**data)


class DebugRequestPayload(BaseModel):
    """Payload for POST /api/v1/debug."""
    code: str
    language: Language = Language.PYTHON
    problem_desc: str
    test_cases: List[TestCaseInput]
    
    # Legacy field support for backward compatibility
    source_code: Optional[str] = None
    description: Optional[str] = None
    
    def __init__(self, **data):
        # Handle field mapping for backward compatibility
        if 'source_code' in data and 'code' not in data:
            data['code'] = data['source_code']
        if 'description' in data and 'problem_desc' not in data:
            data['problem_desc'] = data['description']
        super().__init__(**data)


class DebugJobResponse(BaseModel):
    """Response from POST /api/v1/debug (async job creation)."""
    job_id: str = Field(..., description="UUID of the debug job")
    status: JobStatus = JobStatus.PENDING


class DebugStatusResponse(BaseModel):
    """Response from GET /api/v1/debug/{job_id}/status."""
    job_id: str
    status: JobStatus
    progress: Optional[float] = None  # 0.0-1.0


class TestResult(BaseModel):
    """Individual test execution result."""
    name: str
    passed: bool
    stdout: str
    stderr: str
    execution_time: float


class DebugResultResponse(BaseModel):
    """Response from GET /api/v1/debug/{job_id}/result (completed job)."""
    job_id: str
    status: JobStatus
    fixed_code: Optional[str] = None
    explanation: str
    diff: Optional[str] = None
    test_results: List[TestResult] = []
    error_message: Optional[str] = None
    attempts: int = 0


# ==================== Internal Data Models ====================

@dataclass
class AnalysisReport:
    """Output from Analysis Agent."""
    error_type: ErrorType
    failing_tests: List[str]
    error_messages: List[str]
    suspicious_lines: List[int]
    context: dict  # Additional analysis data


@dataclass
class FixAttempt:
    """Output from Debugging Agent."""
    fixed_code: str
    patch: str  # Unified diff
    root_cause: str
    reasoning: str
    attempt_number: int
    confidence: float = 0.5  # Default confidence
    explanation: str = ""    # Alias for reasoning or additional explanation
    concept_learned: str = ""  # Educational takeaway from the debugging


@dataclass
class VerificationResult:
    """Output from Verification Agent."""
    all_passed: bool
    test_results: List[TestResult]
    failed_tests: List[str]
    lines_changed: int
    execution_time: float
    safety_violations: List[str]


@dataclass
class DebugJob:
    """Internal job state."""
    job_id: str = field(default_factory=lambda: str(uuid4()))
    status: JobStatus = JobStatus.PENDING
    code: str = ""
    language: Language = Language.PYTHON
    problem_desc: str = ""
    test_cases: List[TestCaseInput] = field(default_factory=list)
    
    analysis: Optional[AnalysisReport] = None
    attempts: List[FixAttempt] = field(default_factory=list)
    verification: Optional[VerificationResult] = None
    
    created_at: datetime = field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    
    # Agent decision tracking
    termination_reason: Optional[str] = None
