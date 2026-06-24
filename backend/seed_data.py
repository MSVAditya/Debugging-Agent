#!/usr/bin/env python3
"""
Seed script for DebugMentor — populates realistic problems, submissions, and results.
Run once: python seed_data.py
"""

import sqlite3
import json
import time
import random
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "debugmentor.db")

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

# ─────────────────────────────────────────────────────────────────
# PHASE 1: 9 New Problems
# ─────────────────────────────────────────────────────────────────

NEW_PROBLEMS = [
    # 5 — Reverse Linked List (Python, Medium)
    {
        "title": "Reverse Linked List",
        "lang": "Python",
        "diff": "Medium",
        "time_limit": 45,
        "desc": "The function should reverse a singly linked list in-place and return the new head. The current implementation loses nodes during reversal because it overwrites the next pointer before saving it.",
        "buggy_code": """class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

def reverse_list(head):
    # TODO: Reverse a singly linked list in-place
    # Return the new head of the reversed list
    # Hint: Use three pointers (prev, curr, next_node) to reverse links
    pass
""",
        "test_cases": [
            {"input": "1 2 3 4 5", "expected_output": "5 4 3 2 1"},
            {"input": "1 2", "expected_output": "2 1"},
            {"input": "1", "expected_output": "1"},
            {"input": "10 20 30", "expected_output": "30 20 10"},
        ],
        "hints": [
            "What happens to curr.next after you overwrite it?",
            "You need to save the next node BEFORE changing the pointer",
            "Use a temporary variable: nxt = curr.next before curr.next = prev",
        ],
    },
    # 6 — Fibonacci Memoization (Python, Easy)
    {
        "title": "Fibonacci Memoization",
        "lang": "Python",
        "diff": "Easy",
        "time_limit": 30,
        "desc": "Compute the N-th Fibonacci number efficiently. The current recursive solution has exponential time complexity and will time out for n > 35. Fix it using memoization or iteration.",
        "buggy_code": """def fibonacci(n):
    # TODO: Return the N-th Fibonacci number efficiently
    # fibonacci(0) = 0, fibonacci(1) = 1
    # fibonacci(n) = fibonacci(n-1) + fibonacci(n-2)
    # Hint: A naive recursive approach is too slow; use memoization or iteration
    pass

n = int(input())
print(fibonacci(n))
""",
        "test_cases": [
            {"input": "0", "expected_output": "0"},
            {"input": "1", "expected_output": "1"},
            {"input": "10", "expected_output": "55"},
            {"input": "30", "expected_output": "832040"},
            {"input": "50", "expected_output": "12586269025"},
        ],
        "hints": [
            "The recursive calls recompute the same values many times",
            "Store already-computed results in a dictionary or list",
            "Use functools.lru_cache or a simple memo dict",
        ],
    },
    # 7 — Matrix Spiral Traversal (Python, Hard)
    {
        "title": "Matrix Spiral Traversal",
        "lang": "Python",
        "diff": "Hard",
        "time_limit": 60,
        "desc": "Print all elements of an MxN matrix in spiral order (right, down, left, up). The current code has off-by-one errors on boundary updates, causing elements to be skipped or repeated.",
        "buggy_code": """def spiral_order(matrix):
    # TODO: Return all elements of the matrix in spiral order
    # Traverse: right across top row, down right column, left across bottom row, up left column
    # Hint: Use four boundary variables (top, bottom, left, right)
    pass

import ast, sys
matrix = ast.literal_eval(input())
print(spiral_order(matrix))
""",
        "test_cases": [
            {"input": "[[1,2,3],[4,5,6],[7,8,9]]", "expected_output": "[1, 2, 3, 6, 9, 8, 7, 4, 5]"},
            {"input": "[[1,2,3,4]]", "expected_output": "[1, 2, 3, 4]"},
            {"input": "[[1],[2],[3]]", "expected_output": "[1, 2, 3]"},
        ],
        "hints": [
            "Initialize bottom = len(matrix) - 1 and right = len(matrix[0]) - 1",
            "When traversing left and up, check top < bottom and left < right again",
            "Use inclusive bounds: range(left, right+1) for the top row, etc.",
        ],
    },
    # 8 — Palindrome String Check (C, Easy)
    {
        "title": "Palindrome String Check",
        "lang": "C",
        "diff": "Easy",
        "time_limit": 30,
        "desc": "Check if a given string is a palindrome. The current code has an off-by-one error in the loop comparison that causes it to either miss characters or access out-of-bounds memory.",
        "buggy_code": """#include <stdio.h>
#include <string.h>

int main() {
    // TODO: Read a string and check if it is a palindrome
    // Print "Yes" if palindrome, "No" otherwise
    // Hint: Compare characters from both ends moving inward

    return 0;
}
""",
        "test_cases": [
            {"input": "racecar", "expected_output": "Yes"},
            {"input": "hello", "expected_output": "No"},
            {"input": "madam", "expected_output": "Yes"},
            {"input": "a", "expected_output": "Yes"},
            {"input": "ab", "expected_output": "No"},
        ],
        "hints": [
            "The loop should only go to len/2",
            "str[len] is the null terminator '\\0', not a valid character",
            "Compare str[i] with str[len - 1 - i]",
        ],
    },
    # 9 — Dynamic Memory Leak (C, Medium)
    {
        "title": "Dynamic Memory Leak",
        "lang": "C",
        "diff": "Medium",
        "time_limit": 45,
        "desc": "Read N integers into a dynamically allocated array, compute the sum, and print it. The current code allocates memory but never frees it, and has incorrect pointer arithmetic that causes a segmentation fault on large inputs.",
        "buggy_code": """#include <stdio.h>
#include <stdlib.h>

int main() {
    // TODO: Read N integers into a dynamically allocated array and print their sum
    // Input format: first line is N, second line has N space-separated integers
    // Output: print the sum
    // Hint: Use malloc to allocate memory, and don't forget to free it

    return 0;
}
""",
        "test_cases": [
            {"input": "5\n1 2 3 4 5", "expected_output": "15"},
            {"input": "3\n10 20 30", "expected_output": "60"},
            {"input": "1\n42", "expected_output": "42"},
            {"input": "4\n-1 -2 3 4", "expected_output": "4"},
        ],
        "hints": [
            "malloc(n) allocates n BYTES, not n integers",
            "Use malloc(n * sizeof(int)) to allocate the right amount",
            "Don't forget to free(arr) before return",
        ],
    },
    # 10 — Two Sum Using Map (C++, Easy)
    {
        "title": "Two Sum Using Map",
        "lang": "C++",
        "diff": "Easy",
        "time_limit": 30,
        "desc": "Given an array and a target sum, find two indices whose values add up to the target. Print the indices (0-indexed). The current code returns wrong indices because it checks the map before inserting, causing it to miss the complement or return the same index twice.",
        "buggy_code": """#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;

int main() {
    // TODO: Given N numbers and a target, find two indices whose values sum to target
    // Input: first line has N and target, second line has N space-separated integers
    // Output: print the two 0-indexed indices, or "-1 -1" if no solution
    // Hint: Use a hash map to store seen values and their indices

    return 0;
}
""",
        "test_cases": [
            {"input": "4 9\n2 7 11 15", "expected_output": "0 1"},
            {"input": "3 6\n3 2 4", "expected_output": "1 2"},
            {"input": "2 6\n3 3", "expected_output": "0 1"},
            {"input": "3 10\n1 2 3", "expected_output": "-1 -1"},
        ],
        "hints": [
            "If you insert before checking, you might find the element itself as its own complement",
            "Check the map BEFORE inserting the current element",
            "For duplicate values like [3,3] with target 6, order of check vs insert matters",
        ],
    },
    # 11 — Stack Bracket Validator (C++, Medium)
    {
        "title": "Stack Bracket Validator",
        "lang": "C++",
        "diff": "Medium",
        "time_limit": 45,
        "desc": "Validate whether a string of brackets ()[]{}  is balanced. The current code crashes on edge cases: it doesn't check for empty stack before popping, and mishandles the closing bracket matching logic.",
        "buggy_code": """#include <iostream>
#include <stack>
#include <string>
using namespace std;

int main() {
    // TODO: Read a string of brackets ()[]{}  and check if it is balanced
    // Print "Yes" if balanced, "No" otherwise
    // Hint: Use a stack to match opening and closing brackets
    // Edge cases: empty string is balanced, unmatched closing bracket, leftover opening brackets

    return 0;
}
""",
        "test_cases": [
            {"input": "([]{})", "expected_output": "Yes"},
            {"input": "([)]", "expected_output": "No"},
            {"input": "{}", "expected_output": "Yes"},
            {"input": ")", "expected_output": "No"},
            {"input": "((", "expected_output": "No"},
            {"input": "", "expected_output": "Yes"},
        ],
        "hints": [
            "What happens when you call st.top() on an empty stack?",
            "Check st.empty() before accessing the top element",
            "After processing all characters, the stack should be empty for a valid string",
        ],
    },
    # 12 — Recursive Factorial Overflow (Java, Easy)
    {
        "title": "Recursive Factorial Overflow",
        "lang": "Java",
        "diff": "Easy",
        "time_limit": 30,
        "desc": "Compute the factorial of N. The current code uses int which overflows for N >= 13, and is missing a base case for N=0, causing a StackOverflowError.",
        "buggy_code": """import java.util.Scanner;

public class Solution {
    public static long factorial(int n) {
        // TODO: Compute the factorial of N
        // Return n! as a long to handle large values
        // Hint: Add a base case and use long instead of int to avoid overflow
        return 0;
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        System.out.println(factorial(n));
    }
}
""",
        "test_cases": [
            {"input": "0", "expected_output": "1"},
            {"input": "1", "expected_output": "1"},
            {"input": "5", "expected_output": "120"},
            {"input": "10", "expected_output": "3628800"},
            {"input": "20", "expected_output": "2432902008176640000"},
        ],
        "hints": [
            "Every recursion needs a base case — what is 0! ?",
            "int overflows at 2^31-1 — use long for larger factorials",
            "Add: if (n <= 1) return 1; as the base case",
        ],
    },
    # 13 — Reverse String (Java, Easy)
    {
        "title": "Reverse String",
        "lang": "Java",
        "diff": "Easy",
        "time_limit": 30,
        "desc": "Read a string from stdin and print it reversed. The current code has an off-by-one error in the loop that reverses the character array.",
        "buggy_code": """import java.util.Scanner;

public class Solution {
    public static String reverse(String s) {
        // TODO: Reverse the string and return it
        // Hint: Convert to char array, swap characters from both ends
        return "";
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        String s = sc.nextLine();
        System.out.println(reverse(s));
    }
}
""",
        "test_cases": [
            {"input": "hello", "expected_output": "olleh"},
            {"input": "abcd", "expected_output": "dcba"},
            {"input": "a", "expected_output": "a"},
        ],
        "hints": [
            "Array indices in Java go from 0 to length - 1",
            "If right starts at arr.length, arr[right] is out of bounds",
            "Initialize right = arr.length - 1 to point to the last valid index",
        ],
    },
    # 14 — Find Maximum in Array (Java, Easy)
    {
        "title": "Find Maximum in Array",
        "lang": "Java",
        "diff": "Easy",
        "time_limit": 30,
        "desc": "Read n integers and print the maximum value. The current code initializes max to 0, which fails for arrays with all negative numbers.",
        "buggy_code": """import java.util.Scanner;

public class Solution {
    public static int findMax(int[] arr) {
        // TODO: Find and return the maximum value in the array
        // Hint: Think about what initial value max should have
        return 0;
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        int[] arr = new int[n];
        for (int i = 0; i < n; i++) {
            arr[i] = sc.nextInt();
        }
        System.out.println(findMax(arr));
    }
}
""",
        "test_cases": [
            {"input": "5\n3 1 4 1 5", "expected_output": "5"},
            {"input": "3\n-2 -5 -1", "expected_output": "-1"},
            {"input": "1\n42", "expected_output": "42"},
        ],
        "hints": [
            "What happens when all numbers are negative and max starts at 0?",
            "Initialize max to the first element instead of 0",
            "Set max = arr[0] and start the loop from index 1",
        ],
    },
    # 15 — Count Vowels (Java, Easy)
    {
        "title": "Count Vowels",
        "lang": "Java",
        "diff": "Easy",
        "time_limit": 30,
        "desc": "Read a string and print the number of vowels (a, e, i, o, u). The current code only checks uppercase vowels, so lowercase input always returns 0.",
        "buggy_code": """import java.util.Scanner;

public class Solution {
    public static int countVowels(String s) {
        // TODO: Count and return the number of vowels (a, e, i, o, u) in the string
        // Hint: Check each character — remember to handle both cases
        return 0;
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        String s = sc.nextLine();
        System.out.println(countVowels(s));
    }
}
""",
        "test_cases": [
            {"input": "hello", "expected_output": "2"},
            {"input": "aeiou", "expected_output": "5"},
            {"input": "xyz", "expected_output": "0"},
        ],
        "hints": [
            "The code only checks uppercase vowels — what about lowercase?",
            "Convert the character to lowercase before comparing, or check both cases",
            "Use Character.toLowerCase(c) or add lowercase checks: c == 'a' || c == 'e' ...",
        ],
    },
]

