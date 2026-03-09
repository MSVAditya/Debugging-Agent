#!/usr/bin/env python3
"""
Comprehensive test script to verify 90%+ success rate for C code debugging
Tests the complete LLM response parsing pipeline with multiple C files
"""

import sys
import os
import glob
import traceback
sys.path.append(os.path.dirname(__file__))

from debugging_agent import DebuggingAgent
from analysis_agent import AnalysisAgent
from models import ErrorType, AnalysisReport
import logging

# Set up logging
logging.basicConfig(level=logging.WARNING)  # Reduce log noise

def test_c_file(file_path, debug_agent):
    """Test a single C file and return success status."""
    try:
        with open(file_path, "r") as f:
            code = f.read()
        
        # Determine error type from filename
        error_type = ErrorType.SYNTAX_ERROR
        if "logic" in file_path:
            error_type = ErrorType.LOGIC_ERROR
        elif "runtime" in file_path:
            error_type = ErrorType.RUNTIME_ERROR
        
        # Create minimal test analysis
        analysis = AnalysisReport(
            error_type=error_type,
            failing_tests=["test_compilation"],
            error_messages=["Test error"],
            suspicious_lines=[5],
            context={"language": "c"}
        )
        
        # Test the fix generation
        fix_attempt = debug_agent.generate_fix(
            code=code,
            analysis=analysis,
            test_cases=[],
            problem_desc="Fix the error in this C code",
            attempt=1,
            language="c"
        )
        
        # Check success criteria
        success_criteria = [
            bool(fix_attempt.fixed_code),  # Non-empty fixed code
            '#include' in fix_attempt.fixed_code,  # Preserves includes
            fix_attempt.root_cause != "Failed to parse LLM response",  # Parsing success
            len(fix_attempt.fixed_code) > len(code) * 0.5,  # Substantial code returned
        ]
        
        success = all(success_criteria)
        
        return {
            'file': file_path,
            'success': success,
            'criteria': success_criteria,
            'root_cause': fix_attempt.root_cause,
            'has_include': '#include' in fix_attempt.fixed_code,
            'code_length': len(fix_attempt.fixed_code),
            'error': None
        }
        
    except Exception as e:
        return {
            'file': file_path,
            'success': False,
            'criteria': [False, False, False, False],
            'root_cause': "Exception",
            'has_include': False,
            'code_length': 0,
            'error': str(e)
        }

def main():
    print("=== COMPREHENSIVE C DEBUGGING TEST ===")
    print("Testing LLM response parsing pipeline with multiple C files...")
    print()
    
    # Find C files to test
    c_files = glob.glob("demos/c/complexity_2_moderate/*.c")[:10]  # Test up to 10 files
    
    if not c_files:
        print("❌ No C files found in demos/c/complexity_2_moderate/")
        return
        
    print(f"Found {len(c_files)} C files to test")
    print()
    
    # Create debugging agent
    debug_agent = DebuggingAgent()
    
    # Test each file
    results = []
    for i, file_path in enumerate(c_files, 1):
        filename = os.path.basename(file_path)
        print(f"[{i}/{len(c_files)}] Testing {filename}...", end=" ")
        
        result = test_c_file(file_path, debug_agent)
        results.append(result)
        
        if result['success']:
            print("✅ PASS")
        else:
            print("❌ FAIL")
            if result['error']:
                print(f"    Error: {result['error']}")
            print(f"    Criteria: {result['criteria']}")
    
    # Calculate statistics
    total_tests = len(results)
    successful_tests = sum(1 for r in results if r['success'])
    success_rate = (successful_tests / total_tests) * 100 if total_tests > 0 else 0
    
    # Detailed analysis
    parsing_failures = sum(1 for r in results if r['root_cause'] == "Failed to parse LLM response")
    include_preserved = sum(1 for r in results if r['has_include'])
    
    print()
    print("=== RESULTS ===")
    print(f"Total tests: {total_tests}")
    print(f"Successful: {successful_tests}")
    print(f"Success rate: {success_rate:.1f}%")
    print()
    print(f"✅ #include preservation: {include_preserved}/{total_tests} ({include_preserved/total_tests*100:.1f}%)")
    print(f"✅ Parsing success: {total_tests - parsing_failures}/{total_tests} ({(total_tests - parsing_failures)/total_tests*100:.1f}%)")
    
    print()
    print("=== TARGET ACHIEVEMENT ===")
    if success_rate >= 90:
        print(f"🎯 ✅ SUCCESS: Achieved {success_rate:.1f}% success rate (target: 90%+)")
    else:
        print(f"❌ FAILED: {success_rate:.1f}% success rate (target: 90%+)")
        print("\nFailed tests:")
        for result in results:
            if not result['success']:
                print(f"  - {os.path.basename(result['file'])}: {result['root_cause']}")
    
    print()
    if parsing_failures == 0:
        print("🎯 ✅ ZERO parsing failures - Critical bug fixed!")
    else:
        print(f"❌ Still have {parsing_failures} parsing failures")
    
    if include_preserved == total_tests:
        print("🎯 ✅ ALL #include statements preserved - C preprocessor fix working!")
    else:
        print(f"❌ Missing #include in {total_tests - include_preserved} cases")

if __name__ == "__main__":
    main()