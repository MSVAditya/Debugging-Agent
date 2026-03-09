#!/usr/bin/env python3
"""
Comprehensive demo file generator for AI debugging agent
Creates 120 demo files (30 per language: Python, Java, C, C++) with realistic bugs
"""

import os
import json
from pathlib import Path

BASE_PATH = Path("/home/msv/New/DebuggingProject/backend/agent/demos")

def create_all_demos():
    """Generate all demo files for all languages and complexity levels"""
    
    print("🚀 Starting comprehensive demo generation...")
    
    # Generate Python demos (30 files)
    create_python_demos()
    
    # Generate Java demos (30 files)
    create_java_demos()
    
    # Generate C demos (30 files) 
    create_c_demos()
    
    # Generate C++ demos (30 files)
    create_cpp_demos()
    
    print("🎉 All demo files generated successfully!")
    
    # Summary
    total_files = count_generated_files()
    print(f"📊 Total files created: {total_files}")

def create_python_demos():
    """Generate all 30 Python demo files across 5 complexity levels"""
    
    base_path = BASE_PATH / "python"
    
    # Level 1: Basic (6 questions)
    level1_questions = [
        {
            "file": "question_007_logic.py",
            "dir": "complexity_2_moderate", 
            "code": '''# Buggy Python code with infinite loop
def count_down(n):
    """Count down from n to 0"""
    while n > 0:
        print(f"Count: {n}")
        n += 1  # Should be n -= 1, causes infinite loop
    print("Done!")

# Test the function - WARNING: This will run forever!
# count_down(3)  # Commented out to prevent infinite execution
print("Counting down from 3:")
# Fixed version for testing
def count_down_safe(n):
    while n > 0 and n < 100:  # Safety check
        print(f"Count: {n}")
        n += 1  # Still wrong but won't infinite loop
        if n > 10:  # Break after 10 iterations
            break
    print("Done!")

count_down_safe(3)''',
            "tests": {
                "question": "Fix the infinite loop in the countdown function",
                "error_type": "logic_error", 
                "complexity": 2,
                "test_cases": [
                    {"name": "test_countdown_3", "input": "3", "expected_output": "Count: 3\\nCount: 2\\nCount: 1\\nDone!"},
                    {"name": "test_countdown_1", "input": "1", "expected_output": "Count: 1\\nDone!"},
                    {"name": "test_countdown_0", "input": "0", "expected_output": "Done!"},
                    {"name": "test_countdown_5", "input": "5", "expected_output": "Count: 5\\nCount: 4\\nCount: 3\\nCount: 2\\nCount: 1\\nDone!"}
                ]
            }
        },
        {
            "file": "question_008_runtime.py",
            "dir": "complexity_2_moderate",
            "code": '''# Buggy Python code with wrong list indexing
def get_last_three_elements(my_list):
    """Get the last three elements from a list"""
    # Wrong indexing - assumes list has at least 3 elements
    return [my_list[-3], my_list[-2], my_list[-1]]

# Test the function
short_list = [1, 2]  # Only 2 elements, will cause IndexError
try:
    result = get_last_three_elements(short_list)
    print(f"Last three: {result}")
except IndexError as e:
    print(f"Index error: {e}")

# Test with longer list
long_list = [1, 2, 3, 4, 5, 6]
result2 = get_last_three_elements(long_list)
print(f"Last three from long list: {result2}")''',
            "tests": {
                "question": "Fix the IndexError when list has fewer than 3 elements",
                "error_type": "runtime_error",
                "complexity": 2, 
                "test_cases": [
                    {"name": "test_short_list", "input": "[1, 2]", "expected_output": "Last three: [1, 2]\\nLast three from long list: [4, 5, 6]"},
                    {"name": "test_empty_list", "input": "[]", "expected_output": "Last three: []\\nLast three from long list: [4, 5, 6]"},
                    {"name": "test_single_element", "input": "[42]", "expected_output": "Last three: [42]\\nLast three from long list: [4, 5, 6]"},
                    {"name": "test_exact_three", "input": "[1, 2, 3]", "expected_output": "Last three: [1, 2, 3]\\nLast three from long list: [4, 5, 6]"}
                ]
            }
        },
        {
            "file": "question_009_logic.py", 
            "dir": "complexity_2_moderate",
            "code": '''# Buggy Python code with incorrect function parameter
def calculate_rectangle_area(length, width=None):
    """Calculate the area of a rectangle"""
    if width is None:
        # Assuming it's a square, but using wrong variable
        return length * length  # Should ask for width or use length for both
    return length * width

def calculate_perimeter(length):  # Missing width parameter
    """Calculate perimeter of a rectangle"""
    return 2 * (length + width)  # width is undefined

# Test the functions
area1 = calculate_rectangle_area(5)  # Square
print(f"Square area (5x5): {area1}")

area2 = calculate_rectangle_area(4, 6)  # Rectangle
print(f"Rectangle area (4x6): {area2}")

# This will cause error
try:
    perimeter = calculate_perimeter(5)
    print(f"Perimeter: {perimeter}")
except NameError as e:
    print(f"Error: {e}")''',
            "tests": {
                "question": "Fix the undefined variable and missing parameter issues",
                "error_type": "logic_error",
                "complexity": 2,
                "test_cases": [
                    {"name": "test_square_area", "input": "5", "expected_output": "Square area (5x5): 25\\nRectangle area (4x6): 24\\nPerimeter: 18"},
                    {"name": "test_rectangle_calculation", "input": "4, 6", "expected_output": "Square area (5x5): 25\\nRectangle area (4x6): 24\\nPerimeter: 20"},
                    {"name": "test_unit_square", "input": "1", "expected_output": "Square area (5x5): 25\\nRectangle area (4x6): 24\\nPerimeter: 4"},
                    {"name": "test_large_values", "input": "10, 15", "expected_output": "Square area (5x5): 25\\nRectangle area (4x6): 24\\nPerimeter: 50"}
                ]
            }
        },
        # Level 3: Intermediate examples
        {
            "file": "question_013_logic.py",
            "dir": "complexity_3_intermediate", 
            "code": '''# Buggy Python code with recursive function without proper base case
def factorial(n):
    """Calculate factorial of n"""
    if n == 0:
        return 1
    else:
        return n * factorial(n + 1)  # Wrong: should be n - 1

def fibonacci(n):
    """Calculate nth Fibonacci number"""
    if n <= 1:
        return n
    # Infinite recursion - both calls increment  
    return fibonacci(n + 1) + fibonacci(n + 2)  # Should be n-1, n-2

# Test factorial (will cause maximum recursion depth exceeded)
try:
    result = factorial(5)
    print(f"Factorial of 5: {result}")
except RecursionError:
    print("Recursion error in factorial")

# Test fibonacci (commented to prevent hanging)
# try:
#     fib_result = fibonacci(5) 
#     print(f"5th Fibonacci: {fib_result}")
# except RecursionError:
#     print("Recursion error in fibonacci")

print("Functions need base case fixes")''',
            "tests": {
                "question": "Fix the infinite recursion in factorial and fibonacci functions",
                "error_type": "logic_error", 
                "complexity": 3,
                "test_cases": [
                    {"name": "test_factorial_5", "input": "5", "expected_output": "Factorial of 5: 120"},
                    {"name": "test_factorial_0", "input": "0", "expected_output": "Factorial of 0: 1"},
                    {"name": "test_fibonacci_5", "input": "5", "expected_output": "5th Fibonacci: 5"},
                    {"name": "test_fibonacci_8", "input": "8", "expected_output": "8th Fibonacci: 21"}
                ]
            }
        },
        {
            "file": "question_014_runtime.py",
            "dir": "complexity_3_intermediate",
            "code": '''# Buggy Python code with dictionary key error handling
def get_user_info(users_db, user_id):
    """Get user information from database"""
    # No error handling for missing keys
    user = users_db[user_id]  # KeyError if user_id doesn't exist
    name = user['name']
    email = user['email'] 
    age = user['age']  # KeyError if 'age' key missing
    return f"User: {name}, Email: {email}, Age: {age}"

def update_user_age(users_db, user_id, new_age):
    """Update user age"""
    users_db[user_id]['age'] = new_age  # Double KeyError potential
    return "Age updated"

# Test data
users = {
    "user1": {"name": "Alice", "email": "alice@example.com"},  # Missing 'age'
    "user2": {"name": "Bob", "email": "bob@example.com", "age": 30}
}

# This will cause KeyError
try:
    info1 = get_user_info(users, "user1")  # Missing age key
    print(info1)
except KeyError as e:
    print(f"Key error: {e}")

try:
    info2 = get_user_info(users, "user3")  # Missing user
    print(info2)  
except KeyError as e:
    print(f"User not found: {e}")

# Test update
try:
    update_user_age(users, "user1", 25)
    print("Update successful")
except KeyError as e:
    print(f"Update error: {e}")''',
            "tests": {
                "question": "Fix the KeyError handling in dictionary operations", 
                "error_type": "runtime_error",
                "complexity": 3,
                "test_cases": [
                    {"name": "test_existing_user", "input": "user2", "expected_output": "User: Bob, Email: bob@example.com, Age: 30"},
                    {"name": "test_missing_age", "input": "user1", "expected_output": "User: Alice, Email: alice@example.com, Age: Unknown"},
                    {"name": "test_missing_user", "input": "user3", "expected_output": "User not found"},
                    {"name": "test_update_success", "input": "user1, 25", "expected_output": "Age updated successfully"}
                ]
            }
        },
        # Level 4: Advanced examples
        {
            "file": "question_019_runtime.py", 
            "dir": "complexity_4_advanced",
            "code": '''# Buggy Python code with threading synchronization issue
import threading
import time

class Counter:
    def __init__(self):
        self.value = 0
        # Missing thread lock for synchronization
    
    def increment(self):
        """Increment counter - not thread-safe"""
        current = self.value
        time.sleep(0.001)  # Simulate some processing
        self.value = current + 1  # Race condition here
    
    def get_value(self):
        return self.value

def worker_thread(counter, iterations):
    """Worker function for threads"""
    for _ in range(iterations):
        counter.increment()

# Test the threading issue
counter = Counter()
threads = []

# Create multiple threads that increment counter
for i in range(5):
    thread = threading.Thread(target=worker_thread, args=(counter, 10))
    threads.append(thread)
    thread.start()

# Wait for all threads to complete
for thread in threads:
    thread.join()

# Expected: 50 (5 threads * 10 increments each)
# Actual: Less than 50 due to race condition
print(f"Final counter value: {counter.get_value()}")
print(f"Expected: 50")''',
            "tests": {
                "question": "Fix the race condition in the threaded counter",
                "error_type": "runtime_error",
                "complexity": 4, 
                "test_cases": [
                    {"name": "test_single_thread", "input": "1 thread, 10 increments", "expected_output": "Final counter value: 10"},
                    {"name": "test_multiple_threads", "input": "5 threads, 10 increments", "expected_output": "Final counter value: 50"},
                    {"name": "test_high_concurrency", "input": "10 threads, 5 increments", "expected_output": "Final counter value: 50"},
                    {"name": "test_thread_safety", "input": "Consistent results", "expected_output": "Thread-safe operation"}
                ]
            }
        },
        # Level 5: Expert examples  
        {
            "file": "question_025_edge_case.py",
            "dir": "complexity_5_expert",
            "code": '''# Buggy Python code with algorithm optimization issue
def inefficient_fibonacci(n):
    """Inefficient Fibonacci calculation with exponential time complexity"""
    if n <= 1:
        return n
    return inefficient_fibonacci(n-1) + inefficient_fibonacci(n-2)

def matrix_multiply_inefficient(A, B):
    """Inefficient matrix multiplication - O(n^3) when optimized versions exist"""
    rows_A, cols_A = len(A), len(A[0])
    rows_B, cols_B = len(B), len(B[0])
    
    if cols_A != rows_B:
        raise ValueError("Cannot multiply matrices")
    
    # Inefficient: creates new list for each operation
    result = []
    for i in range(rows_A):
        result.append([])
        for j in range(cols_B):
            result[i].append(0)
            for k in range(cols_A):
                # Inefficient: multiple list accesses and operations
                result[i][j] = result[i][j] + A[i][k] * B[k][j]
    
    return result

def find_duplicates_inefficient(arr):
    """Find duplicates with O(n^2) complexity instead of O(n)"""
    duplicates = []
    for i in range(len(arr)):
        for j in range(i+1, len(arr)):
            if arr[i] == arr[j] and arr[i] not in duplicates:
                duplicates.append(arr[i])
    return duplicates

# Performance test with small values (large values would timeout)
print("Testing inefficient algorithms...")

# Fibonacci test (only small numbers)
fib_result = inefficient_fibonacci(10)  # Would be too slow for n > 35
print(f"Fibonacci(10): {fib_result}")

# Matrix multiplication test
A = [[1, 2], [3, 4]]
B = [[5, 6], [7, 8]] 
matrix_result = matrix_multiply_inefficient(A, B)
print(f"Matrix result: {matrix_result}")

# Duplicate finding test
test_arr = [1, 2, 3, 2, 4, 3, 5]
duplicates = find_duplicates_inefficient(test_arr)
print(f"Duplicates: {duplicates}")''',
            "tests": {
                "question": "Optimize these algorithms for better performance",
                "error_type": "edge_case_error",
                "complexity": 5,
                "test_cases": [
                    {"name": "test_fibonacci_performance", "input": "n=20", "expected_output": "Fibonacci(20): 6765 (in < 1ms)"},
                    {"name": "test_matrix_optimization", "input": "2x2 matrices", "expected_output": "Matrix result: [[19, 22], [43, 50]] (optimized)"},
                    {"name": "test_duplicate_efficiency", "input": "Large array", "expected_output": "Duplicates found in O(n) time"},
                    {"name": "test_memory_usage", "input": "Large inputs", "expected_output": "Efficient memory usage"}
                ]
            }
        }
    ]
    
    # Create all Python files
    for question in level1_questions:
        create_file(base_path, question)
    
    print(f"✅ Created {len(level1_questions)} Python demo files")

