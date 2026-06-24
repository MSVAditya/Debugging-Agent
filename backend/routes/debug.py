"""Debug endpoints — /api/debug and /api/debug-ai."""

import os
import sys
import subprocess
import tempfile
import json
import re
import time
from typing import Optional, Dict

from fastapi import APIRouter, Depends

import database as db
from schemas import DebugRequest, EnhancedDebugRequest, ExecutionResult, DebugResult
from auth import get_current_user
from execution import (
    _norm_lang, _detect_lang_mismatch,
    execute_python_code, execute_c_code, execute_cpp_code,
)
from agent.agents import AI_AVAILABLE, ai_debug_agent_advanced, ai_debug_agent_basic, _strip_all_comments

router = APIRouter()


@router.post("/api/debug")
async def debug_code(request: DebugRequest,
                     user: Optional[Dict] = Depends(get_current_user)):
    """
    Main debugging endpoint for predefined problems:
    1. Look up problem from database
    2. Execute/compile the code with problem test cases
    3. If errors, activate AI debugging agent
    4. Save submission + result to database
    """
    code = request.code
    language = request.language
    problem_id = request.problem_id

    # Find problem from database
    problem = None
    if problem_id:
        problem = db.get_problem_by_id(problem_id)

    if not problem:
        return DebugResult(
            success=False,
            execution_result=ExecutionResult(success=False, error="Problem not found. Use the Custom Debugger for arbitrary code."),
            agent_used=False
        )

    # ── Language mismatch guard ──────────────────────────────
    problem_lang = problem.get("lang", language)
    mismatch_err = _detect_lang_mismatch(code, problem_lang)
    if mismatch_err:
        print(f"⚠️  {mismatch_err}")
        return DebugResult(
            success=False,
            execution_result=ExecutionResult(success=False, error=mismatch_err),
            agent_used=False,
            explanation=mismatch_err,
        )

    # Normalize language to match the problem's declared language
    language = problem_lang

    test_cases = problem.get("test_cases", [])
    function_name = problem.get("function_name", "main")

    print(f"🚀 Running {language} code for problem: {problem['title']}")

    # Save submission to database
    user_id = user["id"] if user else None
    submission_id = db.create_submission(
        user_id=user_id, problem_id=problem_id,
        code=code, language=language, status="pending"
    )
    db.increment_problem_subs(problem_id)

    # Step 1: Execute the code
    norm = _norm_lang(language)
    if norm == "python":
        execution_result = execute_python_code(code, test_cases, function_name)
    elif norm == "c":
        execution_result = execute_c_code(code, test_cases)
    elif norm == "cpp":
        execution_result = execute_cpp_code(code, test_cases)
    elif norm == "java":
        execution_result = ExecutionResult(
            success=False, error="Java local execution unavailable — routing to AI debugging agent.", exit_code=1
        )
    else:
        execution_result = ExecutionResult(
            success=False, error=f"Language {language} not yet supported for local execution. Trying AI agent...", exit_code=1
        )

    # Step 2: Parse test results
    test_results = []
    tests_passed = False

    if execution_result.success and execution_result.output:
        try:
            if norm == "python":
                test_results = json.loads(execution_result.output)
                tests_passed = all(t.get("passed", False) for t in test_results)
            else:
                outputs = execution_result.output.split('\n')
                for i, test_case in enumerate(test_cases):
                    expected = test_case["expected_output"]
                    got = outputs[i] if i < len(outputs) else ""
                    passed = got.strip() == expected.strip()
                    test_results.append({
                        "test": i+1, "input": test_case["input"],
                        "expected": expected, "got": got, "passed": passed
                    })
                tests_passed = all(t["passed"] for t in test_results)
        except Exception as e:
            test_results = [{"error": f"Failed to parse test results: {e}"}]

    # Step 3: If errors, activate AI debugging agent
    agent_result = None
    if not execution_result.success or not tests_passed:
        error_info = execution_result.error or "Test cases failed"
        print(f"❌ Errors detected. Activating AI debugging agent...")

        if request.use_ai and AI_AVAILABLE:
            agent_result = ai_debug_agent_advanced(
                code, language, problem.get("desc", ""), test_cases, error_info
            )
        else:
            agent_result = ai_debug_agent_basic(code, language, error_info, problem)
    else:
        print(f"✅ All tests passed! No debugging needed.")

    # Step 4: Prefer agent's test_results over initial local execution results
    # The initial execute_c_code / execute_cpp_code runs locally and may show
    # different behaviour than Docker (e.g. uninitialised-memory reads produce
    # garbage locally but zero in a fresh container).  The AI agent's
    # verification runs in Docker and gives reliable, consistent results.
    final_test_results = test_results
    final_tests_passed = tests_passed
    if agent_result and agent_result.get("test_results"):
        final_test_results = agent_result["test_results"]
        final_tests_passed = agent_result.get("tests_passed", tests_passed)

    result_status = "passed" if final_tests_passed else ("debugged" if agent_result else "failed")

    # Check dedup BEFORE updating submission status, so the current submission
    # (still 'pending') doesn't falsely count as a prior solve.
    already_solved = db.has_user_solved_problem(user_id, problem_id) if (user_id and final_tests_passed) else False

    db.update_submission_status(submission_id, result_status)

    if user_id and final_tests_passed:
        if already_solved:
            db.update_user_stats(user_id, submissions_delta=1)
        else:
            db.update_user_stats(user_id, score_delta=10, solved_delta=1, submissions_delta=1)
    elif user_id:
        db.update_user_stats(user_id, submissions_delta=1)

    db.create_result(
        submission_id=submission_id,
        fixed_code=agent_result.get("fixed_code", "") if agent_result else "",
        explanation=agent_result.get("explanation", "") if agent_result else "All tests passed! Code is working correctly.",
        root_cause=agent_result.get("root_cause", execution_result.error or "") if agent_result else "",
        concept_learned=agent_result.get("concept_learned", "") if agent_result else "",
        confidence=agent_result.get("confidence", 100) if agent_result else 100,
        tests_passed=final_tests_passed,
        test_results=final_test_results,
        attempts=agent_result.get("attempts", 0) if agent_result else 0,
        agent_used=agent_result is not None,
    )

    return DebugResult(
        success=execution_result.success,
        execution_result=execution_result,
        tests_passed=final_tests_passed,
        test_results=final_test_results,
        fixed_code=agent_result.get("fixed_code") if agent_result else None,
        explanation=agent_result.get("explanation") if agent_result else "All tests passed! Code is working correctly.",
        root_cause=agent_result.get("root_cause", "") if agent_result else "",
        concept_learned=agent_result.get("concept_learned", "") if agent_result else "",
        confidence=agent_result.get("confidence", 100) if agent_result else 100,
        agent_used=agent_result is not None,
        attempts=agent_result.get("attempts", 0) if agent_result else 0
    )


