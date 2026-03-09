#!/usr/bin/env python3
"""
Efficient 120-file demo generator
Creates exactly 30 questions per language (Python, Java, C, C++) = 120 total
6 questions per complexity level × 5 complexity levels = 30 per language
"""

import json
from pathlib import Path

BASE_PATH = Path("/home/msv/New/DebuggingProject/backend/agent/demos")

def create_all_demos():
    """Create all 120 demo files efficiently"""
    
    print("🚀 Creating 120 comprehensive demo files...")
    
    languages = ["python", "java", "c", "cpp"]
    complexities = ["complexity_1_basic", "complexity_2_moderate", "complexity_3_intermediate", 
                   "complexity_4_advanced", "complexity_5_expert"]
    
    error_types = ["syntax_error", "runtime_error", "logic_error", "edge_case_error", "indentation_error"]
    
    total_created = 0
    
    for lang_idx, language in enumerate(languages):
        print(f"\\n📁 Creating {language.upper()} demos (30 files)...")
        
        lang_total = 0
        
        for comp_idx, complexity in enumerate(complexities):
            print(f"  📂 {complexity} (6 questions)...")
            
            # Create 6 questions per complexity level
            for question_idx in range(1, 7):
                # Calculate global question number
                question_num = comp_idx * 6 + question_idx
                
                # Select error type cyclically
                error_type = error_types[question_num % len(error_types)]
                
                # Create question
                create_question(language, complexity, question_num, error_type, comp_idx + 1)
                lang_total += 2  # code + test file
        
        print(f"  ✅ {language.upper()}: {lang_total} files created")
        total_created += lang_total
    
    print(f"\\n🎉 Total files created: {total_created}")
    print(f"📊 Target: 240 files (120 code + 120 test)")
    
    # Verify counts
    verify_file_counts()

def create_question(language, complexity, question_num, error_type, complexity_level):
    """Create a single question with code and test files"""
    
    # File extensions
    extensions = {"python": "py", "java": "java", "c": "c", "cpp": "cpp"}
    ext = extensions[language]
    
    # Create question-specific content based on language and error type
    code, tests = generate_question_content(language, complexity, question_num, error_type, complexity_level)
    
    # File names
    question_file = f"question_{question_num:03d}_{error_type}.{ext}"
    test_file = f"question_{question_num:03d}_{error_type}_tests.json"
    
    # Create directory
    dir_path = BASE_PATH / language / complexity
    dir_path.mkdir(parents=True, exist_ok=True)
    
    # Write code file
    with open(dir_path / question_file, 'w') as f:
        f.write(code)
    
    # Write test file
    with open(dir_path / test_file, 'w') as f:
        json.dump(tests, f, indent=2)

def generate_question_content(language, complexity, question_num, error_type, complexity_level):
    """Generate realistic code and test content"""
    
    # Generate based on language
    if language == "python":
        return generate_python_content(complexity, question_num, error_type, complexity_level)
    elif language == "java":
        return generate_java_content(complexity, question_num, error_type, complexity_level)
    elif language == "c":
        return generate_c_content(complexity, question_num, error_type, complexity_level)
    elif language == "cpp":
        return generate_cpp_content(complexity, question_num, error_type, complexity_level)
    else:
        # Fallback
        return "# Default code", {"question": "Default question", "test_cases": []}