# ─────────────────────────────────────────────────────────────────
# PHASE 2: Student Submissions
# ─────────────────────────────────────────────────────────────────

# Students 3-10 (ids). Student 1 already has data, student 2 is instructor.
STUDENT_IDS = [3, 4, 5, 6, 7, 8, 9, 10]

# Student profiles — strengths, activity levels
STUDENT_PROFILES = {
    3:  {"name": "Ravi Kumar",   "strength": ["Python"],        "activity": "high",   "skill": 0.75},
    4:  {"name": "Priya Mehta",  "strength": ["Python", "Java"],"activity": "high",   "skill": 0.80},
    5:  {"name": "Arjun Singh",  "strength": ["C++", "C"],      "activity": "high",   "skill": 0.70},
    6:  {"name": "Sita Reddy",   "strength": ["Python"],        "activity": "medium", "skill": 0.55},
    7:  {"name": "Kiran Teja",   "strength": ["C++", "Java"],   "activity": "medium", "skill": 0.65},
    8:  {"name": "Ananya Das",   "strength": ["Python", "C"],   "activity": "medium", "skill": 0.60},
    9:  {"name": "Rohit Sharma", "strength": ["Java"],          "activity": "low",    "skill": 0.45},
    10: {"name": "Deepa Nair",   "strength": ["Python", "C++"], "activity": "low",    "skill": 0.50},
}

