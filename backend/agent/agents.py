"""AI debugging agents for DebugMentor API."""

import re
from typing import List, Dict

from execution import _norm_lang


# ---------------------------------------------------------------------------
# Final comment-stripping pass — removes ALL comments from fixed code
# so the student never sees LLM-added annotations like "// fixed" etc.
# ---------------------------------------------------------------------------

def _strip_all_comments(code: str, language: str) -> str:
    """Remove every comment from *code* while preserving string literals.

    Handles:
      - C / C++ / Java: // line comments, /* ... */ block comments
      - Python: # line comments (preserves #include/#define/#pragma/#! /# type:)
      - Inline trailing comments on code lines
    String literals (single-quoted, double-quoted, and raw/triple-quoted for
    Python) are left untouched.
    """
    if not code or not code.strip():
        return code

    lang = _norm_lang(language)

    if lang in ("c", "cpp", "java"):
        return _strip_c_family_comments(code, lang)
    elif lang == "python":
        return _strip_python_comments(code)
    else:
        return code


def _strip_c_family_comments(code: str, lang: str) -> str:
    """Strip // and /* */ comments from C/C++/Java code, respecting strings."""
    result = []
    i = 0
    n = len(code)

    while i < n:
        # --- String literal (double-quoted) ---
        if code[i] == '"':
            j = i + 1
            while j < n:
                if code[j] == '\\':
                    j += 2
                    continue
                if code[j] == '"':
                    j += 1
                    break
                j += 1
            result.append(code[i:j])
            i = j
            continue

        # --- Char literal (single-quoted) ---
        if code[i] == "'":
            j = i + 1
            while j < n:
                if code[j] == '\\':
                    j += 2
                    continue
                if code[j] == "'":
                    j += 1
                    break
                j += 1
            result.append(code[i:j])
            i = j
            continue

        # --- Block comment /* ... */ ---
        if code[i:i+2] == '/*':
            j = code.find('*/', i + 2)
            if j == -1:
                # Unterminated block comment — skip to end
                i = n
            else:
                i = j + 2
            continue

        # --- Line comment // ---
        if code[i:i+2] == '//':
            # Skip to end of line
            j = code.find('\n', i)
            if j == -1:
                i = n
            else:
                # Keep the newline itself
                result.append('\n')
                i = j + 1
            continue

        # --- Preprocessor directive (#include, #define, etc.) ---
        # These are NOT comments — pass through as-is until end-of-line
        if code[i] == '#' and lang in ('c', 'cpp'):
            # Only treat as preprocessor if it's the first non-space char on the line
            line_start = code.rfind('\n', 0, i)
            prefix = code[line_start+1:i]
            if prefix.strip() == '':
                j = code.find('\n', i)
                if j == -1:
                    result.append(code[i:])
                    i = n
                else:
                    result.append(code[i:j+1])
                    i = j + 1
                continue

        # --- Normal character ---
        result.append(code[i])
        i += 1

    cleaned = ''.join(result)

    # Remove lines that became blank (were pure comment lines)
    lines = cleaned.split('\n')
    out = []
    for line in lines:
        # Keep lines that have actual content, or are truly blank separators
        if line.strip():
            out.append(line.rstrip())
        elif out and out[-1].strip():
            out.append('')  # Preserve one blank line between code blocks

    # Remove trailing blank lines
    while out and not out[-1].strip():
        out.pop()

    return '\n'.join(out)


def _strip_python_comments(code: str) -> str:
    """Strip # comments from Python code, preserving strings & special directives."""
    lines = code.split('\n')
    out = []

    for line in lines:
        stripped = line.lstrip()

        # Preserve shebangs and type annotations
        if stripped.startswith('#!') or stripped.startswith('# type:'):
            out.append(line)
            continue

        # Full-line comment — skip entirely
        if stripped.startswith('#'):
            continue

        # Inline comment — scan for # outside of string literals
        cleaned = _remove_python_inline_comment(line)
        if cleaned.strip():
            out.append(cleaned.rstrip())
        elif out and out[-1].strip():
            out.append('')

    while out and not out[-1].strip():
        out.pop()

    return '\n'.join(out)


def _remove_python_inline_comment(line: str) -> str:
    """Remove trailing # comment from a Python line, respecting strings."""
    in_str = False
    quote_char: str = ''
    triple = False
    i = 0
    n = len(line)

    while i < n:
        c = line[i]

        if in_str:
            if c == '\\':
                i += 2
                continue
            if triple:
                if line[i:i+3] == quote_char * 3:
                    in_str = False
                    triple = False
                    i += 3
                    continue
            else:
                if c == quote_char:
                    in_str = False
                    i += 1
                    continue
            i += 1
            continue

        # Not in string
        if c in ('"', "'"):
            if line[i:i+3] in ('"""', "'''"):
                in_str = True
                triple = True
                quote_char = c
                i += 3
                continue
            in_str = True
            triple = False
            quote_char = c
            i += 1
            continue

        if c == '#':
            return line[:i].rstrip()

        i += 1

    return line


