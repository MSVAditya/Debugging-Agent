"""
Terminal orchestrator for synchronous debugging workflow
"""
import logging
import time
from typing import Dict, Any, List

from agent.analysis_agent import AnalysisAgent
from agent.debugging_agent import DebuggingAgent  
from agent.verification_agent import VerificationAgent
from agent.decision_engine import DecisionEngine
from agent.decision_models import DecisionContext, PatchResult, TerminationReason
from models import DebugJob, FixAttempt, JobStatus, TestCaseInput, Language, ErrorType
from config import get_settings

logger = logging.getLogger(__name__)

class TerminalOrchestrator:
    """Synchronous orchestrator for terminal debugging"""
    
    def __init__(self, max_attempts: int = 5, use_docker: bool = True, 
                 primary_llm: str = 'groq', verbose: bool = False):
        """Initialize terminal orchestrator"""
        
        self.max_attempts = max_attempts
        self.use_docker = use_docker
        self.primary_llm = primary_llm
        self.verbose = verbose
        
        # Initialize agents
        self.analysis_agent = AnalysisAgent()
        self.debugging_agent = DebuggingAgent(llm_provider=primary_llm)
        self.verification_agent = VerificationAgent(
            timeout=60,
            memory_limit="512m", 
            cpu_limit=1.5,
            use_docker=use_docker
        )
        
        # Initialize decision engine
        decision_config = {
            'max_retry_attempts': max_attempts,
            'min_confidence_threshold': 0.3,
            'max_lines_threshold': 5,
            'confidence_decline_threshold': 0.2
        }
        self.decision_engine = DecisionEngine(config=decision_config)
        
        if verbose:
            print(f"🤖 Terminal Orchestrator initialized")
            print(f"   Max attempts: {max_attempts}")
            print(f"   Docker: {'enabled' if use_docker else 'disabled'}")
            print(f"   Primary LLM: {primary_llm}")
    
    def run_debug(self, parsed_input: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run the complete debugging workflow
        """
        start_time = time.time()
        
        # Convert input to DebugJob
        debug_job = self._create_debug_job(parsed_input)
        
        if self.verbose:
            print(f"🔍 Starting analysis for {debug_job.language} code...")
        
        try:
            # Step 1: Run initial tests on original code
            if self.verbose:
                print("🧪 Running initial tests...")
            
            original_test_results = self._run_initial_tests(
                debug_job.code, 
                debug_job.test_cases,
                debug_job.language
            )
            
            # Step 2: Analyze code
            if self.verbose:
                print("🔍 Analyzing code structure...")
            
            debug_job.analysis = self.analysis_agent.analyze(
                debug_job.code, 
                original_test_results,
                debug_job.language.value
            )
            
            # Step 3: Check if debugging is needed
            initial_context = DecisionContext(
                attempt_count=0,
                max_attempts=self.max_attempts,
                analysis=debug_job.analysis,
                previous_results=[],
                original_code=debug_job.code,
                current_code=debug_job.code
            )
            
            debugging_decision = self.decision_engine.debugging_required(initial_context)
            
            if not debugging_decision.decision:
                if self.verbose:
                    print("✅ Code appears correct, no debugging needed")
                
                return {
                    'success': True,
                    'fixed_code': debug_job.code,
                    'explanation': 'Code analysis shows no issues detected',
                    'attempts': 0,
                    'test_results': original_test_results,
                    'execution_time': time.time() - start_time,
                    'language': debug_job.language
                }
            
            # Step 4: Intelligent debugging loop
            if self.verbose:
                print("🔧 Starting debugging process...")
            
            result = self._debugging_loop(debug_job, original_test_results)
            result['execution_time'] = time.time() - start_time
            result['language'] = debug_job.language
            
            return result
            
        except Exception as e:
            logger.exception(f"Error in debugging workflow: {e}")
            return {
                'success': False,
                'error': str(e),
                'execution_time': time.time() - start_time,
                'language': debug_job.language if 'debug_job' in locals() else 'unknown'
            }
    
    def _create_debug_job(self, parsed_input: Dict[str, Any]) -> DebugJob:
        """Convert parsed input to DebugJob object"""
        
        # Convert test cases
        test_cases = []
        for tc in parsed_input.get('test_cases', []):
            test_cases.append(TestCaseInput(
                name=tc.get('name', f"test_{len(test_cases)+1}"),
                input=tc.get('input', ''),
                expected_output=str(tc.get('expected_output', ''))
            ))
        
        return DebugJob(
            job_id=f"terminal_{int(time.time())}",
            code=parsed_input['code'],
            language=Language(parsed_input['language']),
            problem_desc=parsed_input['question'],
            test_cases=test_cases,
            status=JobStatus.PENDING
        )
    
    def _run_initial_tests(self, code: str, test_cases: List[TestCaseInput], language: str) -> List[Dict]:
        """Run initial tests to see if code works"""
        if not test_cases:
            return []
        
        try:
            verification_result = self.verification_agent.verify_fix_with_tests(
                code, test_cases, language
            )
            return verification_result.get('test_results', [])
        except Exception as e:
            logger.warning(f"Error running initial tests: {e}")
            return [{'error': str(e), 'passed': False}]
    
    def _debugging_loop(self, debug_job: DebugJob, original_test_results: List[Dict]) -> Dict[str, Any]:
        """Main debugging retry loop"""
        
        fixed_code = debug_job.code
        attempt = 1
        confidence_history = []
        all_attempts = []
        last_compiler_output = ""
        
        while attempt <= self.max_attempts:
            if self.verbose:
                print(f"🔄 Debugging attempt {attempt}/{self.max_attempts}")
            
            try:
                # Build decision context
                context = DecisionContext(
                    attempt_count=attempt,
                    max_attempts=self.max_attempts,
                    analysis=debug_job.analysis,
                    previous_results=all_attempts,
                    original_code=debug_job.code,
                    current_code=fixed_code,
                    confidence_history=confidence_history.copy()
                )
                
                # Decision: Should we attempt another fix?
                # Always attempt the first fix, then use decision engine for subsequent attempts
                if attempt > 1:
                    # Always retry if previous attempt failed (tests didn't pass)
                    prev_failed = all_attempts and not all_attempts[-1].get('verification', {}).get('all_passed', False)
                    if prev_failed:
                        if self.verbose:
                            print(f"🔄 Retrying because previous attempt failed tests")
                    else:
                        retry_decision = self.decision_engine.should_retry(context)
                        if not retry_decision.decision:
                            if self.verbose:
                                print(f"🛑 Agent decided to stop: {retry_decision.reason}")
                            break
                
                # Generate fix attempt
                if self.verbose:
                    print(f"🧠 Generating fix with {self.primary_llm}...")
                
                fix_attempt = self.debugging_agent.generate_fix(
                    code=fixed_code,
                    analysis=debug_job.analysis,
                    test_cases=debug_job.test_cases,
                    problem_desc=debug_job.problem_desc,
                    attempt=attempt,
                    language=debug_job.language.value
                )
                
                if not fix_attempt or not fix_attempt.fixed_code:
                    if self.verbose:
                        print("❌ Failed to generate fix")
                    attempt += 1
                    continue
                
                # Check if the "fixed code" is actually a parse failure sentinel
                if fix_attempt.fixed_code.startswith("# Failed"):
                    if self.verbose:
                        print(f"❌ LLM response could not be parsed: {fix_attempt.fixed_code[:100]}")
                    attempt += 1
                    continue
                
                # Verify the fix
                if self.verbose:
                    print(f"🧪 Testing generated fix ({len(fix_attempt.fixed_code)} chars)...")
                
                verification_result = self.verification_agent.verify_fix_with_tests(
                    fix_attempt.fixed_code,
                    debug_job.test_cases,
                    debug_job.language
                )
                
                # Store compiler output for error classification
                if 'compiler_output' in verification_result:
                    last_compiler_output = verification_result['compiler_output']
                
                # Create patch result for decision
                patch_result = PatchResult(
                    all_tests_pass=verification_result.get('all_passed', False),
                    new_errors_count=len(verification_result.get('safety_violations', [])),
                    confidence=fix_attempt.confidence,
                    lines_changed=1,  # Default to 1 change
                    patch_diff=fix_attempt.patch,
                    root_cause=fix_attempt.root_cause
                )
                
                confidence_history.append(fix_attempt.confidence)
                all_attempts.append({
                    'attempt': attempt,
                    'fixed_code': fix_attempt.fixed_code,
                    'explanation': fix_attempt.explanation,
                    'confidence': fix_attempt.confidence,
                    'root_cause': fix_attempt.root_cause,
                    'concept_learned': fix_attempt.concept_learned,
                    'verification': verification_result
                })
                
                # Decision: Accept this patch?
                accept_decision = self.decision_engine.accept_patch(patch_result, context)
                
                if accept_decision.decision:
                    if self.verbose:
                        print("✅ Fix accepted and verified!")
                    
                    return {
                        'success': True,
                        'fixed_code': fix_attempt.fixed_code,
                        'explanation': fix_attempt.explanation,
                        'root_cause': fix_attempt.root_cause,
                        'concept_learned': fix_attempt.concept_learned,
                        'attempts': attempt,
                        'test_results': verification_result.get('test_results', []),
                        'execution_method': verification_result.get('execution_method', 'unknown'),
                        'compiler_output': last_compiler_output,
                        'analysis': debug_job.analysis.__dict__ if hasattr(debug_job.analysis, '__dict__') else {}
                    }
                else:
                    if self.verbose:
                        print(f"❌ Fix rejected: {accept_decision.reason}")
                    fixed_code = fix_attempt.fixed_code  # Try to improve on this attempt

                    # Feed verification failure details back into the analysis
                    # so the next LLM call knows exactly WHY the fix was rejected.
                    failed_details = []
                    for tr in verification_result.get('test_results', []):
                        if not tr.get('passed', False):
                            exp = tr.get('expected', tr.get('expected_output', ''))
                            got = tr.get('got', tr.get('actual_output', tr.get('output', '')))
                            inp = tr.get('input', tr.get('name', ''))
                            failed_details.append(
                                f"Input: {inp} | Expected: '{exp}' | Got: '{got}'"
                            )
                    if failed_details:
                        mismatch_msg = (
                            f"Previous fix attempt {attempt} FAILED verification. "
                            f"Output did NOT match expected: " +
                            "; ".join(failed_details)
                        )
                        debug_job.analysis.error_messages = [mismatch_msg]
                        debug_job.analysis.failing_tests = failed_details
                
            except Exception as e:
                logger.warning(f"Error in debugging attempt {attempt}: {e}")
                if self.verbose:
                    print(f"⚠️  Error in attempt {attempt}: {e}")
            
            attempt += 1
        
        # If we get here, all attempts failed
        if self.verbose:
            print(f"❌ All {self.max_attempts} attempts failed")
        
        best_attempt = max(all_attempts, key=lambda x: x.get('confidence', 0)) if all_attempts else None
        
        return {
            'success': False,
            'fixed_code': best_attempt['fixed_code'] if best_attempt else debug_job.code,
            'explanation': best_attempt['explanation'] if best_attempt else 'Unable to fix code after multiple attempts',
            'root_cause': best_attempt['root_cause'] if best_attempt else '',
            'concept_learned': best_attempt['concept_learned'] if best_attempt else '',
            'attempts': len(all_attempts),
            'test_results': best_attempt['verification']['test_results'] if best_attempt else [],
            'execution_method': best_attempt['verification'].get('execution_method', 'unknown') if best_attempt else 'unknown',
            'compiler_output': last_compiler_output,
            'analysis': debug_job.analysis.__dict__ if hasattr(debug_job.analysis, '__dict__') else {}
        }