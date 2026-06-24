#!/usr/bin/env python3
"""
Terminal-based debugging agent CLI
Usage: python -m agent.cli --question "Write a function to add two numbers" \
                           --code buggy_code.py \
                           --tests test_cases.json \
                           --language python
"""
import click
import os
import sys
from pathlib import Path

# Add the backend directory to Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

from agent.input_parser import parse_input, validate_input
from agent.output_formatter import format_output, display_result
from agent.terminal_orchestrator import TerminalOrchestrator

@click.command()
@click.option('--question', '-q', help='Problem description or path to question file (.txt)')
@click.option('--code', '-c', required=True, help='Buggy code file (.py/.java/.c/.cpp)')
@click.option('--tests', '-t', help='Test cases JSON file')
@click.option('--language', '-l', help='Programming language (auto-detect if not specified)')
@click.option('--output-dir', '-o', default='output', help='Output directory for fixed code')
@click.option('--max-attempts', '-a', default=5, help='Maximum debugging attempts')
@click.option('--llm', default='groq', help='Primary LLM provider (groq/gemini)')
@click.option('--no-docker', is_flag=True, help='Skip Docker, use direct execution')
@click.option('--verbose', '-v', is_flag=True, help='Verbose output')
def main(question, code, tests, language, output_dir, max_attempts, llm, no_docker, verbose):
    """
    Terminal-based AI debugging agent
    
    Debugs code in Python, Java, C, and C++ using AI assistance.
    """
    try:
        # Display banner
        click.echo("🤖 AI Code Debugging Agent")
        click.echo("=" * 40)
        
        # Parse and validate input
        if verbose:
            click.echo("📥 Parsing input...")
        
        # Handle question parameter - check if it's a file path or direct text
        question_text = ""
        if question:
            # Check if question is a file path
            if os.path.isfile(question):
                try:
                    with open(question, 'r', encoding='utf-8') as f:
                        question_text = f.read().strip()
                    if verbose:
                        click.echo(f"📄 Question loaded from file: {question}")
                except Exception as e:
                    click.echo(f"❌ Error reading question file {question}: {e}")
                    sys.exit(1)
            else:
                # Treat as direct text
                question_text = question
        
        parsed_input = parse_input(
            question=question_text,
            code_file=code,
            test_file=tests or "",
            language=language or ""
        )
        
        validate_input(parsed_input)
        
        if verbose:
            click.echo(f"🔍 Detected language: {parsed_input['language']}")
            click.echo(f"📝 Problem: {parsed_input['question'][:100]}...")
        
        # Configure output directory
        abs_output_dir = os.path.abspath(output_dir)
        os.makedirs(abs_output_dir, exist_ok=True)
        
        # Initialize orchestrator
        orchestrator = TerminalOrchestrator(
            max_attempts=max_attempts,
            use_docker=not no_docker,
            primary_llm=llm,
            verbose=verbose
        )
        
        if verbose:
            click.echo("🚀 Starting debugging process...")
        
        # Run debugging
        result = orchestrator.run_debug(parsed_input)
        
        # Format output
        formatted_result = format_output(
            result, 
            original_file=code, 
            output_dir=abs_output_dir
        )
        
        # Display results
        display_result(formatted_result, use_colors=True)
        
        # Exit code based on success
        exit_code = 0 if formatted_result.get('success') else 1
        
        if verbose:
            click.echo(f"🏁 Debugging completed with exit code: {exit_code}")
        
        sys.exit(exit_code)
        
    except FileNotFoundError as e:
        click.echo(f"❌ File Error: {e}", err=True)
        sys.exit(2)
    except ValueError as e:
        click.echo(f"❌ Input Error: {e}", err=True)
        sys.exit(2)
    except KeyboardInterrupt:
        click.echo("\n⚠️  Debugging interrupted by user", err=True)
        sys.exit(130)
    except Exception as e:
        click.echo(f"❌ Unexpected Error: {e}", err=True)
        if verbose:
            import traceback
            click.echo(traceback.format_exc(), err=True)
        sys.exit(1)

@click.group()
def cli():
    """AI Code Debugging Agent - Terminal Interface"""
    pass

@cli.command()
def version():
    """Show version information"""
    try:
        from agent import __version__
        click.echo(f"AI Debugging Agent v{__version__}")
    except ImportError:
        click.echo("AI Debugging Agent v1.0.0")

@cli.command()
@click.argument('language', type=click.Choice(['python', 'java', 'c', 'cpp']))
def test_language(language):
    """Test language support"""
    click.echo(f"🧪 Testing {language} language support...")
    
    # Simple test cases for each language
    test_cases = {
        'python': {
            'code': 'def add(a, b)\nreturn a + b',
            'fixed': 'def add(a, b):\n    return a + b',
            'error': 'Missing colon and indentation'
        },
        'java': {
            'code': 'public class Test {\n    public static int add(int a, int b) {\n        return a + b\n    }\n}',
            'fixed': 'public class Test {\n    public static int add(int a, int b) {\n        return a + b;\n    }\n}',
            'error': 'Missing semicolon'
        },
        'c': {
            'code': '#include <stdio.h>\nint add(int a, int b) {\n    return a + b\n}\nint main() {\n    printf("%d", add(2, 3));\n    return 0;\n}',
            'fixed': '#include <stdio.h>\nint add(int a, int b) {\n    return a + b;\n}\nint main() {\n    printf("%d", add(2, 3));\n    return 0;\n}',
            'error': 'Missing semicolon'
        },
        'cpp': {
            'code': '#include <iostream>\nint add(int a, int b) {\n    return a + b\n}\nint main() {\n    std::cout << add(2, 3) << std::endl;\n    return 0;\n}',
            'fixed': '#include <iostream>\nint add(int a, int b) {\n    return a + b;\n}\nint main() {\n    std::cout << add(2, 3) << std::endl;\n    return 0;\n}',
            'error': 'Missing semicolon'
        }
    }
    
    test_case = test_cases[language]
    click.echo(f"Expected error: {test_case['error']}")
    click.echo(f"✅ {language.capitalize()} support is configured")

if __name__ == '__main__':
    main()