# Fixed code samples for each problem (maps problem_id -> fixed code)
FIXED_CODE = {
    # Problem 1: Binary Search Boundary Error (Python)
    1: """def binary_search(arr, target):
    left, right = 0, len(arr) - 1
    while left <= right:
        mid = (left + right) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return -1""",

    # Problem 2: Array Bounds Violation (C)
    2: """#include <stdio.h>
int main() {
    int n, sum = 0;
    scanf("%d", &n);
    int arr[n];
    for(int i = 0; i < n; i++) {
        scanf("%d", &arr[i]);
        sum += arr[i];
    }
    printf("%d", sum);
    return 0;
}""",

    # Problem 3: String Equality Reference Bug (Java)
    3: """public class Solution {
    public static boolean isEqual(String a, String b) {
        return a.equals(b);
    }
}""",

    # Problem 4: Merge Sort TLE (Python)
    4: """def sort(arr):
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    left = sort(arr[:mid])
    right = sort(arr[mid:])
    return merge(left, right)

def merge(left, right):
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result""",

    # Problem 5: Reverse Linked List (Python)
    5: """class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

def reverse_list(head):
    prev = None
    curr = head
    while curr:
        nxt = curr.next
        curr.next = prev
        prev = curr
        curr = nxt
    return prev""",

    # Problem 6: Fibonacci Memoization (Python)
    6: """from functools import lru_cache

@lru_cache(maxsize=None)
def fibonacci(n):
    if n == 0:
        return 0
    if n == 1:
        return 1
    return fibonacci(n-1) + fibonacci(n-2)

n = int(input())
print(fibonacci(n))""",

    # Problem 7: Matrix Spiral Traversal (Python)
    7: """def spiral_order(matrix):
    if not matrix:
        return []
    result = []
    top, bottom = 0, len(matrix) - 1
    left, right = 0, len(matrix[0]) - 1
    while top <= bottom and left <= right:
        for i in range(left, right + 1):
            result.append(matrix[top][i])
        top += 1
        for i in range(top, bottom + 1):
            result.append(matrix[i][right])
        right -= 1
        if top <= bottom:
            for i in range(right, left - 1, -1):
                result.append(matrix[bottom][i])
            bottom -= 1
        if left <= right:
            for i in range(bottom, top - 1, -1):
                result.append(matrix[i][left])
            left += 1
    return result

import ast, sys
matrix = ast.literal_eval(input())
print(spiral_order(matrix))""",

    # Problem 8: Palindrome String Check (C)
    8: """#include <stdio.h>
#include <string.h>

int main() {
    char str[100];
    scanf("%s", str);
    int len = strlen(str);
    int is_palindrome = 1;
    for (int i = 0; i < len / 2; i++) {
        if (str[i] != str[len - 1 - i]) {
            is_palindrome = 0;
            break;
        }
    }
    if (is_palindrome)
        printf("Yes");
    else
        printf("No");
    return 0;
}""",

    # Problem 9: Dynamic Memory Leak (C)
    9: """#include <stdio.h>
#include <stdlib.h>

int main() {
    int n;
    scanf("%d", &n);
    int *arr = malloc(n * sizeof(int));
    for (int i = 0; i < n; i++) {
        scanf("%d", &arr[i]);
    }
    int sum = 0;
    for (int i = 0; i < n; i++) {
        sum = sum + *(arr + i);
    }
    printf("%d", sum);
    free(arr);
    return 0;
}""",

    # Problem 10: Two Sum Using Map (C++)
    10: """#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;

int main() {
    int n, target;
    cin >> n >> target;
    vector<int> nums(n);
    for (int i = 0; i < n; i++) cin >> nums[i];

    unordered_map<int, int> seen;
    for (int i = 0; i < n; i++) {
        int comp = target - nums[i];
        if (seen.count(comp)) {
            cout << seen[comp] << " " << i << endl;
            return 0;
        }
        seen[nums[i]] = i;
    }
    cout << "-1 -1" << endl;
    return 0;
}""",

    # Problem 11: Stack Bracket Validator (C++)
    11: """#include <iostream>
#include <stack>
#include <string>
using namespace std;

int main() {
    string s;
    cin >> s;
    stack<char> st;
    for (int i = 0; i < s.size(); i++) {
        char c = s[i];
        if (c == '(' || c == '[' || c == '{') {
            st.push(c);
        } else {
            if (st.empty()) { cout << "No"; return 0; }
            char top = st.top();
            st.pop();
            if (c == ')' && top != '(') { cout << "No"; return 0; }
            if (c == ']' && top != '[') { cout << "No"; return 0; }
            if (c == '}' && top != '{') { cout << "No"; return 0; }
        }
    }
    cout << (st.empty() ? "Yes" : "No");
    return 0;
}""",

    # Problem 12: Recursive Factorial Overflow (Java)
    12: """import java.util.Scanner;

public class Solution {
    public static long factorial(int n) {
        if (n <= 1) return 1;
        return (long) n * factorial(n - 1);
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        System.out.println(factorial(n));
    }
}""",

    # Problem 13: Reverse String (Java)
    13: """import java.util.Scanner;

public class Solution {
    public static String reverse(String s) {
        char[] arr = s.toCharArray();
        int left = 0, right = arr.length - 1;
        while (left < right) {
            char tmp = arr[left];
            arr[left] = arr[right];
            arr[right] = tmp;
            left++;
            right--;
        }
        return new String(arr);
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        String s = sc.nextLine();
        System.out.println(reverse(s));
    }
}""",

    # Problem 14: Find Maximum in Array (Java)
    14: """import java.util.Scanner;

public class Solution {
    public static int findMax(int[] arr) {
        int max = arr[0];
        for (int i = 1; i < arr.length; i++) {
            if (arr[i] > max) {
                max = arr[i];
            }
        }
        return max;
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        int[] arr = new int[n];
        for (int i = 0; i < n; i++) {
            arr[i] = sc.nextInt();
        }
        System.out.println(findMax(arr));
    }
}""",

    # Problem 15: Count Vowels (Java)
    15: """import java.util.Scanner;

public class Solution {
    public static int countVowels(String s) {
        int count = 0;
        for (int i = 0; i < s.length(); i++) {
            char c = Character.toLowerCase(s.charAt(i));
            if (c == 'a' || c == 'e' || c == 'i' || c == 'o' || c == 'u') {
                count++;
            }
        }
        return count;
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        String s = sc.nextLine();
        System.out.println(countVowels(s));
    }
}""",
}

