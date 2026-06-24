"""Analysis Agent: Parse code, detect errors, extract context."""

import ast
import logging
import re
from typing import List, Dict, Any
from dataclasses import dataclass

from models import AnalysisReport, ErrorType

logger = logging.getLogger(__name__)


@dataclass
class ErrorPattern:
    """Represents a specific error pattern with detection logic."""
    name: str
    pattern: str
    description: str
    confidence: float
    error_type: ErrorType
    
    
class AnalysisAgent:
    """Enhanced analyzer for student code with smart pattern detection."""
    
    def __init__(self):
        """Initialize with comprehensive error pattern database."""
        self.error_patterns = {
            'assignment_in_condition': ErrorPattern(
                name='assignment_in_condition',
                pattern=r'if\s+\w+\s*=\s*\w+|while\s+\w+\s*=\s*\w+',
                description='Assignment (=) used instead of comparison (==) in condition',
                confidence=0.95,
                error_type=ErrorType.LOGIC_ERROR
            ),
            'off_by_one_range': ErrorPattern(
                name='off_by_one_range',
                pattern=r'range\(\s*len\([^)]+\)\s*\)',
                description='Potential off-by-one error with range(len())',
                confidence=0.7,
                error_type=ErrorType.LOGIC_ERROR
            ),
            'string_number_concat': ErrorPattern(
                name='string_number_concat',
                pattern=r'str\([^)]+\)\s*\+\s*\d+|\d+\s*\+\s*str\([^)]+\)',
                description='Concatenating string and number without proper conversion',
                confidence=0.9,
                error_type=ErrorType.RUNTIME_ERROR
            ),
            'wrong_operator': ErrorPattern(
                name='wrong_operator',
                pattern=r'return\s+\w+\s*[-*/]\s*\w+',
                description='Potential wrong arithmetic operator in return statement',
                confidence=0.6,
                error_type=ErrorType.LOGIC_ERROR
            ),
            'index_out_of_bounds': ErrorPattern(
                name='index_out_of_bounds',
                pattern=r'for\s+\w+\s+in\s+range\([^)]+\):\s*.*\[\s*\w+\s*\]',
                description='Potential index out of bounds in loop',
                confidence=0.8,
                error_type=ErrorType.RUNTIME_ERROR
            ),
            'function_not_called': ErrorPattern(
                name='function_not_called',
                pattern=r'def\s+\w+\([^)]*\):\s*.*\n(?!.*\w+\()',
                description='Function defined but never called',
                confidence=0.5,
                error_type=ErrorType.LOGIC_ERROR
            )
        }
        
        # Exception type patterns for better classification
        self.exception_patterns = {
            'IndexError': r'IndexError.*list index out of range',
            'KeyError': r'KeyError.*key.*not found',
            'TypeError': r'TypeError.*(unsupported operand|can\'t multiply|can\'t add)',
            'NameError': r'NameError.*name.*is not defined',
            'IndentationError': r'IndentationError|unexpected indent',
            'AttributeError': r'AttributeError.*object has no attribute',
            'ValueError': r'ValueError.*invalid literal|not enough values',
            'ZeroDivisionError': r'ZeroDivisionError.*division by zero'
        }
    
    def analyze(self, code: str, test_results, language: str = "python") -> AnalysisReport:
        """
        Perform enhanced static and dynamic analysis with pattern detection.
        
        Returns AnalysisReport with detailed error classification and insights.
        """
        logger.info("Starting enhanced code analysis")
        
        # Enhanced error classification
        error_type, detected_patterns = self._classify_error_enhanced(code, test_results)
        failing_tests = self._extract_failing_tests(test_results)
        error_messages = self._extract_error_messages(test_results)
        
        # Smart suspicious line detection
        suspicious_lines = self._find_suspicious_lines_enhanced(code, test_results, detected_patterns)
        
        # Enhanced context extraction (language-aware)
        context = self._extract_context_enhanced(code, language)
        context['detected_patterns'] = [p.name for p in detected_patterns]
        context['pattern_descriptions'] = [p.description for p in detected_patterns]
        
        logger.info(f"Analysis complete. Error type: {error_type.value}, Patterns found: {len(detected_patterns)}")
        
        return AnalysisReport(
            error_type=error_type,
            failing_tests=failing_tests,
            error_messages=error_messages,
            suspicious_lines=suspicious_lines,
            context=context,
        )
    
    def _classify_error_enhanced(self, code: str, test_results) -> tuple:
        """Enhanced error classification with pattern detection."""
        detected_patterns = []
        
        # 1. Check syntax first
        try:
            ast.parse(code)
        except SyntaxError as e:
            logger.info(f"Syntax error detected: {e}")
            return ErrorType.SYNTAX_ERROR, []
        
        # 2. Pattern-based detection
        for pattern_obj in self.error_patterns.values():
            if re.search(pattern_obj.pattern, code, re.MULTILINE):
                detected_patterns.append(pattern_obj)
                logger.debug(f"Pattern detected: {pattern_obj.name}")
        
        # 3. Runtime error analysis from test results
        # Handle both dict (full verification result) and list (just test results) formats
        stderr = ""
        if isinstance(test_results, dict):
            # Full verification result format: {'test_results': [...], 'compiler_output': '...'}
            stderr = test_results.get("stderr", test_results.get("compiler_output", ""))
        elif isinstance(test_results, list):
            # List of test results format: [{'passed': bool, 'error': '...', ...}, ...]
            # Extract error messages from failed tests
            error_messages = []
            for test_result in test_results:
                if isinstance(test_result, dict) and not test_result.get('passed', True):
                    error_msg = test_result.get('error', test_result.get('actual', ''))
                    if error_msg and error_msg != 'N/A':
                        error_messages.append(str(error_msg))
            stderr = '\n'.join(error_messages) if error_messages else ""
        
        runtime_exception = self._analyze_exception_type(stderr)
        
        if runtime_exception:
            logger.info(f"Runtime exception detected: {runtime_exception}")
            # Override with runtime error if we have clear exception evidence
            return ErrorType.RUNTIME_ERROR, detected_patterns
        
        # 4. Logic error inference from patterns
        if detected_patterns:
            # If we found high-confidence logic error patterns
            logic_patterns = [p for p in detected_patterns if p.error_type == ErrorType.LOGIC_ERROR and p.confidence > 0.7]
            if logic_patterns:
                return ErrorType.LOGIC_ERROR, detected_patterns
        
        # 5. Default classification
        return ErrorType.LOGIC_ERROR, detected_patterns
    
    def _analyze_exception_type(self, stderr: str):
        """Detect specific exception types for better classification."""
        if not stderr:
            return None
            
        for exc_type, pattern in self.exception_patterns.items():
            if re.search(pattern, stderr):
                return exc_type
        
        # Generic exception detection
        if re.search(r'(Error|Exception)', stderr):
            return 'Unknown'
        
        return None
    
    def _extract_failing_tests(self, test_results) -> List[str]:
        """Extract names of failing tests."""
        # Handle both list and dict formats
        if isinstance(test_results, list):
            tests = test_results
        else:
            tests = test_results.get("tests", [])
        
        failing_tests = []
        for t in tests:
            if not t.get("passed", False):
                # Handle different naming schemes
                name = t.get("name") or t.get("test") or f"test_{len(failing_tests)+1}"
                failing_tests.append(name)
        
        return failing_tests
    
    def _extract_error_messages(self, test_results) -> List[str]:
        """Extract error messages from test output."""
        messages = []
        # Handle both list and dict formats  
        if isinstance(test_results, list):
            tests = test_results
        else:
            tests = test_results.get("tests", [])
        
        for test in tests:
            if test.get("stderr"):
                messages.append(test["stderr"])
        return messages
    
    def _find_suspicious_lines(self, code: str, test_results: dict) -> List[int]:
        """Identify suspicious line numbers (heuristic)."""
        # Simple heuristic: lines with common bug patterns
        lines = code.split("\n")
        suspicious = []
        
        for i, line in enumerate(lines, 1):
            if any(pattern in line for pattern in ["==", "=", "for", "while"]):
                suspicious.append(i)
        
        return suspicious[:5]  # Return top 5
    
    def _extract_context(self, code: str) -> dict:
        """Extract code structure and context."""
        try:
            tree = ast.parse(code)
            functions = [node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
            classes = [node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
            return {
                "functions": functions,
                "classes": classes,
                "line_count": len(code.split("\n")),
            }
        except:
            return {"error": "Could not parse code"}
    
    def _find_suspicious_lines_enhanced(self, code: str, test_results, detected_patterns: List[ErrorPattern]) -> List[int]:
        """Enhanced suspicious line detection using patterns and context."""
        lines = code.split("\n")
        suspicious_lines = []
        
        # Use detected patterns to find specific problematic lines
        for pattern_obj in detected_patterns:
            matches = re.finditer(pattern_obj.pattern, code, re.MULTILINE)
            for match in matches:
                # Find which line the match is on
                line_num = code[:match.start()].count('\n') + 1
                if line_num not in suspicious_lines:
                    suspicious_lines.append(line_num)
                    logger.debug(f"Line {line_num} flagged by pattern '{pattern_obj.name}'")
        
        # Additional heuristic-based detection
        for i, line in enumerate(lines, 1):
            line_stripped = line.strip()
            if not line_stripped or line_stripped.startswith('#'):
                continue
                
            # Check for common problematic patterns
            suspicion_reasons = []
            
            # Assignment in conditions (high confidence)
            if re.search(r'if\s+.*=\s*[^=]|while\s+.*=\s*[^=]', line):
                suspicion_reasons.append("Assignment in condition")
            
            # Arithmetic operations in return statements (medium confidence)
            if re.search(r'return\s+\w+\s*[-+*/]\s*\w+', line):
                suspicion_reasons.append("Arithmetic in return statement")
            
            # Index operations (medium confidence)
            if re.search(r'\[\s*\w+\s*[\+\-\*/]\s*\d+\s*\]', line):
                suspicion_reasons.append("Index calculation")
            
            # Add line if we found suspicious patterns
            if suspicion_reasons and i not in suspicious_lines:
                suspicious_lines.append(i)
                logger.debug(f"Line {i} flagged: {', '.join(suspicion_reasons)}")
        
        # Sort by line number and return top 10
        return sorted(suspicious_lines)[:10]
    
    def _extract_context_enhanced(self, code: str, language: str = "python") -> dict:
        """Extract enhanced code structure and context information (language-aware)."""
        context = {}
        
        # For non-Python languages, use alternative analysis methods
        if language.lower() != "python":
            return self._extract_context_non_python(code, language)
        
        # Python-specific AST analysis
        try:
            tree = ast.parse(code)
            
            # Basic structure
            functions = []
            classes = []
            imports = []
            variables = []
            
            # Walk the AST for detailed analysis
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    functions.append({
                        'name': node.name,
                        'args': [arg.arg for arg in node.args.args],
                        'line': node.lineno
                    })
                elif isinstance(node, ast.ClassDef):
                    classes.append({
                        'name': node.name,
                        'line': node.lineno
                    })
                elif isinstance(node, (ast.Import, ast.ImportFrom)):
                    if isinstance(node, ast.Import):
                        imports.extend([alias.name for alias in node.names])
                    else:
                        imports.append(node.module or 'relative')
                elif isinstance(node, ast.Assign):
                    for target in node.targets:
                        if isinstance(target, ast.Name):
                            variables.append(target.id)
            
            # Code complexity metrics
            lines = code.split('\n')
            non_empty_lines = [line for line in lines if line.strip() and not line.strip().startswith('#')]
            
            context = {
                "functions": functions,
                "classes": classes,
                "imports": imports,
                "variables": variables[:10],  # Limit to first 10
                "complexity_score": self._calculate_complexity_score(tree),
                "total_lines": len(lines),
                "code_lines": len(non_empty_lines),
                "has_loops": any(isinstance(node, (ast.For, ast.While)) for node in ast.walk(tree)),
                "has_conditions": any(isinstance(node, ast.If) for node in ast.walk(tree)),
                "has_functions": len(functions) > 0,
                "has_classes": len(classes) > 0
            }
            
        except Exception as e:
            context["error"] = f"Could not parse code: {str(e)}"
            logger.warning(f"Context extraction failed: {e}")
        
        return context
    
    def _extract_context_non_python(self, code: str, language: str) -> dict:
        """Extract context for non-Python languages using heuristic analysis."""
        context = {}
        language = language.lower()
        
        try:
            lines = code.split('\n')
            non_empty_lines = [line for line in lines if line.strip()]
            
            if language in ['c', 'cpp']:
                context = self._analyze_c_cpp_code(code, lines)
            elif language == 'java':
                context = self._analyze_java_code(code, lines)
            else:
                # Generic analysis
                context = self._analyze_generic_code(code, lines)
            
            # Common metrics for all languages
            context.update({
                "total_lines": len(lines),
                "code_lines": len(non_empty_lines),
                "language": language
            })
            
        except Exception as e:
            context["error"] = f"Could not analyze {language} code: {str(e)}"
            logger.warning(f"Context extraction failed for {language}: {e}")
        
        return context
    
    def _analyze_c_cpp_code(self, code: str, lines: List[str]) -> dict:
        """Analyze C/C++ code structure."""
        import re
        
        functions = []
        includes = []
        variables = []
        
        # Find includes
        for line_num, line in enumerate(lines, 1):
            if line.strip().startswith('#include'):
                includes.append(line.strip())
        
        # Find function definitions (simplified)
        function_pattern = r'^\s*(int|void|char|float|double)\s+(\w+)\s*\('
        for line_num, line in enumerate(lines, 1):
            match = re.search(function_pattern, line)
            if match:
                functions.append({
                    'name': match.group(2),
                    'return_type': match.group(1),
                    'line': line_num
                })
        
        # Find variable declarations (simplified)
        var_pattern = r'^\s*(int|char|float|double)\s+(\w+)'
        for line_num, line in enumerate(lines, 1):
            match = re.search(var_pattern, line)
            if match and ';' in line:  # Variable declaration with semicolon
                variables.append({
                    'name': match.group(2),
                    'type': match.group(1),
                    'line': line_num
                })
        
        return {
            "functions": functions,
            "includes": includes,
            "variables": variables[:10],
            "has_main": any('main' in func['name'] for func in functions),
            "has_loops": any(re.search(r'\b(for|while)\s*\(', line) for line in lines),
            "has_conditions": any(re.search(r'\bif\s*\(', line) for line in lines),
            "has_functions": len(functions) > 0,
            "complexity_score": self._calculate_c_complexity(lines)
        }
    
    def _analyze_java_code(self, code: str, lines: List[str]) -> dict:
        """Analyze Java code structure."""
        import re
        
        classes = []
        methods = []
        imports = []
        
        # Find imports
        for line_num, line in enumerate(lines, 1):
            if line.strip().startswith('import'):
                imports.append(line.strip())
        
        # Find class definitions
        class_pattern = r'^\s*(public\s+)?class\s+(\w+)'
        for line_num, line in enumerate(lines, 1):
            match = re.search(class_pattern, line)
            if match:
                classes.append({
                    'name': match.group(2),
                    'line': line_num
                })
        
        # Find method definitions
        method_pattern = r'^\s*(public|private|protected)?\s*(static\s+)?(void|int|String|\w+)\s+(\w+)\s*\('
        for line_num, line in enumerate(lines, 1):
            match = re.search(method_pattern, line)
            if match:
                methods.append({
                    'name': match.group(4),
                    'return_type': match.group(3),
                    'line': line_num
                })
        
        return {
            "classes": classes,
            "methods": methods,
            "imports": imports,
            "has_main": any('main' in method['name'] for method in methods),
            "has_loops": any(re.search(r'\b(for|while)\s*\(', line) for line in lines),
            "has_conditions": any(re.search(r'\bif\s*\(', line) for line in lines),
            "has_classes": len(classes) > 0,
            "complexity_score": len(methods) + len(classes)
        }
    
    def _analyze_generic_code(self, code: str, lines: List[str]) -> dict:
        """Generic code analysis for unknown languages."""
        return {
            "has_loops": any(re.search(r'\b(for|while|loop)\s*\(', line) for line in lines),
            "has_conditions": any(re.search(r'\bif\s*\(', line) for line in lines),
            "complexity_score": len([line for line in lines if '{' in line or '}' in line])
        }
    
    def _calculate_c_complexity(self, lines: List[str]) -> int:
        """Calculate complexity score for C/C++ code."""
        complexity = 1
        
        for line in lines:
            # Count control structures
            if re.search(r'\b(if|for|while|switch)\s*\(', line):
                complexity += 1
            # Count function definitions
            elif re.search(r'^\s*(int|void|char|float|double)\s+\w+\s*\(', line):
                complexity += 1
        
        return complexity
    
    def _calculate_complexity_score(self, tree: ast.AST) -> int:
        """Calculate a simple complexity score based on control structures."""
        complexity = 1  # Base complexity
        
        for node in ast.walk(tree):
            if isinstance(node, (ast.If, ast.For, ast.While)):
                complexity += 1
            elif isinstance(node, ast.FunctionDef):
                complexity += 1
            elif isinstance(node, ast.Try):
                complexity += 1
        
        return complexity
