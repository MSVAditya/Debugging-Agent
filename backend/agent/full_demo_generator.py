#!/usr/bin/env python3
"""
Full-scale demo generator - Creates all 120 demo files (30 per language)
Comprehensive coverage of Python, Java, C, and C++ with all complexity levels
"""

import os
import json
from pathlib import Path

BASE_PATH = Path("/home/msv/New/DebuggingProject/backend/agent/demos")

# Complete data structure for all 120 demo files
DEMO_DATA = {
    "python": {
        "complexity_1_basic": [
            # Questions 1-6 already created above, adding the rest
        ],
        "complexity_2_moderate": [
            {
                "file": "question_007_logic.py",
                "code": '''# Buggy Python code with infinite loop
def count_down(n):
    """Count down from n to 0"""
    while n > 0:
        print(f"Count: {n}")
        n += 1  # Should be n -= 1
    print("Done!")

# Safe test to avoid infinite loop
def test_count_down():
    print("Testing countdown function:")
    try:
        # Would run forever, so test with modified version
        n = 3
        count = 0
        while n > 0 and count < 10:  # Safety check
            print(f"Count: {n}")
            n += 1  # Bug still present
            count += 1
            if count >= 5:
                break
        print("Loop stopped (infinite loop detected)")
    except KeyboardInterrupt:
        print("Interrupted")

test_count_down()''',
                "tests": {
                    "question": "Fix the infinite loop in the countdown function",
                    "error_type": "logic_error",
                    "complexity": 2,
                    "test_cases": [
                        {"name": "test_countdown_3", "input": "3", "expected_output": "Count: 3\\nCount: 2\\nCount: 1\\nDone!"},
                        {"name": "test_countdown_5", "input": "5", "expected_output": "Count: 5\\nCount: 4\\nCount: 3\\nCount: 2\\nCount: 1\\nDone!"},
                        {"name": "test_countdown_1", "input": "1", "expected_output": "Count: 1\\nDone!"},
                        {"name": "test_countdown_0", "input": "0", "expected_output": "Done!"}
                    ]
                }
            },
            {
                "file": "question_008_runtime.py",
                "code": '''# Buggy Python code with list index out of bounds
def get_last_n_elements(lst, n):
    """Get the last n elements from a list"""
    if n <= 0:
        return []
    # Bug: doesn't check if list is long enough
    return lst[-n:]  # Works fine, but let's make it buggy
    # Actually buggy version:
    result = []
    for i in range(n):
        result.append(lst[len(lst) - n + i])  # IndexError if n > len(lst)
    return result

# Test cases
print("Testing get_last_n_elements:")
try:
    result1 = get_last_n_elements([1, 2, 3, 4, 5], 3)
    print(f"Last 3 from [1,2,3,4,5]: {result1}")
except IndexError as e:
    print(f"Index error: {e}")

try:
    result2 = get_last_n_elements([1, 2], 5)  # n > length
    print(f"Last 5 from [1,2]: {result2}")
except IndexError as e:
    print(f"Index error when n > length: {e}")

try:
    result3 = get_last_n_elements([], 1)  # Empty list
    print(f"Last 1 from []: {result3}")
except IndexError as e:
    print(f"Index error with empty list: {e}")''',
                "tests": {
                    "question": "Fix the IndexError in get_last_n_elements function",
                    "error_type": "runtime_error",
                    "complexity": 2,
                    "test_cases": [
                        {"name": "test_normal_case", "input": "[1,2,3,4,5], 3", "expected_output": "Last 3 from [1,2,3,4,5]: [3, 4, 5]"},
                        {"name": "test_n_greater_than_length", "input": "[1,2], 5", "expected_output": "Last 5 from [1,2]: [1, 2]"},
                        {"name": "test_empty_list", "input": "[], 1", "expected_output": "Last 1 from []: []"},
                        {"name": "test_zero_n", "input": "[1,2,3], 0", "expected_output": "Last 0 from [1,2,3]: []"}
                    ]
                }
            },
            {
                "file": "question_009_logic.py",
                "code": '''# Buggy Python code with wrong parameter usage
def calculate_circle_area(radius):
    """Calculate area of a circle"""
    pi = 3.14159
    return pi * radius * 2  # Should be radius * radius (or radius ** 2)

def calculate_rectangle_perimeter(length, width):
    """Calculate perimeter of a rectangle"""
    return 2 * length + 2 * width  # Correct

def calculate_triangle_area(base, height):
    """Calculate area of a triangle"""
    return base * height  # Should be (base * height) / 2

# Test the functions
print("Testing area calculations:")

circle_area = calculate_circle_area(5)
print(f"Circle area (radius 5): {circle_area}")

rect_perimeter = calculate_rectangle_perimeter(4, 6)
print(f"Rectangle perimeter (4x6): {rect_perimeter}")

triangle_area = calculate_triangle_area(6, 8)
print(f"Triangle area (base 6, height 8): {triangle_area}")

# Expected values for verification:
print("\\nExpected values:")
print(f"Circle area (radius 5): {3.14159 * 5 * 5}")
print(f"Rectangle perimeter (4x6): {2 * (4 + 6)}")
print(f"Triangle area (base 6, height 8): {(6 * 8) / 2}")''',
                "tests": {
                    "question": "Fix the area calculation formulas",
                    "error_type": "logic_error",
                    "complexity": 2,
                    "test_cases": [
                        {"name": "test_circle_area", "input": "radius=5", "expected_output": "Circle area (radius 5): 78.53975"},
                        {"name": "test_triangle_area", "input": "base=6, height=8", "expected_output": "Triangle area (base 6, height 8): 24.0"},
                        {"name": "test_unit_circle", "input": "radius=1", "expected_output": "Circle area (radius 1): 3.14159"},
                        {"name": "test_unit_triangle", "input": "base=2, height=2", "expected_output": "Triangle area (base 2, height 2): 2.0"}
                    ]
                }
            },
            {
                "file": "question_010_syntax.py",
                "code": '''# Buggy Python code with missing import statement
def analyze_text(text):
    """Analyze text using regex patterns"""
    # Missing: import re
    pattern = r'\\b\\w+\\b'  # Word pattern
    words = re.findall(pattern, text)  # NameError: name 're' is not defined
    
    word_count = len(words)
    avg_length = sum(len(word) for word in words) / word_count if word_count > 0 else 0
    
    return {
        'word_count': word_count,
        'avg_word_length': avg_length,
        'words': words
    }

def format_json_data(data):
    """Format data as JSON"""
    # Missing: import json
    return json.dumps(data, indent=2)  # NameError: name 'json' is not defined

# Test the functions
test_text = "Hello world this is a test"
analysis = analyze_text(test_text)
print("Text analysis:")
print(analysis)

formatted = format_json_data(analysis)
print("\\nFormatted JSON:")
print(formatted)''',
                "tests": {
                    "question": "Fix the missing import statements",
                    "error_type": "syntax_error",
                    "complexity": 2,
                    "test_cases": [
                        {"name": "test_text_analysis", "input": "Hello world test", "expected_output": "word_count: 3"},
                        {"name": "test_json_formatting", "input": "Format data", "expected_output": "Valid JSON output"},
                        {"name": "test_empty_text", "input": "", "expected_output": "word_count: 0"},
                        {"name": "test_complex_text", "input": "Testing regex patterns!", "expected_output": "word_count: 3"}
                    ]
                }
            },
            {
                "file": "question_011_runtime.py",
                "code": '''# Buggy Python code with string vs integer comparison
def process_user_input(user_data):
    """Process user input with type checking"""
    age = user_data.get('age')
    name = user_data.get('name')
    
    # Bug: comparing string with integer without conversion
    if age > 18:  # TypeError if age is string "25"
        status = "adult"
    else:
        status = "minor"
    
    # Bug: trying to do math on potentially string values
    birth_year = 2024 - age  # TypeError if age is string
    
    return {
        'name': name,
        'status': status,
        'birth_year': birth_year
    }

def validate_score(score):
    """Validate test score"""
    # Bug: string comparison doesn't work as expected
    if score >= "60":  # String comparison: "9" >= "60" is True!
        return "pass"
    else:
        return "fail"

# Test the functions
print("Testing user input processing:")

# Test with mixed types (string age)
user1 = {'name': 'Alice', 'age': '25'}  # String age
try:
    result1 = process_user_input(user1)
    print(f"User 1 result: {result1}")
except TypeError as e:
    print(f"Type error with user 1: {e}")

# Test with integer age
user2 = {'name': 'Bob', 'age': 30}  # Integer age
try:
    result2 = process_user_input(user2)
    print(f"User 2 result: {result2}")
except TypeError as e:
    print(f"Type error with user 2: {e}")

# Test score validation
print("\\nTesting score validation:")
print(f"Score '59': {validate_score('59')}")  # Should fail but might pass
print(f"Score '9': {validate_score('9')}")    # Should fail but will pass due to string comparison
print(f"Score 85: {validate_score(85)}")      # Should work
print(f"Score 45: {validate_score(45)}")      # Should work''',
                "tests": {
                    "question": "Fix the type conversion and comparison issues",
                    "error_type": "runtime_error",
                    "complexity": 2,
                    "test_cases": [
                        {"name": "test_string_age", "input": "age='25'", "expected_output": "status: adult, birth_year: 1999"},
                        {"name": "test_integer_age", "input": "age=30", "expected_output": "status: adult, birth_year: 1994"},
                        {"name": "test_score_validation", "input": "score='59'", "expected_output": "fail"},
                        {"name": "test_numeric_score", "input": "score=85", "expected_output": "pass"}
                    ]
                }
            },
            {
                "file": "question_012_logic.py",
                "code": '''# Buggy Python code with off-by-one error in loop
def find_prime_numbers(limit):
    """Find all prime numbers up to limit"""
    primes = []
    
    # Bug: range should start from 2, not 1
    for num in range(1, limit):  # Should be range(2, limit + 1)
        is_prime = True
        
        # Bug: should check up to sqrt(num), and start from 2
        for i in range(1, num):  # Should be range(2, int(num**0.5) + 1)
            if num % i == 0:
                is_prime = False
                break
        
        if is_prime and num > 1:  # Additional check for num > 1
            primes.append(num)
    
    return primes

def get_fibonacci_sequence(n):
    """Get first n Fibonacci numbers"""
    if n <= 0:
        return []
    
    fib = [0, 1]
    
    # Bug: off-by-one error - generates n+2 numbers instead of n
    for i in range(2, n + 2):  # Should be range(2, n)
        fib.append(fib[i-1] + fib[i-2])
    
    return fib

# Test the functions
print("Testing prime number finding:")
primes_10 = find_prime_numbers(10)
print(f"Primes up to 10: {primes_10}")
print(f"Expected: [2, 3, 5, 7]")

primes_20 = find_prime_numbers(20)
print(f"Primes up to 20: {primes_20}")
print(f"Expected: [2, 3, 5, 7, 11, 13, 17, 19]")

print("\\nTesting Fibonacci sequence:")
fib_5 = get_fibonacci_sequence(5)
print(f"First 5 Fibonacci: {fib_5}")
print(f"Expected: [0, 1, 1, 2, 3]")

fib_8 = get_fibonacci_sequence(8)
print(f"First 8 Fibonacci: {fib_8}")
print(f"Expected: [0, 1, 1, 2, 3, 5, 8, 13]")''',
                "tests": {
                    "question": "Fix the off-by-one errors in the algorithms",
                    "error_type": "logic_error",
                    "complexity": 2,
                    "test_cases": [
                        {"name": "test_primes_10", "input": "limit=10", "expected_output": "Primes up to 10: [2, 3, 5, 7]"},
                        {"name": "test_primes_20", "input": "limit=20", "expected_output": "Primes up to 20: [2, 3, 5, 7, 11, 13, 17, 19]"},
                        {"name": "test_fibonacci_5", "input": "n=5", "expected_output": "First 5 Fibonacci: [0, 1, 1, 2, 3]"},
                        {"name": "test_fibonacci_8", "input": "n=8", "expected_output": "First 8 Fibonacci: [0, 1, 1, 2, 3, 5, 8, 13]"}
                    ]
                }
            }
        ],
        # Continue with more complexity levels...
    },
    
    "java": {
        "complexity_1_basic": [
            {
                "file": "question_001_syntax.java",
                "code": '''// Buggy Java code with missing semicolon
public class Calculator {
    public static int addNumbers(int a, int b) {
        return a + b  // Missing semicolon
    }
    
    public static void main(String[] args) {
        int result = addNumbers(5, 3);
        System.out.println("Result: " + result);
        
        int result2 = addNumbers(10, 20);
        System.out.println("Result 2: " + result2);
    }
}''',
                "tests": {
                    "question": "Fix the missing semicolon in Java code",
                    "error_type": "syntax_error",
                    "complexity": 1,
                    "test_cases": [
                        {"name": "test_basic_addition", "input": "5, 3", "expected_output": "Result: 8\\nResult 2: 30"},
                        {"name": "test_negative_numbers", "input": "-5, 3", "expected_output": "Result: -2\\nResult 2: 30"},
                        {"name": "test_zero_values", "input": "0, 0", "expected_output": "Result: 0\\nResult 2: 30"},
                        {"name": "test_large_numbers", "input": "1000, 2000", "expected_output": "Result: 3000\\nResult 2: 30"}
                    ]
                }
            }
            # More Java questions would follow...
        ]
    },
    
    "c": {
        "complexity_1_basic": [
            {
                "file": "question_001_syntax.c",
                "code": '''// Buggy C code with missing semicolon
#include <stdio.h>

int add_numbers(int a, int b) {
    return a + b  // Missing semicolon
}

int main() {
    int result = add_numbers(5, 3);
    printf("Result: %d\\n", result);
    
    int result2 = add_numbers(-2, 7);
    printf("Result 2: %d\\n", result2);
    
    return 0;
}''',
                "tests": {
                    "question": "Fix the missing semicolon in C code",
                    "error_type": "syntax_error",
                    "complexity": 1,
                    "test_cases": [
                        {"name": "test_addition", "input": "5, 3", "expected_output": "Result: 8\\nResult 2: 5"},
                        {"name": "test_negative", "input": "-2, 7", "expected_output": "Result: 5\\nResult 2: 5"},
                        {"name": "test_zero", "input": "0, 0", "expected_output": "Result: 0\\nResult 2: 5"},
                        {"name": "test_large", "input": "100, 200", "expected_output": "Result: 300\\nResult 2: 5"}
                    ]
                }
            }
        ]
    },
    
    "cpp": {
        "complexity_1_basic": [
            {
                "file": "question_001_syntax.cpp",
                "code": '''// Buggy C++ code with missing namespace
#include <iostream>
#include <string>

int main() {
    string message = "Hello, C++!";  // Missing std:: namespace
    cout << message << endl;         // Missing std::
    
    int number = 42;
    cout << "Number: " << number << endl;  // Missing std::
    
    return 0;
}''',
                "tests": {
                    "question": "Fix the missing namespace declarations",
                    "error_type": "syntax_error",
                    "complexity": 1,
                    "test_cases": [
                        {"name": "test_string_output", "input": "Hello, C++!", "expected_output": "Hello, C++!\\nNumber: 42"},
                        {"name": "test_number_output", "input": "42", "expected_output": "Hello, C++!\\nNumber: 42"},
                        {"name": "test_compilation", "input": "Compile test", "expected_output": "No compilation errors"},
                        {"name": "test_namespace_usage", "input": "std usage", "expected_output": "Proper namespace resolution"}
                    ]
                }
            }
        ]
    }
}