def generate_python_content(complexity, question_num, error_type, complexity_level):
    """Generate Python-specific content"""
    
    if error_type == "syntax_error":
        if complexity_level == 1:
            code = '''# Buggy Python code with syntax error
def calculate_sum(a, b):
    """Calculate sum of two numbers"""
    return a + b  # Missing closing parenthesis on next line

# Test the function
result = calculate_sum(10, 20
print(f"Sum: {result}")'''
        else:
            code = f'''# Advanced Python syntax error - Level {complexity_level}
class DataProcessor:
    def __init__(self, data)
        """Initialize processor"""  # Missing colon
        self.data = data
        self.results = []
    
    def process(self):
        for item in self.data:
            self.results.append(item * 2
        return self.results  # Missing closing parenthesis

# Test
processor = DataProcessor([1, 2, 3, 4])
print("Results:", processor.process())'''
    
    elif error_type == "runtime_error":
        if complexity_level == 1:
            code = '''# Buggy Python code with runtime error
def divide_numbers(a, b):
    """Divide two numbers"""
    return a / b  # Division by zero possible

# Test cases
print("10 / 2 =", divide_numbers(10, 2))
print("10 / 0 =", divide_numbers(10, 0))  # ZeroDivisionError
print("15 / 3 =", divide_numbers(15, 3))'''
        else:
            code = f'''# Advanced Python runtime error - Level {complexity_level}
import threading
import time

class UnsafeCounter:
    def __init__(self):
        self.count = 0
    
    def increment(self):
        temp = self.count
        time.sleep(0.001)  # Race condition
        self.count = temp + 1

def worker(counter):
    for _ in range(100):
        counter.increment()

counter = UnsafeCounter()
threads = [threading.Thread(target=worker, args=(counter,)) for _ in range(5)]

for t in threads:
    t.start()
for t in threads:
    t.join()

print(f"Expected: 500, Got: {{counter.count}}")'''
    
    elif error_type == "logic_error":
        if complexity_level == 1:
            code = '''# Buggy Python code with logic error
def find_maximum(numbers):
    """Find maximum value in list"""
    max_val = numbers[0]
    for num in numbers:
        if num < max_val:  # Should be > not <
            max_val = num
    return max_val

# Test
test_list = [3, 7, 2, 9, 1, 5]
maximum = find_maximum(test_list)
print(f"Maximum: {maximum}")
print(f"Expected: 9")'''
        else:
            code = f'''# Advanced Python logic error - Level {complexity_level}
def quicksort(arr, low, high):
    """Quicksort implementation with bug"""
    if low < high:
        pivot = partition(arr, low, high)
        quicksort(arr, low, pivot)  # Bug: should be pivot - 1
        quicksort(arr, pivot + 1, high)

def partition(arr, low, high):
    pivot = arr[high]
    i = low - 1
    for j in range(low, high):
        if arr[j] <= pivot:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]
    arr[i + 1], arr[high] = arr[high], arr[i + 1]
    return i + 1

# Test
test_array = [64, 34, 25, 12, 22, 11, 90]
print(f"Original: {{test_array}}")
quicksort(test_array, 0, len(test_array) - 1)
print(f"Sorted: {{test_array}}")'''
    
    elif error_type == "edge_case_error":
        code = f'''# Python edge case error - Level {complexity_level}
def binary_search(arr, target):
    """Binary search with edge case bugs"""
    left, right = 0, len(arr)  # Bug: should be len(arr) - 1
    
    while left < right:  # Bug: should be left <= right
        mid = (left + right) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid
    
    return -1

# Test with edge cases
test_array = [1, 3, 5, 7, 9, 11, 13, 15]
print(f"Array: {{test_array}}")
print(f"Search 1: {{binary_search(test_array, 1)}}")  # First element
print(f"Search 15: {{binary_search(test_array, 15)}}")  # Last element  
print(f"Search 16: {{binary_search(test_array, 16)}}")  # Not found'''
    
    else:  # indentation_error
        code = '''# Python indentation error
def calculate_area(length, width):
"""Calculate rectangle area"""  # Wrong indentation
    if length > 0 and width > 0:
        area = length * width
return area  # Wrong indentation
    else:
        return 0

# Test
print("Area 5x3:", calculate_area(5, 3))
print("Area 0x5:", calculate_area(0, 5))'''
    
    # Generate test cases
    tests = {
        "question": f"Fix the {error_type.replace('_', ' ')} in this Python code (Level {complexity_level})",
        "error_type": error_type,
        "complexity": complexity_level,
        "test_cases": [
            {"name": "test_basic_functionality", "input": "basic_input", "expected_output": "expected_result"},
            {"name": "test_edge_case", "input": "edge_input", "expected_output": "edge_result"},
            {"name": "test_error_handling", "input": "error_input", "expected_output": "handled_error"},
            {"name": "test_validation", "input": "validation_input", "expected_output": "validation_result"},
            {"name": "test_performance", "input": "performance_input", "expected_output": "performance_result"}
        ]
    }
    
    return code, tests

