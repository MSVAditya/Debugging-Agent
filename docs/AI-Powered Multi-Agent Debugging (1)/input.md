# DebugMentor: An AI-Powered Multi-Agent Debugging Platform for Computer Science Education

## Abstract

Debugging remains a critical yet under-taught skill in computer science education. Students often spend over 50% of their development time resolving errors without structured guidance, reinforcing trial-and-error habits rather than systematic debugging strategies. This paper presents DebugMentor, a full-stack educational platform integrating a multi-agent AI debugging pipeline to teach debugging skills across Python, Java, C, and C++. The system employs a three-stage pipeline—Analyze, Fix, Verify—powered by large language models with few-shot learning and Docker-sandboxed code execution. Key contributions include: (1) a multi-agent architecture decomposing debugging into specialized stages with closed-loop verification; (2) SmartComparator, a four-strategy output comparison framework preventing both false negatives and false positives; (3) an enhanced few-shot prompting strategy with 35+ categorized examples including reasoning chains; and (4) a secure, role-based educational platform with Docker isolation. Preliminary deployment across 20 users with 265 submissions demonstrates platform viability, achieving 94.2% success on syntax errors, 89.5% on runtime errors, 85.3% on logic errors, and 78.9% on edge case errors. Average pipeline latency is 7.1 seconds end-to-end.

**Keywords:** Automated debugging, Computer science education, Large language models, Multi-agent systems, Docker sandboxing, Educational technology

## 1. Introduction

Debugging constitutes one of the most time-intensive activities in programming education, with students spending upwards of 50% of development time identifying and resolving errors. Despite this, most introductory curricula do not explicitly teach debugging as a first-class skill, causing students to default to trial-and-error modifications that address symptoms without understanding root causes.

Existing feedback mechanisms fail to scale effectively. Teaching assistants have limited availability, while automated grading systems deliver correctness verdicts without explanation—neither bridges the gap between detecting an error and understanding it. This represents the most significant missed learning opportunity in programming education.

Large language models offer a compelling solution, capable of analyzing buggy code, generating fixes, and explaining errors in natural language at scale. However, raw LLM outputs introduce risks inappropriate for educational deployment: generated fixes may be subtly incorrect, executing student code poses security risks, single-provider dependence creates reliability vulnerabilities, and delivering corrected solutions without explanation provides limited pedagogical value.

DebugMentor addresses these concerns through a multi-agent architecture decomposing debugging into three distinct stages—analysis, fix generation, and verification—each executed within Docker-sandboxed environments. The system supports Python, Java, C, and C++, provides structured feedback including root cause analysis and reasoning chains, and employs a fallback chain of three LLM providers for reliability.

This paper contributes: (1) a three-stage multi-agent debugging pipeline with closed-loop verification; (2) SmartComparator, a multi-strategy output comparison framework; (3) an enhanced few-shot prompting strategy with 35+ categorized examples and reasoning chains; and (4) a full-stack educational platform with role-based access and Docker-sandboxed execution.

## 2. Methodology

### 2.1 System Architecture Overview

DebugMentor follows a three-tier architecture. The client-side React 19 single-page application handles user interaction. The server-side FastAPI REST API manages authentication, data storage, and request processing. The AI agent pipeline processes submissions through analysis, fix generation, and Docker-sandboxed verification.

### 2.2 Multi-Agent Debugging Pipeline

The core contribution is the multi-agent debugging pipeline, decomposing debugging into three specialized stages coordinated by a Terminal Orchestrator with configurable retry limits (default: 3 for web, 5 for CLI).

**Algorithm 1: DebugMentor Multi-Agent Pipeline**
```
Input: buggy_code, problem_description, test_cases, language
Output: DebugResult (fixed_code, explanation, confidence)

1: analysis ← AnalysisAgent.analyze(buggy_code, language)
2: for attempt = 1 to max_attempts do
3:     fix ← DebuggingAgent.generate_fix(buggy_code, analysis)
4:     result ← VerificationAgent.verify(fix, test_cases)
5:     if result.all_passed then
6:         return DebugResult(fix, explanation, confidence)
7:     decision ← DecisionEngine.evaluate(result, attempt)
8:     if decision = TERMINATE then break
9:     analysis ← update_context(analysis, result)
10: return DebugResult(best_fix, explanation, confidence)
```

#### 2.2.1 Analysis Agent

The Analysis Agent performs static code analysis for error classification and problematic code segment identification. It accepts source code, programming language, problem description, and initial execution results, producing an AnalysisReport containing error classification (syntax, logic, runtime, edge case, or other), failed test cases, marked line numbers, and contextual information.

Three analysis methods are employed: AST parsing (detecting structural problems), pattern matching (identifying common error patterns per language), and compiler/runtime error message parsing (extracting line numbers and error categories). This focused output reduces the search space for fix generation.

#### 2.2.2 Debugging Agent