# Root cause explanations per problem
ROOT_CAUSES = {
    1: "The loop condition `left < right` with `left = mid` causes an infinite loop when `left == mid`. Need `left = mid + 1` and `right = mid - 1` with `left <= right`.",
    2: "Loop condition `i <= n` causes out-of-bounds access. Array indices go from 0 to n-1, so the condition should be `i < n`.",
    3: "Using `==` compares object references, not string content. Java strings created at runtime are different objects. Use `.equals()` for content comparison.",
    4: "Bubble sort is O(n^2) which times out on large inputs. Need to implement merge sort (O(n log n)) using divide and conquer.",
    5: "The code overwrites `curr.next = prev` before saving the original next pointer, so `curr = curr.next` follows the already-modified pointer (which is `prev`). Must save `nxt = curr.next` first.",
    6: "The recursive solution recomputes fibonacci(k) exponentially many times. Adding memoization via `@lru_cache` or a dictionary reduces it to O(n).",
    7: "Using exclusive bounds (`bottom = len(matrix)`, `right = len(matrix[0])`) causes index-out-of-range when accessing `matrix[bottom]` and `matrix[i][right]`. Must use inclusive bounds and add boundary checks.",
    8: "Loop runs `i <= len` which accesses `str[len]` (the null terminator). Also `str[len - i]` when i=0 is `str[len]`. Fix: loop `i < len/2`, compare `str[i]` with `str[len-1-i]`.",
    9: "`malloc(n)` allocates n bytes, but `int` is 4 bytes. Need `malloc(n * sizeof(int))`. Also missing `free(arr)` causes a memory leak.",
    10: "Inserting into the map BEFORE checking for the complement means an element can match itself. For [3,3] with target 6, the first 3 gets inserted, then its complement 3 is found in the map pointing to itself. Check FIRST, then insert.",
    11: "Calling `st.top()` on an empty stack (e.g., input `)`) causes undefined behavior / crash. Must check `st.empty()` before popping. Also, after the loop, need to check `st.empty()` — leftover opening brackets mean invalid.",
    12: "Missing base case: `factorial(0)` recurses to `factorial(-1)`, then `-2`, etc. — infinite recursion causing StackOverflowError. Also `int` overflows for n >= 13. Use `long` and add `if (n <= 1) return 1`.",
    13: "`right` is initialized to `arr.length` instead of `arr.length - 1`, causing an ArrayIndexOutOfBoundsException when accessing `arr[right]`. The last valid index is `length - 1`.",
    14: "`max` is initialized to `0` instead of `arr[0]`. When all elements are negative, 0 is never exceeded, so the function returns 0 instead of the actual maximum.",
    15: "The code only checks uppercase vowels (`'A'`, `'E'`, etc.) but the input is lowercase. Since `'a' != 'A'` in Java, no vowels are ever counted. Must convert to lowercase or check both cases.",
}

