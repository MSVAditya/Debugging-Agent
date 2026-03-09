"""
Output formatting for terminal debugging agent
"""
import re
import json
import os
from pathlib import Path
from typing import Dict, Any
from datetime import datetime

def clean_fixed_code(code: str) -> str:
    """Remove comments, markdown, and unnecessary formatting"""
    if not code:
        return ""
    
    lines = code.split('\n')
    cleaned_lines = []
    
    for line in lines:
        # Skip markdown code blocks
        if line.strip().startswith('```'):
            continue
        
        # Remove inline comments (preserve string content)
        if '#' in line and not _in_string_literal(line, '#'):
            line = line[:line.find('#')].rstrip()
        
        # Skip empty comment lines
        if line.strip().startswith('#'):
            continue
            
        # Keep the line if it's not empty
        if line.strip() or not cleaned_lines or cleaned_lines[-1].strip():
            cleaned_lines.append(line)
    
    # Remove trailing empty lines
    while cleaned_lines and not cleaned_lines[-1].strip():
        cleaned_lines.pop()
    
    return '\n'.join(cleaned_lines)

def _in_string_literal(line: str, char_pos: int) -> bool:
    """Check if character position is within a string literal"""
    char_index = line.find('#')
    if char_index == -1:
        return False
        
    in_string = False
    quote_char = None
    
    for i, char in enumerate(line[:char_index]):
        if char in ['"', "'"] and (i == 0 or line[i-1] != '\\'):
            if not in_string:
                in_string = True
                quote_char = char
            elif char == quote_char:
                in_string = False
                quote_char = None
                
    return in_string

def classify_error_type(compiler_output: str, analysis_result = None) -> str:
    """Classify error into one word"""
    if not compiler_output:
        return "logic"
        
    error_lower = compiler_output.lower()
    
    if "indentationerror" in error_lower or "expected an indented block" in error_lower:
        return "indentation"
    elif "syntaxerror" in error_lower or "invalid syntax" in error_lower:
        return "syntax"
    elif "nameerror" in error_lower or "undefined" in error_lower:
        return "undefined"
    elif "typeerror" in error_lower:
        return "type"
    elif "runtimeerror" in error_lower or "exception" in error_lower:
        return "runtime"
    elif "compilation failed" in error_lower or "error:" in error_lower:
        return "compilation"
    else:
        return "logic"  # Default for failed tests with no compiler errors

def extract_error_line(compiler_output: str) -> int:
    """Extract line number from compiler error"""
    if not compiler_output:
        return 1
        
    # Python: "line 5", "File "code.py", line 5"
    python_match = re.search(r'line (\d+)', compiler_output)
    if python_match:
        return int(python_match.group(1))
    
    # Java: "Error at line 5", "filename.java:5:"
    java_match = re.search(r'(\w+\.java):(\d+):', compiler_output)
    if java_match:
        return int(java_match.group(2))
    
    # C/C++: "filename.c:5:10: error:"
    c_match = re.search(r'\w+\.(c|cpp|cc):(\d+):\d+:', compiler_output)
    if c_match:
        return int(c_match.group(2))
    
    # Generic: look for any number followed by colon
    generic_match = re.search(r'(\d+):', compiler_output)
    if generic_match:
        return int(generic_match.group(1))
    
    return 1  # Default to line 1 if not found

def save_fixed_code(code: str, language: str, original_file: str, output_dir: str) -> str:
    """Save fixed code to output directory"""
    # Create output directory if it doesn't exist
    lang_output_dir = os.path.join(output_dir, f"fixed_{language}")
    os.makedirs(lang_output_dir, exist_ok=True)
    
    # Generate output filename
    original_name = Path(original_file).stem
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_filename = f"{original_name}_fixed_{timestamp}.{_get_extension(language)}"
    output_path = os.path.join(lang_output_dir, output_filename)
    
    # Save the fixed code
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(code)
        return output_path
    except Exception as e:
        print(f"Warning: Could not save fixed code to {output_path}: {e}")
        return ""

def _get_extension(language: str) -> str:
    """Get file extension for language"""
    ext_map = {
        'python': 'py',
        'java': 'java',
        'c': 'c',
        'cpp': 'cpp'
    }
    return ext_map.get(language, 'txt')