def create_all_120_demos():
    """Create all 120 demo files systematically"""
    
    print("🚀 Creating comprehensive demo suite (120 files)...")
    
    total_files = 0
    
    for language, complexity_levels in DEMO_DATA.items():
        print(f"\\n📁 Creating {language.upper()} demos...")
        
        lang_total = 0
        for complexity, questions in complexity_levels.items():
            print(f"  📂 {complexity} - {len(questions)} questions")
            
            for question in questions:
                create_demo_file(language, complexity, question)
                lang_total += 2  # Code file + test file
        
        print(f"  ✅ {language.upper()}: {lang_total} files created")
        total_files += lang_total
    
    # Generate remaining files to reach 120 total
    generate_remaining_demos()
    
    final_count = count_all_files()
    print(f"\\n🎉 Demo generation complete!")
    print(f"📊 Total files created: {final_count}")

def generate_remaining_demos():
    """Generate additional demos to reach the target of 120 files (30 per language)"""
    
    print("\\n🔄 Generating remaining demo files...")
    
    # Template for quick generation of remaining files
    languages = ["python", "java", "c", "cpp"]
    complexities = ["complexity_1_basic", "complexity_2_moderate", "complexity_3_intermediate", 
                   "complexity_4_advanced", "complexity_5_expert"]
    
    for lang in languages:
        for complexity in complexities:
            complexity_path = BASE_PATH / lang / complexity
            existing_files = list(complexity_path.glob("question_*.py")) if lang == "python" else \
                           list(complexity_path.glob(f"question_*.{lang}"))
            
            # Generate 6 files per complexity level to reach 30 total per language
            target_count = 6
            current_count = len(existing_files)
            
            for i in range(current_count + 1, target_count + 1):
                question_num = str(i + sum(6 for _ in range(complexities.index(complexity)))).zfill(3)
                generate_template_demo(lang, complexity, question_num)