# Explanations per problem
EXPLANATIONS = {
    1: "Fixed the binary search by using inclusive bounds (`right = len(arr) - 1`, `left <= right`) and ensuring the search window always shrinks (`left = mid + 1`, `right = mid - 1`).",
    2: "Changed loop condition from `i <= n` to `i < n` to prevent out-of-bounds array access. In C, an array of size n has valid indices 0 through n-1.",
    3: "Replaced `==` with `.equals()` for string content comparison. The `==` operator in Java compares object references, not the actual string content.",
    4: "Replaced the O(n^2) bubble sort with O(n log n) merge sort. The merge sort divides the array in half recursively and merges sorted halves back together.",
    5: "Added `nxt = curr.next` before overwriting `curr.next = prev`. This preserves the reference to the next node so we can advance the traversal correctly.",
    6: "Added `@lru_cache(maxsize=None)` decorator to memoize previously computed Fibonacci values, reducing time complexity from O(2^n) to O(n).",
    7: "Fixed boundary initialization to use inclusive bounds (bottom = len-1, right = len[0]-1) and added inner boundary checks before traversing left and up directions.",
    8: "Fixed loop to run `i < len/2` instead of `i <= len`, and comparison to use `str[len-1-i]` instead of `str[len-i]` to avoid accessing the null terminator.",
    9: "Changed `malloc(n)` to `malloc(n * sizeof(int))` to allocate correct memory size for n integers, and added `free(arr)` before return to prevent memory leak.",
    10: "Moved the map lookup before the insertion. Now we check if the complement exists in the map FIRST, then insert the current element. This prevents an element from matching itself.",
    11: "Added `st.empty()` check before calling `st.top()` to prevent undefined behavior on empty stack. Also added final check `st.empty()` after the loop to catch unmatched opening brackets.",
    12: "Added base case `if (n <= 1) return 1` to stop recursion, and changed return type from `int` to `long` to handle factorials up to 20! without overflow.",
    13: "Changed `right = arr.length` to `right = arr.length - 1` so the swap loop starts at the last valid index instead of going out of bounds.",
    14: "Changed `int max = 0` to `int max = arr[0]` so the initial maximum is the first element, correctly handling arrays with all negative numbers.",
    15: "Added `Character.toLowerCase(c)` before the vowel check so both uppercase and lowercase vowels are counted.",
}

