"""Decision Engine for Intelligent Agent Behavior.

This module implements the core decision-making logic for debugging agents,
replacing hardcoded loops and conditionals with intelligent, context-aware decisions
based on the agentinfo.txt specification.
"""

import logging
from typing import Dict, Any, Optional

from agent.decision_models import (
    DecisionContext, 
    PatchResult, 
    DecisionResult, 
    TerminationReason
)
from models import ErrorType

logger = logging.getLogger(__name__)


class DecisionEngine:
    """
    Core decision-making engine for debugging agents.
    
    Implements intelligent decision logic based on agentinfo.txt:
    - retry_conditions: tests_fail_after_patch, patch_incomplete, incorrect_logic_persists  
    - patch_acceptance: all_tests_pass, no_new_errors_introduced, minimal_modification
    - termination_conditions: success, failure, no_action
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize decision engine with configuration"""
        self.config = config or {}
        
        # Decision thresholds (configurable)
        self.min_confidence_threshold = self.config.get('min_confidence_threshold', 0.3)
        self.max_lines_threshold = self.config.get('max_lines_threshold', 5)
        self.max_retry_attempts = self.config.get('max_retry_attempts', 3)
        self.confidence_decline_threshold = self.config.get('confidence_decline_threshold', 0.2)
        
        logger.info(f"DecisionEngine initialized with config: {self.config}")
    
    def should_retry(self, context: DecisionContext) -> DecisionResult:
        """
        Decide whether agent should retry debugging attempt.
        
        Replaces: for attempt in range(max_attempts)
        With: while decision_engine.should_retry(context)
        
        Based on agentinfo.txt retry_conditions:
        - tests_fail_after_patch
        - patch_incomplete  
        - incorrect_logic_persists
        """
        
        # Hard safety limit
        if context.attempt_count >= self.max_retry_attempts:
            return DecisionResult(
                decision=False,
                reason=f"Maximum attempts reached ({self.max_retry_attempts})",
                confidence=1.0,
                context_used={'attempt_count': context.attempt_count, 'max_attempts': self.max_retry_attempts}
            )
        
        # agentinfo.txt: tests_fail_after_patch
        if context.tests_still_failing_after_patch:
            return DecisionResult(
                decision=True,
                reason="Tests still failing after patch application",
                confidence=0.8,
                context_used={'tests_failing': True, 'attempt_count': context.attempt_count}
            )
        
        # agentinfo.txt: patch_incomplete
        if context.patch_incomplete:
            return DecisionResult(
                decision=True,
                reason="Previous patch appears incomplete (low confidence)",
                confidence=0.7,
                context_used={'patch_incomplete': True, 'confidence_history': context.confidence_history}
            )
        
        # agentinfo.txt: incorrect_logic_persists
        if context.incorrect_logic_persists:
            return DecisionResult(
                decision=True,
                reason="Same logical error persists across attempts",
                confidence=0.6,
                context_used={'logic_persists': True, 'error_patterns': context.error_patterns}
            )
        
        # Additional intelligence: confidence trend analysis
        if (context.confidence_trend_declining and 
            context.attempt_count < 2 and 
            context.tests_failed):
            return DecisionResult(
                decision=True,
                reason="Confidence declining but still early attempts with failing tests",
                confidence=0.5,
                context_used={'confidence_declining': True, 'early_attempt': True}
            )
        
        # Default: don't retry if no clear reason
        return DecisionResult(
            decision=False,
            reason="No clear indicators for retry",
            confidence=0.8,
            context_used={'default_case': True}
        )
    
    def accept_patch(self, patch_result: PatchResult, context: DecisionContext) -> DecisionResult:
        """
        Decide whether to accept a generated patch.
        
        Replaces: if verification.all_passed: break
        With: if decision_engine.accept_patch(patch_result)
        
        Based on agentinfo.txt patch_acceptance criteria:
        - all_tests_pass
        - no_new_errors_introduced
        - minimal_modification
        """
        
        reasons = []
        confidence_factors = []
        
        # agentinfo.txt: all_tests_pass (required)
        if not patch_result.all_tests_pass:
            return DecisionResult(
                decision=False,
                reason="Not all tests are passing",
                confidence=1.0,
                context_used={'tests_passing': False}
            )
        
        reasons.append("all tests pass")
        confidence_factors.append(0.4)
        
        # agentinfo.txt: no_new_errors_introduced (required)
        if not patch_result.no_new_errors_introduced:
            return DecisionResult(
                decision=False,
                reason=f"Patch introduced {patch_result.new_errors_count} new errors",
                confidence=1.0,
                context_used={'new_errors': patch_result.new_errors_count}
            )
        
        reasons.append("no new errors")
        confidence_factors.append(0.3)
        
        # agentinfo.txt: minimal_modification (preferred)
        if not patch_result.minimal_modification:
            # Don't reject, but lower confidence
            reasons.append(f"large modification ({patch_result.lines_changed} lines)")
            confidence_factors.append(-0.2)
        else:
            reasons.append("minimal modification")
            confidence_factors.append(0.2)
        
        # Additional intelligence: confidence check
        if patch_result.confidence < self.min_confidence_threshold:
            return DecisionResult(
                decision=False,
                reason=f"Patch confidence too low ({patch_result.confidence:.2f})",
                confidence=0.9,
                context_used={'patch_confidence': patch_result.confidence}
            )
        
        reasons.append(f"good confidence ({patch_result.confidence:.2f})")
        confidence_factors.append(0.1)
        
        # Calculate overall confidence
        overall_confidence = min(1.0, sum(confidence_factors) + 0.5)
        
        return DecisionResult(
            decision=True,
            reason=f"Patch accepted: {', '.join(reasons)}",
            confidence=overall_confidence,
            context_used={
                'tests_pass': patch_result.all_tests_pass,
                'new_errors': patch_result.new_errors_count,
                'lines_changed': patch_result.lines_changed,
                'patch_confidence': patch_result.confidence
            }
        )
    
    def should_terminate(self, context: DecisionContext) -> TerminationReason:
        """
        Decide whether debugging process should terminate and why.
        
        Replaces: Hard-coded attempt limits
        With: Intelligent termination based on situation
        
        Based on agentinfo.txt termination_conditions:
        - success: tests_pass
        - failure: retry_limit_exceeded
        - no_action: code_already_correct
        """
        
        # agentinfo.txt: success condition
        if context.all_tests_passing and context.no_errors_detected:
            logger.info("Terminating with SUCCESS: all tests passing, no errors detected")
            return TerminationReason.SUCCESS
        
        # agentinfo.txt: no_action condition  
        if context.code_already_correct:
            logger.info("Terminating with NO_ACTION: code already appears correct")
            return TerminationReason.NO_ACTION
        
        # agentinfo.txt: failure condition - retry_limit_exceeded
        if context.attempt_count >= self.max_retry_attempts:
            logger.info(f"Terminating with FAILURE: retry limit exceeded ({self.max_retry_attempts})")
            return TerminationReason.FAILURE
        
        # Additional intelligent failure conditions
        
        # Confidence consistently declining
        if (context.confidence_trend_declining and 
            context.attempt_count >= 2 and
            context.confidence_history and
            len(context.confidence_history) >= 2 and
            context.confidence_history[-1] < self.confidence_decline_threshold):
            logger.info("Terminating with FAILURE: confidence trend declining below threshold")
            return TerminationReason.FAILURE
        
        # Same error repeated multiple times
        if context.same_error_repeated >= 3:
            logger.info(f"Terminating with FAILURE: same error repeated {context.same_error_repeated} times")
            return TerminationReason.FAILURE
        
        # Syntax errors that persist (usually unfixable by agents)
        if (context.analysis.error_type == ErrorType.SYNTAX_ERROR and 
            context.attempt_count >= 2):
            logger.info("Terminating with FAILURE: syntax errors persisting after multiple attempts")
            return TerminationReason.FAILURE
        
        # Continue debugging
        logger.debug(f"Continuing debugging: attempt {context.attempt_count}/{self.max_retry_attempts}")
        return TerminationReason.CONTINUE
    
    def debugging_required(self, context: DecisionContext) -> DecisionResult:
        """
        Decide whether debugging is actually needed.
        
        New decision point based on agentinfo.txt debugging_required conditions:
        - syntax_error_detected
        - runtime_error_detected  
        - tests_failed
        """
        
        reasons = []
        
        # agentinfo.txt: syntax_error_detected
        if context.analysis.error_type == ErrorType.SYNTAX_ERROR:
            reasons.append("syntax error detected")
        
        # agentinfo.txt: runtime_error_detected
        if context.analysis.error_type == ErrorType.RUNTIME_ERROR:
            reasons.append("runtime error detected")
        
        # agentinfo.txt: tests_failed
        if context.tests_failed:
            reasons.append("tests are failing")
        
        # Additional logic errors
        if context.analysis.error_type == ErrorType.LOGIC_ERROR:
            reasons.append("logic error detected")
        
        if reasons:
            return DecisionResult(
                decision=True,
                reason=f"Debugging required: {', '.join(reasons)}",
                confidence=0.9,
                context_used={'error_type': context.analysis.error_type.value, 'tests_failed': context.tests_failed}
            )
        
        return DecisionResult(
            decision=False,
            reason="No errors detected, debugging not required",
            confidence=0.95,
            context_used={'code_correct': True}
        )
    
    def log_decision(self, decision_type: str, result: DecisionResult, context: DecisionContext):
        """Log decision with reasoning for transparency"""
        logger.info(
            f"AGENT DECISION [{decision_type}]: {result.decision} "
            f"(confidence: {result.confidence:.2f}) - {result.reason}"
        )
        logger.debug(f"Decision context: {result.context_used}")
        logger.debug(f"Attempt: {context.attempt_count}/{self.max_retry_attempts}")