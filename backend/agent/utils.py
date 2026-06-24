# Utility functions to replace missing dependencies
import re
from typing import Tuple, Any


class SmartComparator:
    """Fallback smart comparator for output comparison"""
    
    @staticmethod
    def compare_outputs(actual: str, expected: str, test_name: str = "test") -> Tuple[bool, str]:
        """
        Compare actual and expected outputs with smart logic
        Returns (is_match, explanation)
        """
        if not actual or not expected:
            return False, f"Empty output: actual='{actual}', expected='{expected}'"
        
        actual_clean = actual.strip()
        expected_clean = expected.strip()
        
        # Exact match
        if actual_clean == expected_clean:
            return True, "Exact match"
        
        # Normalize whitespace and try again
        actual_norm = re.sub(r'\s+', ' ', actual_clean)
        expected_norm = re.sub(r'\s+', ' ', expected_clean)
        
        if actual_norm == expected_norm:
            return True, "Match after whitespace normalization"
        
        # Try numeric comparison for single-number outputs
        try:
            actual_float = float(actual_clean)
            expected_float = float(expected_clean)
            if abs(actual_float - expected_float) < 1e-6:
                return True, f"Numeric match (within tolerance): {actual_float} ≈ {expected_float}"
        except (ValueError, TypeError):
            pass
        
        # Per-line, per-token numeric comparison
        # Handles cases like "Average: 6.000000" vs "Average: 6.0"
        # where individual numeric tokens differ in format but not value
        expected_lines = [l.strip() for l in expected_clean.split('\n') if l.strip()]
        actual_lines = [l.strip() for l in actual_clean.split('\n') if l.strip()]
        if expected_lines and len(expected_lines) == len(actual_lines):
            all_lines_match = True
            for exp_line, act_line in zip(expected_lines, actual_lines):
                if exp_line == act_line:
                    continue
                # Split into tokens and compare token-by-token
                exp_tokens = exp_line.split()
                act_tokens = act_line.split()
                if len(exp_tokens) != len(act_tokens):
                    all_lines_match = False
                    break
                for et, at in zip(exp_tokens, act_tokens):
                    if et == at:
                        continue
                    # Try numeric comparison on this token pair
                    try:
                        if abs(float(et) - float(at)) < 1e-6:
                            continue
                    except (ValueError, TypeError):
                        pass
                    all_lines_match = False
                    break
                if not all_lines_match:
                    break
            if all_lines_match:
                return True, "Match after per-token numeric comparison"
        
        # Check if one contains the other (for partial matches)
        # Check on both raw and whitespace-normalized versions
        # NOTE: Removed — overly permissive substring matching caused false positives
        # (e.g. expected "-1" matching inside error messages like "line 10 return -1 IndentationError...")
        
        # Prompt-prefix match: strip everything up to and including the last ':'
        # on each actual output line, then compare. Handles cases like
        # "Enter a string: Yes" vs "Yes", "Enter n: 5" vs "5"
        if ':' in actual_clean:
            stripped_actual_lines = []
            for line in actual_clean.split('\n'):
                if ':' in line:
                    stripped_actual_lines.append(line.split(':')[-1].strip())
                else:
                    stripped_actual_lines.append(line.strip())
            stripped_actual = '\n'.join(stripped_actual_lines)
            stripped_actual_norm = re.sub(r'\s+', ' ', stripped_actual)
            if stripped_actual == expected_clean or stripped_actual_norm == expected_norm:
                return True, "Match after stripping stdin prompt prefix"
        
        return False, f"Output mismatch - Expected: '{expected_clean}', Got: '{actual_clean}'"


def format_code(code: str, language: str = "python") -> str:
    """Basic code formatter fallback"""
    if not code:
        return ""
    
    lines = code.split('\n')
    formatted_lines = []
    
    for line in lines:
        # Remove trailing whitespace
        line = line.rstrip()
        # Skip empty lines at start/end
        if line or formatted_lines:
            formatted_lines.append(line)
    
    # Remove trailing empty lines
    while formatted_lines and not formatted_lines[-1]:
        formatted_lines.pop()
    
    return '\n'.join(formatted_lines)


def clean_output(output: str) -> str:
    """Clean execution output"""
    if not output:
        return ""
    
    # Remove common debug prints, warnings
    lines = output.split('\n')
    cleaned_lines = []
    
    for line in lines:
        line = line.strip()
        # Skip empty lines, debug prints, warnings
        if line and not line.startswith(('DEBUG:', 'WARNING:', 'INFO:')):
            cleaned_lines.append(line)
    
    return '\n'.join(cleaned_lines)