def generate_java_content(complexity, question_num, error_type, complexity_level):
    """Generate Java-specific content"""
    
    if error_type == "syntax_error":
        code = f'''// Java syntax error - Level {complexity_level}
public class Question{question_num:03d} {{
    public static void main(String[] args) {{
        int result = calculateSum(10, 20)  // Missing semicolon
        System.out.println("Result: " + result);
    }}
    
    public static int calculateSum(int a, int b) {{
        return a + b;
    }}
}}'''
    
    elif error_type == "runtime_error":
        code = f'''// Java runtime error - Level {complexity_level}
public class Question{question_num:03d} {{
    public static void main(String[] args) {{
        String text = null;
        System.out.println("Length: " + text.length());  // NullPointerException
    }}
}}'''
    
    elif error_type == "logic_error":
        code = f'''// Java logic error - Level {complexity_level}
public class Question{question_num:03d} {{
    public static void main(String[] args) {{
        int[] array = {{5, 2, 8, 1, 9}};
        int max = findMinimum(array);  // Function name doesn't match purpose
        System.out.println("Maximum: " + max);
    }}
    
    public static int findMinimum(int[] arr) {{
        int min = arr[0];
        for (int i = 1; i < arr.length; i++) {{
            if (arr[i] > min) {{  // Should be < for minimum
                min = arr[i];
            }}
        }}
        return min;
    }}
}}'''
    
    else:  # edge_case_error or others
        code = f'''// Java edge case error - Level {complexity_level}
public class Question{question_num:03d} {{
    public static void main(String[] args) {{
        int[] array = {{}};  // Empty array
        int sum = calculateSum(array);  // Will cause issues
        System.out.println("Sum: " + sum);
    }}
    
    public static int calculateSum(int[] arr) {{
        int sum = 0;
        for (int i = 0; i <= arr.length; i++) {{  // Off-by-one: should be < not <=
            sum += arr[i];  // ArrayIndexOutOfBoundsException
        }}
        return sum;
    }}
}}'''
    
    tests = {
        "question": f"Fix the {error_type.replace('_', ' ')} in this Java code (Level {complexity_level})",
        "error_type": error_type,
        "complexity": complexity_level,
        "test_cases": [
            {"name": "test_compilation", "input": "compile", "expected_output": "No compilation errors"},
            {"name": "test_basic_functionality", "input": "basic", "expected_output": "expected_result"},
            {"name": "test_edge_cases", "input": "edge", "expected_output": "edge_result"},
            {"name": "test_error_handling", "input": "error", "expected_output": "proper_handling"}
        ]
    }
    
    return code, tests

def generate_c_content(complexity, question_num, error_type, complexity_level):
    """Generate C-specific content"""
    
    if error_type == "syntax_error":
        code = f'''// C syntax error - Level {complexity_level}
#include <stdio.h>

int main() {{
    int a = 10, b = 20;
    int result = a + b  // Missing semicolon
    printf("Result: %d\\n", result);
    return 0;
}}'''
    
    elif error_type == "runtime_error":
        code = f'''// C runtime error - Level {complexity_level}
#include <stdio.h>
#include <stdlib.h>

int main() {{
    int *ptr = malloc(5 * sizeof(int));
    
    for (int i = 0; i <= 5; i++) {{  // Off-by-one: buffer overflow
        ptr[i] = i * 2;
    }}
    
    for (int i = 0; i < 5; i++) {{
        printf("ptr[%d] = %d\\n", i, ptr[i]);
    }}
    
    // Memory leak: forgot free(ptr)
    return 0;
}}'''
    
    elif error_type == "logic_error":
        code = f'''// C logic error - Level {complexity_level}
#include <stdio.h>
#include <string.h>

int main() {{
    char source[] = "Hello, World!";
    char destination[5];  // Too small for source string
    
    strcpy(destination, source);  // Buffer overflow
    printf("Copied: %s\\n", destination);
    
    return 0;
}}'''
    
    else:  # edge_case_error
        code = f'''// C edge case error - Level {complexity_level}
#include <stdio.h>

int factorial(int n) {{
    if (n == 0)
        return 1;
    return n * factorial(n + 1);  // Wrong direction: infinite recursion
}}

int main() {{
    printf("Factorial of 5: %d\\n", factorial(5));
    return 0;
}}'''
    
    tests = {
        "question": f"Fix the {error_type.replace('_', ' ')} in this C code (Level {complexity_level})",
        "error_type": error_type,
        "complexity": complexity_level,
        "test_cases": [
            {"name": "test_compilation", "input": "compile", "expected_output": "No compilation errors"},
            {"name": "test_execution", "input": "run", "expected_output": "Successful execution"},
            {"name": "test_memory_safety", "input": "memory", "expected_output": "No memory errors"},
            {"name": "test_correctness", "input": "correct", "expected_output": "Correct output"}
        ]
    }
    
    return code, tests

