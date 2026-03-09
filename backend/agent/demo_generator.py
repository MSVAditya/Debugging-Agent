#!/usr/bin/env python3
"""
Demo file generator for AI debugging agent
Creates 120 demo files (30 per language) with realistic bugs
"""

import os
import json
from pathlib import Path

def create_python_demos():
    """Generate Python demo files"""
    
    base_path = Path("/home/msv/New/DebuggingProject/backend/agent/demos/python")
    
    # Python Level 1: Basic (6 questions)
    questions = [
        # Question 003
        {
            "file": "question_003_runtime.py", 
            "dir": "complexity_1_basic",
            "code": '''# Buggy Python code with division by zero runtime error
def calculate_average(numbers):
    """Calculate the average of a list of numbers"""
    total = sum(numbers)
    count = len(numbers)
    return total / count  # Division by zero when empty list

# Test the function
test_numbers = []
average = calculate_average(test_numbers)
print(f"Average: {average}")

# Valid test
valid_numbers = [1, 2, 3, 4, 5]
valid_average = calculate_average(valid_numbers)
print(f"Valid average: {valid_average}")''',
            "tests": {
                "question": "Fix the division by zero error in this function",
                "error_type": "runtime_error",
                "complexity": 1,
                "test_cases": [
                    {"name": "test_empty_list", "input": "[]", "expected_output": "Average: 0\\nValid average: 3.0"},
                    {"name": "test_single_value", "input": "[5]", "expected_output": "Average: 5.0\\nValid average: 3.0"},
                    {"name": "test_multiple_values", "input": "[1, 2, 3]", "expected_output": "Average: 2.0\\nValid average: 3.0"},
                    {"name": "test_negative_values", "input": "[-1, -2, -3]", "expected_output": "Average: -2.0\\nValid average: 3.0"}
                ]
            }
        },
        # Question 004  
        {
            "file": "question_004_logic.py",
            "dir": "complexity_1_basic", 
            "code": '''# Buggy Python code with logic error - wrong variable name
def find_maximum(numbers):
    """Find the maximum value in a list of numbers"""
    max_value = numbers[0]
    for num in numbers:
        if num > max_val:  # Wrong variable name
            max_value = num
    return max_value

# Test the function
test_list = [3, 7, 2, 9, 1]
maximum = find_maximum(test_list)
print(f"Maximum value: {maximum}")''',
            "tests": {
                "question": "Fix the undefined variable error in this function", 
                "error_type": "logic_error",
                "complexity": 1,
                "test_cases": [
                    {"name": "test_positive_numbers", "input": "[3, 7, 2, 9, 1]", "expected_output": "Maximum value: 9"},
                    {"name": "test_negative_numbers", "input": "[-5, -1, -10, -3]", "expected_output": "Maximum value: -1"},
                    {"name": "test_single_value", "input": "[42]", "expected_output": "Maximum value: 42"},
                    {"name": "test_mixed_values", "input": "[-2, 0, 5, -1]", "expected_output": "Maximum value: 5"}
                ]
            }
        },
        # Question 005
        {
            "file": "question_005_syntax.py",
            "dir": "complexity_1_basic",
            "code": '''# Buggy Python code with missing colon after if statement
def check_even_odd(number):
    """Check if a number is even or odd"""
    if number % 2 == 0  # Missing colon
        return "even"
    else:
        return "odd"

# Test the function
test_number = 7
result = check_even_odd(test_number)
print(f"{test_number} is {result}")

# Additional test
test_number2 = 8
result2 = check_even_odd(test_number2)
print(f"{test_number2} is {result2}")''',
            "tests": {
                "question": "Fix the syntax error in the if statement",
                "error_type": "syntax_error", 
                "complexity": 1,
                "test_cases": [
                    {"name": "test_odd_number", "input": "7", "expected_output": "7 is odd\\n8 is even"},
                    {"name": "test_even_number", "input": "8", "expected_output": "8 is even\\n8 is even"},
                    {"name": "test_zero", "input": "0", "expected_output": "0 is even\\n8 is even"},
                    {"name": "test_negative_odd", "input": "-3", "expected_output": "-3 is odd\\n8 is even"}
                ]
            }
        },
        # Question 006
        {
            "file": "question_006_runtime.py", 
            "dir": "complexity_1_basic",
            "code": '''# Buggy Python code with empty list access
def get_first_element():
    """Get the first element from a list"""
    my_list = []
    return my_list[0]  # IndexError: list index out of range

# Test the function  
try:
    first = get_first_element()
    print(f"First element: {first}")
except Exception as e:
    print(f"Error: {e}")

# Also test with data
def get_first_from_data(data):
    return data[0]  # Same issue if empty

test_data = [1, 2, 3]
print(f"First from data: {get_first_from_data(test_data)}")''',
            "tests": {
                "question": "Fix the IndexError when accessing empty list",
                "error_type": "runtime_error",
                "complexity": 1,
                "test_cases": [
                    {"name": "test_empty_list", "input": "[]", "expected_output": "Error: list index out of range\\nFirst from data: 1"},
                    {"name": "test_non_empty_list", "input": "[5, 10]", "expected_output": "First element: 5\\nFirst from data: 1"},
                    {"name": "test_single_item", "input": "[42]", "expected_output": "First element: 42\\nFirst from data: 1"},
                    {"name": "test_string_list", "input": "['hello', 'world']", "expected_output": "First element: hello\\nFirst from data: 1"}
                ]
            }
        }
    ]
    
    # Create the files
    for question in questions:
        # Create code file
        code_path = base_path / question["dir"] / question["file"]
        code_path.parent.mkdir(parents=True, exist_ok=True)
        with open(code_path, 'w') as f:
            f.write(question["code"])
        
        # Create test file
        test_file = question["file"].replace('.py', '_tests.json')
        test_path = base_path / question["dir"] / test_file  
        with open(test_path, 'w') as f:
            json.dump(question["tests"], f, indent=2)
    
    print(f"Created {len(questions)} Python Level 1 demo files")

if __name__ == "__main__":
    create_python_demos()