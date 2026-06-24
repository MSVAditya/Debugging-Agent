"""Main orchestrator: Coordinate analysis -> fix -> verify loop with intelligent decisions."""

import logging
from typing import List

from agent.analysis_agent import AnalysisAgent
from agent.debugging_agent import DebuggingAgent
from agent.verification_agent import VerificationAgent
from agent.decision_engine import DecisionEngine
from agent.decision_models import DecisionContext, PatchResult, TerminationReason
from config import get_settings
from models import DebugJob, FixAttempt, JobStatus

logger = logging.getLogger(__name__)
settings = get_settings()


class DebugOrchestrator:
    """Orchestrates the full debugging pipeline with intelligent agent decisions."""
    
    def __init__(self):
        self.analysis_agent = AnalysisAgent()
        self.debugging_agent = DebuggingAgent()
        self.verification_agent = VerificationAgent(
            timeout=settings.sandbox_timeout,
            memory_limit=settings.sandbox_memory_limit,
            cpu_limit=settings.sandbox_cpu_limit,
        )
        
        # NEW: Initialize decision engine for intelligent agent behavior
        decision_config = {
            'max_retry_attempts': settings.agent_max_attempts,
            'min_confidence_threshold': getattr(settings, 'confidence_threshold', 0.3),
            'max_lines_threshold': 5,
            'confidence_decline_threshold': 0.2
        }
        self.decision_engine = DecisionEngine(config=decision_config)
        
        logger.info("DebugOrchestrator initialized with intelligent decision engine")
    
    def run(self, job: DebugJob) -> DebugJob:
        """
        Execute the full debugging workflow with intelligent agent decisions:
        1. Analyze code and decide if debugging is needed
        2. Run tests to identify failures  
        3. Intelligent retry loop with agent decisions:
           a. Decide whether to attempt another fix
           b. Generate fix
           c. Verify fix  
           d. Decide whether to accept patch
           e. Decide whether to terminate
        4. Return job with results and termination reasoning
        """
        logger.info(f"Starting intelligent orchestration for job {job.job_id}")
        
        try:
            # Step 1: Run tests on original code
            original_test_results = self._run_initial_tests(job.code, job.test_cases)
            
            # Step 2: Analyze code
            job.analysis = self.analysis_agent.analyze(job.code, original_test_results)
            
            # Step 3: Agent decides if debugging is actually needed
            initial_context = DecisionContext(
                attempt_count=0,
                max_attempts=settings.agent_max_attempts,
                analysis=job.analysis,
                previous_results=[],
                original_code=job.code,
                current_code=job.code
            )
            
            debugging_decision = self.decision_engine.debugging_required(initial_context)
            self.decision_engine.log_decision("DEBUGGING_REQUIRED", debugging_decision, initial_context)
            
            if not debugging_decision.decision:
                job.status = JobStatus.COMPLETED
                job.termination_reason = "no_action"
                logger.info("Agent decided no debugging required - code appears correct")
                return job
            
            # Step 4: Intelligent debugging loop (replaces hardcoded for loop)
            fixed_code = job.code
            attempt = 1
            confidence_history = []
            error_patterns = []
            
            while True:
                logger.info(f"Agent decision cycle - Attempt {attempt}")
                
                # Build decision context for this attempt
                context = DecisionContext(
                    attempt_count=attempt,
                    max_attempts=settings.agent_max_attempts,
                    analysis=job.analysis,
                    previous_results=job.attempts,
                    verification_result=getattr(job, 'verification', None),
                    original_code=job.code,
                    current_code=fixed_code,
                    confidence_history=confidence_history.copy(),
                    error_patterns=error_patterns.copy()
                )
                
                # AGENT DECISION 1: Should we try another fix attempt?
                if attempt > 1:  # Skip retry decision on first attempt
                    retry_decision = self.decision_engine.should_retry(context)
                    self.decision_engine.log_decision("RETRY", retry_decision, context)
                    
                    if not retry_decision.decision:
                        logger.info(f"Agent decided not to retry: {retry_decision.reason}")
                        break
                
                # Generate fix attempt
                logger.info(f"Agent attempting fix #{attempt}")
                fix_attempt = self.debugging_agent.generate_fix(
                    code=fixed_code,
                    analysis=job.analysis,
                    test_cases=job.test_cases,
                    problem_desc=job.problem_desc,
                    attempt=attempt,
                )
                job.attempts.append(fix_attempt)
                fixed_code = fix_attempt.fixed_code
                
                # Track confidence and error patterns for decisions
                if hasattr(fix_attempt, 'confidence'):
                    confidence_history.append(getattr(fix_attempt, 'confidence', 0.5))
                if hasattr(fix_attempt, 'root_cause'):
                    error_patterns.append(getattr(fix_attempt, 'root_cause', 'unknown'))
                
                # Verify fix
                verification = self.verification_agent.verify(
                    fixed_code=fixed_code,
                    test_cases=job.test_cases,
                    original_code=job.code,
                )
                job.verification = verification
                
                # Create patch result for decision
                patch_result = PatchResult(
                    all_tests_pass=verification.all_passed,
                    new_errors_count=len(verification.safety_violations),
                    lines_changed=verification.lines_changed,
                    confidence=getattr(fix_attempt, 'confidence', 0.5),
                    patch_diff=getattr(fix_attempt, 'patch', ''),
                    root_cause=getattr(fix_attempt, 'root_cause', ''),
                    verification_details=verification
                )
                
                # Update context with verification results
                context.verification_result = verification
                context.confidence_history = confidence_history
                context.error_patterns = error_patterns
                
                # AGENT DECISION 2: Should we accept this patch?
                acceptance_decision = self.decision_engine.accept_patch(patch_result, context)
                self.decision_engine.log_decision("PATCH_ACCEPTANCE", acceptance_decision, context)
                
                if acceptance_decision.decision:
                    logger.info(f"Agent accepted patch at attempt {attempt}: {acceptance_decision.reason}")
                    job.termination_reason = "success"
                    break
                
                # AGENT DECISION 3: Should we terminate the debugging process?
                termination_reason = self.decision_engine.should_terminate(context)
                
                if termination_reason != TerminationReason.CONTINUE:
                    logger.info(f"Agent decided to terminate: {termination_reason.value}")
                    job.termination_reason = termination_reason.value
                    break
                
                attempt += 1
            
            job.status = JobStatus.COMPLETED
            
        except Exception as e:
            logger.exception(f"Orchestration failed: {e}")
            job.status = JobStatus.FAILED
            job.error_message = str(e)
            job.termination_reason = "error"
        
        logger.info(f"Orchestration completed for job {job.job_id}: {job.status.value} ({getattr(job, 'termination_reason', 'unknown')})")
        return job
    
    def _run_initial_tests(self, code: str, test_cases: List) -> dict:
        """Run tests on original code to identify failures."""
        logger.info("Running initial tests on original code")
        
        # Temporarily verify to get test results
        result = self.verification_agent.verify(code, test_cases)
        
        return {
            "tests": [
                {
                    "name": tr.name,
                    "passed": tr.passed,
                    "stdout": tr.stdout,
                    "stderr": tr.stderr,
                }
                for tr in result.test_results
            ],
            "stderr": "\n".join(tr.stderr for tr in result.test_results if tr.stderr),
        }