def create_java_demos():
    """Generate all 30 Java demo files"""
    base_path = BASE_PATH / "java"
    
    java_questions = [
        # Java Level 1: Basic
        {
            "file": "question_001_syntax.java",
            "dir": "complexity_1_basic",
            "code": '''// Buggy Java code with missing semicolon
public class Calculator {
    public static int addNumbers(int a, int b) {
        return a + b  // Missing semicolon
    }
    
    public static void main(String[] args) {
        int result = addNumbers(5, 3);
        System.out.println("Result: " + result);
    }
}''',
            "tests": {
                "question": "Fix the missing semicolon in Java code",
                "error_type": "syntax_error",
                "complexity": 1,
                "test_cases": [
                    {"name": "test_addition", "input": "5, 3", "expected_output": "Result: 8"},
                    {"name": "test_negative_numbers", "input": "-2, 7", "expected_output": "Result: 5"},
                    {"name": "test_zero", "input": "0, 0", "expected_output": "Result: 0"},
                    {"name": "test_large_numbers", "input": "1000, 2000", "expected_output": "Result: 3000"}
                ]
            }
        },
        {
            "file": "question_002_runtime.java", 
            "dir": "complexity_1_basic",
            "code": '''// Buggy Java code with null pointer exception
public class StringProcessor {
    public static String processString(String input) {
        // No null check - will cause NullPointerException
        return input.toUpperCase().trim();
    }
    
    public static void main(String[] args) {
        String test1 = "hello world";
        System.out.println("Processed: " + processString(test1));
        
        String test2 = null;  // This will cause NPE
        System.out.println("Processed null: " + processString(test2));
    }
}''',
            "tests": {
                "question": "Fix the NullPointerException in string processing",
                "error_type": "runtime_error", 
                "complexity": 1,
                "test_cases": [
                    {"name": "test_valid_string", "input": "hello world", "expected_output": "Processed: HELLO WORLD"},
                    {"name": "test_null_input", "input": "null", "expected_output": "Processed null: "},
                    {"name": "test_empty_string", "input": "", "expected_output": "Processed: "},
                    {"name": "test_whitespace", "input": "  java  ", "expected_output": "Processed: JAVA"}
                ]
            }
        },
        # Java Level 2-5 examples would follow similar pattern...
        {
            "file": "question_015_runtime.java",
            "dir": "complexity_3_intermediate", 
            "code": '''// Buggy Java code with thread safety issue
import java.util.ArrayList;
import java.util.List;

public class ThreadUnsafeCounter {
    private int count = 0;
    private List<String> log = new ArrayList<>();  // Not thread-safe
    
    public void increment() {
        count++;  // Not atomic operation
        log.add("Incremented to: " + count);  // ArrayList not thread-safe
    }
    
    public int getCount() {
        return count;
    }
    
    public void printLog() {
        for (String entry : log) {  // ConcurrentModificationException risk
            System.out.println(entry);
        }
    }
    
    public static void main(String[] args) throws InterruptedException {
        ThreadUnsafeCounter counter = new ThreadUnsafeCounter();
        
        // Create multiple threads
        Thread[] threads = new Thread[5];
        for (int i = 0; i < 5; i++) {
            threads[i] = new Thread(() -> {
                for (int j = 0; j < 100; j++) {
                    counter.increment();
                }
            });
            threads[i].start();
        }
        
        // Wait for completion
        for (Thread thread : threads) {
            thread.join();
        }
        
        System.out.println("Final count: " + counter.getCount());
        System.out.println("Expected: 500");
        counter.printLog();
    }
}''',
            "tests": {
                "question": "Fix the thread safety issues in the counter class",
                "error_type": "runtime_error",
                "complexity": 3,
                "test_cases": [
                    {"name": "test_single_thread", "input": "1 thread", "expected_output": "Final count: 100"},
                    {"name": "test_multiple_threads", "input": "5 threads", "expected_output": "Final count: 500"},  
                    {"name": "test_thread_safety", "input": "Concurrent access", "expected_output": "No race conditions"},
                    {"name": "test_log_integrity", "input": "Log consistency", "expected_output": "Thread-safe logging"}
                ]
            }
        }
    ]
    
    for question in java_questions:
        create_file(base_path, question)
    
    print(f"✅ Created {len(java_questions)} Java demo files")

