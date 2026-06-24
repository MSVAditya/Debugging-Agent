"""Code execution helpers and language-mismatch detection for DebugMentor API."""

import os
import sys
import subprocess
import tempfile
import re
from typing import Optional, List, Dict, Any

from schemas import ExecutionResult


def _norm_lang(language: str) -> str:
    v = (language or "").strip().lower()
    if v in ("c++", "cpp"):
        return "cpp"
    return v or "python"


# ── Language-mismatch heuristic ──────────────────────────────
_LANG_SIGNATURES = {
    "python": {
        "positive": [r'\bdef\s+\w+\s*\(', r'\bimport\s+\w+', r'\bfrom\s+\w+\s+import',
                     r'\bprint\s*\(', r':\s*$'],
        "negative": [r'#include\s*[<"]', r'\bint\s+main\s*\(', r'\bpublic\s+class\b',
                     r'\bSystem\.out', r'\bscanf\s*\(', r'\bprintf\s*\(', r'\bcin\s*>>',
                     r'\bcout\s*<<', r'#include\s*<\w+\.h>',  r'\bvoid\s+\w+\s*\(.*\)\s*\{'],
    },
    "java": {
        "positive": [r'\bpublic\s+class\b', r'\bSystem\.out', r'\bimport\s+java\.'],
        "negative": [r'#include\s*[<"]', r'\bdef\s+\w+\s*\(', r'\bprintf\s*\(', r'\bscanf\s*\('],
    },
    "c": {
        "positive": [r'#include\s*<\w+\.h>', r'\bprintf\s*\(', r'\bscanf\s*\(', r'\bint\s+main\s*\('],
        "negative": [r'\bdef\s+\w+\s*\(', r'\bprint\s*\(', r'\bimport\s+\w+', r'\bcout\s*<<',
                     r'\bcin\s*>>', r'\bpublic\s+class\b', r'\bSystem\.out'],
    },
    "cpp": {
        "positive": [r'#include\s*<\w+>', r'\bcout\s*<<', r'\bcin\s*>>', r'\busing\s+namespace\s+std',
                     r'#include\s*<iostream>'],
        "negative": [r'\bdef\s+\w+\s*\(', r'\bprint\s*\(', r'\bimport\s+\w+',
                     r'\bpublic\s+class\b', r'\bSystem\.out'],
    },
}

_LANG_DISPLAY = {"python": "Python", "java": "Java", "c": "C", "cpp": "C++"}


def _detect_lang_mismatch(code: str, declared_lang: str) -> Optional[str]:
    """Return a human-readable error string if the code clearly doesn't match
    the declared language, or None if it looks OK (or ambiguous)."""
    norm = _norm_lang(declared_lang)
    sigs = _LANG_SIGNATURES.get(norm)
    if not sigs:
        return None

    neg_hits = sum(1 for pat in sigs["negative"] if re.search(pat, code, re.MULTILINE))
    pos_hits = sum(1 for pat in sigs["positive"] if re.search(pat, code, re.MULTILINE))

    # Strong mismatch: multiple negative signals and negatives clearly dominate positives
    if neg_hits >= 2 and neg_hits > pos_hits * 2:
        # Try to guess what the code actually is
        guessed = None
        for lang_key, lang_sigs in _LANG_SIGNATURES.items():
            if lang_key == norm:
                continue
            hits = sum(1 for pat in lang_sigs["positive"] if re.search(pat, code, re.MULTILINE))
            if hits >= 2:
                guessed = lang_key
                break
        expected_name = _LANG_DISPLAY.get(norm, declared_lang)
        if guessed:
            guessed_name = _LANG_DISPLAY.get(guessed, guessed)
            return (f"Language mismatch: This problem requires {expected_name} code, "
                    f"but your submission appears to be {guessed_name}. "
                    f"Please submit {expected_name} code.")
        return (f"Language mismatch: This problem requires {expected_name} code, "
                f"but your submission doesn't appear to be valid {expected_name}. "
                f"Please check your code.")


def _problem_to_frontend(problem: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "id": problem.get("id"),
        "title": problem.get("title", "Untitled Problem"),
        "lang": problem.get("lang", "Python"),
        "diff": problem.get("diff", "Easy"),
        "subs": problem.get("subs", 0),
        "fixRate": problem.get("fixRate", problem.get("fix_rate", 0)),
        "timeLimit": problem.get("timeLimit", problem.get("time_limit", 30)),
        "desc": problem.get("desc", ""),
        "hints": problem.get("hints", []),
        "buggy": problem.get("buggy_code", problem.get("buggy", "")),
        "testCases": problem.get("test_cases", []),
        "tags": problem.get("tags", []),
        "constraints": problem.get("constraints", ""),
    }