# Map problem lang for submissions
PROBLEM_LANG = {
    1: "Python", 2: "C", 3: "Java", 4: "Python",
    5: "Python", 6: "Python", 7: "Python",
    8: "C", 9: "C",
    10: "C++", 11: "C++",
    12: "Java", 13: "Java", 14: "Java", 15: "Java",
}


def generate_timestamp(days_ago_min, days_ago_max):
    """Generate a timestamp between days_ago_min and days_ago_max days in the past."""
    now = time.time()
    min_t = now - days_ago_max * 86400
    max_t = now - days_ago_min * 86400
    return random.uniform(min_t, max_t)


def generate_submissions(conn, all_problem_ids):
    """Generate realistic submissions for students 3-10."""
    random.seed(42)  # Reproducible

    activity_map = {"high": (10, 15), "medium": (7, 10), "low": (5, 8)}

    all_submissions = []

    for sid in STUDENT_IDS:
        profile = STUDENT_PROFILES[sid]
        skill = profile["skill"]
        min_subs, max_subs = activity_map[profile["activity"]]
        num_subs = random.randint(min_subs, max_subs)

        # Pick which problems this student attempted
        # Prefer problems in their strong languages
        strong_probs = [pid for pid in all_problem_ids if PROBLEM_LANG.get(pid, "") in profile["strength"]]
        weak_probs = [pid for pid in all_problem_ids if PROBLEM_LANG.get(pid, "") not in profile["strength"]]

        # Select problems: mostly strong, some weak
        n_strong = min(len(strong_probs), max(num_subs * 2 // 3, 3))
        n_weak = min(len(weak_probs), num_subs - n_strong)
        chosen_strong = random.sample(strong_probs, min(n_strong, len(strong_probs)))
        chosen_weak = random.sample(weak_probs, min(n_weak, len(weak_probs)))
        chosen = chosen_strong + chosen_weak
        random.shuffle(chosen)

        # For some problems, student submits multiple times (retry)
        submissions_plan = []
        for pid in chosen:
            # 30% chance of a second attempt
            attempts = 1 + (1 if random.random() < 0.3 else 0)
            for _ in range(attempts):
                submissions_plan.append(pid)

        # Trim or pad to desired count
        if len(submissions_plan) > num_subs:
            submissions_plan = submissions_plan[:num_subs]
        elif len(submissions_plan) < num_subs:
            extras = random.choices(chosen, k=num_subs - len(submissions_plan))
            submissions_plan.extend(extras)

        # Spread timestamps over the last 60 days
        for idx, pid in enumerate(submissions_plan):
            lang = PROBLEM_LANG.get(pid, "Python")
            is_strong = lang in profile["strength"]
            # Pass probability: higher for strong langs, higher skill
            pass_prob = skill + (0.15 if is_strong else -0.10)
            # Later attempts on same problem are more likely to pass
            prior_attempts_on_this = sum(1 for s in all_submissions if s["user_id"] == sid and s["problem_id"] == pid)
            pass_prob += prior_attempts_on_this * 0.15
            pass_prob = min(pass_prob, 0.95)

            passed = random.random() < pass_prob
            confidence = random.choice([85, 90, 90, 95, 100]) if passed else random.choice([30, 40, 50, 60, 70])
            attempts_count = 1 if passed else random.choice([1, 2, 3])

            # Timestamp: spread across 60 days, roughly ordered
            ts = generate_timestamp(
                max(1, 60 - idx * (60 // max(num_subs, 1)) - random.randint(0, 5)),
                max(2, 60 - idx * (60 // max(num_subs, 1)) + random.randint(0, 5))
            )

            all_submissions.append({
                "user_id": sid,
                "problem_id": pid,
                "lang": lang,
                "passed": passed,
                "confidence": confidence,
                "attempts": attempts_count,
                "timestamp": ts,
            })

    # Sort by timestamp for realistic ordering
    all_submissions.sort(key=lambda x: x["timestamp"])

    # Now insert
    inserted = 0
    for sub in all_submissions:
        pid = sub["problem_id"]
        lang = sub["lang"]
        status = "passed" if sub["passed"] else "debugged"
        code = FIXED_CODE.get(pid, "# code") if sub["passed"] else (
            # Use buggy code for failed attempts
            next((p["buggy_code"] for p in NEW_PROBLEMS if p["title"] == get_problem_title(conn, pid)), "# buggy code")
            if pid > 4 else get_buggy_code(conn, pid)
        )

        cursor = conn.execute(
            """INSERT INTO submissions (user_id, problem_id, code, language, status, problem_desc, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (sub["user_id"], pid, code, lang, status, "", sub["timestamp"])
        )
        sub_id = cursor.lastrowid

        # Insert result
        fixed = FIXED_CODE.get(pid, "")
        expl = EXPLANATIONS.get(pid, "Code was analyzed and fixed.")
        root = ROOT_CAUSES.get(pid, "Bug identified and corrected.")

        conn.execute(
            """INSERT INTO results (submission_id, fixed_code, explanation, root_cause,
                                    confidence, tests_passed, test_results_json, attempts,
                                    agent_used, execution_time, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (sub_id,
             fixed if sub["passed"] else code,  # failed attempts return original code
             expl if sub["passed"] else "The AI attempted to fix the code but the fix did not pass all test cases.",
             root if sub["passed"] else "Further debugging required.",
             sub["confidence"],
             1 if sub["passed"] else 0,
             json.dumps([]),
             sub["attempts"],
             1,  # agent_used
             round(random.uniform(1.5, 8.0), 2),
             sub["timestamp"] + random.uniform(2, 15))  # result a few seconds after submission
        )
        inserted += 1

    return inserted


def get_problem_title(conn, pid):
    row = conn.execute("SELECT title FROM problems WHERE id = ?", (pid,)).fetchone()
    return row["title"] if row else ""


def get_buggy_code(conn, pid):
    row = conn.execute("SELECT buggy_code FROM problems WHERE id = ?", (pid,)).fetchone()
    return row["buggy_code"] if row else "# code"


def sync_counters(conn):
    """Phase 3: Sync all counters to match actual data."""

    # 1. problems.subs = count of submissions for that problem
    conn.execute("""
        UPDATE problems SET subs = (
            SELECT COUNT(*) FROM submissions WHERE submissions.problem_id = problems.id
        )
    """)

    # 2. problems.fix_rate = percentage of submissions that passed
    conn.execute("""
        UPDATE problems SET fix_rate = COALESCE((
            SELECT ROUND(
                SUM(CASE WHEN r.tests_passed = 1 THEN 1.0 ELSE 0.0 END) / COUNT(*) * 100
            )
            FROM submissions s
            JOIN results r ON r.submission_id = s.id
            WHERE s.problem_id = problems.id
        ), 0)
    """)

    # 3. users.submissions_count = actual submission count
    conn.execute("""
        UPDATE users SET submissions_count = (
            SELECT COUNT(*) FROM submissions WHERE submissions.user_id = users.id
        ) WHERE role = 'student'
    """)

    # 4. users.solved = distinct problems with at least one passed submission
    conn.execute("""
        UPDATE users SET solved = (
            SELECT COUNT(DISTINCT s.problem_id)
            FROM submissions s
            JOIN results r ON r.submission_id = s.id
            WHERE s.user_id = users.id AND r.tests_passed = 1 AND s.problem_id IS NOT NULL
        ) WHERE role = 'student'
    """)

    # 5. users.score = 50 per solved problem + 10 per passed submission
    conn.execute("""
        UPDATE users SET score = COALESCE((
            SELECT
                (SELECT COUNT(DISTINCT s2.problem_id) FROM submissions s2 JOIN results r2 ON r2.submission_id = s2.id WHERE s2.user_id = users.id AND r2.tests_passed = 1 AND s2.problem_id IS NOT NULL) * 50
                +
                (SELECT COUNT(*) FROM submissions s3 JOIN results r3 ON r3.submission_id = s3.id WHERE s3.user_id = users.id AND r3.tests_passed = 1) * 10
        ), 0) WHERE role = 'student'
    """)

    # 6. users.streak — based on activity spread: high=5-7, medium=2-4, low=0-1
    for sid, prof in STUDENT_PROFILES.items():
        if prof["activity"] == "high":
            streak = random.randint(5, 8)
        elif prof["activity"] == "medium":
            streak = random.randint(2, 4)
        else:
            streak = random.randint(0, 1)
        conn.execute("UPDATE users SET streak = ? WHERE id = ?", (streak, sid))

    # Also fix student 1 (who has real data)
    conn.execute("""
        UPDATE users SET
            submissions_count = (SELECT COUNT(*) FROM submissions WHERE user_id = 1),
            solved = (SELECT COUNT(DISTINCT s.problem_id) FROM submissions s JOIN results r ON r.submission_id = s.id WHERE s.user_id = 1 AND r.tests_passed = 1 AND s.problem_id IS NOT NULL),
            score = COALESCE((
                (SELECT COUNT(DISTINCT s.problem_id) FROM submissions s JOIN results r ON r.submission_id = s.id WHERE s.user_id = 1 AND r.tests_passed = 1 AND s.problem_id IS NOT NULL) * 50
                + (SELECT COUNT(*) FROM submissions s JOIN results r ON r.submission_id = s.id WHERE s.user_id = 1 AND r.tests_passed = 1) * 10
            ), 0)
        WHERE id = 1
    """)


def main():
    conn = get_conn()

    print("=" * 60)
    print("DebugMentor Seed Script")
    print("=" * 60)

    # ── Phase 1: Insert problems ──
    print("\n[Phase 1] Inserting 11 new problems...")
    new_problem_ids = []
    for p in NEW_PROBLEMS:
        cursor = conn.execute(
            """INSERT INTO problems (title, lang, diff, desc, hints_json, test_cases_json, function_name, time_limit, buggy_code)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (p["title"], p["lang"], p["diff"], p["desc"],
             json.dumps(p["hints"]), json.dumps(p["test_cases"]),
             "main", p["time_limit"], p["buggy_code"])
        )
        pid = cursor.lastrowid
        new_problem_ids.append(pid)
        print(f"  + [{pid}] {p['title']} ({p['lang']}, {p['diff']})")

    conn.commit()
    print(f"  Inserted {len(new_problem_ids)} problems (IDs: {new_problem_ids})")

    # Update PROBLEM_LANG for new IDs (in case auto-increment didn't start at 5)
    for i, pid in enumerate(new_problem_ids):
        actual_pid = pid
        expected_pid = 5 + i
        if actual_pid != expected_pid:
            # Remap
            PROBLEM_LANG[actual_pid] = PROBLEM_LANG.pop(expected_pid, "Python")
            FIXED_CODE[actual_pid] = FIXED_CODE.pop(expected_pid, "")
            ROOT_CAUSES[actual_pid] = ROOT_CAUSES.pop(expected_pid, "")
            EXPLANATIONS[actual_pid] = EXPLANATIONS.pop(expected_pid, "")

    all_problem_ids = list(range(1, 5)) + new_problem_ids

    # ── Phase 2: Insert submissions ──
    print(f"\n[Phase 2] Generating submissions for students {STUDENT_IDS}...")

    # First, delete any existing sparse submissions for students 3-10 (they only have 0-2)
    for sid in STUDENT_IDS:
        conn.execute("DELETE FROM results WHERE submission_id IN (SELECT id FROM submissions WHERE user_id = ?)", (sid,))
        conn.execute("DELETE FROM submissions WHERE user_id = ?", (sid,))
    conn.commit()
    print("  Cleared old sparse submissions for students 3-10")

    num_inserted = generate_submissions(conn, all_problem_ids)
    conn.commit()
    print(f"  Inserted {num_inserted} submissions + results")

    # ── Phase 3: Sync counters ──
    print("\n[Phase 3] Syncing counters...")
    random.seed(42)
    sync_counters(conn)
    conn.commit()
    print("  Synced problems.subs, problems.fix_rate")
    print("  Synced users.score, users.solved, users.streak, users.submissions_count")

    # ── Summary ──
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)

    rows = conn.execute("SELECT COUNT(*) as c FROM problems").fetchone()
    print(f"  Problems:    {rows['c']}")

    rows = conn.execute("SELECT COUNT(*) as c FROM submissions").fetchone()
    print(f"  Submissions: {rows['c']}")

    rows = conn.execute("SELECT COUNT(*) as c FROM results").fetchone()
    print(f"  Results:     {rows['c']}")

    print("\n  Per-student breakdown:")
    for row in conn.execute("""
        SELECT u.id, u.name, u.score, u.solved, u.streak, u.submissions_count,
               (SELECT COUNT(*) FROM submissions WHERE user_id = u.id) as actual_subs
        FROM users u WHERE u.role = 'student' ORDER BY u.id
    """):
        print(f"    [{row['id']}] {row['name']:15s}  score={row['score']:4d}  solved={row['solved']}  streak={row['streak']}d  subs={row['actual_subs']}")

    print("\n  Per-problem breakdown:")
    for row in conn.execute("SELECT id, title, lang, diff, subs, fix_rate FROM problems ORDER BY id"):
        print(f"    [{row['id']:2d}] {row['title']:35s}  {row['lang']:6s}  {row['diff']:6s}  subs={row['subs']:3d}  fix_rate={row['fix_rate']}%")

    conn.close()
    print("\nDone! Database seeded successfully.")


if __name__ == "__main__":
    main()
