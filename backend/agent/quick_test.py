#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.dirname(__file__))

from debugging_agent import DebuggingAgent
from analysis_agent import AnalysisAgent
from models import ErrorType, AnalysisReport

# Read a logic error C code
with open("demos/c/complexity_2_moderate/question_007_logic_error.c", "r") as f:
    code = f.read()

print("Testing C logic error fix...")
print(f"Original code:\n{code[:200]}...")

# Create minimal test analysis
analysis = AnalysisReport(
    error_type=ErrorType.LOGIC_ERROR,
    failing_tests=["test_logic"],
    error_messages=["Logic error in algorithm"],
    suspicious_lines=[8],
    context={"language": "c"}
)

# Create debugging agent
debug_agent = DebuggingAgent()

# Test the fix generation
fix_attempt = debug_agent.generate_fix(
    code=code,
    analysis=analysis,
    test_cases=[],
    problem_desc="Fix the logic error in this C code",
    attempt=1,
    language="c"
)

print(f"\nResult:")
print(f"Root cause: {fix_attempt.root_cause}")
print(f"Fixed code starts with: {fix_attempt.fixed_code[:100]}...")
print(f"✅ SUCCESS: Contains #include? {('#include' in fix_attempt.fixed_code)}")
