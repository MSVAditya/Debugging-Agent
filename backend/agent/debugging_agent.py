"""Debugging Agent: Generate fixes using enhanced few-shot learning and LLM."""

import json
import logging
import time
import re
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

import requests

from config import get_settings
from models import AnalysisReport, FixAttempt, ErrorType

logger = logging.getLogger(__name__)
settings = get_settings()


@dataclass
class FewShotExample:
    """Enhanced few-shot example with metadata for better selection."""
    problem: str
    buggy_code: str
    fixed_code: str
    explanation: str
    error_type: ErrorType
    complexity: int
    patterns: List[str]
    reasoning_steps: List[str]
    root_cause: str


# Enhanced few-shot database with reasoning chains
ENHANCED_FEWSHOT_EXAMPLES = [
    # Simple syntax/indentation errors (highest priority)
    FewShotExample(
        problem="Function should print hello world",
        buggy_code="def hello():\nprint(\"hello world\")",
        fixed_code="def hello():\n    print(\"hello world\")",
        explanation="Added proper indentation to the print statement inside the function.",
        error_type=ErrorType.SYNTAX_ERROR,
        complexity=1,
        patterns=["indentation_error"],
        reasoning_steps=[
            "Python requires proper indentation for code blocks",
            "Function body must be indented (typically 4 spaces)",
            "Print statement needs to be indented to be inside the function"
        ],
        root_cause="Indentation error on line 2"
    ),
    FewShotExample(
        problem="Function should return sum of two numbers",
        buggy_code="def add(a, b)\n    return a + b",
        fixed_code="def add(a, b):\n    return a + b",
        explanation="Added missing colon after function definition.",
        error_type=ErrorType.SYNTAX_ERROR,
        complexity=1,
        patterns=["missing_colon"],
        reasoning_steps=[
            "Function definition requires a colon after the parameter list",
            "Python syntax mandates colon to start code block",
            "Missing colon causes SyntaxError"
        ],
        root_cause="Missing colon after function definition"
    ),
    FewShotExample(
        problem="Check if number is even",
        buggy_code="def is_even(n):\n    if n % 2 = 0:\n        return True\n    return False",
        fixed_code="def is_even(n):\n    if n % 2 == 0:\n        return True\n    return False",
        explanation="Changed assignment operator to comparison operator in if condition.",
        error_type=ErrorType.SYNTAX_ERROR,
        complexity=1,
        patterns=["assignment_in_condition"],
        reasoning_steps=[
            "If statements require comparison operators, not assignment",
            "Single '=' is for assignment, '==' is for comparison",
            "Python doesn't allow assignment in if conditions"
        ],
        root_cause="Assignment operator used instead of comparison in if statement"
    ),
    FewShotExample(
        problem="Calculate area of circle",
        buggy_code="def calculate_area(radius):\n    pi = 3.14\n    area = pi * radius * radius\n    return area\nprint(calculate_area(5)",
        fixed_code="def calculate_area(radius):\n    pi = 3.14\n    area = pi * radius * radius\n    return area\nprint(calculate_area(5))",
        explanation="Added missing closing parenthesis for function call.",
        error_type=ErrorType.SYNTAX_ERROR,
        complexity=1,
        patterns=["missing_parenthesis"],
        reasoning_steps=[
            "Function call requires matching opening and closing parentheses",
            "calculate_area(5) is missing closing parenthesis",
            "Unmatched parentheses cause SyntaxError"
        ],
        root_cause="Missing closing parenthesis on line 5"
    ),
    # Algorithm-specific examples (medium priority)
    FewShotExample(
        problem="Given a string s, find the length of the longest substring without repeating characters",
        buggy_code="def solution():\n    pass",
        fixed_code="def lengthOfLongestSubstring(s):\n    char_set = set()\n    left = 0\n    max_length = 0\n    \n    for right in range(len(s)):\n        while s[right] in char_set:\n            char_set.remove(s[left])\n            left += 1\n        char_set.add(s[right])\n        max_length = max(max_length, right - left + 1)\n    \n    return max_length",
        explanation="Student needs to implement sliding window algorithm to find longest substring without repeating characters. The solution uses two pointers and a set to track unique characters in the current window.",
        error_type=ErrorType.LOGIC_ERROR,
        complexity=3,
        patterns=["incomplete_implementation", "missing_algorithm"],
        reasoning_steps=[
            "Problem asks for longest substring without repeating characters",
            "Student defined empty function with no algorithm implementation", 
            "Sliding window technique is optimal for this substring problem",
            "Use set to track characters, expand window with right pointer, contract with left when duplicates found",
            "Track maximum window size seen so far"
        ],
        root_cause="Missing sliding window algorithm implementation for substring without repeating characters"
    ),
    FewShotExample(
        problem="Find all pairs in array that sum to target value",
        buggy_code="def two_sum(nums, target):\n    for i in range(len(nums)):\n        for j in range(len(nums)):\n            if nums[i] + nums[j] == target:\n                return [i, j]",
        fixed_code="def two_sum(nums, target):\n    for i in range(len(nums)):\n        for j in range(i + 1, len(nums)):\n            if nums[i] + nums[j] == target:\n                return [i, j]",
        explanation="Algorithm was checking same element twice and could return same index twice. Fixed by starting j from i+1 to avoid comparing element with itself.",
        error_type=ErrorType.LOGIC_ERROR,
        complexity=2,
        patterns=["wrong_loop_bounds", "algorithm_logic"],
        reasoning_steps=[
            "Problem asks for two different elements that sum to target",
            "Current algorithm starts j from 0, which includes checking i with itself",
            "This can return [i, i] which violates the requirement for different indices",
            "Fix by starting j from i+1 to only check remaining elements"
        ],
        root_cause="Algorithm allows checking same element with itself - violates problem constraints"
    ),
    FewShotExample(
        problem="Reverse a linked list",
        buggy_code="def reverse_list(head):\n    prev = None\n    current = head\n    while current:\n        next_node = current.next\n        current.next = prev\n        current = next_node\n    return prev",
        fixed_code="def reverse_list(head):\n    prev = None\n    current = head\n    while current:\n        next_node = current.next\n        current.next = prev\n        prev = current\n        current = next_node\n    return prev",
        explanation="Algorithm correctly identified the three-pointer approach but forgot to update 'prev' pointer, causing incorrect reversal.",
        error_type=ErrorType.LOGIC_ERROR,
        complexity=2,
        patterns=["missing_pointer_update", "algorithm_logic"],
        reasoning_steps=[
            "Linked list reversal requires three pointers: prev, current, next",
            "Algorithm correctly saves next node and reverses current.next to prev",
            "But forgot to move prev to current before advancing current",
            "Without updating prev, all nodes point to None instead of previous node"
        ],
        root_cause="Missing pointer update in three-pointer algorithm"
    ),
    FewShotExample(
        problem="Function should sum numbers",
        buggy_code="def add(a, b):\n    return a - b",
        fixed_code="def add(a, b):\n    return a + b",
        explanation="Changed subtraction to addition operator to match function purpose.",
        error_type=ErrorType.LOGIC_ERROR,
        complexity=1,
        patterns=["wrong_operator", "arithmetic_mistake"],
        reasoning_steps=[
            "Function name 'add' suggests it should sum numbers",
            "Current implementation uses subtraction (-) instead",
            "The root cause is wrong arithmetic operator",
            "Solution: Replace '-' with '+' to match intended behavior"
        ],
        root_cause="Wrong arithmetic operator: used subtraction instead of addition"
    ),
    FewShotExample(
        problem="Function should sum numbers", 
        buggy_code="def add(a, b):\n    return a * b",
        fixed_code="def add(a, b):\n    return a + b",
        explanation="Changed multiplication to addition operator to match function purpose.",
        error_type=ErrorType.LOGIC_ERROR,
        complexity=1,
        patterns=["wrong_operator", "arithmetic_mistake"],
        reasoning_steps=[
            "Function name indicates addition operation",
            "Implementation uses multiplication (*) which gives wrong result",
            "Test failures confirm wrong arithmetic operation",
            "Fix: Replace '*' with '+' for correct addition"
        ],
        root_cause="Wrong arithmetic operator: used multiplication instead of addition"
    ),
    FewShotExample(
        problem="Function should sum numbers",
        buggy_code="def add(a, b):\n    return a / b", 
        fixed_code="def add(a, b):\n    return a + b",
        explanation="Changed division to addition operator to match function purpose.",
        error_type=ErrorType.LOGIC_ERROR,
        complexity=1,
        patterns=["wrong_operator", "arithmetic_mistake"],
        reasoning_steps=[
            "Function should perform addition based on name",
            "Current code performs division (/) instead",
            "Division produces quotient, not sum",
            "Solution: Use addition operator (+) instead"
        ],
        root_cause="Wrong arithmetic operator: used division instead of addition"
    ),
    FewShotExample(
        problem="Function returns wrong value",
        buggy_code="def multiply(x, y):\n    return x + y",
        fixed_code="def multiply(x, y):\n    return x * y", 
        explanation="Changed addition to multiplication operator to match function name.",
        error_type=ErrorType.LOGIC_ERROR,
        complexity=1,
        patterns=["wrong_operator", "arithmetic_mistake"],
        reasoning_steps=[
            "Function 'multiply' should perform multiplication",
            "Current implementation adds numbers instead",
            "Addition gives sum, not product",
            "Fix: Use multiplication operator (*) for correct behavior"
        ],
        root_cause="Wrong arithmetic operator: used addition instead of multiplication"
    ),
    FewShotExample(
        problem="Loop index causes out of bounds error",
        buggy_code="def get_items(lst):\n    result = []\n    for i in range(len(lst)):\n        result.append(lst[i+1])\n    return result",
        fixed_code="def get_items(lst):\n    result = []\n    for i in range(len(lst)):\n        result.append(lst[i])\n    return result",
        explanation="Fixed index calculation to prevent out of bounds access.",
        error_type=ErrorType.RUNTIME_ERROR,
        complexity=2,
        patterns=["index_error", "off_by_one"],
        reasoning_steps=[
            "Loop iterates from 0 to len(lst)-1",
            "Accessing lst[i+1] goes beyond list bounds on last iteration", 
            "This causes IndexError when i == len(lst)-1",
            "Solution: Use lst[i] instead of lst[i+1]"
        ],
        root_cause="Off-by-one error: accessing index beyond list bounds"
    ),
    FewShotExample(
        problem="Condition uses assignment instead of comparison",
        buggy_code="def check_value(x):\n    if x = 5:\n        return True\n    return False",
        fixed_code="def check_value(x):\n    if x == 5:\n        return True\n    return False",
        explanation="Changed assignment operator to comparison operator in condition.",
        error_type=ErrorType.SYNTAX_ERROR,
        complexity=1,
        patterns=["assignment_in_condition"],
        reasoning_steps=[
            "Condition statement uses single '=' (assignment)",
            "Python requires '==' for equality comparison",
            "Assignment in conditions causes SyntaxError",
            "Fix: Use '==' for comparing values"
        ],
        root_cause="Syntax error: assignment operator used instead of comparison in if statement"
    ),
    FewShotExample(
        problem="Binary search algorithm has index out of bounds error",
        buggy_code="def binary_search(arr, target):\n    left = 0\n    right = len(arr)\n    while left <= right:\n        mid = (left + right) // 2\n        if arr[mid] == target:\n            return mid\n        elif arr[mid] < target:\n            left = mid + 1\n        else:\n            right = mid - 1\n    return -1",
        fixed_code="def binary_search(arr, target):\n    left = 0\n    right = len(arr) - 1\n    while left <= right:\n        mid = (left + right) // 2\n        if arr[mid] == target:\n            return mid\n        elif arr[mid] < target:\n            left = mid + 1\n        else:\n            right = mid - 1\n    return -1",
        explanation="Fixed off-by-one error in right pointer initialization to prevent index out of bounds.",
        error_type=ErrorType.RUNTIME_ERROR,
        complexity=3,
        patterns=["index_error", "off_by_one", "binary_search"],
        reasoning_steps=[
            "Binary search initializes right = len(arr), but valid indices are 0 to len(arr)-1",
            "When accessing arr[mid] with mid calculated from right = len(arr), we get IndexError",
            "Arrays are 0-indexed, so last valid index is len(arr) - 1", 
            "Solution: Initialize right = len(arr) - 1 for correct bounds",
            "Return -1 should be after the while loop, not inside else block"
        ],
        root_cause="Off-by-one error: right pointer set to len(arr) instead of len(arr) - 1"
    )
]