def format_output(result: Dict[str, Any], original_file: str = "", output_dir: str = "") -> Dict[str, Any]:
    """Format debugging result according to requirements"""
    
    # Clean the fixed code
    cleaned_code = clean_fixed_code(result.get('fixed_code', ''))
    
    # Extract error information
    compiler_output = result.get('compiler_output', '')
    error_type = classify_error_type(compiler_output, result.get('analysis'))
    error_line = extract_error_line(compiler_output)
    
    # Determine lines to change (default to error line)
    lines_to_change = result.get('lines_to_change', [error_line]) if error_line > 0 else []
    
    # Save fixed code if requested
    saved_path = ""
    if cleaned_code and output_dir and original_file:
        language = result.get('language', 'unknown')
        saved_path = save_fixed_code(cleaned_code, language, original_file, output_dir)
    
    # Format final output
    formatted_result = {
        'success': result.get('success', False),
        'execution_method': result.get('execution_method', 'unknown'),
        'attempts': result.get('attempts', 0),
        'fixed_code': cleaned_code,
        'error_classification': {
            'type': error_type,
            'error_line': error_line,
            'lines_to_change': lines_to_change,
            'compiler_error': compiler_output
        },
        'explanation': result.get('explanation', ''),
        'test_results': result.get('test_results', []),
        'saved_to': saved_path
    }
    
    return formatted_result

def display_result(result: Dict[str, Any], use_colors: bool = True) -> None:
    """Display formatted result to terminal"""
    try:
        from rich.console import Console
        from rich.panel import Panel
        from rich.text import Text
        from rich.syntax import Syntax
        from rich.table import Table
        
        console = Console()
        
        # Success/Failure indicator
        if result.get('success'):
            console.print("✅ [green]Code debugging completed successfully![/green]")
        else:
            console.print("❌ [red]Code debugging failed[/red]")
        
        # Execution method
        method = result.get('execution_method', 'unknown')
        if method == 'docker':
            console.print(f"🐳 [blue]Executed in Docker container[/blue]")
        elif method == 'direct_execution':
            console.print(f"⚠️  [yellow]Executed directly (Docker unavailable)[/yellow]")
        
        # Error classification
        error_info = result.get('error_classification', {})
        error_type = error_info.get('type', 'unknown')
        error_line = error_info.get('error_line', 0)
        lines_to_change = error_info.get('lines_to_change', [])
        
        console.print(f"\n📊 [bold]Error Analysis:[/bold]")
        console.print(f"   Type: [red]{error_type}[/red]")
        console.print(f"   Error Line: [yellow]{error_line}[/yellow]")
        console.print(f"   Lines to Change: [cyan]{lines_to_change}[/cyan]")
        
        # Attempts
        attempts = result.get('attempts', 0)
        console.print(f"   Attempts: [magenta]{attempts}[/magenta]")
        
        # Explanation
        explanation = result.get('explanation', '')
        if explanation:
            console.print(f"\n💡 [bold]Explanation:[/bold]")
            console.print(Panel(explanation, border_style="blue"))
        
        # Fixed code
        fixed_code = result.get('fixed_code', '')
        if fixed_code:
            console.print(f"\n🔧 [bold]Fixed Code:[/bold]")
            # Try to determine language for syntax highlighting
            language = "python"  # Default
            if result.get('language'):
                language = result['language']
            
            syntax = Syntax(fixed_code, language, theme="monokai", line_numbers=True)
            console.print(Panel(syntax, border_style="green", title="Fixed Code"))
        
        # Test results
        test_results = result.get('test_results', [])
        if test_results:
            console.print(f"\n🧪 [bold]Test Results:[/bold]")
            table = Table()
            table.add_column("Test", style="cyan")
            table.add_column("Expected", style="yellow")
            table.add_column("Actual", style="magenta")
            table.add_column("Status", style="green")
            
            for test in test_results:
                status = "✅ PASS" if test.get('passed') else "❌ FAIL"
                table.add_row(
                    str(test.get('test', '')),
                    str(test.get('expected', '')),
                    str(test.get('actual', '')),
                    status
                )
            console.print(table)
        
        # Saved file location
        saved_path = result.get('saved_to', '')
        if saved_path:
            console.print(f"\n💾 [green]Fixed code saved to:[/green] [cyan]{saved_path}[/cyan]")
        
    except ImportError:
        # Fallback to plain text if rich is not available
        _display_plain_text(result)

def _display_plain_text(result: Dict[str, Any]) -> None:
    """Fallback display without rich formatting"""
    print("\n" + "="*60)
    print("DEBUGGING RESULT")
    print("="*60)
    
    if result.get('success'):
        print("✅ SUCCESS: Code debugging completed!")
    else:
        print("❌ FAILED: Code debugging failed")
    
    method = result.get('execution_method', 'unknown')
    print(f"Execution: {method}")
    
    error_info = result.get('error_classification', {})
    print(f"Error Type: {error_info.get('type', 'unknown')}")
    print(f"Error Line: {error_info.get('error_line', 0)}")
    print(f"Lines to Change: {error_info.get('lines_to_change', [])}")
    print(f"Attempts: {result.get('attempts', 0)}")
    
    explanation = result.get('explanation', '')
    if explanation:
        print(f"\nExplanation:\n{explanation}")
    
    fixed_code = result.get('fixed_code', '')
    if fixed_code:
        print(f"\nFixed Code:\n{fixed_code}")
    
    saved_path = result.get('saved_to', '')
    if saved_path:
        print(f"\nSaved to: {saved_path}")
    
    print("="*60)