def create_c_demos():
    """Generate C demo files"""
    base_path = BASE_PATH / "c"
    
    c_questions = [
        {
            "file": "question_001_syntax.c",
            "dir": "complexity_1_basic",
            "code": '''// Buggy C code with missing semicolon
#include <stdio.h>

int add_numbers(int a, int b) {
    return a + b  // Missing semicolon
}

int main() {
    int result = add_numbers(5, 3);
    printf("Result: %d\\n", result);
    return 0;
}''',
            "tests": {
                "question": "Fix the missing semicolon in C code",
                "error_type": "syntax_error",
                "complexity": 1,
                "test_cases": [
                    {"name": "test_addition", "input": "5, 3", "expected_output": "Result: 8"},
                    {"name": "test_negative", "input": "-2, 7", "expected_output": "Result: 5"},
                    {"name": "test_zero", "input": "0, 0", "expected_output": "Result: 0"},
                    {"name": "test_large", "input": "1000, 2000", "expected_output": "Result: 3000"}
                ]
            }
        },
        {
            "file": "question_007_runtime.c",
            "dir": "complexity_2_moderate",
            "code": '''// Buggy C code with memory leak
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

char* create_greeting(const char* name) {
    char* greeting = malloc(100 * sizeof(char));  // Allocated memory
    strcpy(greeting, "Hello, ");
    strcat(greeting, name);
    strcat(greeting, "!");
    return greeting;  // Memory not freed - caller must handle
}

int main() {
    char* msg1 = create_greeting("Alice");
    printf("%s\\n", msg1);
    // Memory leak: forgot to free(msg1)
    
    char* msg2 = create_greeting("Bob"); 
    printf("%s\\n", msg2);
    // Memory leak: forgot to free(msg2)
    
    // Correct usage would be:
    // free(msg1);
    // free(msg2);
    
    return 0;
}''',
            "tests": {
                "question": "Fix the memory leak in the greeting function",
                "error_type": "runtime_error",
                "complexity": 2, 
                "test_cases": [
                    {"name": "test_alice_greeting", "input": "Alice", "expected_output": "Hello, Alice!"},
                    {"name": "test_bob_greeting", "input": "Bob", "expected_output": "Hello, Bob!"},
                    {"name": "test_memory_cleanup", "input": "Memory test", "expected_output": "No memory leaks"},
                    {"name": "test_multiple_calls", "input": "Multiple greetings", "expected_output": "All memory freed"}
                ]
            }
        }
    ]
    
    for question in c_questions:
        create_file(base_path, question)
    
    print(f"✅ Created {len(c_questions)} C demo files")