def execute_python_code(code: str, test_cases: List[Dict], function_name: str) -> ExecutionResult:
    """Execute Python code with test cases"""
    try:
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.write("\n\n")
            f.write("# Test execution\n")
            f.write("import sys\n")
            f.write("import json\n")
            f.write("results = []\n")

            for i, test_case in enumerate(test_cases):
                test_input = test_case["input"]
                expected = test_case["expected_output"]

                f.write(f"try:\n")
                if function_name == "binary_search":
                    f.write(f"    arr, target = {test_input}\n")
                    f.write(f"    result = {function_name}(arr, target)\n")
                else:
                    f.write(f"    result = {function_name}({test_input})\n")

                f.write(f"    expected = {expected}\n")
                f.write(f"    passed = str(result) == str(expected)\n")
                f.write(f"    results.append({{'test': {i+1}, 'input': '{test_input}', 'expected': '{expected}', 'got': str(result), 'passed': passed}})\n")
                f.write(f"except Exception as e:\n")
                f.write(f"    results.append({{'test': {i+1}, 'input': '{test_input}', 'expected': '{expected}', 'got': str(e), 'passed': False}})\n")

            f.write("print(json.dumps(results))\n")
            temp_file = f.name

        result = subprocess.run([sys.executable, temp_file],
                               capture_output=True, text=True, timeout=10)
        os.unlink(temp_file)

        return ExecutionResult(
            success=result.returncode == 0,
            output=result.stdout,
            error=result.stderr,
            exit_code=result.returncode
        )

    except subprocess.TimeoutExpired:
        return ExecutionResult(success=False, error="Code execution timed out", exit_code=1)
    except Exception as e:
        return ExecutionResult(success=False, error=str(e), exit_code=1)


def execute_c_code(code: str, test_cases: List[Dict]) -> ExecutionResult:
    """Execute C code with test cases"""
    try:
        with tempfile.NamedTemporaryFile(mode='w', suffix='.c', delete=False) as f:
            f.write(code)
            source_file = f.name

        exe_file = source_file.replace('.c', '')
        compile_result = subprocess.run(['gcc', source_file, '-o', exe_file],
                                       capture_output=True, text=True)

        if compile_result.returncode != 0:
            os.unlink(source_file)
            return ExecutionResult(
                success=False,
                error=f"Compilation error: {compile_result.stderr}",
                exit_code=compile_result.returncode
            )

        all_output = []
        for test_case in test_cases:
            test_input = test_case["input"]
            result = subprocess.run([exe_file], input=test_input,
                                   capture_output=True, text=True, timeout=5)
            all_output.append(result.stdout.strip())

        os.unlink(source_file)
        os.unlink(exe_file)

        return ExecutionResult(success=True, output="\n".join(all_output), error="", exit_code=0)

    except Exception as e:
        return ExecutionResult(success=False, error=str(e), exit_code=1)


def execute_cpp_code(code: str, test_cases: List[Dict]) -> ExecutionResult:
    """Execute C++ code with test cases using g++"""
    try:
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cpp', delete=False) as f:
            f.write(code)
            source_file = f.name

        exe_file = source_file.replace('.cpp', '')
        compile_result = subprocess.run(
            ['g++', source_file, '-o', exe_file, '-std=c++17'],
            capture_output=True, text=True
        )

        if compile_result.returncode != 0:
            os.unlink(source_file)
            return ExecutionResult(
                success=False,
                error=f"Compilation error: {compile_result.stderr}",
                exit_code=compile_result.returncode
            )

        all_output = []
        for test_case in test_cases:
            test_input = test_case.get("input", "")
            result = subprocess.run([exe_file], input=test_input,
                                   capture_output=True, text=True, timeout=5)
            if result.returncode != 0:
                all_output.append(result.stderr.strip() or f"Runtime error (exit code {result.returncode})")
            else:
                all_output.append(result.stdout.strip())

        os.unlink(source_file)
        if os.path.exists(exe_file):
            os.unlink(exe_file)

        return ExecutionResult(success=True, output="\n".join(all_output), error="", exit_code=0)

    except Exception as e:
        return ExecutionResult(success=False, error=str(e), exit_code=1)
