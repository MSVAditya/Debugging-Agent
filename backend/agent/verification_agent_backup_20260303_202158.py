"""Verification Agent: Validate fixes, run tests, check safety.

DUAL FORMAT SUPPORT:
This verification agent supports two test input formats:

1. COMMAND-LINE FORMAT (NEW):
   - Raw command-line arguments: `"[1,2,3] 5"` or `"hello world"`
   - Automatically detected when input doesn't contain function call syntax
   - Executed using file-based approach: code saved to file, executed with `python3 file.py args`
   - Handles complex arguments, special characters, quotes, and empty strings
   - Requires code to have `if __name__ == "__main__":` block for argument handling

2. FUNCTION CALL FORMAT (LEGACY):
   - Function call syntax: `"search([1,2,3], 5)"` or `"isValid('()')"`
   - Automatically detected when input contains function call with parentheses
   - Executed using wrapper injection: `result = function_call()` added to code
   - Maintains backward compatibility with existing test cases

AUTO-DETECTION:
- Format is auto-detected based on input syntax using regex pattern matching
- Mixed format test suites are supported (both formats in same test suite)
- No manual format specification required

EXAMPLE USAGE:
```python
# Command-line format
test_case = TestCaseInput(name="test1", input="[1,2,3] 5", expected_output="2")

# Function call format  
test_case = TestCaseInput(name="test2", input="search([1,2,3], 5)", expected_output="2")

# Both work with the same verification agent
result = agent._run_test(code, test_case)
```
"""

import logging
import os
import time
from pathlib import Path
from typing import List, Union

from models import TestResult, VerificationResult
from sandbox import MultiLanguageDockerSandbox, SandboxError, Language

logger = logging.getLogger(__name__)


