# AI Debugging Agent Pipeline

The DebugMentor AI debugging agent uses a multi-step pipeline to automatically fix buggy code. This document describes the architecture, components, and algorithms used.

## Pipeline Overview

```
    +------------------+
    |  Buggy Code +    |
    |  Test Cases      |
    +--------+---------+
             |
    +--------v---------+
    |  Analysis Agent   |  Step 1: Classify the error
    |  (Static Analysis)|
    +--------+---------+
             |
    +--------v---------+
    |  Debugging Agent  |  Step 2: Generate a fix via LLM
    |  (LLM + Few-Shot) |
    +--------+---------+
             |
    +--------v---------+
    |  Verification     |  Step 3: Test the fix in Docker sandbox
    |  Agent            |
    +--------+---------+
             |
    +--------v---------+
    |  Decision Engine  |  Retry or accept?
    +--------+---------+
             |
        +----+----+
        |         |
     Retry     Accept
     (back to   (return
      Step 2)    fix)
```

## Components

### 1. Analysis Agent (`analysis_agent.py`, 21KB)

Performs static analysis on the buggy code to classify the error type and identify suspicious lines.

**Input**: Source code, language, problem description
**Output**: `AnalysisReport` containing:
- `error_type`: One of `syntax_error`, `runtime_error`, `logic_error`, `edge_case_error`, `unknown`
- `failing_tests`: Which test cases fail and why
- `suspicious_lines`: Line numbers likely containing the bug
- `context`: Additional analysis context

**Techniques**:
- AST parsing (for Python)
- Pattern matching for common error signatures
- Error message analysis from initial code execution

### 2. Debugging Agent (`debugging_agent.py`, 1975 lines, 91KB)

The core component. Uses LLM providers to generate corrected code based on analysis and few-shot examples.

**Input**: Buggy code, `AnalysisReport`, language, problem description, test cases
**Output**: `FixAttempt` containing:
- `fixed_code`: Corrected source code (all comments stripped)
- `patch`: Diff between buggy and fixed code
- `root_cause`: Explanation of the root cause
- `reasoning`: Step-by-step reasoning chain
- `confidence`: Confidence score (0-100)
- `concept_learned`: Educational concept for the student

**Key Features**:

#### Few-Shot Learning
Contains 35+ categorized examples (`ENHANCED_FEWSHOT_EXAMPLES`) organized by:
- Error type (syntax, logic, runtime, edge case)
- Language (Python, Java, C, C++)
- Complexity level
- Pattern category

Each example includes:
- Problem description
- Buggy code
- Fixed code
- Explanation
- Reasoning steps
- Root cause

#### LLM Provider Chain
```
Groq (llama-3.3-70b-versatile)  -- Primary
         |
    (on failure)
         |
Gemini (gemini-2.5-flash)       -- Fallback 1
         |
    (on failure)
         |
NVIDIA (moonshotai/kimi-k2.5)   -- Fallback 2
```

All providers are called via raw `requests.post()` to their REST APIs (not SDKs).

#### Response Parsing (Multi-Strategy)
The LLM response is parsed using `_parse_llm_response_enhanced()` with multiple fallback strategies:

1. **JSON from code fences**: Extract JSON from `` ```json `` blocks
2. **JSON candidate extraction**: Three sub-strategies:
   - Bracket-counting for nested JSON objects
   - Multiple regex patterns (simple, one-level nesting, key-based)
   - Fuzzy extraction looking for key markers (`root_cause`, `fixed_code`, etc.)
3. **Markdown code extraction**: Language-specific code block detection supporting `c`, `cpp`, `python`, `java`, `javascript`
4. **C-code heuristic**: Pattern matching for `#include...int main...{}` structures
5. **Plain code extraction**: Last resort

#### Comment Stripping
A state machine removes all comments (inline and full-line) from AI-generated fixed code. This is intentional -- students should see clean code without AI commentary.

### 3. Verification Agent (`verification_agent.py`, 1322 lines, 56KB)

Tests the fixed code against test cases in a Docker sandbox.

**Input**: Fixed code, test cases, language
**Output**: `VerificationResult` containing:
- `all_passed`: Boolean
- `test_results`: Per-test pass/fail with stdout/stderr
- `failed_tests`: List of failing test names
- `safety_violations`: Any security issues detected