class DebuggingAgent:
    """Enhanced code fixes using dynamic few-shot learning and Gemini LLM."""
    
    # Class variables for API throttling
    _last_api_call_time = 0
    _min_call_interval = 30.0  # Much longer minimum seconds between API calls for free tier
    
    def __init__(self, llm_provider: str = None):
        """
        Initialize DebuggingAgent with optional LLM provider override.
        
        Args:
            llm_provider: Optional LLM provider to use ("groq", "gemini", "nvidia").
                         If None, uses the config default.
        """
        self.gemini_api_key = settings.gemini_api_key
        self.gemini_model = settings.gemini_model
        self.groq_api_key = settings.groq_api_key
        self.groq_model = settings.groq_model
        self.nvidia_api_key = settings.nvidia_api_key
        self.nvidia_model = settings.nvidia_model
        self.nvidia_base_url = settings.nvidia_base_url
        
        # Use provided LLM provider or fall back to config default
        self.llm_provider = llm_provider if llm_provider else settings.llm_provider
        
        self.examples_database = ENHANCED_FEWSHOT_EXAMPLES
    
    def generate_fix(
        self, 
        code: str, 
        analysis: AnalysisReport, 
        test_cases: List, 
        problem_desc: str = "", 
        attempt: int = 1,
        language: str = "python"
    ) -> FixAttempt:
        """
        Generate enhanced code fix using dynamic few-shot selection.
        
        Constructs intelligent prompt with:
        - Contextually relevant few-shot examples
        - Structured reasoning chains
        - Enhanced analysis context
        - Step-by-step fix guidance
        """
        logger.info(f"Generating enhanced fix (attempt {attempt})")
        
        # Select relevant examples dynamically
        relevant_examples = self._select_relevant_examples(code, analysis)
        
        # Build enhanced prompt with reasoning chains
        prompt = self._build_enhanced_prompt(code, analysis, test_cases, problem_desc, relevant_examples, language)
        
        response_text = self._call_llm(prompt)
        
        # Handle rate limiting fallback responses  
        if response_text in ["Rate limit exceeded - please try again later", 
                           "API temporarily unavailable - please try again later"]:
            logger.warning("API rate limited, using smart fallback system")
            
            # Use smart fallback to provide helpful response
            test_results = getattr(analysis, 'test_results', [])
            fallback_data = self._generate_smart_fallback(code, test_results, analysis.__dict__)
            
            return FixAttempt(
                fixed_code=fallback_data['fixed_code'],
                patch="",  # Could generate a simple diff here if needed
                root_cause=fallback_data['root_cause'],
                reasoning=f"{fallback_data['fix_recommendation']} (Smart fallback - API unavailable)",
                attempt_number=attempt,
                confidence=0.3,  # Low confidence for fallback
                explanation=fallback_data.get('fix_recommendation', '')
            )
        
        # Parse LLM response with enhanced error handling
        try:
            fix_data = self._parse_llm_response_enhanced(response_text, language)
            
            return FixAttempt(
                fixed_code=fix_data.get("fixed_code", ""),
                patch=fix_data.get("patch", ""),
                root_cause=fix_data.get("root_cause", ""),
                reasoning=fix_data.get("reasoning", ""),
                attempt_number=attempt,
                confidence=0.7,  # Good confidence for LLM response
                explanation=fix_data.get("reasoning", ""),
                concept_learned=fix_data.get("concept_learned", "")
            )
        except Exception as e:
            logger.error(f"Failed to parse LLM response: {e}")
            logger.debug(f"Raw response: {response_text}")
            # Return fallback
            return FixAttempt(
                fixed_code=code,
                patch="",
                root_cause="Failed to parse LLM response",
                reasoning=f"Error parsing response: {str(e)}",
                attempt_number=attempt,
                confidence=0.1,  # Very low confidence for error case
                explanation=f"Error parsing response: {str(e)}"
            )
    
    def _select_relevant_examples(self, code: str, analysis: AnalysisReport) -> List[FewShotExample]:
        """Intelligently select most relevant few-shot examples."""
        # Extract detected patterns from enhanced analysis
        detected_patterns = analysis.context.get('detected_patterns', [])
        error_type = analysis.error_type
        
        logger.debug(f"Selecting examples for error type: {error_type.value}, patterns: {detected_patterns}")
        
        # Score examples based on relevance
        scored_examples = []
        for example in self.examples_database:
            score = self._calculate_example_relevance(example, error_type, detected_patterns, code)
            if score > 0:
                scored_examples.append((example, score))
        
        # Sort by score and return top 3
        scored_examples.sort(key=lambda x: x[1], reverse=True)
        selected = [example for example, _ in scored_examples[:3]]
        
        # Ensure we have at least 1 example (fallback to error type match)
        if not selected:
            fallback_examples = [ex for ex in self.examples_database if ex.error_type == error_type]
            selected = fallback_examples[:2] if fallback_examples else self.examples_database[:2]
        
        logger.info(f"Selected {len(selected)} relevant examples")
        return selected
    
    def _calculate_example_relevance(self, example: FewShotExample, error_type: ErrorType, 
                                   detected_patterns: List[str], code: str) -> float:
        """Calculate relevance score for a few-shot example."""
        score = 0.0
        
        # Error type match (high weight)
        if example.error_type == error_type:
            score += 1.0
        
        # Pattern overlap (medium weight)
        pattern_overlap = set(example.patterns) & set(detected_patterns)
        score += len(pattern_overlap) * 0.6
        
        # Code structure similarity (low weight)
        if self._has_similar_structure(example.buggy_code, code):
            score += 0.3
        
        # Function name similarity (low weight)  
        if self._has_similar_function_names(example.buggy_code, code):
            score += 0.2
        
        return score
    
    def _has_similar_structure(self, example_code: str, target_code: str) -> bool:
        """Check if codes have similar structure."""
        # Simple heuristic: similar number of lines and basic patterns
        example_lines = len(example_code.split('\n'))
        target_lines = len(target_code.split('\n'))
        
        # Similar line count (within 50%)
        line_similarity = abs(example_lines - target_lines) <= max(2, min(example_lines, target_lines) * 0.5)
        
        # Check for common structural elements
        common_elements = ['def ', 'return ', 'if ', 'for ', 'while ']
        example_elements = sum(1 for elem in common_elements if elem in example_code)
        target_elements = sum(1 for elem in common_elements if elem in target_code)
        
        structure_similarity = abs(example_elements - target_elements) <= 1
        
        return line_similarity and structure_similarity
    
    def _has_similar_function_names(self, example_code: str, target_code: str) -> bool:
        """Check if function names suggest similar purpose."""
        # Extract function names
        example_funcs = re.findall(r'def\s+(\w+)\s*\(', example_code)
        target_funcs = re.findall(r'def\s+(\w+)\s*\(', target_code)
        
        if not example_funcs or not target_funcs:
            return False
        
        # Simple similarity check (same name or semantic similarity)
        semantic_groups = [
            {'add', 'sum', 'plus'},
            {'multiply', 'mult', 'times'},
            {'subtract', 'sub', 'minus'},
            {'divide', 'div'}
        ]
        
        for ex_func in example_funcs:
            for target_func in target_funcs:
                if ex_func == target_func:
                    return True
                
                # Check semantic similarity
                for group in semantic_groups:
                    if ex_func.lower() in group and target_func.lower() in group:
                        return True
        
        return False
    
    def _build_enhanced_prompt(self, code: str, analysis: AnalysisReport, test_cases: List, 
                             problem_desc: str, relevant_examples: List[FewShotExample], language: str = "python") -> str:
        """Build enhanced prompt with reasoning chains and contextual examples."""
        
        # Determine language-specific code block markers and syntax patterns
        language_info = self._get_language_info(language)
        
        # Build examples section with reasoning chains
        examples_section = ""
        for i, example in enumerate(relevant_examples, 1):
            reasoning_chain = "\n".join([f"   {j+1}. {step}" for j, step in enumerate(example.reasoning_steps)])
            
            examples_section += f"""
Example {i} - {example.error_type.value}:
Problem: {example.problem}

Buggy Code:
```{language_info['marker']}
{example.buggy_code}
```

Step-by-step Analysis:
{reasoning_chain}

Root Cause: {example.root_cause}

Fixed Code:
```{language_info['marker']}  
{example.fixed_code}
```

Explanation: {example.explanation}
---"""

        # Extract enhanced context from analysis
        detected_patterns = analysis.context.get('detected_patterns', [])
        pattern_descriptions = analysis.context.get('pattern_descriptions', [])
        complexity_info = f"Complexity Score: {analysis.context.get('complexity_score', 'Unknown')}"
        
        # Detect if code uses input() — add special guidance so the LLM keeps
        # stdin-based I/O intact instead of refactoring it away.
        import re as _re
        if _re.search(r'\binput\s*\(', code):
            stdin_note = """
📌 STDIN / input() NOTE:
This code reads data via input() (stdin).  The testing environment pipes test
case data into stdin automatically, so input() WILL work.  You MUST keep
input() calls in the fixed code.  Do NOT replace input() with function
parameters, hardcoded values, or sys.argv.  Only fix actual bugs in the logic.
"""
        else:
            stdin_note = ""
        
        # Build comprehensive prompt
        prompt = f"""You are an expert {language_info['name']} code debugging assistant. Your job is to identify and fix code errors with clear, direct explanations.

🎯 ERROR DETECTION PRIORITY (check in this order):
1. SYNTAX ERRORS: {', '.join(language_info['syntax_examples'])}
2. RUNTIME ERRORS: {', '.join(language_info['common_errors'][:2])}
3. LOGIC ERRORS: Wrong operators, incorrect algorithm implementation
4. ALGORITHM ISSUES: Missing or incomplete algorithm implementation

🎯 STUDENT'S PROBLEM CONTEXT:
{problem_desc}

{examples_section}

📋 CURRENT DEBUGGING CASE:

Problem Requirements: {problem_desc}
Error Classification: {analysis.error_type.value}
{complexity_info}

Code Issues Detected: {', '.join(detected_patterns) if detected_patterns else 'None'}
Specific Problems: {'; '.join(pattern_descriptions) if pattern_descriptions else 'Code error analysis needed'}

Failing Tests: {', '.join(analysis.failing_tests)}
Error Messages: {analysis.error_messages}

Student's {language_info['name']} Code to Debug:
```{language_info['marker']}
{code}
```

Test Cases That Must Pass:
{json.dumps([{"name": t.name, "input": t.input, "expected": t.expected_output} for t in test_cases], indent=2)}

🎯 DEBUGGING INSTRUCTIONS FOR {language_info['name'].upper()}:
- FIRST: Check for {language_info['name']} syntax errors ({', '.join(language_info['syntax_examples'][:3])})
- THEN: Check for {language_info['name']} runtime issues ({', '.join(language_info['common_errors'][:2])})
- FINALLY: Check algorithm logic if no syntax/runtime errors found
- Provide SIMPLE, DIRECT error identification
- Give SPECIFIC, ACTIONABLE fix instructions

⚠️ CRITICAL ALGORITHM-SPECIFIC RULES:
{self._get_algorithm_specific_guidance(code, problem_desc)}
{stdin_note}
🔧 COMMON FIXES FOR ALGORITHM PROBLEMS:
- Stack/Queue problems: Return True/False for validation (not integers)
- Binary Search: Use "right = mid - 1" when target not found (prevents infinite loops)
- DP problems: Return the tracked maximum/optimal value, not intermediate calculations
- Loop issues: Ensure return statements are OUTSIDE loops unless early exit is intended

REQUIRED JSON RESPONSE:
{{
    "root_cause": "Clear identification of the root cause in 2-3 sentences. Explain what the error is, where it occurs in the code, and why it causes incorrect behavior or failure.",
    "fix_recommendation": "Detailed step-by-step fix recommendation in 2-4 sentences. Explain exactly what needs to change in the code and why the fix works.",
    "fixed_code": "Complete corrected {language_info['name']} code with PROPER LINE BREAKS and INDENTATION - NO markdown markers",
    "reasoning": "Detailed explanation (3-5 sentences) of what was wrong, how the fix addresses it, and why the corrected approach is better. Include any relevant language-specific considerations or edge cases the student should be aware of.",
    "concept_learned": "Educational takeaway in 2-3 sentences. Explain the programming concept behind this bug, why it is a common mistake, and a general principle students can apply to avoid similar bugs in the future."
}}

CRITICAL REQUIREMENTS:
- 'root_cause' must clearly identify the bug location and explain why it fails
- 'fix_recommendation' must be SPECIFIC, ACTIONABLE, and explain the reasoning  
- 'fixed_code' must contain COMPLETE {language_info['name']} code with PROPER FORMATTING
- 'fixed_code' must have CORRECT LINE BREAKS between statements
- 'fixed_code' must have PROPER INDENTATION (4 spaces for Python)
- 'fixed_code' output must EXACTLY match the expected test output — do NOT add extra print statements or output beyond what the tests expect
- For C code: match the EXACT numeric format of expected output. If expected shows "6.0", use printf("%.1f", val). If expected shows "6", use printf("%d", (int)val). If expected shows "6.00", use printf("%.2f", val). Do NOT use bare %f (it prints 6 decimal places).
- For C++ code: match the EXACT numeric format of expected output. If expected shows "6.0", use cout << fixed << setprecision(1) << val. If expected shows "6", cast to int or use cout << (int)val. IMPORTANT: You MUST add #include <iomanip> at the top of the file whenever you use setprecision or fixed. Missing this include causes a compilation error.
- For Java code: ensure System.out.println() outputs ONLY the raw expected value with NO labels, prefixes, or extra text. If the expected output is "36", use System.out.println(result) — NOT System.out.println("Sum:" + result) or System.out.println("Result: " + result). Remove ANY string concatenation that adds text around the computed value. The output must be the bare value and nothing else.
- CRITICAL FOR ALL LANGUAGES — NO INPUT PROMPTS: The testing environment pipes data via stdin automatically. Any prompt text written to stdout WILL pollute the output and cause test failures.
  * Python: use bare input() with NO arguments — NEVER input("Enter a string: ") or input("Enter n: ")
  * C: do NOT use printf() before scanf() to show prompts — just call scanf() directly
  * C++: do NOT use cout << "Enter..." before cin >> — just read with cin directly
  * Java: do NOT use System.out.print("Enter...") before Scanner reads — just read directly
- Return ONLY the fixed function(s)/class(es) and necessary imports. Do NOT append test code, main blocks, example calls, test case arrays, or driver code at the bottom of the fixed code.
- If the code has lines that produce output NOT required by the tests, REMOVE those lines entirely
- Do NOT add any comments to the fixed code — no inline comments, no explanatory comments, no "// fixed" or "# corrected" or "/* changed */" annotations. Return clean, comment-free code only.
- Focus on the MOST OBVIOUS error first, not complex algorithm analysis

EXAMPLE OF PROPER 'fixed_code' FORMAT:
```
"fixed_code": "def example():\\n    x = 1\\n    if x > 0:\\n        return True\\n    return False"
```

CRITICAL: In the JSON 'fixed_code' value, every line break MUST be represented as the
two-character escape sequence \\n (backslash-n).  Do NOT use literal newlines inside
the JSON string — that produces invalid JSON.  This applies to ALL languages
(Python, C, C++, Java).  Example for C:
```
"fixed_code": "#include <stdio.h>\\nint main() {{\\n    printf(\\"Hello\\\\n\\");\\n    return 0;\\n}}"
```

CRITICAL: For algorithms that use loops:
- Return statements should typically be OUTSIDE the loop (at function level)
- Only return INSIDE loops for early termination/found conditions
- Example: max_sum calculation should return AFTER the for loop ends

Remember: Provide thorough, educational explanations that help students understand the underlying concepts. The goal is learning, so be detailed and clear in your reasoning."""

        return prompt
    
    def _get_algorithm_specific_guidance(self, code: str, problem_desc: str) -> str:
        """Get algorithm-specific debugging guidance based on code patterns."""
        guidance = []
        
        # Stack-based algorithm guidance
        if 'stack' in code.lower() and any(keyword in problem_desc.lower() for keyword in ['parentheses', 'valid', 'bracket']):
            guidance.append("- STACK VALIDATION: Return boolean (True/False), not stack length")
            guidance.append("- RETURN PLACEMENT: Put 'return not len(stack)' AFTER the loop, not inside else block")
        
        # Binary search guidance
        if 'binary_search' in code.lower() or ('left' in code and 'right' in code and 'mid' in code):
            guidance.append("- BINARY SEARCH: Use 'right = mid - 1' when target > arr[mid]")
            guidance.append("- LOOP BOUNDS: Ensure 'left <= right' to prevent infinite loops")
        
        # Dynamic programming guidance
        if any(keyword in problem_desc.lower() for keyword in ['maximum', 'subarray', 'kadane']):
            guidance.append("- DP PROBLEMS: Return the tracked maximum (max_sum), not current calculation")
            guidance.append("- VARIABLE TRACKING: Keep separate variables for current vs optimal values")
            guidance.append("- RETURN PLACEMENT: Put 'return max_sum' AFTER the for loop, not inside it")
            guidance.append("- LOOP STRUCTURE: The for loop should only update variables, return comes after")
        
        # General loop guidance
        if 'for ' in code and 'return' in code:
            guidance.append("- LOOP RETURNS: Ensure return statements are at correct indentation level")
            guidance.append("- LOGIC FLOW: Check if returns should be inside or outside the loop")
        
        return '\n'.join(guidance) if guidance else "- General algorithm debugging applies"
    
    def _get_language_info(self, language: str) -> dict:
        """Get language-specific information for prompting."""
        language = language.lower()
        
        language_configs = {
            "python": {
                "marker": "python",
                "name": "Python",
                "syntax_examples": ["Missing colon after function definition", "Indentation error", "Missing parentheses"],
                "common_errors": ["SyntaxError", "IndentationError", "NameError"],
                "file_ext": ".py"
            },
            "c": {
                "marker": "c",
                "name": "C",
                "syntax_examples": ["Missing semicolon", "Missing brace", "Undeclared variable"],
                "common_errors": ["compilation error", "segmentation fault", "undefined reference"],
                "file_ext": ".c"
            },
            "cpp": {
                "marker": "cpp",
                "name": "C++",
                "syntax_examples": ["Missing semicolon", "Missing namespace", "Template error"],
                "common_errors": ["compilation error", "segmentation fault", "linker error"],
                "file_ext": ".cpp"
            },
            "java": {
                "marker": "java",
                "name": "Java",
                "syntax_examples": ["Missing semicolon", "Class not found", "Method not declared"],
                "common_errors": ["CompileTimeError", "RuntimeException", "ClassNotFoundException"],
                "file_ext": ".java"
            }
        }
        
        return language_configs.get(language, language_configs["python"])
    
    def _parse_llm_response_enhanced(self, response_text: str, language: str = "python") -> dict:
        """Enhanced LLM response parsing with multiple robust strategies."""
        import re
        
        # Debug: Log raw response
        logger.debug(f"Raw LLM response (first 500 chars): {response_text[:500]}")
        
        # Strategy 1: Extract from ```json...``` code fence  
        if "```json" in response_text:
            start = response_text.find("```json") + 7
            end = response_text.find("```", start)
            if end > start:
                json_str = response_text[start:end].strip()
                try:
                    logger.debug(f"Attempting to parse JSON from code fence: {json_str[:200]}")
                    return json.loads(json_str)
                except json.JSONDecodeError as e:
                    logger.warning(f"JSON decode failed in code fence: {e}")
        
        # Strategy 2: Enhanced JSON object detection with bracket matching
        json_candidates = self._extract_json_candidates(response_text)
        
        for candidate in json_candidates:
            try:
                logger.debug(f"Attempting to parse JSON candidate: {candidate[:200]}")
                data = json.loads(candidate)
                
                # Validate required fields
                if "fixed_code" in data:
                    return self._normalize_response_data(data, language)
                    
            except json.JSONDecodeError as e:
                logger.debug(f"JSON decode failed for candidate: {e}")
                continue
        
        # Strategy 3: Extract code from markdown blocks
        logger.warning("JSON parsing failed, attempting fallback extraction")
        fixed_code = self._extract_code_from_markdown(response_text)
        logger.debug(f"Extracted code from markdown: {fixed_code[:100] if fixed_code else 'None'}")
        
        return {
            "fixed_code": fixed_code if fixed_code else "# Failed to extract fixed code",
            "reasoning": "Response parsing failed, manual review needed",
            "root_cause": "Could not parse LLM response",
            "patch": ""
        }
    
    def _extract_json_candidates(self, text: str) -> List[str]:
        """Extract potential JSON objects using multiple strategies."""
        import re
        candidates = []
        
        # Strategy 1: Bracket counting for nested JSON
        candidates.extend(self._extract_json_by_brackets(text))
        
        # Strategy 2: Improved regex patterns  
        candidates.extend(self._extract_json_by_patterns(text))
        
        # Strategy 3: Fuzzy JSON extraction (look for key markers)
        candidates.extend(self._extract_json_fuzzy(text))
        
        # Remove duplicates while preserving order
        seen = set()
        unique_candidates = []
        for candidate in candidates:
            # Use hash of candidate string instead of the candidate itself
            candidate_hash = hash(candidate)
            if candidate_hash not in seen:
                seen.add(candidate_hash)
                unique_candidates.append(candidate)
                
        return unique_candidates
    
    def _extract_json_by_brackets(self, text: str) -> List[str]:
        """Extract JSON using bracket counting to handle nested structures."""
        candidates = []
        
        for i, char in enumerate(text):
            if char == '{':
                bracket_count = 1
                start = i
                
                for j in range(i + 1, len(text)):
                    if text[j] == '{':
                        bracket_count += 1
                    elif text[j] == '}':
                        bracket_count -= 1
                        
                    if bracket_count == 0:
                        candidate = text[start:j+1]
                        # Clean up the JSON string
                        candidate = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', candidate)
                        candidates.append(candidate)
                        break
                        
        return candidates
    
    def _extract_json_by_patterns(self, text: str) -> List[str]:
        """Extract JSON using improved regex patterns."""
        import re
        candidates = []
        
        # Pattern 1: Simple JSON object
        pattern1 = r'\{[^{}]*\}'
        matches1 = re.findall(pattern1, text, re.DOTALL)
        candidates.extend(matches1)
        
        # Pattern 2: JSON with one level of nesting
        pattern2 = r'\{[^{}]*\{[^{}]*\}[^{}]*\}'
        matches2 = re.findall(pattern2, text, re.DOTALL)
        candidates.extend(matches2)
        
        # Pattern 3: Look for JSON starting with expected keys
        pattern3 = r'\{\s*["\'](?:root_cause|fixed_code|reasoning)["\'].*?\}(?=\s*(?:\n|$|[^}]))'
        matches3 = re.findall(pattern3, text, re.DOTALL | re.IGNORECASE)
        candidates.extend(matches3)
        
        return candidates
    
    def _extract_json_fuzzy(self, text: str) -> List[str]:
        """Fuzzy JSON extraction by looking for key markers."""
        import re
        candidates = []
        
        # Look for lines with our expected keys
        required_keys = ["root_cause", "fixed_code", "reasoning", "fix_recommendation"]
        
        # Find potential JSON start/end markers
        lines = text.split('\n')
        json_start = -1
        json_end = -1
        found_keys = set()
        
        for i, line in enumerate(lines):
            # Check for JSON start
            if '{' in line and json_start == -1:
                json_start = i
            
            # Check for our keys
            for key in required_keys:
                if f'"{key}"' in line or f"'{key}'" in line:
                    found_keys.add(key)
            
            # Check for JSON end
            if '}' in line and json_start != -1 and len(found_keys) >= 2:
                json_end = i
                break
        
        if json_start != -1 and json_end != -1:
            potential_json = '\n'.join(lines[json_start:json_end+1])
            candidates.append(potential_json)
        
        return candidates
    
    def _normalize_response_data(self, data: dict, language: str = "python") -> dict:
        """Normalize and validate response data structure."""
        normalized = {
            "fixed_code": data.get("fixed_code", ""),
            "reasoning": data.get("reasoning", ""),
            "root_cause": data.get("root_cause", ""), 
            "patch": data.get("patch", "")
        }
        
        # Aggressively clean markdown artifacts and comments from fixed_code
        fixed_code = normalized["fixed_code"]
        if fixed_code:
            fixed_code = self._clean_code_output(fixed_code, language)
            normalized["fixed_code"] = fixed_code
        
        # Handle nested analysis structure
        if "step_by_step_analysis" in data:
            analysis = data["step_by_step_analysis"]
            normalized["root_cause"] = analysis.get("root_cause", normalized["root_cause"])
            normalized["reasoning"] = f"{analysis.get('fix_strategy', '')} - {normalized['reasoning']}".strip(' -')
        
        return normalized
    
    def _clean_code_output(self, code: str, language: str = "python") -> str:
        """Clean and format code output using language-aware cleaning."""
        try:
            # Trust-first approach - no special case handling needed
            # Let the LLM generate proper code and trust its output
            
            # First format the code to add proper newlines
            formatted_code = self._format_code_structure(code, language)
            
            # Then use language-aware code cleaning
            cleaned = self._basic_clean_code_output(formatted_code, language)
            
            # Post-process: auto-fix missing #include <iomanip> for C++
            if language in ('cpp', 'c++') and cleaned:
                if ('setprecision' in cleaned or 'fixed' in cleaned) and '<iomanip>' not in cleaned:
                    # Add #include <iomanip> after the last existing #include
                    lines = cleaned.split('\n')
                    last_include_idx = -1
                    for i, line in enumerate(lines):
                        if line.strip().startswith('#include'):
                            last_include_idx = i
                    if last_include_idx >= 0:
                        lines.insert(last_include_idx + 1, '#include <iomanip>')
                    else:
                        lines.insert(0, '#include <iomanip>')
                    cleaned = '\n'.join(lines)
            
            return cleaned
        except ImportError:
            # Fallback to simple cleaning if formatter not available
            return self._basic_clean_code_output(code, language)
    
    def _format_code_structure(self, code: str, language: str) -> str:
        """Add proper newlines and formatting to flattened code.
        
        For compiled languages (C/C++/Java), we protect string literal contents
        so that escape sequences like \\n inside printf("...\\n") are preserved.
        For Python, we unescape and apply minimal cleanup as before.
        """
        if not code:
            return code
        
        lang = language.lower() if language else 'python'
        
        # --- Compiled languages: trust LLM output, protect string literals ---
        if lang in ('c', 'cpp', 'c++', 'java', 'javascript'):
            # If code already has proper newlines (multi-line), return as-is.
            # The LLM almost always returns properly formatted code in JSON,
            # so there is nothing to unescape or reformat.
            lines = code.split('\n')
            if len(lines) > 2:
                return code
            
            # Edge case: code arrived as a single long line (from JSON extraction).
            # Smart-unescape structural \\n while keeping string-literal \\n intact.
            result = self._smart_unescape_compiled(code)
            
            # If still on one line after unescaping (LLM returned spaces instead of \\n),
            # attempt basic structural splitting so the code at least compiles.
            if '\n' not in result or len(result.split('\n')) <= 2:
                result = self._emergency_split_compiled(result, lang)
            
            return result
        
        # --- Python: unescape then minimal cleanup ---
        code = code.replace('\\n', '\n')
        code = code.replace('\\t', '\t')
        code = code.replace('\\"', '"')
        
        if lang == 'python':
            # Check if any line has flattened statements (multiple statements on one line)
            # Key signal: 4+ consecutive spaces between non-space characters within a line
            # (this never occurs in properly formatted Python)
            # Also detect glued calls like ")process_data()"
            import re as _re
            has_flattened = any(
                # 4+ spaces between non-space chars within the line content (not leading indent)
                _re.search(r'(?<=\S)    +(?=\S)', line.lstrip())
                or
                # Concatenated statements: closing bracket immediately followed by identifier+paren
                _re.search(r'[)\]]\s*[a-z_]\w*\(', line.lstrip()[1:] if len(line.strip()) > 1 else '')
                for line in code.split('\n')
                if len(line.strip()) > 0
            )
            if has_flattened:
                code = self._emergency_split_python(code)
            
            return self._minimal_python_cleanup(code)
        
        # Fallback for any other language
        return code
    
    def _smart_unescape_compiled(self, code: str) -> str:
        """Unescape JSON escape sequences while protecting string literal contents.
        
        For compiled languages, \\n inside string literals (e.g. printf("Sum: %d\\n", x))
        must remain as literal backslash-n, while \\n between statements should become
        real newlines to restore code structure.
        """
        import re
        
        # 1. Find and protect all string literals (double- and single-quoted)
        #    Regex handles escaped quotes inside strings: "hello \"world\" \\n"
        string_pattern = r'"(?:[^"\\]|\\.)*"' + r"|" + r"'(?:[^'\\]|\\.)*'"
        placeholders = []
        
        def _protect(match):
            placeholders.append(match.group(0))
            return f'__STRLIT_{len(placeholders) - 1}__'
        
        protected = re.sub(string_pattern, _protect, code)
        
        # 2. Unescape structural escape sequences (outside string literals)
        protected = protected.replace('\\n', '\n')
        protected = protected.replace('\\t', '\t')
        protected = protected.replace('\\"', '"')
        
        # 3. Restore original string literals with their escape sequences intact
        for i, original in enumerate(placeholders):
            protected = protected.replace(f'__STRLIT_{i}__', original)
        
        return protected
    
    def _emergency_split_compiled(self, code: str, language: str) -> str:
        """Last-resort structural splitting for single-line compiled code.
        
        When the LLM returns C/C++/Java code on a single line with spaces
        instead of newlines, try to insert newlines at safe structural points
        while protecting string literal contents.
        """
        import re
        
        # Protect string literals first
        string_pattern = r'"(?:[^"\\]|\\.)*"' + r"|" + r"'(?:[^'\\]|\\.)*'"
        placeholders = []
        
        def _protect(match):
            placeholders.append(match.group(0))
            return f'__STRLIT_{len(placeholders) - 1}__'
        
        protected = re.sub(string_pattern, _protect, code)
        
        # Insert newlines at safe structural boundaries (outside strings)
        # After #include directives
        protected = re.sub(r'(#include\s*[<"][^>"]+[>"])\s+', r'\1\n', protected)
        # After using namespace ...;
        protected = re.sub(r'(using\s+namespace\s+\w+;)\s+', r'\1\n', protected)
        # After opening brace followed by non-brace
        protected = re.sub(r'{\s+', '{\n', protected)
        # Before closing brace
        protected = re.sub(r'\s+}', '\n}', protected)
        # After semicolon followed by a keyword or type (not inside for-loop parens)
        # Only split at "safe" points: after ; when followed by int/char/float/double/return/if/for/while/printf/scanf/cout/cin
        protected = re.sub(
            r';\s+(?=(int|char|void|float|double|return|if|for|while|printf|scanf|cout|cin|#|__STRLIT))',
            ';\n', protected
        )
        
        # Restore string literals
        for i, original in enumerate(placeholders):
            protected = protected.replace(f'__STRLIT_{i}__', original)
        
        return protected
    
    def _emergency_split_python(self, code: str) -> str:
        """Last-resort structural splitting for flattened Python code.
        
        When the LLM returns Python code with function bodies on a single line
        (spaces instead of newlines), split at boundaries where 4+ consecutive
        spaces appear between non-space characters (which never occurs in
        properly formatted Python). Also handles glued calls like ")func(".
        
        Uses a simple indent-tracking approach: after a line ending with ':',
        increase indent by 4. This guarantees syntactically valid Python even
        though the indentation may not be semantically perfect. The retry loop
        can then fix semantic issues since the code is at least parseable.
        """
        import re
        
        # Protect string literals globally first
        string_pattern = r'"""[\s\S]*?"""' + r"|" + r"'''[\s\S]*?'''" + r"|" + r'"(?:[^"\\]|\\.)*"' + r"|" + r"'(?:[^'\\]|\\.)*'"
        placeholders = []
        
        def _protect(match):
            placeholders.append(match.group(0))
            return f'__PYSTRLIT_{len(placeholders) - 1}__'
        
        protected_code = re.sub(string_pattern, _protect, code)
        
        lines = protected_code.split('\n')
        result_lines = []
        
        for line in lines:
            stripped = line.lstrip()
            leading_spaces = len(line) - len(stripped)
            base_indent = ' ' * leading_spaces
            
            if not stripped:
                result_lines.append(line)
                continue
            
            # Check: does the content have 4+ consecutive spaces between non-space chars?
            has_mid_spaces = bool(re.search(r'(?<=\S)    +(?=\S)', stripped))
            
            # Also check for glued calls: )identifier( or ]identifier(
            has_glued = bool(re.search(r'[)\]]\s*[a-z_]\w*\(', stripped[1:] if len(stripped) > 1 else ''))
            
            if not (has_mid_spaces or has_glued):
                result_lines.append(line)
                continue
            
            # Split on 4+ spaces between non-space characters
            parts = re.split(r'(?<=\S)    +(?=\S)', stripped)
            
            # Also split glued calls within each part
            new_parts = []
            for part in parts:
                sub = re.sub(r'([)\]])\s*([a-z_]\w*\()', r'\1\n\2', part)
                new_parts.extend(sub.split('\n'))
            parts = new_parts
            
            if len(parts) <= 1:
                result_lines.append(line)
                continue
            
            # Use indent tracking: after a ':' line, indent +4
            # This guarantees valid Python syntax
            current_indent = leading_spaces
            
            for i, part in enumerate(parts):
                part = part.rstrip()
                if not part:
                    continue
                
                is_top_level = any(part.startswith(kw) for kw in ['def ', 'class ', 'import ', 'from '])
                
                if is_top_level and leading_spaces == 0 and i > 0:
                    # Top-level declarations go to column 0
                    current_indent = 0
                    result_lines.append(part)
                else:
                    result_lines.append(' ' * current_indent + part)
                
                # If this line ends with ':', increase indent for next line
                if part.rstrip().endswith(':'):
                    current_indent += 4
        
        result = '\n'.join(result_lines)
        
        # Restore string literals
        for i, original in enumerate(placeholders):
            result = result.replace(f'__PYSTRLIT_{i}__', original)
        
        return result
    
    def _minimal_python_cleanup(self, code: str) -> str:
        """
        Trust-first minimal cleanup for Python code.
        Only removes markdown artifacts and validates syntax - preserves LLM formatting.
        """
        if not code:
            return code
            
        # Step 1: Remove only markdown artifacts (preserve all code structure)
        import re
        
        # Remove markdown code fences
        code = re.sub(r'^```[a-z]*\s*\n?', '', code, flags=re.MULTILINE)
        code = re.sub(r'^```\s*\n?', '', code, flags=re.MULTILINE) 
        code = re.sub(r'\n```\s*$', '', code)
        code = re.sub(r'```', '', code)
        
        # Remove inline markdown formatting (but preserve code structure)
        code = re.sub(r'`([^`]+)`', r'\1', code)  # Remove backticks
        
        # Clean up only excessive whitespace (preserve intentional spacing)
        code = re.sub(r'\n\s*\n\s*\n+', '\n\n', code)  # Multiple blank lines → double
        code = code.strip()
        
        # Step 2: Syntax validation using Python AST parser
        if self._validate_python_syntax(code):
            return code
        else:
            # If syntax is invalid, try minimal fixes
            return self._attempt_minimal_syntax_fixes(code)
    
    def _validate_python_syntax(self, code: str) -> bool:
        """Validate Python syntax using AST parser - the proper way."""
        try:
            import ast
            ast.parse(code)
            return True
        except SyntaxError as e:
            print(f"Syntax validation failed: {e}")
            return False
        except Exception:
            return False
    
    def _attempt_minimal_syntax_fixes(self, code: str) -> str:
        """
        Only attempt minimal fixes if syntax validation fails.
        Only unescape JSON artifacts — do NOT apply structural regex changes
        that can corrupt default params, kwargs, f-strings, etc.
        """
        import re
        
        # Only safe fixes: JSON escape artifacts from LLM responses
        fixes = [
            (r'\\n', '\n'),
            (r'\\"', '"'),
            (r"\\'", "'"),
        ]
        
        for pattern, replacement in fixes:
            code = re.sub(pattern, replacement, code)
            
            # Test if this fix resolved the syntax issue
            if self._validate_python_syntax(code):
                return code
        
        # If none of the minimal fixes work, return as-is
        # Better to show the user the original than corrupt it further
        return code
    
    def _basic_clean_code_output(self, code: str, language: str = "python") -> str:
        """Fallback basic code cleaning with language awareness."""
        import re
        
        # Remove all markdown code fences
        code = re.sub(r'^```[a-z]*\s*\n?', '', code, flags=re.MULTILINE)
        code = re.sub(r'^```\s*\n?', '', code, flags=re.MULTILINE)
        code = re.sub(r'\n```\s*$', '', code)
        code = re.sub(r'```', '', code)
        
        # Remove inline markdown artifacts
        code = re.sub(r'`([^`]+)`', r'\1', code)  # Remove backticks around code
        # NOTE: Do NOT remove bold (**) or italic (*) markdown — those regexes
        # corrupt Python *args, **kwargs and C pointer declarations.
        
        # Split into lines for processing
        lines = code.split('\n')
        cleaned_lines = []
        
        for line in lines:
            line = line.rstrip()
            
            # Preserve blank lines — they are part of code structure
            if not line:
                cleaned_lines.append(line)
                continue
                
            # Language-aware comment handling — strip full-line comments
            # that are LLM-added explanations, but preserve valid code constructs.
            is_comment_line = False
            stripped = line.lstrip()
            
            if language.lower() in ['c', 'cpp', 'c++']:
                # Preserve preprocessor directives (#include, #define, #pragma, etc.)
                if stripped.startswith('#'):
                    cleaned_lines.append(line)
                    continue
                # Full-line // comments are LLM explanations — strip them
                if stripped.startswith('//'):
                    is_comment_line = True
            elif language.lower() == 'java':
                # Full-line // comments are LLM explanations — strip them
                if stripped.startswith('//'):
                    is_comment_line = True
            elif language.lower() == 'python':
                # Preserve shebangs and type annotations
                if stripped.startswith('#!') or stripped.startswith('# type:'):
                    cleaned_lines.append(line)
                    continue
                # Full-line # comments are LLM explanations — strip them
                if stripped.startswith('#'):
                    is_comment_line = True
            
            # Skip comment lines
            if is_comment_line:
                continue
                
            # Remove inline comments but preserve string literals with comment chars
            cleaned_line = self._remove_inline_comments(line, language)
            
            # Skip lines that became empty after comment removal
            if not cleaned_line:
                continue
                
            cleaned_lines.append(cleaned_line)
        
        # Rejoin and clean up whitespace
        cleaned_code = '\n'.join(cleaned_lines)
        
        # Remove excessive blank lines
        cleaned_code = re.sub(r'\n\s*\n\s*\n', '\n\n', cleaned_code)
        cleaned_code = cleaned_code.strip()
        
        return cleaned_code
    
    def _remove_inline_comments(self, line: str, language: str) -> str:
        """Remove inline comments based on language while preserving string literals."""
        if language.lower() in ['c', 'cpp', 'c++']:
            # For C/C++, look for // comments
            if '//' in line and not self._is_comment_chars_in_string(line, '//'):
                line = self._strip_inline_comment(line, '//')
        elif language.lower() in ['python']:
            # For Python, look for # comments
            if '#' in line and not self._is_hash_in_string(line):
                line = self._strip_inline_comment(line, '#')
        elif language.lower() in ['java', 'javascript', 'js']:
            # For Java/JavaScript, look for // comments
            if '//' in line and not self._is_comment_chars_in_string(line, '//'):
                line = self._strip_inline_comment(line, '//')
        
        return line.rstrip()  # Only remove trailing whitespace, preserve indentation
    
    def _is_comment_chars_in_string(self, line: str, comment_chars: str) -> bool:
        """Check if all comment characters in the line are within string literals."""
        if comment_chars not in line:
            return False
            
        in_string = False
        quote_char = None
        
        for i, char in enumerate(line):
            if char in ['"', "'"] and (i == 0 or line[i-1] != '\\'):
                if not in_string:
                    in_string = True
                    quote_char = char
                elif char == quote_char:
                    in_string = False
                    quote_char = None
            elif line[i:i+len(comment_chars)] == comment_chars and not in_string:
                return False  # Found comment chars outside of string
                
        return True  # All comment characters are in strings
    
    def _strip_inline_comment(self, line: str, comment_chars: str) -> str:
        """Strip inline comments while preserving string literals."""
        in_string = False
        quote_char = None
        
        for i, char in enumerate(line):
            if char in ['"', "'"] and (i == 0 or line[i-1] != '\\'):
                if not in_string:
                    in_string = True
                    quote_char = char
                elif char == quote_char:
                    in_string = False
                    quote_char = None
            elif line[i:i+len(comment_chars)] == comment_chars and not in_string:
                return line[:i].strip()
                
        return line
    
    def _is_hash_in_string(self, line: str) -> bool:
        """Check if all # characters in the line are within string literals."""
        if '#' not in line:
            return False
            
        in_string = False
        quote_char = None
        
        for i, char in enumerate(line):
            if char in ['"', "'"] and (i == 0 or line[i-1] != '\\'):
                if not in_string:
                    in_string = True
                    quote_char = char
                elif char == quote_char:
                    in_string = False
                    quote_char = None
            elif char == '#' and not in_string:
                return False  # Found # outside of string
                
        return True  # All # characters are in strings
    
    
    def _extract_code_from_markdown(self, text: str) -> str:
        """Extract code from markdown code blocks as fallback with enhanced detection."""
        import re
        
        # Strategy 1: Look for language-specific code blocks
        for lang in ['c', 'cpp', 'python', 'java', 'javascript', 'js']:
            pattern = rf'```{lang}\s*\n(.*?)\n```'
            matches = re.findall(pattern, text, re.DOTALL | re.IGNORECASE)
            if matches:
                logger.debug(f"Found {lang} code block")
                return matches[-1].strip()  # Return the last code block
        
        # Strategy 2: Look for generic code blocks
        code_pattern = r'```\s*\n(.*?)\n```'
        matches = re.findall(code_pattern, text, re.DOTALL)
        if matches:
            logger.debug("Found generic code block")
            return matches[-1].strip()
            
        # Strategy 3: Look for code in single backticks (inline code)
        inline_pattern = r'`([^`\n]{20,})`'  # At least 20 chars, no newlines
        matches = re.findall(inline_pattern, text)
        if matches:
            # Find the longest match that looks like code
            code_candidates = [m for m in matches if self._looks_like_code(m)]
            if code_candidates:
                logger.debug("Found inline code candidate")
                return max(code_candidates, key=len).strip()
        
        # Strategy 4: Heuristic code extraction for C language
        c_code = self._extract_c_code_heuristic(text)
        if c_code:
            logger.debug("Found C code using heuristic extraction")
            return c_code
            
        # Strategy 5: Extract potential code blocks without markers
        potential_code = self._extract_plain_code(text)
        if potential_code:
            logger.debug("Found potential plain code")
            return potential_code
            
        logger.warning("No code found in any extraction strategy")
        return ""
    
    def _looks_like_code(self, text: str) -> bool:
        """Heuristic to determine if text looks like code."""
        code_indicators = [
            # C/C++ indicators
            'int main', '#include', 'printf', 'scanf', 'return', 'void',
            # Python indicators  
            'def ', 'import ', 'print(', 'if __name__',
            # Java indicators
            'public class', 'public static void main', 'System.out',
            # General programming indicators
            '()', '{', '}', ';', '==', '!=', '<=', '>=',
        ]
        
        # Count code-like patterns
        indicators_found = sum(1 for indicator in code_indicators if indicator in text)
        
        # Threshold: at least 2 programming indicators
        return indicators_found >= 2
    
    def _extract_c_code_heuristic(self, text: str) -> str:
        """Heuristic extraction specifically for C code."""
        import re
        
        # Look for C code patterns
        c_patterns = [
            # Pattern 1: Complete C program
            r'(#include.*?int\s+main\s*\([^)]*\)\s*\{.*?\})',
            # Pattern 2: Main function only  
            r'(int\s+main\s*\([^)]*\)\s*\{.*?\})',
            # Pattern 3: Code block starting with variable declarations
            r'(\{[^{}]*(?:int|char|float|double)[^{}]*\})',
        ]
        
        for pattern in c_patterns:
            matches = re.findall(pattern, text, re.DOTALL | re.IGNORECASE)
            if matches:
                # Return the longest match (most complete code)
                return max(matches, key=len).strip()
        
        return ""
    
    def _extract_plain_code(self, text: str) -> str:
        """Extract potential code from plain text."""
        lines = text.split('\n')
        
        # Look for consecutive lines that look like code
        code_blocks = []
        current_block = []
        
        for line in lines:
            stripped = line.strip()
            if stripped and self._looks_like_code_line(stripped):
                current_block.append(line)
            else:
                if len(current_block) >= 3:  # At least 3 lines of code
                    code_blocks.append('\n'.join(current_block))
                current_block = []
        
        # Check final block
        if len(current_block) >= 3:
            code_blocks.append('\n'.join(current_block))
        
        if code_blocks:
            # Return the longest code block
            return max(code_blocks, key=len).strip()
        
        return ""
    
    def _looks_like_code_line(self, line: str) -> bool:
        """Heuristic to determine if a line looks like code."""
        # Skip obvious non-code lines
        if line.startswith(('The ', 'Here', 'This ', 'In ', 'For ', 'To ', 'A ', 'An ')):
            return False
        
        # Check for code-like patterns
        code_patterns = [
            r'^\s*#include',           # C includes
            r'^\s*(int|char|float|double|void)\s+\w+',  # C declarations
            r'^\s*printf\s*\(',        # C printf
            r'^\s*return\s+',          # Return statements
            r'^\s*if\s*\(',            # If statements
            r'^\s*for\s*\(',           # For loops
            r'^\s*while\s*\(',         # While loops
            r'[{};]$',                 # Ends with code punctuation
            r'^\s*\w+\s*=\s*',         # Assignments
        ]
        
        return any(re.search(pattern, line) for pattern in code_patterns)
    
    def _call_llm(self, prompt: str) -> str:
        """Call LLM API with proper error handling and fallback logic."""
        import time
        import random
        
        # Define fallback order
        providers_to_try = []
        
        # Primary provider
        if self.llm_provider == "nvidia" and self.nvidia_api_key:
            providers_to_try.append("nvidia")
        elif self.llm_provider == "groq" and self.groq_api_key:
            providers_to_try.append("groq")
        elif self.llm_provider == "gemini" and self.gemini_api_key:
            providers_to_try.append("gemini")
        
        # Add fallbacks
        if "groq" not in providers_to_try and self.groq_api_key:
            providers_to_try.append("groq")
        if "gemini" not in providers_to_try and self.gemini_api_key:
            providers_to_try.append("gemini")
        if "nvidia" not in providers_to_try and self.nvidia_api_key:
            providers_to_try.append("nvidia")
        
        if not providers_to_try:
            raise ValueError("No LLM API key configured (NVIDIA_API_KEY, GROQ_API_KEY or GEMINI_API_KEY)")
        
        # Try each provider in order
        last_error = None
        for provider in providers_to_try:
            try:
                logger.info(f"Trying {provider.upper()} API...")
                if provider == "nvidia":
                    return self._call_nvidia_llm(prompt)
                elif provider == "groq":
                    return self._call_groq_llm(prompt)
                elif provider == "gemini":
                    return self._call_gemini_llm(prompt)
            except Exception as e:
                logger.warning(f"{provider.upper()} API failed: {e}")
                last_error = e
                continue
        
        # If all providers failed
        logger.error(f"All LLM providers failed. Last error: {last_error}")
        raise Exception(f"All LLM providers failed. Last error: {last_error}")

    def _call_groq_llm(self, prompt: str) -> str:
        """Call Groq API with rate limiting."""
        import time
        import random
        
        if not self.groq_api_key:
            raise ValueError("GROQ_API_KEY not set")
        
        current_time = time.time()
        
        # Global rate limiting (less aggressive for Groq)
        # Simple local rate limiting for terminal version
        try:
            time_since_last_call = current_time - DebuggingAgent._last_api_call_time
            GLOBAL_MIN_INTERVAL = 1.0  # 1 second between calls for Groq (30 RPM = 1 per 2s)
            
            if time_since_last_call < GLOBAL_MIN_INTERVAL:
                wait_time = GLOBAL_MIN_INTERVAL - time_since_last_call
                logger.info(f"Groq rate limiting: waiting {wait_time:.2f} seconds")
                time.sleep(wait_time)
                
        except Exception as e:
            logger.warning(f"Rate limiting failed for Groq: {e}")
            time.sleep(2.0)  # Default delay
        
        DebuggingAgent._last_api_call_time = time.time()
        
        url = "https://api.groq.com/openai/v1/chat/completions"
        
        payload = {
            "model": self.groq_model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.3,
            "max_tokens": 2048
        }
        
        headers = {
            "Authorization": f"Bearer {self.groq_api_key}",
            "Content-Type": "application/json"
        }
        
        max_retries = 3
        base_delay = 10.0
        
        for attempt in range(max_retries):
            try:
                # For retries (attempt > 0), delay is handled in the except block below
                
                logger.info(f"Making Groq API call (attempt {attempt + 1}/{max_retries})")
                
                resp = requests.post(
                    url,
                    json=payload,
                    headers=headers,
                    timeout=60
                )
                resp.raise_for_status()
                data = resp.json()
                
                choices = data.get("choices", [])
                if not choices:
                    raise ValueError("No choices in Groq response")
                
                message = choices[0].get("message", {})
                content = message.get("content", "")
                
                if not content:
                    raise ValueError("No content in Groq response")
                
                logger.info("Groq API call successful")
                return content
                
            except requests.exceptions.HTTPError as e:
                if e.response.status_code == 429:
                    # Log rate limit headers if available
                    retry_after = e.response.headers.get('retry-after', '')
                    remaining = e.response.headers.get('x-ratelimit-remaining-tokens', 'unknown')
                    reset = e.response.headers.get('x-ratelimit-reset-tokens', 'unknown')
                    print(f"Rate limited (429) on attempt {attempt + 1}/{max_retries} "
                                   f"(retry-after={retry_after}, remaining-tokens={remaining}, reset={reset})")
                    
                    # If retry-after is longer than 30s, don't wait — fall through to next provider
                    try:
                        retry_after_secs = float(retry_after) if retry_after else 0
                    except (ValueError, TypeError):
                        retry_after_secs = 0
                    
                    if retry_after_secs > 30:
                        print(f"Groq rate limit too long ({retry_after_secs:.0f}s), falling back to next provider")
                        raise Exception(f"Groq rate limited for {retry_after_secs:.0f}s, need fallback provider")
                    
                    if attempt == max_retries - 1:
                        logger.error("Rate limited after all attempts, falling back to next provider")
                        raise Exception("Groq rate limited after all retry attempts")
                    # Short rate limit — wait and retry
                    wait_secs = retry_after_secs + random.uniform(2, 5) if retry_after_secs > 0 else base_delay * (2 ** (attempt + 1)) + random.uniform(2, 5)
                    print(f"Groq rate limited, waiting {wait_secs:.1f} seconds before retry {attempt + 2}/{max_retries}")
                    time.sleep(wait_secs)
                    continue
                else:
                    logger.error(f"HTTP error: {e}")
                    if attempt == max_retries - 1:
                        raise Exception(f"Groq HTTP error after all attempts: {e}")
                    
            except Exception as e:
                logger.error(f"Groq API error: {e}")
                if attempt == max_retries - 1:
                    raise
        
        raise Exception("Groq API failed after all retry attempts")
    
    def _call_gemini_llm(self, prompt: str) -> str:
        """Call Gemini API with global Redis-based rate limiting."""
        import time
        import random
        
        if not self.gemini_api_key:
            raise ValueError("GEMINI_API_KEY not set")
        
        current_time = time.time()  # Define at start for all code paths
        
        # Simple local rate limiting for terminal version
        try:
            time_since_last_call = current_time - DebuggingAgent._last_api_call_time
            GLOBAL_MIN_INTERVAL = 2.0  # 2 seconds between calls for Gemini
            
            if time_since_last_call < GLOBAL_MIN_INTERVAL:
                wait_time = GLOBAL_MIN_INTERVAL - time_since_last_call
                logger.info(f"Gemini rate limiting: waiting {wait_time:.2f} seconds")
                time.sleep(wait_time)
                
        except Exception as e:
            logger.warning(f"Rate limiting failed for Gemini: {e}")
            time.sleep(5.0)  # Default delay
        
        # Update local timestamp as backup
        DebuggingAgent._last_api_call_time = time.time()
        
        url = f"https://generativelanguage.googleapis.com/v1/models/{self.gemini_model}:generateContent"
        
        payload = {
            "contents": [
                {
                    "parts": [{"text": prompt}]
                }
            ]
        }
        
        headers = {"Content-Type": "application/json"}
        
        # Reduced retry logic for faster fallback testing
        max_retries = 3  # Reduced retries to trigger fallback faster
        base_delay = 5.0  # Shorter base delay for testing
        
        for attempt in range(max_retries):
            try:
                if attempt > 0:
                    # Exponential backoff with jitter on retries
                    delay = base_delay * (2 ** attempt) + random.uniform(2, 5)
                    logger.warning(f"Rate limited, waiting {delay:.2f} seconds before retry {attempt + 1}/{max_retries}")
                    time.sleep(delay)
                
                logger.info(f"Making Gemini API call (attempt {attempt + 1}/{max_retries})")
                
                resp = requests.post(
                    url,
                    json=payload,
                    params={"key": self.gemini_api_key},
                    timeout=60,  # Increased timeout
                )
                resp.raise_for_status()
                data = resp.json()
                
                candidates = data.get("candidates", [])
                if not candidates:
                    raise ValueError("No candidates in Gemini response")
                
                parts = candidates[0].get("content", {}).get("parts", [])
                if not parts:
                    raise ValueError("No parts in candidate")
                
                logger.info("Gemini API call successful")
                return parts[0].get("text", "")
                
            except requests.exceptions.HTTPError as e:
                if e.response.status_code == 429:  # Too Many Requests
                    logger.warning(f"Rate limited (429) on attempt {attempt + 1}/{max_retries}")
                    if attempt < max_retries - 1:
                        continue  # Will retry with delay in next iteration
                    else:
                        logger.error(f"Rate limited after {max_retries} attempts, giving up")
                        # Return a fallback response instead of raising
                        logger.warning("Returning fallback response due to rate limiting")
                        return "Rate limit exceeded - please try again later"
                else:
                    logger.error(f"HTTP error {e.response.status_code}: {e}")
                    if attempt < max_retries - 1:
                        continue  # Retry on other HTTP errors too
                    raise
            except requests.exceptions.RequestException as e:
                logger.error(f"Request failed: {e}")
                if attempt < max_retries - 1:
                    continue  # Retry on network errors
                raise
            except Exception as e:
                logger.error(f"LLM call failed: {e}")
                if attempt < max_retries - 1:
                    continue
                raise
        
        # Fallback if all retries exhausted
        logger.error("All retry attempts exhausted")
        return "API temporarily unavailable - please try again later"
    
    def _call_nvidia_llm(self, prompt: str) -> str:
        """Call NVIDIA Kimi API (OpenAI-compatible) with global Redis-based rate limiting."""
        import time
        import random
        
        if not self.nvidia_api_key:
            raise ValueError("NVIDIA_API_KEY not set")
        
        current_time = time.time()
        
        # Global Redis-based rate limiting
        # Simple local rate limiting for terminal version
        try:
            time_since_last_call = current_time - DebuggingAgent._last_api_call_time
            GLOBAL_MIN_INTERVAL = 5.0  # 5 seconds between calls for NVIDIA
            
            if time_since_last_call < GLOBAL_MIN_INTERVAL:
                wait_time = GLOBAL_MIN_INTERVAL - time_since_last_call
                logger.info(f"NVIDIA rate limiting: waiting {wait_time:.2f} seconds")
                time.sleep(wait_time)
                
        except Exception as e:
            logger.warning(f"Rate limiting failed for NVIDIA: {e}")
            time.sleep(2.0)  # Default delay
        
        DebuggingAgent._last_api_call_time = time.time()
        
        # NVIDIA Kimi uses OpenAI-compatible API
        url = f"{self.nvidia_base_url}/chat/completions"
        
        max_retries = 3
        for attempt in range(max_retries):
            try:
                # Add small delay to avoid rate limits
                if attempt > 0:
                    delay = random.uniform(2, 5) * (attempt + 1)
                    logger.info(f"NVIDIA API retry delay: {delay:.2f} seconds")
                    time.sleep(delay)
                
                logger.info(f"Making NVIDIA Kimi API call (attempt {attempt + 1}/{max_retries})")
                
                payload = {
                    "model": self.nvidia_model,
                    "messages": [
                        {"role": "system", "content": "You are an expert code debugging assistant. Fix the buggy code and return ONLY the fixed code without explanations."},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.2,
                    "max_tokens": 2048,
                }
                
                resp = requests.post(
                    url,
                    json=payload,
                    headers={
                        "Authorization": f"Bearer {self.nvidia_api_key}",
                        "Content-Type": "application/json"
                    },
                    timeout=60,
                )
                resp.raise_for_status()
                data = resp.json()
                
                choices = data.get("choices", [])
                if not choices:
                    raise ValueError("No choices in NVIDIA response")
                
                message = choices[0].get("message", {})
                content = message.get("content", "")
                
                logger.info("NVIDIA Kimi API call successful")
                return content
                
            except requests.exceptions.HTTPError as e:
                if e.response.status_code == 429:  # Too Many Requests
                    logger.warning(f"Rate limited (429) on attempt {attempt + 1}/{max_retries}")
                    if attempt < max_retries - 1:
                        continue
                    else:
                        logger.error(f"Rate limited after {max_retries} attempts")
                        return "Rate limit exceeded - please try again later"
                else:
                    logger.error(f"HTTP error {e.response.status_code}: {e}")
                    if attempt < max_retries - 1:
                        continue
                    raise
            except requests.exceptions.RequestException as e:
                logger.error(f"Request failed: {e}")
                if attempt < max_retries - 1:
                    continue
                raise
            except Exception as e:
                logger.error(f"LLM call failed: {e}")
                if attempt < max_retries - 1:
                    continue
                raise
        
        logger.error("All NVIDIA retry attempts exhausted")
        return "API temporarily unavailable - please try again later"
    
    def _fallback_response(self) -> str:
        """Generate fallback response when LLM API calls fail."""
        return "API rate limited or unavailable. Please try again in a moment."
    
    def _generate_smart_fallback(self, code: str, test_results: List[dict], analysis: Dict) -> dict:
        """Generate intelligent fallback responses for common errors when API is unavailable."""
        error_type = analysis.get('error_type', 'unknown')
        
        # Common syntax error patterns with fixes
        syntax_fixes = {
            'indentation': {
                'root_cause': 'Indentation error',
                'fix_recommendation': 'Add proper 4-space indentation after function definition',
                'fixed_code': self._fix_indentation_error(code)
            },
            'missing_colon': {
                'root_cause': 'Missing colon',
                'fix_recommendation': 'Add colon after function/if/for/while statements',
                'fixed_code': self._fix_missing_colon(code)
            },
            'parentheses': {
                'root_cause': 'Mismatched parentheses',
                'fix_recommendation': 'Check parentheses are properly closed',
                'fixed_code': code  # Basic fallback
            }
        }
        
        # Detect specific syntax error patterns
        if 'expected an indented block' in str(analysis.get('syntax_error', '')):
            return syntax_fixes['indentation']
        elif 'expected \':\'\"' in str(analysis.get('syntax_error', '')) or 'expected \":\"' in str(analysis.get('syntax_error', '')):
            return syntax_fixes['missing_colon']
        elif 'invalid syntax' in str(analysis.get('syntax_error', '')) and ':' not in code.split('\n')[0]:
            return syntax_fixes['missing_colon']
        elif error_type == 'syntax_error':
            return syntax_fixes['parentheses']
        
        # Logic error fallbacks based on test results
        if test_results and not any(test.get('passed', False) for test in test_results):
            return {
                'root_cause': 'Function not working as expected',
                'fix_recommendation': 'Review logic and variable names',
                'fixed_code': code
            }
        
        # Generic fallback
        return {
            'root_cause': 'Code needs review',
            'fix_recommendation': 'Check syntax and logic carefully',
            'fixed_code': code
        }
    
    def _fix_indentation_error(self, code: str) -> str:
        """Fix basic indentation errors in Python code."""
        lines = code.split('\n')
        fixed_lines = []
        
        for i, line in enumerate(lines):
            stripped = line.strip()
            if not stripped:
                fixed_lines.append(line)
                continue
                
            # Check if previous line ended with colon (function/if/etc.)
            if i > 0 and lines[i-1].strip().endswith(':'):
                if not line.startswith('    '):  # Needs indentation
                    fixed_lines.append('    ' + stripped)
                else:
                    fixed_lines.append(line)
            else:
                fixed_lines.append(line)
        
        return '\n'.join(fixed_lines)
    
    def _fix_missing_colon(self, code: str) -> str:
        """Fix missing colon in function definitions."""
        lines = code.split('\n')
        fixed_lines = []
        
        for line in lines:
            stripped = line.strip()
            if stripped.startswith(('def ', 'if ', 'for ', 'while ', 'else', 'elif ')) and not stripped.endswith(':'):
                fixed_lines.append(line + ':')
            else:
                fixed_lines.append(line)
        
        return '\n'.join(fixed_lines)
    
    def _parse_llm_response(self, response_text: str) -> dict:
        """Extract JSON from LLM response (with code fence and nested JSON handling)."""
        import re
        
        # Strategy 1: Extract from ```json...``` code fence
        if "```json" in response_text:
            start = response_text.find("```json") + 7
            end = response_text.find("```", start)
            if end > start:
                json_str = response_text[start:end].strip()
                try:
                    return json.loads(json_str)
                except json.JSONDecodeError:
                    pass
        
        # Strategy 2: Extract from ```...``` code fence
        if "```" in response_text:
            start = response_text.find("```") + 3
            # Skip language specifier if present
            newline_pos = response_text.find("\n", start)
            if newline_pos > start:
                start = newline_pos + 1
            end = response_text.find("```", start)
            if end > start:
                json_str = response_text[start:end].strip()
                try:
                    return json.loads(json_str)
                except json.JSONDecodeError:
                    pass
        
        # Strategy 3: Find JSON object in response using regex
        # Look for { ... } pattern that could be valid JSON
        json_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
        matches = re.findall(json_pattern, response_text)
        for match in matches:
            try:
                return json.loads(match)
            except json.JSONDecodeError:
                continue
        
        # Strategy 4: Try the whole response as JSON
        try:
            return json.loads(response_text)
        except json.JSONDecodeError:
            pass
        
        logger.error(f"Could not extract JSON from response: {response_text[:200]}")
        # Return default structure with extracted fixed_code if present
        return {
            "fixed_code": response_text,
            "root_cause": "Could not parse response",
            "reasoning": "",
            "patch": "",
        }
