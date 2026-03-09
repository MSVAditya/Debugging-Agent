#!/usr/bin/env python3
"""
Quick test script to inspect LLM responses for C code debugging
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

from debugging_agent import DebuggingAgent
from analysis_agent import AnalysisAgent
from models import ErrorType, AnalysisReport
import logging

# Set up logging to see debug output
logging.basicConfig(level=logging.DEBUG)

# Read the C code
with open("demos/c/complexity_2_moderate/question_010_syntax_error.c", "r") as f:
    code = f.read()

print("=== TESTING LLM RESPONSE PARSING ===")
print(f"Original C code:\n{code}")
print("\n" + "="*50)

# Create minimal test analysis
analysis = AnalysisReport(
    error_type=ErrorType.SYNTAX_ERROR,
    failing_tests=["test_compilation"],
    error_messages=["Missing semicolon"],
    suspicious_lines=[6],
    context={"language": "c"}
)

# Create debugging agent
debug_agent = DebuggingAgent()

# Test the fix generation with language parameter
fix_attempt = debug_agent.generate_fix(
    code=code,
    analysis=analysis,
    test_cases=[],
    problem_desc="Fix the syntax error in this C code",
    attempt=1,
    language="c"
)

print(f"\nGenerated fix:")
print(f"Root cause: {fix_attempt.root_cause}")
print(f"Reasoning: {fix_attempt.reasoning}")
print(f"Fixed code:\n{fix_attempt.fixed_code}")