**Key Features**:

#### Dual Test Input Formats
- **Command-line format**: Raw args like `"[1,2,3] 5"`, executed via `python3 file.py args`
- **Function call format**: Syntax like `"search([1,2,3], 5)"`, executed via wrapper injection
- Auto-detects format via regex pattern matching

#### SmartComparator
Compares actual output against expected output using 4 strategies (tried in order):

1. **Exact match**: `actual.strip() == expected.strip()`
2. **Whitespace-normalized match**: Collapses all whitespace, compares
3. **Numeric tolerance match**: Parses numbers, allows floating-point tolerance
4. **Prompt-prefix match**: Handles cases where output includes prompt text before the answer

Substring matching was intentionally removed to prevent false positives.

#### Docker Sandbox Execution
- Creates isolated Docker containers per execution
- Resource limits: 512MB memory, 1.5 CPUs, 60s timeout
- Per-language images with appropriate compilers/runtimes
- Falls back to direct `subprocess` execution if Docker unavailable

### 4. Decision Engine (`decision_engine.py`, 12KB)

Decides whether to retry fixing or accept the current result.

**Input**: `DecisionContext` containing:
- Current attempt count
- Analysis report
- Previous verification results
- Confidence history
- Error patterns

**Decision Factors**:
- `all_tests_passing` -- Accept immediately
- `confidence_trend_declining` -- Stop retrying
- `same_error_repeated` -- Stop retrying (different approach needed)
- `code_already_correct` -- Accept
- Max attempts reached -- Stop

**Output**: `DecisionResult` with decision (continue/stop), reason, and confidence.

### 5. Orchestrator (`terminal_orchestrator.py`, 15KB)

Coordinates the full Analyze -> Fix -> Verify -> Decide loop.

**Configuration**:
- `max_attempts`: Maximum fix attempts (default: 3 for web, 5 for CLI)
- `use_docker`: Enable Docker sandbox (default: true)
- `primary_llm`: LLM provider to use (default: groq)

**Flow**:
```python
for attempt in range(max_attempts):
    analysis = analysis_agent.analyze(code, language, problem)
    fix = debugging_agent.generate_fix(code, analysis, language, problem, tests)
    verification = verification_agent.verify(fix.fixed_code, tests, language)

    if verification.all_passed:
        return fix  # Success

    decision = decision_engine.decide(context)
    if not decision.continue:
        return fix  # Best effort

    code = fix.fixed_code  # Try fixing the fix
```

## File Sizes Reference

| File | Lines | Size | Role |
|------|-------|------|------|
| `debugging_agent.py` | 1,975 | 91KB | LLM fix generation, few-shot examples |
| `verification_agent.py` | 1,322 | 56KB | Docker test execution, SmartComparator |
| `analysis_agent.py` | -- | 21KB | Static code analysis |
| `sandbox.py` | -- | 20KB | Multi-language Docker sandbox |
| `terminal_orchestrator.py` | -- | 15KB | Pipeline orchestrator |
| `decision_engine.py` | -- | 12KB | Retry/terminate logic |
| `output_formatter.py` | -- | 11KB | Output formatting |
| `orchestrator.py` | -- | 9KB | Alternative orchestrator |
| `cli.py` | -- | 7KB | CLI interface |
| `decision_models.py` | 167 | 6KB | Decision dataclasses |
| `utils.py` | -- | 5KB | SmartComparator, utilities |
| `input_parser.py` | -- | 4KB | Input parsing |

## Supported Languages

| Language | File Extension | Docker Image | Compiler/Runtime |
|----------|---------------|--------------|------------------|
| Python | `.py` | `debugging-agent-python` | Python 3.x |
| Java | `.java` | `debugging-agent-java` | OpenJDK |
| C | `.c` | `agentic-debugger-cpp-sandbox` | GCC (`-std=c11 -Wall -Wextra`) |
| C++ | `.cpp` | `agentic-debugger-cpp-sandbox` | G++ |

**Language enum values** (`models.py`): `python`, `java`, `c`, `cpp`
Note: `"c++"` is NOT a valid enum value. The `_norm_lang()` helper maps `"c++"/"C++"` to `"cpp"`.