# Check AI availability at module level
try:
    from agent.terminal_orchestrator import TerminalOrchestrator
    from models import Language, TestCaseInput
    from agent.sandbox import MultiLanguageDockerSandbox, SandboxResult
    AI_AVAILABLE = True
    print("🤖 AI debugging agents loaded successfully")
except ImportError as e:
    AI_AVAILABLE = False
    print(f"⚠️ AI debugging agents not available: {e}")
    print("   Falling back to basic debugging")


def ai_debug_agent_advanced(code: str, language: str, problem_desc: str, test_cases: List[Dict], error_info: str = "") -> Dict:
    """Advanced AI debugging using TerminalOrchestrator"""
    if not AI_AVAILABLE:
        return ai_debug_agent_basic(code, language, error_info, {})

    try:
        print(f"🤖 Advanced AI Agent activated for {language} code")
        from agent.terminal_orchestrator import TerminalOrchestrator

        orchestrator = TerminalOrchestrator(
            max_attempts=3, use_docker=True, primary_llm='groq', verbose=True
        )

        formatted_test_cases = []
        for tc in test_cases:
            formatted_test_cases.append({
                'input': tc.get('input', ''),
                'expected_output': tc.get('expected_output', ''),
                'name': tc.get('description', f"test_{len(formatted_test_cases)+1}")
            })

        parsed_input = {
            'code': code,
            'language': _norm_lang(language),
            'question': problem_desc,
            'test_cases': formatted_test_cases
        }

        result = orchestrator.run_debug(parsed_input)

        norm_lang = _norm_lang(language)

        if result.get('success', False):
            fixed = _strip_all_comments(result.get('fixed_code', code), norm_lang)
            return {
                "fixed_code": fixed,
                "explanation": result.get('explanation', 'AI debugging completed successfully'),
                "root_cause": result.get('root_cause', ''),
                "concept_learned": result.get('concept_learned', ''),
                "confidence": 90,
                "attempts": result.get('attempts', 0),
                "test_results": result.get('test_results', []),
                "tests_passed": True,
            }
        else:
            # All verification attempts failed, but the orchestrator still
            # returns the best attempted fix (highest confidence).  Use that
            # instead of falling back to the basic rule-based agent which
            # would just return the original code unchanged.
            best_code = result.get('fixed_code', '')
            has_real_fix = best_code and best_code.strip() != code.strip()
            if has_real_fix:
                print("⚠️ AI fix not verified — returning best unverified attempt")
                best_code = _strip_all_comments(best_code, norm_lang)
                return {
                    "fixed_code": best_code,
                    "explanation": result.get('explanation', 'AI produced a fix but it could not be fully verified against all test cases. Review carefully.'),
                    "root_cause": result.get('root_cause', error_info or ''),
                    "concept_learned": result.get('concept_learned', ''),
                    "confidence": 50,
                    "attempts": result.get('attempts', 0),
                    "test_results": result.get('test_results', []),
                    "tests_passed": False,
                }
            else:
                print("⚠️ AI could not produce a different fix, falling back to basic rules")
                return ai_debug_agent_basic(code, language, error_info, {})

    except Exception as e:
        print(f"❌ Error in advanced AI debugging: {e}")
        return ai_debug_agent_basic(code, language, error_info, {})


def ai_debug_agent_basic(code: str, language: str, error_info: str, problem_context: Dict) -> Dict:
    """Improved basic rule-based debugging agent — fallback when AI is not available"""
    print(f"🔧 Basic Agent activated for {language} code with error: {error_info}")

    # ── Binary search fix pattern ──
    if language.lower() == "python":
        if "binary_search" in code.lower() and ("infinite" in error_info.lower() or "timeout" in error_info.lower() or "left = mid" in code):
            fixed_code = code.replace("left = mid", "left = mid + 1").replace("right = mid", "right = mid - 1")
            return {
                "fixed_code": fixed_code,
                "explanation": "Fixed infinite loop in binary search: Changed `left = mid` to `left = mid + 1` and `right = mid` to `right = mid - 1` to ensure the search window always shrinks.",
                "confidence": 95,
                "attempts": 1
            }

    # ── Generic fallback with better diagnostics ──
    diagnostics = []
    if error_info:
        diagnostics.append(f"Error: {error_info}")
    if "NameError" in (error_info or ""):
        diagnostics.append("A function or variable name is not defined. Check spelling and that all functions are defined before being called.")
    if "TypeError" in (error_info or ""):
        diagnostics.append("A function was called with wrong argument types or wrong number of arguments.")
    if "IndexError" in (error_info or ""):
        diagnostics.append("An array/list index is out of range. Check your loop bounds.")
    if "SyntaxError" in (error_info or ""):
        diagnostics.append("There is a syntax error in your code. Check for missing colons, brackets, or incorrect indentation.")

    explanation = "The AI agent could not automatically fix this code. "
    if diagnostics:
        explanation += "Diagnostics:\n" + "\n".join(f"- {d}" for d in diagnostics)
    else:
        explanation += f"The {language} code produced errors during execution. Review the error message in 'Root Cause' and check your logic."

    return {
        "fixed_code": code,
        "explanation": explanation,
        "confidence": 30,
        "attempts": 1,
        "root_cause": error_info or "Unknown error during execution."
    }
