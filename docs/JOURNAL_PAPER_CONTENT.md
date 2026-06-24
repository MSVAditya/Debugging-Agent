# DebugMentor: An AI-Powered Multi-Agent Debugging Platform for Computer Science Education

---

## Abstract

Debugging is a fundamental yet challenging skill in computer science education. Students frequently struggle to identify and fix errors in their programs, and traditional pedagogical approaches offer limited scalable feedback. This paper presents DebugMentor, a full-stack web-based educational platform that integrates a multi-agent AI debugging pipeline to assist students in learning debugging skills across multiple programming languages. The system employs a three-step pipeline — Analyze, Fix, Verify — powered by large language models (LLMs) with few-shot learning and Docker-sandboxed code execution. We describe the system architecture, the AI agent pipeline design, the output comparison framework (SmartComparator), and the security model. Preliminary deployment data from 20 users over 265 submissions across 14 problems demonstrates the platform's viability as a tool for structured debugging education. DebugMentor supports Python, Java, C, and C++, and provides role-based interfaces for both students and instructors.

**Keywords**: Automated debugging, Computer science education, Large language models, Multi-agent systems, Docker sandboxing, Educational technology

---

## 1. Introduction

### 1.1 Problem Statement

Debugging is widely recognized as one of the most time-consuming and pedagogically significant activities in programming education [1]. While students spend upwards of 50% of their development time debugging [2], most introductory CS curricula do not explicitly teach debugging strategies as a first-class skill. When students encounter errors, they often resort to trial-and-error modifications without understanding the root cause, reinforcing poor debugging habits rather than systematic problem-solving approaches.

Traditional feedback mechanisms in programming education — such as teaching assistants, office hours, and automated grading systems — face scalability limitations. Teaching assistants are limited in number and availability. Automated grading systems can tell students whether their code is correct but rarely explain why it is wrong or how to fix it. This gap between detection and explanation represents a significant missed learning opportunity.

### 1.2 Motivation

Recent advances in large language models (LLMs) have demonstrated remarkable capability in code understanding, error diagnosis, and program repair [3, 4]. However, directly exposing students to raw LLM outputs raises several concerns:

1. **Correctness**: LLM-generated fixes may compile but produce incorrect output for edge cases. Without systematic verification, students may learn from incorrect solutions.
2. **Security**: Executing student-submitted code on shared infrastructure poses security risks. Arbitrary code execution requires sandboxing to prevent resource exhaustion and system compromise.
3. **Pedagogy**: Simply providing a correct solution is insufficient. Educational value requires root cause analysis, conceptual explanations, and structured feedback that guides understanding.
4. **Reliability**: LLM API services experience downtime and rate limiting. A production educational platform requires fallback mechanisms.

DebugMentor addresses these concerns through a multi-agent architecture that separates error analysis, fix generation, and fix verification into distinct, independently testable stages, executed within Docker-sandboxed environments.

### 1.3 Contributions

This paper makes the following contributions:

1. **A multi-agent AI debugging pipeline** that decomposes the debugging task into three specialized stages (Analysis, Debugging, Verification), each implemented as an independent agent with well-defined inputs and outputs.
2. **SmartComparator**, a multi-strategy output comparison framework that handles the inherent ambiguity in program output matching (whitespace variations, floating-point tolerances, prompt prefixes) while avoiding false positives.
3. **A full-stack educational platform** with role-based access for students and instructors, supporting four programming languages (Python, Java, C, C++) with Docker-sandboxed execution.
4. **An enhanced few-shot prompting strategy** with 35+ categorized examples organized by error type, language, and complexity level, incorporating reasoning chains to improve LLM fix quality.
5. **A practical deployment** demonstrating the system's viability with real student data (20 users, 265 submissions, 14 problems).

---

## 2. Related Work

### 2.1 Automated Program Repair (APR)

Automated program repair has been an active research area for over a decade. Early approaches relied on search-based techniques such as GenProg [5], which uses genetic programming to evolve patches. Template-based approaches like PAR [6] encode common fix patterns as transformation rules. More recently, neural approaches using sequence-to-sequence models have shown promise. DeepFix [7] uses attention-based neural networks trained on student programs to predict fixes for compilation errors. BIFI [8] employs a break-it-fix-it approach to generate training data for neural program repair.

DebugMentor differs from these approaches by leveraging pre-trained LLMs with few-shot prompting rather than training task-specific models, eliminating the need for large labeled datasets of buggy-fix pairs. The multi-agent architecture also provides a verification step absent from most APR tools.

### 2.2 AI in Computer Science Education

Several systems have explored AI assistance in programming education. CodeHelp [9] provides Socratic-style hints without directly giving solutions. Codex-based tools like GitHub Copilot [10] offer code completion but are not designed for debugging pedagogy. AutoTutor [11] uses dialogue-based tutoring but does not handle code execution or verification.

Recent work has explored LLM-based feedback for student code. Koutcheme et al. [12] examined GPT-4's ability to generate repair hints for novice programmers. Phung et al. [13] explored generating targeted hints from LLMs in educational contexts. However, these approaches typically lack integrated test verification and secure execution environments.

DebugMentor integrates several capabilities that are typically studied in isolation: LLM-based fix generation, sandboxed test execution, output comparison, and educational feedback — all within a single deployable platform.

### 2.3 Secure Code Execution in Education

Online judge systems like Codeforces and LeetCode execute user code in sandboxed environments but focus on competitive programming rather than debugging education. Systems like JupyterHub use containerization for notebook execution but do not integrate AI-assisted debugging. Docker-based sandboxing has been adopted in autograding systems [14] for security isolation.