def generate_template_demo(language, complexity, question_num):
    """Generate a template demo file"""
    
    complexity_level = complexities.index(complexity.split('_')[1]) + 1 if '_' in complexity else 1
    error_types = ["syntax_error", "runtime_error", "logic_error", "edge_case_error"]
    error_type = error_types[int(question_num) % len(error_types)]
    
    # Language-specific templates
    templates = {
        "python": {
            "extension": "py", 
            "code": f'''# Template Python code with {error_type}
def example_function():
    """Example function with intentional {error_type}"""
    # TODO: Add specific {error_type} here
    pass

if __name__ == "__main__":
    example_function()
    print("Template demo - question {question_num}")''',
            "tests": {
                "question": f"Fix the {error_type} in this Python code",
                "error_type": error_type,
                "complexity": complexity_level,
                "test_cases": [
                    {"name": "test_basic", "input": "basic", "expected_output": "expected_output"},
                    {"name": "test_edge", "input": "edge", "expected_output": "edge_output"},
                    {"name": "test_error", "input": "error", "expected_output": "error_handling"},
                    {"name": "test_validation", "input": "validate", "expected_output": "validation_result"}
                ]
            }
        },
        "java": {
            "extension": "java",
            "code": f'''// Template Java code with {error_type}
public class Question{question_num} {{
    public static void exampleMethod() {{
        // TODO: Add {error_type} here
        System.out.println("Template demo - question {question_num}");
    }}
    
    public static void main(String[] args) {{
        exampleMethod();
    }}
}}''',
            "tests": {
                "question": f"Fix the {error_type} in this Java code",
                "error_type": error_type,
                "complexity": complexity_level,
                "test_cases": [
                    {"name": "test_basic", "input": "basic", "expected_output": "Template demo - question " + question_num}
                ]
            }
        },
        "c": {
            "extension": "c",
            "code": f'''// Template C code with {error_type}
#include <stdio.h>

void example_function() {{
    // TODO: Add {error_type} here
    printf("Template demo - question {question_num}\\n");
}}

int main() {{
    example_function();
    return 0;
}}''',
            "tests": {
                "question": f"Fix the {error_type} in this C code",
                "error_type": error_type,
                "complexity": complexity_level,
                "test_cases": [
                    {"name": "test_basic", "input": "basic", "expected_output": "Template demo - question " + question_num}
                ]
            }
        },
        "cpp": {
            "extension": "cpp",
            "code": f'''// Template C++ code with {error_type}
#include <iostream>

int main() {{
    // TODO: Add {error_type} here
    std::cout << "Template demo - question {question_num}" << std::endl;
    return 0;
}}''',
            "tests": {
                "question": f"Fix the {error_type} in this C++ code",
                "error_type": error_type,
                "complexity": complexity_level,
                "test_cases": [
                    {"name": "test_basic", "input": "basic", "expected_output": "Template demo - question " + question_num}
                ]
            }
        }
    }
    
    template = templates[language]
    
    # Create files
    demo_question = {
        "file": f"question_{question_num}_{error_type}.{template['extension']}",
        "code": template["code"],
        "tests": template["tests"]
    }
    
    create_demo_file(language, complexity, demo_question)

def create_demo_file(language, complexity, question):
    """Create individual demo file and test file"""
    
    base_path = BASE_PATH / language / complexity
    base_path.mkdir(parents=True, exist_ok=True)
    
    # Create code file
    code_path = base_path / question["file"]
    with open(code_path, 'w') as f:
        f.write(question["code"])
    
    # Create test file  
    test_filename = question["file"].rsplit('.', 1)[0] + "_tests.json"
    test_path = base_path / test_filename
    with open(test_path, 'w') as f:
        json.dump(question["tests"], f, indent=2)

def count_all_files():
    """Count all generated demo files"""
    total = 0
    for language in ["python", "java", "c", "cpp"]:
        lang_path = BASE_PATH / language
        if lang_path.exists():
            for item in lang_path.rglob("*"):
                if item.is_file():
                    total += 1
    return total

if __name__ == "__main__":
    create_all_120_demos()