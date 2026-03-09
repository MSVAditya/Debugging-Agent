"""
Input parsing for terminal debugging agent
"""
import json
import os
from pathlib import Path
from typing import Dict, List, Any

def detect_language(filepath: str) -> str:
    """Detect programming language from file extension"""
    ext = Path(filepath).suffix.lower()
    
    language_map = {
        '.py': 'python',
        '.java': 'java',
        '.c': 'c',
        '.cpp': 'cpp',
        '.cc': 'cpp',
        '.cxx': 'cpp'
    }
    
    return language_map.get(ext, 'unknown')

def read_code_file(filepath: str) -> str:
    """Read code from file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        raise FileNotFoundError(f"Code file not found: {filepath}")
    except Exception as e:
        raise Exception(f"Error reading code file {filepath}: {e}")

def parse_test_cases(test_file: str) -> Dict[str, Any]:
    """Parse test cases from JSON file"""
    try:
        with open(test_file, 'r', encoding='utf-8') as f:
            test_data = json.load(f)
        
        # Validate required fields
        if 'question' not in test_data:
            raise ValueError("Test file must contain 'question' field")
        if 'test_cases' not in test_data:
            raise ValueError("Test file must contain 'test_cases' field")
            
        return test_data
    except FileNotFoundError:
        raise FileNotFoundError(f"Test file not found: {test_file}")
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON in test file {test_file}: {e}")
    except Exception as e:
        raise Exception(f"Error parsing test file {test_file}: {e}")

def parse_input(question: str = "", code_file: str = "", test_file: str = "", language: str = "") -> Dict[str, Any]:
    """Parse all input for the debugging agent"""
    
    # Read code file
    code = read_code_file(code_file)
    
    # Detect or validate language
    if not language:
        language = detect_language(code_file)
        if language == 'unknown':
            raise ValueError(f"Cannot detect language from file extension: {code_file}")
    else:
        detected = detect_language(code_file)
        if detected != 'unknown' and detected != language:
            print(f"Warning: Specified language '{language}' doesn't match file extension '{detected}'")
    
    # Parse test cases if file provided
    final_question = question or ""
    if test_file:
        test_data = parse_test_cases(test_file)
        if question and question != test_data.get('question', ''):
            print(f"Warning: Command line question differs from test file question")
        final_question = question if question else test_data.get('question', '')
        test_cases = test_data['test_cases']
    else:
        test_cases = []
    
    return {
        'question': final_question,
        'code': code,
        'language': language,
        'test_cases': test_cases,
        'code_file': code_file
    }

def validate_input(parsed_input: Dict[str, Any]) -> bool:
    """Validate parsed input"""
    required_fields = ['question', 'code', 'language']
    
    for field in required_fields:
        if not parsed_input.get(field):
            raise ValueError(f"Missing required field: {field}")
    
    if parsed_input['language'] not in ['python', 'java', 'c', 'cpp']:
        raise ValueError(f"Unsupported language: {parsed_input['language']}")
    
    return True