DebugMentor extends the sandboxing approach by using per-language Docker containers not only for student code execution but also for verifying AI-generated fixes, creating a closed-loop verification system.

### 2.4 Output Comparison in Automated Assessment

Output comparison is a well-known challenge in automated assessment. Exact string matching is brittle — differences in whitespace, floating-point precision, or output formatting cause false negatives. Systems like MOSS [15] address plagiarism detection but not output matching. Some autograders use custom comparators, but these are typically ad-hoc and problem-specific.

DebugMentor's SmartComparator provides a general-purpose, multi-strategy comparison framework that applies four ordered strategies (exact, whitespace-normalized, numeric-tolerant, prompt-prefix) to handle common output format variations without requiring per-problem configuration.

---

## 3. System Architecture

### 3.1 Overview

DebugMentor follows a three-tier architecture consisting of a client-side single-page application, a server-side REST API, and an AI agent pipeline with Docker-sandboxed code execution. Figure 1 illustrates the high-level architecture.

```
Figure 1: DebugMentor System Architecture

                         +---------------------+
                         |    Web Browser       |
                         | (React 19 SPA, Vite) |
                         |   Port 5173          |
                         +---------+-----------+
                                   |
                            /api/* proxy
                                   |
                         +---------v-----------+
                         |   FastAPI Server     |
                         |   (Uvicorn, ASGI)    |
                         |   Port 8000          |
                         +---------+-----------+
                                   |
              +--------------------+--------------------+
              |                    |                     |
    +---------v--------+  +-------v--------+  +---------v---------+
    |   SQLite DB      |  |  AI Agent      |  |  Docker Sandbox   |
    |  (WAL mode)      |  |  Pipeline      |  |  (Code Execution) |
    |                  |  |                |  |                   |
    | - users          |  | Analysis       |  | - Python image    |
    | - problems       |  | Debugging      |  | - Java image      |
    | - submissions    |  | Verification   |  | - C/C++ image     |
    | - results        |  | Decision       |  |                   |
    +------------------+  +-------+--------+  +-------------------+
                                  |
                     +------------+------------+
                     |            |             |
               +-----v---+ +-----v----+ +------v-----+
               |  Groq   | | Gemini   | |  NVIDIA    |
               |  LLM    | | LLM      | |  LLM       |
               | Primary | | Fallback | |  Fallback  |
               +---------+ +----------+ +------------+
```

### 3.2 Frontend

The frontend is a React 19 single-page application bundled with Vite. It provides role-differentiated interfaces for students and instructors.

**Student interface**: Code editor (CodeMirror 6 with syntax highlighting for all four supported languages), problem browser, custom code debugger, submission history, and profile management.

**Instructor interface**: Dashboard with platform analytics, student management (create, block/unblock, delete accounts), problem management (CRUD operations with test case editing), performance tracking, and submission viewer.

The user interface employs a dual-theme system (dark and light modes) implemented entirely through inline style objects — no CSS framework or CSS-in-JS library is used. Theme objects (`D` for dark, `L` for light) define all colors, and the active theme `T` is propagated through component props. This approach eliminates class name conflicts and makes theme switching instantaneous. Three font families are used: Barlow Condensed (display), DM Sans (body), and JetBrains Mono (code).

A Vite development proxy forwards all `/api/*` requests to the backend server, enabling same-origin API calls during development without CORS complications.

### 3.3 Backend

The backend is built with FastAPI, served by Uvicorn (ASGI). It exposes 25+ REST endpoints organized into 8 route modules: authentication, profile, problems, students, submissions, debugging, tests, and health.

**Data layer**: All data is stored in SQLite with WAL (Write-Ahead Logging) mode enabled for concurrent read access. The database contains 6 tables: `users`, `problems`, `submissions`, `results`, `reset_codes`, and `sqlite_sequence`. Data access uses Python's built-in `sqlite3` module with parameterized queries — no ORM is used.

**Authentication**: JWT tokens (HS256, 24-hour expiry) with automatic refresh. Passwords are hashed using bcrypt with 12 rounds and per-user random salts. Three FastAPI dependency functions provide tiered access control: `get_current_user` (optional auth), `require_user` (mandatory auth), and `require_instructor` (role-restricted auth).

**Input validation**: All API inputs are validated using Pydantic v2 schemas, providing automatic type coercion and error messaging.

### 3.4 Database Design