@router.post("/api/debug-ai")
async def debug_code_ai(request: EnhancedDebugRequest,
                        user: Optional[Dict] = Depends(get_current_user)):
    """
    Enhanced AI debugging endpoint for custom / arbitrary code.
    Accepts problem_desc + test_cases from the user directly.
    Falls back to basic agent if AI is unavailable.
    """
    code = request.code
    language = request.language
    problem_desc = request.problem_desc or "Debug this code and fix any errors."
    test_cases = request.test_cases or []

    print(f"🤖 Custom debug request for {language} code ({len(test_cases)} test cases)")

    # Save submission to database
    user_id = user["id"] if user else None
    submission_id = db.create_submission(
        user_id=user_id, problem_id=None,
        code=code, language=language, status="pending",
        problem_desc=problem_desc
    )

    # ── Try AI debugging ──
    if AI_AVAILABLE:
        try:
            from agent.terminal_orchestrator import TerminalOrchestrator

            orchestrator = TerminalOrchestrator(
                max_attempts=3, use_docker=True, primary_llm='groq', verbose=True
            )

            parsed_input = {
                'code': code,
                'language': _norm_lang(language),
                'question': problem_desc,
                'test_cases': test_cases
            }

            result = orchestrator.run_debug(parsed_input)

            success = result.get('success', False)
            fixed_code = _strip_all_comments(result.get('fixed_code', ''), _norm_lang(language))
            explanation = result.get('explanation', '')
            test_results = result.get('test_results', [])
            attempts = result.get('attempts', 0)

            db.update_submission_status(submission_id, "passed" if success else "debugged")
            db.create_result(
                submission_id=submission_id,
                fixed_code=fixed_code, explanation=explanation,
                root_cause=result.get('root_cause', ''),
                concept_learned=result.get('concept_learned', ''),
                confidence=90 if success else 60,
                tests_passed=success, test_results=test_results,
                attempts=attempts, agent_used=True,
            )

            # Update user stats for custom debug submissions
            # Custom debug has no problem_id, so no dedup needed — always award points
            if user_id:
                if success:
                    db.update_user_stats(user_id, score_delta=10, solved_delta=1, submissions_delta=1)
                else:
                    db.update_user_stats(user_id, submissions_delta=1)

            return {
                "success": success,
                "fixed_code": fixed_code,
                "explanation": explanation,
                "root_cause": result.get('root_cause', ''),
                "concept_learned": result.get('concept_learned', ''),
                "test_results": test_results,
                "attempts": attempts,
                "execution_time": result.get('execution_time', 0),
                "confidence": 90 if success else 60,
                "agent_used": True,
                "execution_result": {"success": not bool(result.get('error')), "error": result.get('error', ''), "output": result.get('output', ''), "exit_code": 0, "execution_time": 0},
                "tests_passed": success,
            }

        except Exception as e:
            print(f"❌ AI debugging failed: {e}")
            # Fall through to basic agent

    # ── Fallback: basic agent ──
    # First try to actually run the code to get error info
    error_info = ""
    if language.lower() == "python" and test_cases:
        fn_match = re.search(r'def\s+(\w+)\s*\(', code)
        fn_name = fn_match.group(1) if fn_match else "main"
        exec_result = execute_python_code(code, test_cases, fn_name)
        error_info = exec_result.error or ""
        if exec_result.success and exec_result.output:
            try:
                test_results = json.loads(exec_result.output)
                all_pass = all(t.get("passed") for t in test_results)
                if all_pass:
                    db.update_submission_status(submission_id, "passed")
                    db.create_result(
                        submission_id=submission_id,
                        fixed_code="", explanation="All tests passed! Code is working correctly.",
                        confidence=100, tests_passed=True, test_results=test_results,
                        attempts=0, agent_used=False,
                    )
                    if user_id:
                        db.update_user_stats(user_id, score_delta=10, solved_delta=1, submissions_delta=1)
                    return {
                        "success": True, "fixed_code": "", "explanation": "All tests passed!",
                        "test_results": test_results, "attempts": 0, "execution_time": 0,
                        "confidence": 100, "agent_used": False,
                        "execution_result": {"success": True, "error": "", "output": exec_result.output, "exit_code": 0, "execution_time": 0},
                        "tests_passed": True,
                    }
            except Exception:
                pass
    elif language.lower() == "python":
        # No test cases — just try to run the code
        try:
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                f.write(code)
                temp_file = f.name
            run = subprocess.run([sys.executable, temp_file], capture_output=True, text=True, timeout=10)
            error_info = run.stderr or ""
            os.unlink(temp_file)
        except Exception as e:
            error_info = str(e)

    basic = ai_debug_agent_basic(code, language, error_info, {})

    db.update_submission_status(submission_id, "debugged")
    db.create_result(
        submission_id=submission_id,
        fixed_code=basic.get("fixed_code", ""),
        explanation=basic.get("explanation", ""),
        root_cause=basic.get("root_cause", error_info),
        confidence=basic.get("confidence", 30),
        tests_passed=False, attempts=1, agent_used=False,
    )

    # Update user stats for fallback path
    if user_id:
        db.update_user_stats(user_id, submissions_delta=1)

    return {
        "success": False,
        "fixed_code": basic.get("fixed_code", code),
        "explanation": basic.get("explanation", ""),
        "test_results": [],
        "attempts": 1,
        "execution_time": 0,
        "confidence": basic.get("confidence", 30),
        "agent_used": False,
        "execution_result": {"success": False, "error": error_info, "output": None, "exit_code": 1, "execution_time": 0},
        "tests_passed": False,
    }