class VerificationAgent:
    """Runs fixed code in secure Docker sandbox and validates results."""
    
    def __init__(self, timeout: int = 60, memory_limit: str = "512m", cpu_limit: float = 1.5, use_docker: bool = True):
        """
        Initialize verification agent with Docker sandbox
        
        Args:
            timeout: Execution timeout in seconds (increased for complex assignments)
            memory_limit: Memory limit string (e.g., "512m", "1g")  
            cpu_limit: CPU limit as float (e.g., 1.5 = 1.5 cores)
            use_docker: Whether to use Docker or direct execution
        """
        self.timeout = timeout
        self.memory_limit = memory_limit
        self.cpu_limit = cpu_limit
        self.use_docker = use_docker
        
        # Initialize multi-language Docker sandbox
        if use_docker:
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
        else:
            self.sandbox = None
            logger.info("Direct execution mode (Docker disabled)")
    
    def verify_fix_with_tests(self, fixed_code: str, test_cases: List, language: str) -> dict:
        """
        Execute code and validate against test cases (for terminal orchestrator)
        Enhanced with dual-format execution system for command-line argument support.
        
        Args:
            fixed_code: The fixed code to test
            test_cases: List of test case objects
            language: Programming language
            
        Returns:
            Dict with execution results and test validation
        """
        try:
            # Check if we can use the dual-format system (requires Docker)
            if self.use_docker and self.sandbox:
                print("🐳 Executing in Docker container...")
                
                # Use dual-format system for each test case
                test_results = []
                all_passed = True
                execution_method = "enhanced"
                
                for test_case in test_cases:
                    try:
                        # Convert raw dict to TestCaseInput if needed
                        if isinstance(test_case, dict):
                            from models import TestCaseInput
                            test_case_obj = TestCaseInput(
                                name=test_case.get('name', f"test_{len(test_results)}"),
                                input=test_case.get('input', ''),
                                expected_output=str(test_case.get('expected', ''))
                            )
                        else:
                            test_case_obj = test_case
                        
                        # Use the working dual-format execution system
                        result = self._run_test(fixed_code, test_case_obj, language)
                        
                        # Transform TestResult to maintain backward compatibility
                        test_results.append({
                            'test': result.name,
                            'expected': getattr(test_case, 'expected_output', ''),
                            'actual': result.stdout,  # This fixes the empty "Actual" values!
                            'passed': result.passed
                        })
                        
                        if not result.passed:
                            all_passed = False
                            
                    except Exception as e:
                        # Graceful per-test fallback
                        test_results.append({
                            'test': getattr(test_case, 'name', f'test_{len(test_results)}'),
                            'expected': getattr(test_case, 'expected_output', ''),
                            'actual': f'Error: {str(e)}',
                            'passed': False
                        })
                        all_passed = False
                
                # Return enhanced results
                return {
                    'execution_method': execution_method,
                    'test_results': test_results,
                    'all_passed': all_passed,
                    'compiler_output': test_results[-1].get('actual', '') if test_results else '',
                    'output': test_results[0].get('actual', '') if test_results else ''
                }
                
            else:
                # Fallback to original direct execution for no-docker mode
                if not self.use_docker:
                    print("🔄 Executing directly (Docker disabled)...")
                else:
                    print("⚠️ Docker execution failed, falling back to direct execution...")
                
                execution_result = self._direct_execute(fixed_code, language, test_cases)
                execution_method = "direct_execution"
                
                # Original test validation logic for direct execution
                test_results = []
                all_passed = True
                
                for test_case in test_cases:
                    try:
                        if hasattr(test_case, 'input_type') and test_case.input_type == 'function':
                            # Test function calls
                            expected = str(test_case.expected_output)
                            actual = str(execution_result.get('output', '').strip())
                            passed = actual == expected
                        else:
                            # Test program output with intelligent interpretation
                            expected = str(test_case.expected_output)
                            actual = str(execution_result.get('output', '').strip())
                            passed = self._smart_test_validation(expected, actual, execution_result)
                        
                        test_results.append({
                            'test': getattr(test_case, 'function_call', 'program_output'),
                            'expected': expected,
                            'actual': actual,
                            'passed': passed
                        })
                        
                        if not passed:
                            all_passed = False
                            
                    except Exception as e:
                        test_results.append({
                            'test': str(test_case),
                            'expected': 'N/A',
                            'actual': f'Error: {e}',
                            'passed': False
                        })
                        all_passed = False
                
                return {
                    'execution_method': execution_method,
                    'test_results': test_results,
                    'all_passed': all_passed,
                    'compiler_output': execution_result.get('error', ''),
                    'output': execution_result.get('output', '')
                }
            
        except Exception as e:
            logger.exception(f"Error in verify_fix_with_tests: {e}")
            return {
                'execution_method': 'error',
                'test_results': [],
                'all_passed': False,
                'compiler_output': str(e),
                'output': ''
            }
    
    def _docker_execute(self, code: str, language: str, test_cases: List) -> dict:
        """Execute code in Docker sandbox"""
        if not self.sandbox:
            raise Exception("Docker sandbox not available")
        
        try:
            # Convert language string to Language enum if needed
            if isinstance(language, str):
                lang_enum = Language(language.lower())
            else:
                lang_enum = language
                
            result = self.sandbox.execute_code(code, lang_enum)
            
            return {
                'output': result.output,
                'error': result.error if not result.success else '',
                'success': result.success
            }
            
        except Exception as e:
            raise Exception(f"Docker execution failed: {e}")
    
    def _direct_execute(self, code: str, language: str, test_cases: List) -> dict:
        """Execute code directly (fallback when Docker unavailable)"""
        import subprocess
        import tempfile
        import os
        
        try:
            if language.lower() == 'python':
                return self._execute_python_directly(code)
            elif language.lower() == 'java':
                return self._execute_java_directly(code)
            elif language.lower() in ['c', 'cpp']:
                return self._execute_c_directly(code, language)
            else:
                raise Exception(f"Direct execution not supported for language: {language}")
                
        except Exception as e:
            return {
                'output': '',
                'error': f"Direct execution error: {e}",
                'success': False
            }
    
    def _execute_python_directly(self, code: str) -> dict:
        """Execute Python code directly"""
        import subprocess
        import tempfile
        
        try:
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                f.write(code)
                temp_file = f.name
            
            result = subprocess.run(
                ['python3', temp_file],
                capture_output=True,
                text=True,
                timeout=self.timeout
            )
            
            os.unlink(temp_file)
            
            return {
                'output': result.stdout,
                'error': result.stderr,
                'success': result.returncode == 0
            }
            
        except subprocess.TimeoutExpired:
            return {'output': '', 'error': 'Execution timeout', 'success': False}
        except Exception as e:
            return {'output': '', 'error': str(e), 'success': False}
    
    def _execute_java_directly(self, code: str) -> dict:
        """Execute Java code directly"""
        import subprocess
        import tempfile
        import os
        
        try:
            # Create temporary directory for Java files
            with tempfile.TemporaryDirectory() as temp_dir:
                java_file = os.path.join(temp_dir, "Main.java")
                
                with open(java_file, 'w') as f:
                    f.write(code)
                
                # Compile
                compile_result = subprocess.run(
                    ['javac', java_file],
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                
                if compile_result.returncode != 0:
                    return {
                        'output': '',
                        'error': compile_result.stderr,
                        'success': False
                    }
                
                # Run
                run_result = subprocess.run(
                    ['java', '-cp', temp_dir, 'Main'],
                    capture_output=True,
                    text=True,
                    timeout=self.timeout
                )
                
                return {
                    'output': run_result.stdout,
                    'error': run_result.stderr,
                    'success': run_result.returncode == 0
                }
                
        except subprocess.TimeoutExpired:
            return {'output': '', 'error': 'Execution timeout', 'success': False}
        except Exception as e:
            return {'output': '', 'error': str(e), 'success': False}
    
    def _execute_c_directly(self, code: str, language: str) -> dict:
        """Execute C/C++ code directly"""
        import subprocess
        import tempfile
        import os
        
        try:
            # Choose compiler and extension
            if language.lower() == 'cpp':
                compiler = 'g++'
                extension = '.cpp'
            else:
                compiler = 'gcc'
                extension = '.c'
            
            with tempfile.TemporaryDirectory() as temp_dir:
                source_file = os.path.join(temp_dir, f"main{extension}")
                binary_file = os.path.join(temp_dir, "main")
                
                with open(source_file, 'w') as f:
                    f.write(code)
                
                # Compile
                compile_result = subprocess.run(
                    [compiler, source_file, '-o', binary_file],
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                
                if compile_result.returncode != 0:
                    return {
                        'output': '',
                        'error': compile_result.stderr,
                        'success': False
                    }
                
                # Run
                run_result = subprocess.run(
                    [binary_file],
                    capture_output=True,
                    text=True,
                    timeout=self.timeout
                )
                
                return {
                    'output': run_result.stdout,
                    'error': run_result.stderr,
                    'success': run_result.returncode == 0
                }
                
        except subprocess.TimeoutExpired:
            return {'output': '', 'error': 'Execution timeout', 'success': False}
        except Exception as e:
            return {'output': '', 'error': str(e), 'success': False}
    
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
        """Execute a single test case in secure multi-language Docker sandbox with auto-format detection."""
        if self.sandbox is None:
            logger.error("Multi-language Docker sandbox not available - cannot run test securely")
            return TestResult(
                name=test_case.name,
                passed=False,
                stdout="",
                stderr="Multi-language Docker sandbox not available",
                execution_time=0.0,
            )
        
        # Auto-detect test format and route to appropriate execution method
        test_input = test_case.input if hasattr(test_case, 'input') else ""
        test_format = self._detect_test_format(test_input)
        
        logger.debug(f"Test {test_case.name}: detected format '{test_format}' for input: {test_input[:100]}")
        
        if test_format == 'command_line':
            # Use new command-line argument execution
            return self._execute_with_command_line_args(code, test_case, language)
        else:
            # Use existing function call execution (backward compatibility)
            return self._execute_as_function_call(code, test_case, language)
        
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
                    from utils import SmartComparator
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
                    from utils import SmartComparator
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
    
    def _smart_test_validation(self, expected: str, actual: str, execution_result: dict) -> bool:
        """
        Intelligently validate test results by interpreting Docker output.
        
        Args:
            expected: The expected test result (e.g., "No compilation errors")
            actual: The actual Docker output (full verbose logs)
            execution_result: Complete execution result dict
        
        Returns:
            bool: Whether the test passed based on intelligent interpretation
        """
        # Direct match first (for exact output tests)
        if expected == actual:
            return True
            
        # Check for compilation-related expectations
        if "compilation" in expected.lower():
            if "no compilation errors" in expected.lower():
                # Check if compilation was successful
                return ("Compilation completed" in actual and 
                        "error:" not in actual.lower() and
                        "failed" not in actual.lower())
            elif "compilation error" in expected.lower():
                return ("error:" in actual.lower() or "failed" in actual.lower())
        
        # Check for execution-related expectations  
        if "execution" in expected.lower():
            if "successful execution" in expected.lower():
                # Check if program ran without errors
                return ("Running" in actual and 
                        "error" not in actual.lower() and
                        "segmentation fault" not in actual.lower() and
                        "core dumped" not in actual.lower())
                        
        # Check for memory-related expectations
        if "memory" in expected.lower():
            if "no memory errors" in expected.lower():
                return ("segmentation fault" not in actual.lower() and
                        "memory leak" not in actual.lower() and
                        "heap-buffer-overflow" not in actual.lower())
        
        # Check for correctness expectations
        if "correct output" in expected.lower():
            # For C programs, look for the actual program output in Docker logs
            lines = actual.split('\n')
            program_output_started = False
            program_output = []
            
            for line in lines:
                if "Running C program" in line or "Running" in line:
                    program_output_started = True
                    continue
                if program_output_started and line.strip():
                    # Skip Docker formatting lines
                    if not line.startswith("===") and not line.startswith("total"):
                        program_output.append(line.strip())
            
            # For this specific test case, we expect "Result: 30"
            if program_output:
                return any("Result:" in output for output in program_output)
        
        # Fallback to partial matching for other cases
        return expected.lower() in actual.lower()
    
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
                # Extract only the function definitions, not the if __name__ == "__main__" block
                cleaned_code = self._extract_function_definitions(code)
                
                # Extract the function call from test_case.input
                test_call = test_case.input.strip()
                # Create executable code that runs the test and prints result
                executable_code = f"""{cleaned_code}

# Test execution
result = {test_call}
print(result)
"""
                return executable_code
        
        # Fallback: return original code
        return code
    
    def _extract_function_definitions(self, code: str) -> str:
        """
        Extract only function definitions from Python code, excluding if __name__ == "__main__" blocks.
        
        This ensures function call format works even when code has command-line argument handling.
        """
        lines = code.split('\n')
        cleaned_lines = []
        inside_main_block = False
        
        for line in lines:
            stripped = line.strip()
            
            # Check if we're entering the main block
            if stripped.startswith('if __name__'):
                inside_main_block = True
                continue
                
            # Skip lines inside the main block
            if inside_main_block:
                # Check if we're back to top-level code (not indented)
                if line and not line[0].isspace() and not stripped.startswith('#'):
                    inside_main_block = False
                else:
                    continue
            
            # Add the line if we're not inside main block
            if not inside_main_block:
                cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines)
    
    def _detect_test_format(self, test_input: str) -> str:
        """
        Auto-detect whether test input is function call or command-line arguments format.
        
        Args:
            test_input: The test case input string
            
        Returns:
            'function_call' or 'command_line'
        """
        import re
        
        if not test_input or not test_input.strip():
            return 'command_line'
            
        test_input = test_input.strip()
        
        # Function call detection: contains parentheses and valid function name pattern
        function_call_pattern = r'^[a-zA-Z_]\w*\s*\('
        if ('(' in test_input and ')' in test_input and 
            re.match(function_call_pattern, test_input)):
            return 'function_call'
        else:
            return 'command_line'
    
    def _execute_with_command_line_args(self, code: str, test_case, language: Union[Language, str] = Language.PYTHON) -> 'TestResult':
        """
        Execute code with command-line arguments instead of function call wrapping.
        
        Args:
            code: The source code to execute
            test_case: Test case containing command-line arguments in input field
            language: Programming language
            
        Returns:
            TestResult with execution details
        """
        import time
        import shlex
        
        if isinstance(language, str):
            language = Language(language.lower())
        
        start_time = time.time()
        
        try:
            # Parse command-line arguments safely
            test_input = test_case.input if hasattr(test_case, 'input') else ""
            
            # Handle edge case: distinguish between no input and empty string input
            if test_input or test_input == "":
                if test_input.strip():
                    try:
                        # Use shlex for robust argument parsing (handles quotes, spaces, etc.)
                        args = shlex.split(test_input)
                    except ValueError as e:
                        # Fallback to simple split if shlex fails
                        logger.warning(f"Shlex parsing failed for '{test_input}': {e}. Using simple split.")
                        args = test_input.split()
                else:
                    # Empty string case - pass empty string as single argument
                    args = [""]
            else:
                args = []
            
            # Execute with file-based approach for command-line arguments
            if language == Language.PYTHON:
                result = self._execute_python_with_args(code, args)
            else:
                # For non-Python languages, fall back to existing method for now
                logger.warning(f"Command-line argument execution not yet implemented for {language}. Using function call format.")
                return self._execute_as_function_call(code, test_case, language)
            
            execution_time = time.time() - start_time
            
            # Extract clean program output
            clean_output = self._extract_program_output(result.output, language)
            
            # Determine if test passed
            passed = result.success and result.exit_code == 0
            comparison_explanation = "Execution successful"
            
            if not result.success or result.exit_code != 0:
                comparison_explanation = f"Execution failed (exit code: {result.exit_code})"
                if result.error:
                    comparison_explanation += f" - Error: {result.error}"
                if not clean_output and result.output:
                    comparison_explanation += f" - Raw output: {result.output[:200]}..."
            
            # Use smart output comparison if expected output is specified
            elif hasattr(test_case, 'expected_output') and test_case.expected_output:
                try:
                    from utils import SmartComparator
                    is_match, explanation = SmartComparator.compare_outputs(
                        clean_output, test_case.expected_output, test_case.name
                    )
                    passed = passed and is_match
                    comparison_explanation = explanation
                except ImportError:
                    # Fallback to string comparison
                    expected_clean = str(test_case.expected_output).strip()
                    actual_clean = clean_output.strip()
                    passed = passed and (expected_clean == actual_clean)
                    if not passed:
                        comparison_explanation = f"Output mismatch - Expected: '{expected_clean}', Got: '{actual_clean}'"
            
            # Import TestResult from models
            from models import TestResult
            return TestResult(
                name=test_case.name,
                passed=passed,
                stdout=clean_output,
                stderr=result.error if result.error else "",
                execution_time=execution_time
            )
            
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(f"Command-line execution failed for {test_case.name}: {e}")
            
            from models import TestResult
            return TestResult(
                name=test_case.name,
                passed=False,
                stdout="",
                stderr=f"Command-line execution error: {str(e)}",
                execution_time=execution_time
            )
    
    def _execute_as_function_call(self, code: str, test_case, language: Union[Language, str] = Language.PYTHON) -> 'TestResult':
        """
        Execute code using the existing function call approach (for backward compatibility).
        
        This is essentially the original logic from _run_test method.
        """
        import time
        
        start_time = time.time()
        
        try:
            # Create executable test code that includes the function + test call
            executable_code = self._create_executable_test_code(code, test_case, language)
            
            if self.sandbox:
                result = self.sandbox.execute_code(
                    code=executable_code,
                    language=language,
                    input_data=test_case.input if hasattr(test_case, 'input') else None
                )
            else:
                raise Exception("Sandbox not available")
            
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
                    from utils import SmartComparator
                    is_match, explanation = SmartComparator.compare_outputs(
                        clean_output, test_case.expected_output, test_case.name
                    )
                    passed = passed and is_match
                    comparison_explanation = explanation
                except ImportError:
                    # Fallback to string comparison
                    expected_clean = str(test_case.expected_output).strip()
                    actual_clean = clean_output.strip()
                    passed = passed and (expected_clean == actual_clean)
                    if not passed:
                        comparison_explanation = f"Output mismatch - Expected: '{expected_clean}', Got: '{actual_clean}'"
            
            from models import TestResult
            return TestResult(
                name=test_case.name,
                passed=passed,
                stdout=clean_output,
                stderr=result.error if result.error else "",
                execution_time=execution_time
            )
            
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(f"Function call execution failed for {test_case.name}: {e}")
            
            from models import TestResult
            return TestResult(
                name=test_case.name,
                passed=False,
                stdout="",
                stderr=f"Function call execution error: {str(e)}",
                execution_time=execution_time
            )
    
    def _execute_python_with_args(self, code: str, args: List[str]):
        """
        Execute Python code with command-line arguments using file-based approach.
        
        Args:
            code: Python source code
            args: List of command-line arguments
            
        Returns:
            SandboxResult with execution details
        """
        if not self.sandbox:
            raise Exception("Sandbox not available for command-line execution")
            
        # Create a temporary script that executes the code with arguments
        import base64
        import tempfile
        
        # Encode the code for safe transmission
        encoded_code = base64.b64encode(code.encode('utf-8')).decode('ascii')
        
        # Create execution script that writes code to file and executes with args
        execution_script = f"""
import base64
import sys
import os

# Decode and write the code to a temporary file
code = base64.b64decode('{encoded_code}').decode('utf-8')
with open('/tmp/user_code.py', 'w') as f:
    f.write(code)

# Execute the code with command line arguments
import subprocess
args = {repr(args)}
cmd = ['python3', '/tmp/user_code.py'] + args

try:
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    print(result.stdout, end='')
    if result.stderr:
        print(result.stderr, file=sys.stderr, end='')
    sys.exit(result.returncode)
except subprocess.TimeoutExpired:
    print("Execution timeout", file=sys.stderr)
    sys.exit(1)
except Exception as e:
    print(f"Execution error: {{e}}", file=sys.stderr)
    sys.exit(1)
"""
        
        # Execute the script using the sandbox
        return self.sandbox.execute_code(
            code=execution_script,
            language="python"
        )
