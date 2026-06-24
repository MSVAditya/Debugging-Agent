"""Decision models for agent decision-making system."""

from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from enum import Enum

from models import AnalysisReport, FixAttempt, VerificationResult, ErrorType


class TerminationReason(Enum):
    """Possible termination reasons based on agentinfo.txt"""
    SUCCESS = "success"
    FAILURE = "failure" 
    NO_ACTION = "no_action"
    CONTINUE = "continue"


@dataclass
class DecisionContext:
    """Context information for agent decision-making"""
    
    # Basic attempt information
    attempt_count: int
    max_attempts: int
    
    # Analysis and results
    analysis: AnalysisReport
    previous_results: List[FixAttempt]
    verification_result: Optional[VerificationResult] = None
    
    # Code state
    original_code: str = ""
    current_code: str = ""
    
    # Performance tracking  
    confidence_history: Optional[List[float]] = None
    error_patterns: Optional[List[str]] = None
    
    def __post_init__(self):
        if self.confidence_history is None:
            self.confidence_history = []
        if self.error_patterns is None:
            self.error_patterns = []
    
    # Computed properties for decision logic
    @property
    def tests_failed(self) -> bool:
        """Check if tests are currently failing"""
        if self.verification_result:
            return not self.verification_result.all_passed
        return len(self.analysis.failing_tests) > 0
    
    @property
    def tests_still_failing_after_patch(self) -> bool:
        """agentinfo.txt: tests_fail_after_patch"""
        return (self.verification_result is not None and 
                not self.verification_result.all_passed and 
                self.attempt_count > 1)
    
    @property
    def patch_incomplete(self) -> bool:
        """agentinfo.txt: patch_incomplete"""
        if not self.previous_results:
            return False
        
        last_result = self.previous_results[-1]
        # Consider patch incomplete if confidence is very low
        return hasattr(last_result, 'confidence') and getattr(last_result, 'confidence', 1.0) < 0.3
    
    @property
    def incorrect_logic_persists(self) -> bool:
        """agentinfo.txt: incorrect_logic_persists"""
        if len(self.previous_results) < 2:
            return False
        
        # Check if same error type appears in last 2 attempts
        recent_errors = []
        for result in self.previous_results[-2:]:
            if hasattr(result, 'root_cause'):
                recent_errors.append(getattr(result, 'root_cause', ''))
        
        return len(set(recent_errors)) == 1 and recent_errors[0]  # Same non-empty error
    
    @property
    def confidence_trend_declining(self) -> bool:
        """Check if agent confidence is getting worse"""
        if not self.confidence_history or len(self.confidence_history) < 2:
            return False
        
        # Check if last 2 attempts show declining confidence
        return self.confidence_history[-1] < self.confidence_history[-2]
    
    @property
    def same_error_repeated(self) -> int:
        """Count consecutive occurrences of the same error"""
        if not self.error_patterns or len(self.error_patterns) < 2:
            return 0
        
        last_error = self.error_patterns[-1]
        count = 1
        
        for error in reversed(self.error_patterns[:-1]):
            if error == last_error:
                count += 1
            else:
                break
                
        return count
    
    @property
    def code_already_correct(self) -> bool:
        """agentinfo.txt: no_action condition"""
        return (not self.tests_failed and 
                self.analysis.error_type != ErrorType.SYNTAX_ERROR and
                self.analysis.error_type != ErrorType.RUNTIME_ERROR)
    
    @property
    def all_tests_passing(self) -> bool:
        """Check if all tests are currently passing"""
        if self.verification_result:
            return self.verification_result.all_passed
        return len(self.analysis.failing_tests) == 0
    
    @property
    def no_errors_detected(self) -> bool:
        """Check if no errors are detected in current state"""
        return (self.analysis.error_type != ErrorType.SYNTAX_ERROR and 
                self.analysis.error_type != ErrorType.RUNTIME_ERROR)


@dataclass 
class PatchResult:
    """Result of a patch application for decision-making"""
    
    all_tests_pass: bool
    new_errors_count: int
    lines_changed: int
    confidence: float
    
    # Additional metadata
    patch_diff: str = ""
    root_cause: str = ""
    verification_details: Optional[VerificationResult] = None
    
    @property
    def no_new_errors_introduced(self) -> bool:
        """agentinfo.txt: no_new_errors_introduced criteria"""
        return self.new_errors_count == 0
    
    @property
    def minimal_modification(self) -> bool:
        """agentinfo.txt: minimal_modification criteria"""
        # Consider minimal if <= 5 lines changed (configurable)
        return self.lines_changed <= 5


@dataclass
class DecisionResult:
    """Result of an agent decision with reasoning"""
    
    decision: bool  # True/False for the decision
    reason: str     # Human-readable explanation
    confidence: float  # Decision confidence (0.0-1.0)
    context_used: Dict[str, Any]  # Context factors that influenced decision
    
    def __str__(self) -> str:
        return f"Decision: {self.decision} (confidence: {self.confidence:.2f}) - {self.reason}"