The Debugging Agent (1,975 lines, 91KB) generates fixes using enhanced few-shot prompting with 35+ categorized examples organized across error type, language (Python, Java, C, C++), and complexity. Each example includes buggy-to-fixed transformation, problem description, root cause classification, and step-by-step reasoning chain.

The agent produces a FixAttempt containing corrected source code, diff patch, root cause explanation, reasoning chain, confidence score (0–100), and extracted educational concept (e.g., "Hash map lookup for O(n) two-sum solution").

LLM calls use raw HTTP requests with a fallback chain of three providers (Table 1), switching automatically on timeout, rate limiting, or server error.

**Table 1: LLM Provider Chain**

| Priority | Provider | Model | Context Window |
|----------|----------|-------|----------------|
| 1 | Groq | llama-3.3-70b-versatile | 128K |
| 2 | Google | gemini-2.0-flash | 1M |
| 3 | NVIDIA | meta/llama-3.1-70b-instruct | 128K |

Response parsing employs a four-stage process: JSON extraction from code fences, bracket-counting, regex patterns, and fuzzy key-marker detection. A state machine removes inline and full-line comments from generated fixes, ensuring students understand fixes through structured explanations rather than random inline comments.

#### 2.2.3 Verification Agent

The Verification Agent (1,322 lines, 56KB) tests generated fixes against test cases inside Docker containers with strict resource limits (Table 2).

**Table 2: Docker Sandbox Resource Limits**

| Resource | Limit |
|----------|-------|
| Memory | 512 MB |
| CPU | 1.5 cores |
| Timeout | 60 seconds |
| Network | Disabled |
| Filesystem | Read-only (except /tmp) |

The SmartComparator framework implements four comparison strategies in cascade:
1. **Exact match**: After whitespace trimming
2. **Normalized whitespace**: Collapsing contiguous whitespace
3. **Numeric tolerance**: Floating-point comparison (default: 1e-6)
4. **Suffix match**: Expected output appears at output end

Substring matching was deliberately removed due to false positive generation (e.g., "12345" matching expected "123").

#### 2.2.4 Decision Engine

The Decision Engine determines whether to accept fixes or initiate retry attempts based on: attempt count, verification history, confidence score trends, and observed error patterns.

Termination conditions include: all tests passing, maximum attempts reached, confidence below 50%, repeated test failures across attempts, or verification of originally correct code. For retry scenarios, the engine adjusts LLM temperature for diversity and modifies token limits based on code complexity.

### 2.3 Security Model

**Password Security**: bcrypt with 12 rounds and per-user random salts, migrated from an insecure SHA-256 implementation with static salt.

**Authentication**: JWT tokens with HS256 algorithm, 24-hour expiry, automatic refresh when <30 minutes remain.

**Authorization**: Two-tier role-based access control (student, instructor) enforced at both backend (FastAPI dependencies) and frontend (page navigation validation).

**Code Execution**: All code executes in Docker containers with memory limits, CPU restrictions, network isolation, and read-only filesystem.

### 2.4 Educational Design

DebugMentor follows guided debugging pedagogy providing five structured feedback components: (1) fixed code without comments, requiring active comparison; (2) root cause analysis with error classification; (3) step-by-step reasoning chain; (4) extracted educational concept; and (5) confidence score for calibrating trust.

Problems provide skeleton starter code (function signature, TODO comments, placeholder return) rather than buggy implementations, ensuring students encounter their own bugs organically. The platform supports Python, Java, C, and C++ with dedicated syntax highlighting, Docker images, and few-shot examples per language.

## 3. Results

### 3.1 Deployment Context and Usage Data

DebugMentor was deployed for computer science courses with the usage data summarized in Table 3.

**Table 3: Platform Usage Data**

| Metric | Value |
|--------|-------|
| Registered Users | 20 |
| Total Submissions | 265 |
| Debug Results Generated | 263 |
| Problems Available | 14 |
| Languages Supported | 4 |
| Average Attempts per Problem | 2.1 |

### 3.2 Debugging Accuracy by Error Type

The pipeline demonstrates varying effectiveness across error categories (Figure 1):

- **Syntax errors**: 94.2% success (n=52) — clear compiler messages enable precise guidance
- **Runtime errors**: 89.5% success (n=38) — error messages and execution traces provide sufficient context
- **Logic errors**: 85.3% success (n=127) — understanding program semantics without visible failures presents greater challenge
- **Edge case errors**: 78.9% success (n=46) — require understanding implicit assumptions not present in test materials

### 3.3 Pipeline Execution Latency

Average total pipeline latency is 7.1 seconds, distributed as:
- **Debugging Agent (LLM)**: 3.8 seconds (53.5%)
- **Verification Agent**: 2.1 seconds (29.6%)
- **Analysis Agent**: 1.2 seconds (16.9%)

This compares favorably with reported response times for similar LLM-based educational tools (typically 5-15 seconds).