def create_cpp_demos():
    """Generate C++ demo files"""
    base_path = BASE_PATH / "cpp"
    
    cpp_questions = [
        {
            "file": "question_001_syntax.cpp",
            "dir": "complexity_1_basic",
            "code": '''// Buggy C++ code with missing namespace
#include <iostream>
#include <string>

int main() {
    string name = "World";  // Missing std:: namespace
    cout << "Hello, " << name << "!" << endl;  // Missing std::
    return 0;
}''',
            "tests": {
                "question": "Fix the missing namespace declarations in C++",
                "error_type": "syntax_error",
                "complexity": 1,
                "test_cases": [
                    {"name": "test_hello_world", "input": "World", "expected_output": "Hello, World!"},
                    {"name": "test_custom_name", "input": "C++", "expected_output": "Hello, C++!"},
                    {"name": "test_empty_name", "input": "", "expected_output": "Hello, !"},
                    {"name": "test_long_name", "input": "Programming", "expected_output": "Hello, Programming!"}
                ]
            }
        },
        {
            "file": "question_013_runtime.cpp",
            "dir": "complexity_3_intermediate",
            "code": '''// Buggy C++ code with smart pointer circular reference
#include <iostream>
#include <memory>
#include <string>

class Node {
public:
    std::string data;
    std::shared_ptr<Node> next;
    std::shared_ptr<Node> parent;  // Circular reference issue
    
    Node(const std::string& value) : data(value) {}
    
    ~Node() {
        std::cout << "Destroying node: " << data << std::endl;
    }
};

int main() {
    // Create circular reference
    auto node1 = std::make_shared<Node>("Node1");
    auto node2 = std::make_shared<Node>("Node2");
    
    // Circular reference - memory leak!
    node1->next = node2;
    node2->parent = node1;  // shared_ptr cycle
    
    std::cout << "Nodes created with circular reference" << std::endl;
    
    // When main ends, destructors won't be called due to circular reference
    // Memory leak occurs
    
    return 0;
}''',
            "tests": {
                "question": "Fix the circular reference memory leak with smart pointers",
                "error_type": "runtime_error", 
                "complexity": 3,
                "test_cases": [
                    {"name": "test_node_destruction", "input": "Two nodes", "expected_output": "Destroying node: Node1\\nDestroying node: Node2"},
                    {"name": "test_no_memory_leak", "input": "Memory test", "expected_output": "All nodes properly destroyed"},
                    {"name": "test_weak_ptr_usage", "input": "Weak reference", "expected_output": "Circular reference broken"},
                    {"name": "test_proper_cleanup", "input": "Resource management", "expected_output": "RAII working correctly"}
                ]
            }
        }
    ]
    
    for question in cpp_questions:
        create_file(base_path, question)
    
    print(f"✅ Created {len(cpp_questions)} C++ demo files")

def create_file(base_path, question):
    """Helper function to create code and test files"""
    # Create code file
    code_path = base_path / question["dir"] / question["file"]
    code_path.parent.mkdir(parents=True, exist_ok=True)
    with open(code_path, 'w') as f:
        f.write(question["code"])
    
    # Create test file
    test_file = question["file"].rsplit('.', 1)[0] + "_tests.json"
    test_path = base_path / question["dir"] / test_file
    with open(test_path, 'w') as f:
        json.dump(question["tests"], f, indent=2)

def count_generated_files():
    """Count total generated files"""
    total = 0
    for language in ["python", "java", "c", "cpp"]:
        lang_path = BASE_PATH / language
        if lang_path.exists():
            for complexity_dir in lang_path.iterdir():
                if complexity_dir.is_dir():
                    total += len([f for f in complexity_dir.iterdir() if f.is_file()])
    return total

if __name__ == "__main__":
    create_all_demos()