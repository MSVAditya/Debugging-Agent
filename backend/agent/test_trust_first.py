#!/usr/bin/env python3
"""
Test the trust-first approach locally
"""

import ast
import sys
import os

# Add the agent directory to path
sys.path.append('/home/msv/New/DebuggingProject/backend/agent')

from debugging_agent import DebuggingAgent

def test_syntax_validation():
    """Test the new syntax validation function"""
    agent = DebuggingAgent()
    
    # Test valid Python code
    valid_code = """def search(nums, target):
    left = 0
    right = len(nums) - 1
    
    while left <= right:
        mid = (left + right) // 2
        if nums[mid] == target:
            return mid
        elif nums[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    
    return -1
"""
    
    # Test invalid Python code
    invalid_code = """def search(nums, target):
    left = 0
    right = len(nums) - 1
    while left <= right:
        mid = (left + right) // 2
        if nums[mid] == target:
            return mid
    elif nums[mid] < target:  # Wrong indentation
        left = mid + 1
    else:
        right = mid - 1
    return -1
"""
    
    print("Testing valid code:")
    result1 = agent._validate_python_syntax(valid_code)
    print(f"Valid code result: {result1}")
    
    print("\nTesting invalid code:")
    result2 = agent._validate_python_syntax(invalid_code)
    print(f"Invalid code result: {result2}")
    
    print("\nTesting minimal cleanup:")
    cleaned = agent._minimal_python_cleanup(valid_code)
    print("Cleaned code:")
    print(cleaned)
    print(f"Cleaned code is valid: {agent._validate_python_syntax(cleaned)}")

if __name__ == "__main__":
    test_syntax_validation()