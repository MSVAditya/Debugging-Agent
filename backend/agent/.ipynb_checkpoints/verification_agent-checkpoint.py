"""Verification Agent: Validate fixes, run tests, check safety."""

import logging
import time
from pathlib import Path
from typing import List, Union

from data_models import TestResult, VerificationResult
from multi_language_sandbox import MultiLanguageDockerSandbox, SandboxError, Language

logger = logging.getLogger(__name__)


class VerificationAgent:
    """Runs fixed code in secure Docker sandbox and validates results."""
    
    def __init__(self, timeout: int = 60, memory_limit: str = "512m", cpu_limit: float = 1.5):
        """
        Initialize verification agent with Docker sandbox
        
        Args:
            timeout: Execution timeout in seconds (increased for complex assignments)
            memory_limit: Memory limit string (e.g., "512m", "1g")  
            cpu_limit: CPU limit as float (e.g., 1.5 = 1.5 cores)
        """
        self.timeout = timeout
        self.memory_limit = memory_limit
        self.cpu_limit = cpu_limit
        
        # Initialize multi-language Docker sandbox
        try:
            self.sandbox = MultiLanguageDockerSandbox(
                timeout=timeout,
                memory_limit=memory_limit,
                cpu_limit=cpu_limit
            )
            logger.info("Multi-language Docker sandbox initialized for verification")
        except SandboxError as e:
            logger.error(f"Failed to initialize multi-language Docker sandbox: {e}")
            # Fallback to None - will be handled in verify method
            self.sandbox = None
    
    def verify(
        self,
        fixed_code: str,
        test_cases: List,
        original_code: str = "",
        language: Union[Language, str] = Language.PYTHON
    ) -> VerificationResult:
        """
        Run fixed code against test cases in sandbox.
        
        Args:
            fixed_code: The fixed code to test
            test_cases: List of test cases to run
            original_code: Original code for comparison
            language: Programming language (Language enum or string)
        
        Returns VerificationResult with pass/fail, test outputs, and safety checks.
        """
        logger.info(f"Starting verification for {language}")
        
        test_results = []
        all_passed = True
        
        for test_case in test_cases:
            result = self._run_test(fixed_code, test_case, language)
            test_results.append(result)
            if not result.passed:
                all_passed = False
        
        lines_changed = self._count_changed_lines(original_code, fixed_code)
        safety_violations = self._check_safety(fixed_code)
        
        return VerificationResult(
            all_passed=all_passed,
            test_results=test_results,
            failed_tests=[t.name for t in test_results if not t.passed],
            lines_changed=lines_changed,
            execution_time=sum(t.execution_time for t in test_results),
            safety_violations=safety_violations,
        )
    
    def _run_test(self, code: str, test_case, language: Union[Language, str] = Language.PYTHON) -> TestResult:
        """Execute a single test case in secure multi-language Docker sandbox."""
        if self.sandbox is None:
            logger.error("Multi-language Docker sandbox not available - cannot run test securely")
            return TestResult(
                name=test_case.name,
                passed=False,
                stdout="",
                stderr="Multi-language Docker sandbox not available",
                execution_time=0.0,
            )
        
        start_time = time.time()
        
        try:
            # Execute code in multi-language Docker sandbox
            # Create executable test code that includes the function + test call
            executable_code = self._create_executable_test_code(code, test_case, language)
            
            result = self.sandbox.execute_code(
                code=executable_code,
                language=language,
                input_data=test_case.input if hasattr(test_case, 'input') else None
            )
            
            execution_time = time.time() - start_time
            
            # Extract clean program output (remove compilation/debug messages)
            clean_output = self._extract_program_output(result.output, language)
            
            # Determine if test passed - start with basic execution success
            passed = result.success and result.exit_code == 0
            comparison_explanation = "Execution successful"
            
            # If execution failed, provide detailed error information
            if not result.success or result.exit_code != 0:
                comparison_explanation = f"Execution failed (exit code: {result.exit_code})"
                if result.error:
                    comparison_explanation += f" - Error: {result.error}"
                if not clean_output and result.output:
                    comparison_explanation += f" - Raw output: {result.output[:200]}..."
            
            # Use smart output comparison if expected output is specified
            elif hasattr(test_case, 'expected_output') and test_case.expected_output:
                try:
                    from smart_comparator import SmartComparator
                    is_match, explanation = SmartComparator.compare_outputs(
                        clean_output, test_case.expected_output, test_case.name
                    )
                    passed = passed and is_match
                    comparison_explanation = explanation
                except ImportError:
                    # Fallback to basic comparison if smart comparator not available
                    basic_match = clean_output.strip() == test_case.expected_output.strip()
                    passed = passed and basic_match
                    comparison_explanation = "Basic string comparison" if basic_match else f"Output mismatch: expected '{test_case.expected_output}', got '{clean_output}'"
            
            # Handle test cases with 'expected' field (legacy support)
            elif hasattr(test_case, 'expected') and test_case.expected:
                try:
                    from smart_comparator import SmartComparator
                    is_match, explanation = SmartComparator.compare_outputs(
                        clean_output, test_case.expected, test_case.name
                    )
                    passed = passed and is_match
                    comparison_explanation = explanation
                except ImportError:
                    basic_match = clean_output.strip() == test_case.expected.strip()
                    passed = passed and basic_match
                    comparison_explanation = "Basic string comparison" if basic_match else f"Output mismatch: expected '{test_case.expected}', got '{clean_output}'"
            
            logger.info(f"Test {test_case.name}: {comparison_explanation}")
            
            return TestResult(
                name=test_case.name,
                passed=passed,
                stdout=clean_output,
                stderr=result.error if result.error else comparison_explanation if not passed else "",
                execution_time=execution_time,
            )
            
        except Exception as e:
            logger.error(f"Error executing test in Docker sandbox: {e}")
            return TestResult(
                name=test_case.name,
                passed=False,
                stdout="",
                stderr=f"Sandbox execution error: {str(e)}",
                execution_time=time.time() - start_time,
            )
    
    def _extract_program_output(self, raw_output: str, language: Union[Language, str]) -> str:
        """
        Extract clean program output from raw execution output.
        
        For compiled languages (Java, C, C++), this removes compilation 
        and debug messages, returning only the actual program output.
        """
        if isinstance(language, str):
            language = Language(language.lower())
        
        # For Python, return output directly (no compilation messages)
        if language == Language.PYTHON:
            return raw_output
        
        # For compiled languages, extract output after "=== Running" marker
        lines = raw_output.split('\n')
        program_lines = []
        capturing = False
        
        for line in lines:
            if "=== Running" in line:
                capturing = True
                continue
            if capturing:
                # Skip empty lines at the start but include them later
                if program_lines or line.strip():
                    program_lines.append(line)
        
        return '\n'.join(program_lines).rstrip()
    
    def _count_changed_lines(self, original: str, fixed: str) -> int:
        """Count number of lines changed."""
        if not original:
            return 0
        original_lines = set(original.split("\n"))
        fixed_lines = set(fixed.split("\n"))
        return len(original_lines ^ fixed_lines)
    
    def _check_safety(self, code: str) -> List[str]:
        """
        Check for potentially dangerous patterns.
        
        Note: With Docker sandbox isolation, many previously dangerous operations
        are now safely contained, but we still warn about suspicious patterns.
        """
        violations = []
        
        # Check for patterns that might indicate malicious intent
        # (These are now safely contained in Docker but worth flagging)
        suspicious_patterns = [
            ("subprocess", "Direct subprocess execution - contained in sandbox"),
            ("os.system", "System command execution - contained in sandbox"),
            ("eval", "Dynamic code evaluation - potential security risk"),
            ("exec", "Dynamic code execution - potential security risk"),
            ("__import__", "Dynamic imports - potential security risk"),
            ("open(", "File operations - monitor for suspicious file access"),
            ("urllib", "Network operations - contained (no network access in sandbox)"),
            ("requests", "HTTP requests - contained (no network access in sandbox)")
        ]
        
        for pattern, description in suspicious_patterns:
            if pattern in code:
                violations.append(f"Detected: {pattern} - {description}")
        
        # Check for extremely long code (potential DoS)
        if len(code) > 50000:  # 50KB limit
            violations.append("Code exceeds size limit - potential DoS attempt")
        
        # Check for suspicious loops that might cause infinite execution
        if "while True:" in code and "break" not in code:
            violations.append("Infinite loop detected - will be terminated by timeout")
        
        return violations
    
    def _create_executable_test_code(self, code: str, test_case, language: Union[Language, str] = Language.PYTHON) -> str:
        """Create executable test code that includes function definition + test call with output."""
        if isinstance(language, str):
            language = Language(language.lower())
        
        if language == Language.PYTHON:
            # For Python, add a test call that prints the result
            if hasattr(test_case, 'input') and test_case.input:
                # Extract the function call from test_case.input
                test_call = test_case.input.strip()
                # Create executable code that runs the test and prints result
                executable_code = f"""{code}

# Test execution
result = {test_call}
print(result)
"""
                return executable_code
        
        # Fallback: return original code
        return code
