"""Run-tests route."""

import re
import json
from typing import Dict

from fastapi import APIRouter

import database as db
from schemas import RunTestsCompatRequest
from execution import _norm_lang, _detect_lang_mismatch, execute_python_code

router = APIRouter()


@router.post("/api/run-tests")
def run_tests_compat(payload: RunTestsCompatRequest):
    tests = payload.test_cases or []
    if not tests and payload.problem_id:
        p = db.get_problem_by_id(payload.problem_id)
        if p:
            tests = p.get("test_cases", [])

    if not tests:
        return {"results": [{"passed": True, "input": "", "expected": "", "got": "No tests defined"}]}

    language = _norm_lang(payload.language or "python")
    code = payload.code

    # ── Language mismatch guard (for predefined problems) ────
    if payload.problem_id:
        prob = db.get_problem_by_id(payload.problem_id)
        if prob:
            problem_lang = _norm_lang(prob.get("lang", ""))
            if problem_lang:
                mismatch_err = _detect_lang_mismatch(code, problem_lang)
                if mismatch_err:
                    print(f"⚠️  run-tests: {mismatch_err}")
                    return {"results": [{"passed": False, "input": "", "expected": "",
                                         "got": mismatch_err}]}
                language = problem_lang  # use authoritative problem language

    # Detect if code reads stdin
    stdin_patterns = {
        "python": [r'input\s*\('],
        "java": [r'Scanner\s*\(', r'BufferedReader\s*\(', r'System\.in'],
        "c": [r'scanf\s*\(', r'gets\s*\(', r'fgets\s*\(', r'\bstdin\b'],
        "cpp": [r'cin\s*>>', r'getline\s*\(\s*cin'],
    }
    uses_stdin = False
    for pat in stdin_patterns.get(language, stdin_patterns.get("python", [])):
        if re.search(pat, code):
            uses_stdin = True
            break

    # Detect function name for Python function-style code
    fn_match = re.search(r'def\s+(\w+)\s*\(', code)
    fn_name = fn_match.group(1) if fn_match else None

    # Try Docker sandbox execution for all languages
    results = []
    try:
        from agent.sandbox import MultiLanguageDockerSandbox
        sandbox = MultiLanguageDockerSandbox(timeout=30)
        for i, tc in enumerate(tests):
            inp = tc.get("input", "")
            expected = str(tc.get("expected") or tc.get("expected_output") or "")

            # Build execution code
            if uses_stdin:
                # Code reads from stdin — pipe input directly
                exec_code = code
                input_data = inp
                # Normalize space-separated single-line input into newline-separated
                if input_data and '\n' not in input_data and ' ' in input_data:
                    input_data = input_data.replace(' ', '\n')
            elif fn_name and language == "python":
                # Python function-style: call the function and print result
                args = inp.strip()
                exec_code = code + f"\nprint({fn_name}({args}))"
                input_data = None
            else:
                # Direct execution (code already prints output)
                exec_code = code
                input_data = inp if inp else None

            sandbox_result = sandbox.execute_code(
                code=exec_code,
                language=language,
                input_data=input_data
            )

            got = sandbox_result.output.strip() if sandbox_result.success else (sandbox_result.error or "Runtime error")

            # If sandbox execution failed, test is automatically failed
            if not sandbox_result.success:
                passed = False
            else:
                # For compiled languages, extract only program output after the last "=== Running ..." marker
                if language in ("c", "cpp", "java") and "=== Running " in got:
                    marker_idx = got.rfind("=== Running ")
                    after_marker = got[marker_idx:]
                    newline_idx = after_marker.find("\n")
                    if newline_idx != -1:
                        got = after_marker[newline_idx + 1:].strip()
                    else:
                        got = ""
                # Use smart comparison (handles whitespace normalization, numeric tolerance)
                try:
                    from agent.utils import SmartComparator
                    passed, _ = SmartComparator.compare_outputs(got, expected.strip())
                except ImportError:
                    passed = got == expected.strip()
            results.append({
                "passed": passed,
                "input": inp,
                "expected": expected,
                "got": got
            })
    except Exception as e:
        print(f"⚠️ Docker sandbox error in run-tests: {e}")
        # Fallback: try execute_python_code for Python
        if language == "python" and payload.problem_id:
            p = db.get_problem_by_id(payload.problem_id)
            if p:
                exec_result = execute_python_code(code, tests, p.get("function_name", "main"))
                if exec_result.success and exec_result.output:
                    try:
                        test_results = json.loads(exec_result.output)
                        return {"results": test_results}
                    except Exception:
                        pass
        # Final fallback
        for tc in tests:
            expected = tc.get("expected") or tc.get("expected_output") or ""
            inp = tc.get("input", "")
            results.append({"passed": False, "input": inp, "expected": expected, "got": f"Execution error: {str(e)}"})

    return {"results": results}