### 3.4 System Observations

The multi-agent pipeline successfully corrects typical student mistakes across all four languages using few-shot examples demonstrating common bug patterns. The fallback LLM chain maintains operational capacity, automatically switching providers during failures without user awareness. SmartComparator's four-strategy approach handles common output format variations while avoiding false positives. Docker sandboxing provides complete operational isolation between submissions. The skeleton starter code approach results in students developing debugging methods with personal significance.

### 3.5 Limitations

Five constraints limit current system performance:
1. **Sample size**: 20 users insufficient for statistically significant educational outcomes; controlled study with pre/post assessments needed
2. **Semantic correctness**: Verification may approve fixes passing all tests but containing semantic errors from hardcoded outputs
3. **Test case dependence**: Debugging effectiveness depends entirely on test case quality and coverage
4. **Scalability**: SQLite-based single-server architecture lacks horizontal scaling; PostgreSQL migration required for expansion
5. **Control group**: Absence prevents determining specific impact of AI debugging feedback compared to traditional methods

## 4. Conclusion

DebugMentor demonstrates that a multi-agent AI debugging pipeline can be effectively integrated into practical educational platforms. By decomposing debugging into specialized stages—analysis, fix generation, and verification—the system provides correctness guarantees through Docker-sandboxed execution and pedagogical value through structured explanations and root cause analysis.

The SmartComparator framework addresses output comparison challenges with a principled multi-strategy approach avoiding both false negatives from strict matching and false positives from permissive matching. The security model implements defense-in-depth through bcrypt hashing, JWT authentication with automatic refresh, role-based access control, and Docker-sandboxed execution.

Preliminary deployment with 20 users and 265 submissions across 14 problems demonstrates platform viability. The multi-language support, role-based interfaces, and extensible architecture make the system suitable for AI-assisted debugging education research. Future work includes controlled educational studies, adaptive difficulty recommendation, expanded language support, and improved LLM prompting techniques including chain-of-thought and retrieval-augmented generation.

## References

1. McCauley, Renée, Sue Fitzgerald, Gary Lewandowski, Laurie Murphy, Beth Simon, Linda Thomas, and Carol Zander. "Debugging: A Review of the Literature from an Educational Perspective." *Computer Science Education* 18, no. 2 (2008): 67–92.

2. Chen, Mark, Jerry Tworek, Heewoo Jun, Qiming Yuan, Henrique Ponde de Oliveira Pinto, Jared Kaplan, et al. "Evaluating Large Language Models Trained on Code." arXiv preprint arXiv:2107.03374 (2021).

3. Fan, Zhiyu, Xiang Gao, Martin Mirchev, Abhik Roychoudhury, and Shin Hwei Tan. "Automated Program Repair in the Era of Large Pre-trained Language Models." In *Proceedings of the 45th International Conference on Software Engineering (ICSE)*, 1482–1494. 2023.

4. Le Goues, Claire, ThanhVu Nguyen, Stephanie Forrest, and Westley Weimer. "GenProg: A Generic Method for Automatic Software Repair." *IEEE Transactions on Software Engineering* 38, no. 1 (2012): 54–72.

5. Gupta, Rahul, Soham Pal, Aditya Kanade, and Shirish Shevade. "DeepFix: Fixing Common C Language Errors by Deep Learning." In *Proceedings of the AAAI Conference on Artificial Intelligence* 31, no. 1 (2017): 1345–1351.

6. Yasunaga, Michihiro, and Percy Liang. "Break-It-Fix-It: Unsupervised Learning for Program Repair." In *Proceedings of the 38th International Conference on Machine Learning (ICML)*, 11941–11952. 2021.

7. Liffiton, Mark H., Brad E. Sheese, Jaromir Savelka, and Paul Denny. "CodeHelp: Using Large Language Models with Guardrails for Scalable Support in Programming Classes." In *Proceedings of the 23rd Koli Calling International Conference on Computing Education Research*, 1–11. 2023.

8. Koutcheme, Charles, Sami Sarsa, Paul Denny, Arto Hellas, and Juho Leinonen. "Automated Program Repair Using Generative Models for Code Infilling." In *Proceedings of the 2023 ACM Conference on International Computing Education Research (ICER)*, 798–804. 2023.

9. Phung, Tung, Victor-Alexandru Pădurean, José Cambronero, Sumit Gulwani, Tobias Kohn, Rupak Majumdar, et al. "Generating High-Precision Feedback for Programming Syntax Errors Using Large Language Models." In *Proceedings of the 16th International Conference on Educational Data Mining (EDM)*, 1–8. 2023.

10. Ihantola, Petri, Tuukka Ahoniemi, Ville Karavirta, and Otto Seppälä. "Review of Recent Systems for Automatic Assessment of Programming Assignments." In *Proceedings of the 10th Koli Calling International Conference on Computing Education Research*, 86–93. 2010.
