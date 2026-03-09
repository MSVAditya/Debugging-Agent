# AI Code Debugging Terminal Agent

A standalone terminal-based AI debugging agent extracted from the web-based DebugingProject. This tool can debug code in multiple languages (Python, Java, C, C++) using AI assistance through a simple command-line interface.

## Features

- **Multi-language support**: Python (.py), Java (.java), C (.c), C++ (.cpp)
- **AI-powered debugging**: Uses Groq (primary) and Gemini (fallback) APIs
- **Docker execution**: Secure code execution with fallback to direct execution
- **Test case validation**: JSON-based test cases for verification
- **Clean output**: Provides fixed code without comments or formatting noise
- **Error classification**: Categorizes errors (syntax, logic, indentation, runtime, etc.)
- **Retry logic**: Keeps trying until code is fixed (with max attempts limit)

## Installation

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment variables** (copy `.env.example` to `.env`):
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

3. **Required API Keys**:
   - `GROQ_API_KEY`: Primary LLM provider (get from https://console.groq.com/)
   - `GEMINI_API_KEY`: Fallback LLM provider (get from Google AI Studio)

4. **Optional Docker setup** for secure execution:
   ```bash
   # Python sandbox
   docker build -t debugging-agent-python ./docker/python
   
   # Java sandbox  
   docker build -t debugging-agent-java ./docker/java
   
   # C/C++ sandbox
   docker build -t debugging-agent-cpp ./docker/cpp
   ```

## Usage

### Basic Usage

```bash
python cli.py --code buggy_file.py --question "Fix the syntax error"
```

### With Test Cases

```bash
python cli.py --code buggy_file.py --tests test_cases.json
```

### Full Options

```bash
python cli.py \
  --question "Fix the infinite recursion" \
  --code factorial.py \
  --tests factorial_tests.json \
  --language python \
  --output-dir fixed_code \
  --max-attempts 3 \
  --llm groq \
  --verbose
```

## Input Formats

### Test Cases JSON Format

```json
{
  "question": "Fix the syntax error in this function",
  "test_cases": [
    {
      "name": "test_basic",
      "input": "5, 3",
      "expected_output": "8"
    },
    {
      "name": "test_negative",
      "input": "-2, 7", 
      "expected_output": "5"
    }
  ]
}
```

### Supported Languages

- **Python** (.py): Full support with extensive examples
- **Java** (.java): Basic support for common patterns
- **C** (.c): Core language features
- **C++** (.cpp): Modern C++ support

## Output

The agent provides:

1. **Fixed Code**: Clean, working code without comments
2. **Error Classification**: One-word error type (syntax/logic/runtime/etc.)
3. **Error Details**: Line number and description
4. **Test Results**: Pass/fail status for each test case
5. **Saved Files**: Fixed code saved to output directory

## Examples

### Example 1: Syntax Error

**Input** (`buggy_syntax.py`):
```python
def add(a, b):
    return a + b

result = add(5, 3
print(result)
```

**Command**:
```bash
python cli.py --code buggy_syntax.py --question "Fix syntax error"
```

**Output**: Fixed code with proper closing parenthesis

### Example 2: Logic Error with Tests

**Input** (`factorial.py`):
```python
def factorial(n):
    if n == 0:
        return 1
    return n * factorial(n + 1)  # Wrong: should be n - 1
```

**Test Cases** (`factorial_tests.json`):
```json
{
  "question": "Fix infinite recursion in factorial",
  "test_cases": [
    {"name": "test_0", "input": "0", "expected_output": "1"},
    {"name": "test_5", "input": "5", "expected_output": "120"}
  ]
}
```

**Command**:
```bash
python cli.py --code factorial.py --tests factorial_tests.json
```

## Configuration Options

### CLI Options

- `--question, -q`: Problem description
- `--code, -c`: Buggy code file (required)
- `--tests, -t`: Test cases JSON file
- `--language, -l`: Programming language (auto-detected)
- `--output-dir, -o`: Output directory (default: output)
- `--max-attempts, -a`: Max debugging attempts (default: 5)
- `--llm`: Primary LLM provider (groq/gemini)
- `--no-docker`: Skip Docker, use direct execution
- `--verbose, -v`: Verbose output

### Environment Variables

- `GROQ_API_KEY`: Groq API key
- `GEMINI_API_KEY`: Gemini API key
- `USE_DOCKER`: Enable Docker execution (default: true)
- `DOCKER_TIMEOUT`: Docker execution timeout (default: 60)
- `MAX_ATTEMPTS`: Default max attempts (default: 5)

## Architecture

The agent consists of several components:

- **CLI Interface** (`cli.py`): Command-line interface
- **Input Parser** (`input_parser.py`): Parses code files and test cases
- **Terminal Orchestrator** (`terminal_orchestrator.py`): Synchronous workflow management
- **Analysis Agent** (`analysis_agent.py`): Initial code analysis
- **Debugging Agent** (`debugging_agent.py`): AI-powered fix generation (1291 lines of examples)
- **Verification Agent** (`verification_agent.py`): Test execution and validation
- **Decision Engine** (`decision_engine.py`): Retry and termination logic
- **Output Formatter** (`output_formatter.py`): Clean code output and display

## Troubleshooting

### Common Issues

1. **Missing API Keys**: Set `GROQ_API_KEY` and/or `GEMINI_API_KEY` in `.env`
2. **Docker Not Available**: Use `--no-docker` flag for direct execution
3. **Language Not Detected**: Specify `--language` explicitly
4. **Timeout Issues**: Increase `DOCKER_TIMEOUT` in environment

### Debug Mode

Run with `--verbose` for detailed output:

```bash
python cli.py --code file.py --question "debug this" --verbose
```

### File Locations

- **Fixed code**: Saved to output directories (`fixed_python/`, `fixed_java/`, etc.)
- **Logs**: Check console output with `--verbose`
- **Config**: Environment variables in `.env` file

## API Rate Limits

The agent includes built-in rate limiting for API calls. If you encounter rate limit errors:

1. Reduce `--max-attempts` to limit retries
2. Add delays between multiple debugging sessions
3. Check your API provider's rate limits

## Contributing

This is a standalone extraction from a larger web-based project. The core debugging logic resides in `debugging_agent.py` with 35+ examples for few-shot learning.

For issues or contributions, refer to the original project structure.