def generate_cpp_content(complexity, question_num, error_type, complexity_level):
    """Generate C++-specific content"""
    
    if error_type == "syntax_error":
        code = f'''// C++ syntax error - Level {complexity_level}
#include <iostream>
#include <vector>

int main() {{
    std::vector<int> numbers = {{1, 2, 3, 4, 5}}
    
    for (const auto& num : numbers) {{  // Missing semicolon above
        std::cout << num << " ";
    }}
    
    std::cout << std::endl;
    return 0;
}}'''
    
    elif error_type == "runtime_error":
        code = f'''// C++ runtime error - Level {complexity_level}
#include <iostream>
#include <vector>

int main() {{
    std::vector<int> vec = {{1, 2, 3}};
    
    std::cout << "Element at index 5: " << vec[5] << std::endl;  // Out of bounds
    std::cout << "Vector size: " << vec.size() << std::endl;
    
    return 0;
}}'''
    
    elif error_type == "logic_error":
        code = f'''// C++ logic error - Level {complexity_level}
#include <iostream>
#include <algorithm>
#include <vector>

int main() {{
    std::vector<int> numbers = {{5, 2, 8, 1, 9, 3}};
    
    // Wrong sorting: using greater instead of less
    std::sort(numbers.begin(), numbers.end(), std::greater<int>());
    
    std::cout << "Sorted (ascending): ";
    for (const auto& num : numbers) {{
        std::cout << num << " ";
    }}
    std::cout << std::endl;
    
    return 0;
}}'''
    
    else:  # edge_case_error
        code = f'''// C++ edge case error - Level {complexity_level}
#include <iostream>
#include <memory>

class Node {{
public:
    int data;
    std::shared_ptr<Node> next;
    std::shared_ptr<Node> prev;  // Circular reference potential
    
    Node(int val) : data(val) {{}}
}};

int main() {{
    auto node1 = std::make_shared<Node>(1);
    auto node2 = std::make_shared<Node>(2);
    
    // Create circular reference - memory leak
    node1->next = node2;
    node2->prev = node1;
    
    std::cout << "Nodes created with potential memory leak" << std::endl;
    return 0;
}}'''
    
    tests = {
        "question": f"Fix the {error_type.replace('_', ' ')} in this C++ code (Level {complexity_level})",
        "error_type": error_type,
        "complexity": complexity_level,
        "test_cases": [
            {"name": "test_compilation", "input": "compile", "expected_output": "No compilation errors"},
            {"name": "test_execution", "input": "run", "expected_output": "Successful execution"},
            {"name": "test_memory_management", "input": "memory", "expected_output": "Proper memory management"},
            {"name": "test_modern_cpp", "input": "modern", "expected_output": "Modern C++ practices"}
        ]
    }
    
    return code, tests

def verify_file_counts():
    """Verify that we have the correct number of files"""
    
    print("\\n🔍 Verifying file counts...")
    
    languages = ["python", "java", "c", "cpp"]
    total_files = 0
    
    for language in languages:
        lang_path = BASE_PATH / language
        if lang_path.exists():
            lang_files = sum(1 for _ in lang_path.rglob("*") if _.is_file())
            total_files += lang_files
            print(f"  {language.upper()}: {lang_files} files")
    
    print(f"\\n📊 Total verification: {total_files} files")
    print(f"🎯 Target: 240 files (120 code + 120 tests)")
    
    if total_files >= 240:
        print("✅ File count target achieved!")
    else:
        print(f"⚠️  Need {240 - total_files} more files")

if __name__ == "__main__":
    create_all_demos()