The relational schema uses 5 application tables (plus SQLite's internal `sqlite_sequence`):

| Table | Purpose | Key Fields |
|-------|---------|------------|
| `users` | Student and instructor accounts | id, email, password_hash, role, status, score, solved, streak |
| `problems` | Coding problems with test cases | id, title, lang, diff, test_cases_json, buggy_code |
| `submissions` | Every code submission | id, user_id, problem_id, code, language, status |
| `results` | Debug session outcomes | id, submission_id, fixed_code, explanation, confidence, tests_passed |
| `reset_codes` | Temporary password reset tokens | email, code, created_at |

Key relationships: `users (1) → (N) submissions`, `problems (1) → (N) submissions`, `submissions (1) → (1) results`. Foreign keys are enforced at the database level.

The `problems` table stores test cases as a JSON array within the `test_cases_json` column. Each test case object contains `input`, `expected_output`, and `description` fields. The `buggy_code` field contains skeleton starter code (function signature with TODO comments and placeholder return values), not buggy implementations — this is a deliberate pedagogical choice, as discussed in Section 8.

---

## 4. AI Debugging Agent Pipeline

The core intellectual contribution of DebugMentor is its multi-agent debugging pipeline. Rather than using a single monolithic LLM call, the system decomposes debugging into three specialized stages, each implemented as an independent agent with well-defined interfaces.

### 4.1 Pipeline Architecture

The pipeline follows the Analyze → Fix → Verify → Decide pattern:

```
Figure 2: Agent Pipeline Flow

  Input: Buggy Code + Test Cases + Language
                    |
         +----------v-----------+
         |   Analysis Agent     |
         |  (error_classification,|
         |   suspicious_lines)   |
         +----------+-----------+
                    |
         +----------v-----------+
         |   Debugging Agent    |
         |  (LLM fix generation,|
         |   few-shot prompting) |
         +----------+-----------+
                    |
         +----------v-----------+
         |  Verification Agent  |
         |  (Docker execution,  |
         |   SmartComparator)    |
         +----------+-----------+
                    |
         +----------v-----------+
         |   Decision Engine    |
         |  (retry or accept?)  |
         +----------+-----------+
                    |
              +-----+-----+
              |           |
           Retry       Accept
          (Step 2)     (return)
```

The orchestrator (`TerminalOrchestrator`) coordinates the loop with configurable maximum attempts (default: 3 for web requests, 5 for CLI usage).

### 4.2 Analysis Agent

The Analysis Agent (`analysis_agent.py`, 21KB) performs static analysis on the submitted code to classify the error and identify suspicious code regions.

**Inputs**: Source code, programming language, problem description, and initial execution results (if available).

**Outputs**: An `AnalysisReport` containing:
- `error_type`: Classified as one of `syntax_error`, `runtime_error`, `logic_error`, `edge_case_error`, or `unknown`
- `failing_tests`: Which test cases fail and preliminary failure reasons
- `suspicious_lines`: Line numbers most likely to contain the bug
- `context`: Additional analysis context passed to the Debugging Agent

**Techniques**:
- **AST parsing** (Python): Detects structural issues like unmatched brackets, incorrect indentation, and invalid syntax constructs
- **Pattern matching**: Identifies common error signatures (off-by-one patterns, null dereference patterns, infinite loop conditions)
- **Error message analysis**: Parses compiler/runtime error messages to extract line numbers and error categories

The Analysis Agent's output provides focused context to the Debugging Agent, reducing the search space for fix generation and improving prompt quality.

### 4.3 Debugging Agent

The Debugging Agent (`debugging_agent.py`, 1,975 lines, 91KB) is the largest and most complex component. It generates corrected code using LLM providers with enhanced few-shot prompting.

**Inputs**: Buggy code, `AnalysisReport` from Step 1, programming language, problem description, test cases.

**Outputs**: A `FixAttempt` containing:
- `fixed_code`: Corrected source code with all comments stripped
- `patch`: Diff between buggy and fixed code
- `root_cause`: Human-readable explanation of the root cause
- `reasoning`: Step-by-step reasoning chain showing the agent's thought process
- `confidence`: Confidence score (0–100) indicating the agent's certainty
- `concept_learned`: Educational concept extracted from the fix (e.g., "Hash map lookup for O(n) two-sum solution")

#### 4.3.1 Few-Shot Learning Strategy

The Debugging Agent employs an enhanced few-shot learning strategy with 35+ categorized examples stored in the `ENHANCED_FEWSHOT_EXAMPLES` data structure. Examples are organized along three dimensions:

1. **Error type**: syntax_error, logic_error, runtime_error, edge_case_error
2. **Language**: Python, Java, C, C++
3. **Complexity level**: Simple, moderate, complex

Each example includes not just the buggy → fixed code transformation, but also:
- Problem description providing context
- Explanation of what was wrong
- Step-by-step reasoning chain showing diagnostic thought process
- Root cause classification

This structured few-shot approach provides the LLM with exemplars of the desired output format and reasoning depth, significantly improving the quality and consistency of generated fixes compared to zero-shot prompting.

#### 4.3.2 LLM Provider Chain

DebugMentor uses a fallback chain of three LLM providers, all accessed via raw HTTP requests (not SDKs):

| Priority | Provider | Model | Purpose |
|----------|----------|-------|---------|
| Primary | Groq | llama-3.3-70b-versatile | Fast inference, good code quality |
| Fallback 1 | Google Gemini | gemini-2.5-flash | High quality, moderate latency |
| Fallback 2 | NVIDIA | moonshotai/kimi-k2.5 | Additional fallback |

The decision to use raw `requests.post()` calls instead of provider SDKs was deliberate: it reduces dependency count, provides uniform error handling across providers, and gives full control over request/response processing. When the primary provider fails (timeout, rate limit, server error), the system automatically falls back to the next provider.

#### 4.3.3 Response Parsing

LLM responses are inherently unstructured, requiring robust parsing. The `_parse_llm_response_enhanced()` function implements a multi-strategy parsing pipeline:

1. **JSON from code fences**: Extracts JSON from `` ```json `` blocks in the response
2. **JSON candidate extraction**: Three sub-strategies:
   - Bracket-counting parser for nested JSON objects
   - Multiple regex patterns (simple, one-level nesting, key-based)
   - Fuzzy extraction looking for key markers (`root_cause`, `fixed_code`, etc.)
3. **Markdown code extraction**: Language-specific code block detection supporting `c`, `cpp`, `python`, `java`, `javascript`, plus a C-code heuristic for `#include...int main...{}` patterns
4. **Plain code extraction**: Last-resort extraction of any code-like content

This multi-strategy approach addresses a documented issue (Issue #2 in the LLM parsing analysis) where earlier single-strategy parsing failed on diverse LLM output formats.

#### 4.3.4 Comment Stripping

A state machine removes all comments (both inline and full-line) from AI-generated fixed code. This is a deliberate pedagogical decision: students should read clean code and understand the fix from the structured explanation, root cause analysis, and concept learned — not from inline commentary that the AI may insert inconsistently.

### 4.4 Verification Agent

The Verification Agent (`verification_agent.py`, 1,322 lines, 56KB) tests the generated fix against the problem's test cases in a Docker sandbox.

**Inputs**: Fixed code, test cases (input/expected_output pairs), programming language.

**Outputs**: A `VerificationResult` containing:
- `all_passed`: Boolean indicating whether all tests passed
- `test_results`: Per-test results with stdout, stderr, execution time, and pass/fail status
- `failed_tests`: List of failing test identifiers
- `safety_violations`: Any security issues detected during execution

#### 4.4.1 Docker Sandbox Execution

Each code execution occurs in an isolated Docker container with resource constraints:

| Resource | Limit |
|----------|-------|
| Memory | 512 MB |
| CPU | 1.5 cores |
| Execution time | 60 seconds |
| Network | Disabled |
| Filesystem | Read-only (except /tmp) |

Per-language Docker images provide the necessary compilers and runtimes:

| Language | Image | Toolchain |
|----------|-------|-----------|
| Python | `debugging-agent-python` | Python 3.x |
| Java | `debugging-agent-java` | OpenJDK |
| C | `agentic-debugger-cpp-sandbox` | GCC (`-std=c11 -Wall -Wextra`) |
| C++ | `agentic-debugger-cpp-sandbox` | G++ |

If Docker is unavailable, the system falls back to direct `subprocess` execution with timeout enforcement. This fallback is useful for development but is less secure and not recommended for production deployment.

#### 4.4.2 Dual Test Input Formats

The Verification Agent supports two test input formats, auto-detected via regex pattern matching:

1. **Command-line format**: Raw arguments passed as command-line parameters (e.g., `"[1,2,3] 5"`), executed as `python3 file.py [1,2,3] 5`
2. **Function-call format**: Explicit function call syntax (e.g., `"search([1,2,3], 5)"`), executed via wrapper code injection that calls the specified function and prints the result

This dual-format support accommodates different problem styles without requiring changes to the problem definition schema.

#### 4.4.3 SmartComparator

Output comparison is a critical challenge in automated code testing. Exact string matching produces false negatives due to inconsequential differences in output formatting. Overly permissive matching (such as substring matching) produces false positives.

SmartComparator implements four comparison strategies, applied in order of increasing flexibility:

**Strategy 1: Exact Match**
```
actual.strip() == expected.strip()
```
The simplest strategy. Strips leading/trailing whitespace and performs character-by-character comparison.

**Strategy 2: Whitespace-Normalized Match**
Collapses all contiguous whitespace (spaces, tabs, newlines) into single spaces, then compares. Handles cases where output differs only in formatting (e.g., `"1  2  3"` vs. `"1 2 3"`).

**Strategy 3: Numeric Tolerance Match**
Extracts all numeric values from both strings, then compares using a configurable tolerance (default: 1e-6). Handles floating-point representation differences (e.g., `"3.14159"` vs. `"3.141590"`).

**Strategy 4: Prompt-Prefix Match**
Handles cases where program output includes a prompt string before the answer (e.g., `"Enter a number: 42"` when the expected output is `"42"`). Checks whether the expected output appears at the end of the actual output, ignoring any preceding prompt text.

**Design decision — removal of substring matching**: An earlier version of SmartComparator included a substring matching strategy. This was deliberately removed because it caused false positives: a program outputting `"12345"` would match an expected output of `"123"`, incorrectly marking the test as passed. The current four-strategy approach provides sufficient flexibility while maintaining correctness.

### 4.5 Decision Engine

The Decision Engine (`decision_engine.py`, 12KB) determines whether to retry fixing or accept the current result after each verification cycle.

**Inputs**: A `DecisionContext` containing the current attempt count, analysis report, previous verification results, confidence score history, and observed error patterns.

**Decision factors**:
- **All tests passing**: Accept immediately — the fix is verified correct
- **Confidence trend declining**: Stop retrying — additional attempts are unlikely to improve the result
- **Same error repeated**: Stop retrying — the LLM is stuck in a local minimum and a fundamentally different approach is needed
- **Code already correct**: Accept — the original code was correct or the fix has been verified
- **Maximum attempts reached**: Stop — resource limit enforced

The Decision Engine prevents the system from wasting API calls on unfixable problems while allowing retry when there is evidence that an alternative fix might succeed (e.g., confidence increased on the latest attempt or the error pattern changed).

---

## 5. Security and Authentication

### 5.1 Password Security

DebugMentor uses bcrypt with 12 rounds for password hashing. Each password hash includes a per-user random salt embedded in the hash string (bcrypt hashes are prefixed with `$2b$12$` and are 60 characters long). This ensures that identical passwords produce different hashes, preventing rainbow table attacks.

The system was migrated from an earlier SHA-256 implementation that used a static salt (`debugmentor-salt-2024`). The static salt was insecure because identical passwords produced identical hashes. Migration is handled transparently: the `verify_password()` function detects the hash format (bcrypt vs. 64-character hex SHA-256), and `migrate_password_if_needed()` automatically re-hashes legacy passwords with bcrypt on login. All existing accounts were bulk-converted during the migration.

### 5.2 JWT Token Management

Authentication uses JSON Web Tokens (JWT) with the HS256 algorithm and a configurable secret key. Tokens expire after 24 hours.

The frontend implements an automatic refresh mechanism: every 5 minutes, a timer checks the token's remaining validity. If less than 30 minutes remain, the frontend sends a `POST /api/auth/refresh` request, and the backend issues a fresh token. This prevents session interruptions during active use while maintaining a reasonable expiry window.

Token storage uses `localStorage` (key: `dm_tok`). On page reload, the frontend sends `GET /api/auth/me` to validate the stored token and restore the session.

### 5.3 Role-Based Access Control

Two roles exist: `student` and `instructor`. Authorization is enforced at two levels:

1. **Backend (primary)**: Each endpoint declares its auth requirement via FastAPI dependencies. `require_user()` raises HTTP 401 for unauthenticated requests. `require_instructor()` raises HTTP 403 for non-instructor users.
2. **Frontend (secondary)**: The `changePage()` function in `App.jsx` validates navigation requests against allowed pages per role, preventing UI-level access to unauthorized views.

The role is determined exclusively by the backend database (`users.role` column). The frontend has no role selection mechanism — it uses whatever role the backend reports in the login response. This prevents client-side role spoofing.

### 5.4 Account Blocking

Instructors can block student accounts via `PUT /api/students/{id}/toggle-block`, which toggles the `users.status` field between `active` and `blocked`. Blocked users receive an HTTP 403 response at login time, before any JWT is issued. The `/api/auth/me` endpoint also checks account status, providing defense-in-depth against tokens issued before blocking.

### 5.5 Code Execution Security

All student-submitted code and AI-generated fixes are executed inside Docker containers with strict resource limits (512MB memory, 1.5 CPU cores, 60-second timeout, no network access, read-only filesystem except `/tmp`). This prevents resource exhaustion, network-based attacks, and filesystem modification.

### 5.6 Security Summary

| Threat | Mitigation |
|--------|-----------|
| Password cracking | bcrypt (12 rounds), per-user salt |
| Rainbow table attacks | Per-user random salt (bcrypt default) |
| Token theft | 24-hour expiry, automatic refresh |
| Privilege escalation | Backend role check on every protected endpoint |
| Blocked user access | Login-time block check (403 before JWT issuance) |
| Malicious code execution | Docker sandbox with memory/CPU/time limits, no network |
| SQL injection | Parameterized queries (Python sqlite3) |
| Cross-origin attacks | CORS origin whitelist |
| Invalid input | Pydantic schema validation on all API inputs |

---

## 6. Educational Methodology

### 6.1 Guided Debugging Approach

DebugMentor follows a guided debugging pedagogy rather than a direct-answer approach. When a student submits buggy code, the system provides:

1. **Fixed code**: A corrected version of the student's program, presented without comments so the student must actively compare it against their original submission to identify the changes.
2. **Root cause analysis**: A classification of the error type (syntax, runtime, logic, edge case) with an explanation of what was wrong.
3. **Reasoning chain**: Step-by-step reasoning showing how the error was diagnosed and what logical process led to the fix.
4. **Concept learned**: An educational concept extracted from the fix (e.g., "Off-by-one errors in loop bounds," "Hash map for O(n) lookup").
5. **Confidence score**: A 0–100 score indicating the AI's certainty in the fix, helping students calibrate their trust in the suggestion.

This multi-faceted feedback aims to develop meta-cognitive debugging skills — teaching students not just what to fix, but how to think about debugging systematically.

### 6.2 Skeleton Starter Code

Problems provide skeleton starter code rather than buggy implementations. Each starter contains only:
- The function signature
- TODO comments indicating what needs to be implemented
- A placeholder return value

This design choice ensures students write their own code from scratch, encountering their own bugs organically. The alternative — providing pre-written buggy code for students to fix — teaches code reading but not the debugging of self-authored code, which is the more common real-world scenario.

### 6.3 Multi-Language Support

DebugMentor supports Python, Java, C, and C++, reflecting the most common languages in undergraduate CS curricula. Each language has dedicated:
- CodeMirror syntax highlighting mode in the editor
- Docker sandbox image with appropriate compiler/runtime
- Few-shot examples in the debugging agent's prompt
- Language normalization (the `_norm_lang()` helper maps display names like `"C++"` to enum values like `"cpp"`)

Supporting multiple languages within a single platform allows instructors to use DebugMentor across different courses (introductory Python, data structures in Java, systems programming in C/C++).

### 6.4 Problem Design

The platform currently hosts 14 problems spanning multiple languages and difficulty levels (Easy, Medium, Hard). Each problem includes:
- Title and description
- Programming language
- Difficulty classification
- Time limit (minutes)
- Test cases (input/expected output pairs with descriptions)
- Hints (JSON array of progressive hint strings)
- Skeleton starter code

Instructors can create, edit, and delete problems through the instructor interface, allowing the problem set to evolve with the curriculum.

### 6.5 Performance Tracking

The system tracks several metrics per student:
- **Score**: Cumulative points (+10 per first successful solution)
- **Solved count**: Number of unique problems solved
- **Streak**: Consecutive days with activity
- **Submission count**: Total submissions made
- **Last active date**: Most recent platform interaction

Instructors can view these metrics across all students through the performance dashboard, identifying students who may be struggling (low scores, many submissions without solves) or disengaged (no recent activity).

---

## 7. Implementation Details

### 7.1 Technology Stack

| Component | Technology | Version | Rationale |
|-----------|-----------|---------|-----------|
| Frontend framework | React | 19 | Component-based UI, large ecosystem |
| Build tool | Vite | Latest | Fast HMR, native ESM support |
| Code editor | CodeMirror | 6 | Extensible, multi-language syntax support |
| Backend framework | FastAPI | 0.115+ | Async-capable, auto-generated docs, Pydantic integration |
| ASGI server | Uvicorn | 0.30+ | High-performance Python ASGI server |
| Database | SQLite | Built-in | Zero-config, single-file, sufficient for educational scale |
| Authentication | PyJWT + bcrypt | 2.8 / 4.2 | Industry-standard JWT and password hashing |
| Data validation | Pydantic | 2.5+ | Type-safe request/response schemas |
| HTTP client | requests | 2.31+ | Simple HTTP for LLM API calls |
| Containerization | Docker | Latest | Secure code execution sandboxing |
| Environment config | python-dotenv | Latest | Environment variable management |

### 7.2 Backend Architecture

The FastAPI application is structured as follows:

```
backend/
  api.py                    # Entrypoint: creates FastAPI app, mounts 8 routers
  auth.py                   # JWT creation/validation, auth dependencies
  config.py                 # Pydantic Settings (loads .env)
  database.py               # SQLite data access layer (654 lines)
  models.py                 # Data models and enums (Language, Role)
  schemas.py                # API request/response Pydantic schemas
  execution.py              # Direct code execution helpers
  seed_data.py              # Database seeder (14 problems, sample users)

  routes/
    auth_routes.py           # Login, register, refresh, forgot/reset password
    profile.py               # GET/PUT profile
    problems.py              # CRUD for problems (instructor-restricted)
    students.py              # Student management (instructor-restricted)
    submissions.py           # Submission listing
    debug.py                 # POST /api/debug, POST /api/debug-ai (345 lines)
    tests.py                 # POST /api/run-tests
    health.py                # Health check endpoints

  agent/
    analysis_agent.py        # Error classification (21KB)
    debugging_agent.py       # LLM fix generation (91KB, 1975 lines)
    verification_agent.py    # Docker test execution (56KB, 1322 lines)
    decision_engine.py       # Retry/terminate logic (12KB)
    decision_models.py       # Decision dataclasses (167 lines)
    sandbox.py               # Docker sandbox management (20KB)
    terminal_orchestrator.py # Pipeline coordinator (15KB)
    utils.py                 # SmartComparator (5KB)
```

The `database.py` module (654 lines) provides all data access functions using Python's built-in `sqlite3` module with parameterized queries. No ORM is used — this is a deliberate choice for simplicity and direct SQL control at the scale of an educational application.

### 7.3 Frontend Architecture

```
frontend/src/
  main.jsx                   # ReactDOM.createRoot entry
  App.jsx                    # Root SPA: auth state, page routing, theme (118 lines)
  api/client.js              # HTTP client with JWT auto-refresh
  config/
    theme.js                 # Dark (D) and Light (L) theme objects, fonts (F)
    constants.js             # Navigation items, languages, pipeline stages
  components/
    CodeEditor.jsx           # CodeMirror 6 wrapper
    DebugEngine.jsx          # Debug pipeline visualization
    DragHandle.jsx           # Resizable panel handles
    Logo.jsx                 # Application logo
    layout/                  # Sidebar, Topbar
    ui/                      # Btn, Input, Modal, Table, etc.
  pages/
    auth/                    # LoginPage, RegisterPage, ForgotPassword, ResetPassword
    student/                 # CustomDebug, Problems, History, Profile
    instructor/              # Dashboard, Students, ProblemsMgmt, Performance
```

The application is a single-page app with no client-side router library. Page navigation is managed by `App.jsx`'s `changePage()` function, which validates the requested page against the user's role before updating state. This provides role-based access control at the UI level, complementing the backend's endpoint-level authorization.

### 7.4 Theme System

The theme system uses JavaScript objects rather than CSS classes or a CSS-in-JS library. Two theme objects define all colors:

- **Dark mode** (`D`): Background `#1a1a1a`, accent `#89E900` (green), text `#f0f0f0`
- **Light mode** (`L`): Background `#ecedf5`, accent `#27187E` (indigo), text `#383a42`

Components receive the active theme object `T` and apply styles via inline `style={{}}` props. Theme-conditional logic uses `T.id === "dark"`. This approach:
- Eliminates CSS specificity conflicts
- Makes theme switching instantaneous (no stylesheet swaps)
- Keeps all styling co-located with component logic
- Avoids adding a CSS framework dependency

### 7.5 Language Normalization

A recurring implementation challenge was the inconsistency between language representations across the system. The frontend displays `"C++"` to users but must transmit `"cpp"` to the backend (since `"c++"` is not a valid Python enum value). The `_norm_lang()` helper function, used consistently across all backend endpoints, maps display names to enum values:

```
"c++"  → "cpp"
"C++"  → "cpp"
"C"    → "c"
```

This normalization is applied at every point where language strings enter the system, preventing enum validation errors.

---

## 8. Preliminary Evaluation

### 8.1 Deployment Context

DebugMentor has been deployed at PVP Siddhartha Institute of Technology for use in computer science courses. The system runs on a single server accessed via local network at `http://100.84.196.56:5173/`.

### 8.2 Usage Data

As of March 2026, the platform has accumulated the following usage data:

| Metric | Value |
|--------|-------|
| Total registered users | 20 |
| Active students | 18 (2 blocked) |
| Instructor accounts | 1 |
| Problems available | 14 |
| Total submissions | 265 |
| Debug results recorded | 263 |
| Languages represented | Python, Java, C, C++ |
| Difficulty distribution | Easy, Medium, Hard |

### 8.3 Problem Coverage

The 14 problems span multiple languages and difficulty levels, providing coverage across common introductory CS topics. Problems include function signature-only starters with test cases, allowing students to encounter their own bugs rather than debugging pre-written code.

### 8.4 Submission Analysis

With 265 submissions across 20 users, the platform has generated 263 debug results (the discrepancy of 2 likely represents submissions that failed before producing results). Each result includes:
- Fixed code (with comments stripped)
- Root cause classification
- Confidence score
- Number of test cases passed
- Number of AI attempts used
- Execution time
- Educational concept learned

### 8.5 Observations

While a rigorous controlled experiment is beyond the scope of this initial deployment, several qualitative observations can be made:

1. **The multi-agent pipeline successfully generates fixes for common student errors** across all four supported languages. The few-shot examples cover the most frequently encountered bug patterns.
2. **The fallback LLM chain provides resilience.** When Groq experiences rate limiting or downtime, the system transparently falls back to Gemini or NVIDIA without user awareness.
3. **SmartComparator's four-strategy approach handles common output format variations** without the false positives that plagued the earlier substring matching implementation.
4. **Docker sandboxing prevents resource exhaustion.** Multiple concurrent student submissions are isolated from each other and from the host system.
5. **The skeleton starter code approach** encourages students to write their own implementations, producing more diverse and personally meaningful debugging experiences.

### 8.6 Limitations

1. **Scale**: The current deployment (20 users) is too small for statistically significant conclusions about learning outcomes. A controlled study with pre/post assessments is needed.
2. **LLM correctness**: While the verification step catches many incorrect fixes, the system may occasionally accept fixes that pass all test cases but are semantically incorrect (e.g., hardcoding expected outputs).
3. **Test case coverage**: The quality of debugging feedback depends heavily on the quality and coverage of test cases provided for each problem. Insufficient test cases may allow incorrect fixes to pass verification.
4. **Single-server deployment**: The current SQLite-based architecture does not support horizontal scaling. A transition to PostgreSQL would be necessary for larger deployments.
5. **No controlled comparison**: The current deployment lacks a control group, making it impossible to attribute learning gains specifically to the AI debugging feedback versus other instructional factors.

---

## 9. Future Work

Several directions for future development are planned:

### 9.1 Controlled Educational Study
Design and conduct a randomized controlled experiment comparing learning outcomes (measured by debugging skill assessments) between students using DebugMentor and those using traditional debugging methods (manual debugging, print-statement debugging, debugger tools).

### 9.2 Adaptive Difficulty
Implement a recommendation system that suggests problems based on a student's demonstrated skill level and error patterns. Students who frequently make logic errors should receive more logic-focused problems at appropriate difficulty levels.

### 9.3 Plagiarism Detection
Integrate code similarity analysis to detect when students submit identical or near-identical code, potentially indicating collaboration beyond permitted levels.

### 9.4 Expanded Language Support
Add support for JavaScript and TypeScript, which are increasingly prominent in CS curricula. The `Language` enum and Docker sandbox infrastructure are designed to be extensible.

### 9.5 Improved LLM Prompting
Explore chain-of-thought prompting, self-consistency decoding, and retrieval-augmented generation (RAG) to improve fix quality. Fine-tuning a smaller model on the accumulated submission-fix pairs could also improve domain-specific performance.

### 9.6 Real-Time Collaboration
Add WebSocket-based features for real-time instructor observation of student debugging sessions, enabling timely intervention when students are struggling.

### 9.7 Accessibility
Ensure WCAG 2.1 compliance, including screen reader support, keyboard navigation, and high-contrast theme options.

---

## 10. Conclusion

DebugMentor demonstrates that a multi-agent AI debugging pipeline can be effectively integrated into a practical educational platform. By decomposing the debugging task into specialized stages — analysis, fix generation, and verification — the system provides both correctness guarantees (via Docker-sandboxed test execution) and pedagogical value (via structured explanations and root cause analysis).

The SmartComparator framework addresses the practical challenge of output comparison with a principled multi-strategy approach that avoids both false negatives (from overly strict matching) and false positives (from overly permissive matching). The deliberate removal of substring matching exemplifies the design philosophy of preferring correctness over convenience.

The security model addresses the unique challenges of educational code execution platforms: bcrypt password hashing, JWT authentication with auto-refresh, role-based access control, and Docker-sandboxed execution provide defense-in-depth protection.

Preliminary deployment at PVP Siddhartha Institute of Technology with 20 users and 265 submissions across 14 problems demonstrates the platform's viability. While a rigorous evaluation of learning outcomes requires a controlled study, the system's multi-language support, role-based interfaces, and extensible architecture position it as a foundation for further research in AI-assisted debugging education.

The source code and documentation are available for educational and research use.

---

## References

[1] McCauley, R., Fitzgerald, S., Lewandowski, G., Murphy, L., Simon, B., Thomas, L., & Zander, C. (2008). Debugging: A review of the literature from an educational perspective. *Computer Science Education*, 18(2), 67-92.

[2] Beller, M., Gousios, G., Panichella, A., & Zaidman, A. (2018). When, how, and why developers (do not) test in their IDEs. *Proceedings of the 2018 ACM Joint Meeting on European Software Engineering Conference and Symposium on the Foundations of Software Engineering (ESEC/FSE)*, 179-190.

[3] Chen, M., Tworek, J., Jun, H., Yuan, Q., Pinto, H. P. O., Kaplan, J., ... & Zaremba, W. (2021). Evaluating large language models trained on code. *arXiv preprint arXiv:2107.03374*.

[4] Fan, Z., Gao, X., Mirchev, M., Roychoudhury, A., & Tan, S. H. (2023). Automated program repair in the era of large pre-trained language models. *Proceedings of the 45th International Conference on Software Engineering (ICSE)*, 1482-1494.

[5] Le Goues, C., Nguyen, T. V., Forrest, S., & Weimer, W. (2012). GenProg: A generic method for automatic software repair. *IEEE Transactions on Software Engineering*, 38(1), 54-72.

[6] Kim, D., Nam, J., Song, J., & Kim, S. (2013). Automatic patch generation learned from human-written patches. *Proceedings of the 35th International Conference on Software Engineering (ICSE)*, 802-811.

[7] Gupta, R., Pal, S., Kanade, A., & Shevade, S. (2017). DeepFix: Fixing common C language errors by deep learning. *Proceedings of the AAAI Conference on Artificial Intelligence*, 31(1), 1345-1351.

[8] Yasunaga, M., & Liang, P. (2021). Break-it-fix-it: Unsupervised learning for program repair. *Proceedings of the 38th International Conference on Machine Learning (ICML)*, 11941-11952.

[9] Liffiton, M. H., Sheese, B. E., Saeedi, S., & Cao, D. (2023). CodeHelp: Using large language models with guardrails for scalable support in programming classes. *Proceedings of the 23rd Koli Calling International Conference on Computing Education Research*, 1-11.

[10] Chen, M., et al. (2021). Evaluating large language models trained on code. *arXiv preprint arXiv:2107.03374*.

[11] Nye, B. D., Graesser, A. C., & Hu, X. (2014). AutoTutor and family: A review of 17 years of natural language tutoring. *International Journal of Artificial Intelligence in Education*, 24(4), 427-469.

[12] Koutcheme, C., Sarsa, S., Denny, P., Hellas, A., & Leinonen, J. (2023). Automated program repair using generative models for code infilling. *Proceedings of the 2023 ACM Conference on International Computing Education Research (ICER)*, 798-804.

[13] Phung, T., Pădurean, V. A., Cambronero, J., Gulwani, S., Kohn, T., Majumdar, R., ... & Singla, A. (2023). Generating high-precision feedback for programming syntax errors using large language models. *Proceedings of the 16th International Conference on Educational Data Mining (EDM)*, 1-8.

[14] Ihantola, P., Ahoniemi, T., Karavirta, V., & Seppälä, O. (2010). Review of recent systems for automatic assessment of programming assignments. *Proceedings of the 10th Koli Calling International Conference on Computing Education Research*, 86-93.

[15] Schleimer, S., Wilkerson, D. S., & Aiken, A. (2003). Winnowing: Local algorithms for document fingerprinting. *Proceedings of the 2003 ACM SIGMOD International Conference on Management of Data*, 76-85.

---

## Appendix A: API Endpoints Summary

| Method | Endpoint | Auth Required | Description |
|--------|----------|---------------|-------------|
| POST | /api/auth/login | No | Authenticate user |
| POST | /api/register | No | Register new student |
| POST | /api/auth/refresh | Yes | Refresh JWT token |
| GET | /api/auth/me | Yes | Get current user info |
| POST | /api/auth/forgot-password | No | Request password reset |
| POST | /api/auth/reset-password | No | Reset password with code |
| GET | /api/profile | Yes | Get user profile |
| PUT | /api/profile | Yes | Update profile |
| GET | /api/problems | Yes | List all problems |
| GET | /api/problems/{id} | Yes | Get single problem |
| POST | /api/problems | Instructor | Create problem |
| PUT | /api/problems/{id} | Instructor | Update problem |
| DELETE | /api/problems/{id} | Instructor | Delete problem |
| GET | /api/students | Instructor | List students |
| POST | /api/students | Instructor | Create student |
| PUT | /api/students/{id}/toggle-block | Instructor | Toggle block status |
| DELETE | /api/students/{id} | Instructor | Delete student |
| POST | /api/debug | Yes | Debug predefined problem |
| POST | /api/debug-ai | Yes | Debug custom code |
| POST | /api/run-tests | Yes | Run tests only |
| POST | /api/submissions | Yes | Record submission |
| GET | /api/submissions | Yes | List submissions |
| GET | /api/my-history | Yes | Get own submission history |
| GET | / | No | API info |
| GET | /health | No | Health check |
| GET | /api/status | No | Detailed status |

## Appendix B: Database Entity-Relationship Diagram

```
  +----------+         +--------------+         +----------+
  |  users   |         | submissions  |         | problems |
  |----------|    1:N  |--------------|    N:1   |----------|
  | id (PK)  +-------->| id (PK)      |<--------+ id (PK)  |
  | name     |         | user_id (FK) |         | title    |
  | email    |         | problem_id(FK)|        | lang     |
  | password |         | code         |         | diff     |
  |  _hash   |         | language     |         | test_    |
  | role     |         | status       |         |  cases   |
  | status   |         | created_at   |         |  _json   |
  | score    |         +---------+----+         | buggy_   |
  | solved   |                   |              |  code    |
  | streak   |              1:1  |              +----------+
  +----------+         +---------v----+
                       |   results    |
                       |--------------|
                       | id (PK)      |
                       | submission_  |
                       |  id (FK)     |
                       | fixed_code   |
                       | explanation  |
                       | root_cause   |
                       | confidence   |
                       | tests_passed |
                       | concept_     |
                       |  learned     |
                       +--------------+
```

## Appendix C: SmartComparator Algorithm

```
function smart_compare(actual, expected):
    // Strategy 1: Exact match
    if actual.strip() == expected.strip():
        return PASS

    // Strategy 2: Whitespace-normalized
    norm_actual = collapse_whitespace(actual)
    norm_expected = collapse_whitespace(expected)
    if norm_actual == norm_expected:
        return PASS

    // Strategy 3: Numeric tolerance
    nums_actual = extract_numbers(actual)
    nums_expected = extract_numbers(expected)
    if len(nums_actual) == len(nums_expected):
        if all(|a - e| < 1e-6 for a, e in zip(nums_actual, nums_expected)):
            return PASS

    // Strategy 4: Prompt-prefix
    if actual.strip().endswith(expected.strip()):
        return PASS

    return FAIL
```
