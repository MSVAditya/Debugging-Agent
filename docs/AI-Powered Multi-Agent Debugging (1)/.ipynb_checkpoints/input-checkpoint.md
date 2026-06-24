> **DebugMentor:** **AnAI-Powered** **Multi-Agent** **Debugging**
> **Platform** **for** **Computer** **Science** **Education**

**Dr.** **Y.** **Padma,** **Assistant** **Professor**

**Department** **of** **Information** **Technology**

**Prasad** **V.** **Potluri** **Siddhartha** **Institute** **of**
**Technology** **Vijayawada,** **India** **padmayenuga@gmail.com**

**Prabhu** **Sharanya** **Makkapati** **Department** **of**
**Information** **Technology**

**Prasad** **V.** **Potluri** **Siddhartha** **Institute** **of**
**Technology** **Vijayawada,** **India** **sharanyamakkapati@gmail.com**

**Sai** **Venkata** **Aditya** **Vardhan** **Mandava**

**Department** **of** **Information** **Technology**

**Prasad** **V.** **Potluri** **Siddhartha** **Institute** **of**
**Technology** **Vijayawada,** **India** **msvaditya129@gmail.com**

**Eswar** **teja** **Kosuru** **Department** **of** **Information**
**Technology**

**Prasad** **V.** **Potluri** **Siddhartha** **Institute** **of**
**Technology** **Vijayawada,** **India** **eswartejakosuru@gmail.com**

**Geetha** **RajaRajeswari** **Kuncha** **Department** **of**
**Information** **Technology**

**Prasad** **V.** **Potluri** **Siddhartha** **Institute** **of**
**Technology** **Vijayawada,** **India** **kunchageetha22@gmail.com**

**Abstract**

Debugging is a fundamental yet challenging skill in computer science
education. Students frequently struggle to identify and fix errors in
their programs, and traditional pedagogical approaches offer limited
scalable feedback. This paper presents DebugMentor, a full-stack
web-based educational platform that integrates a multi-agent AI
debugging pipeline to assist students in learning debugging skills
across multiple programming languages. The system employs athree-step
pipeline —Analyze, Fix, Verify — powered by large language models (LLMs)
with few-shot learning and Docker-sandboxed code execution. We describe
the system architecture, theAI agent pipeline design, the output
comparison framework (SmartComparator), and the security model.
Preliminary deployment data from 20 users over 265 submissions across 14
problems demonstrates the platform's viability as a tool for structured
debugging education. DebugMentor supports Python, Java, C, and C++, and
provides role-based interfaces for both students and instructors.

**Keywords:** Automated debugging, Computer science education, Large
language models, Multi-agent systems, Docker sandboxing, Educational
technology

**1.** **Introduction**

Debugging is one of the most time-consuming and pedagogically
significant activities in programming education. Studies show that
students spend upwards of 50% of their development time identifying and
resolving errors, yet most introductory computer science curricula do
not explicitly teach debugging as a first-class skill. Without
structured guidance, students default to trial-and-error modifications,
patching symptoms without understanding root causes and reinforcing poor
habits that compound over time.

Existing feedback mechanisms are insufficient at scale. Teaching
assistants are limited in availability, automated

grading systems deliver correctness verdicts without
explanation,andneither bridges thegapbetween detecting an error and
understanding it.This gap represents the most significant missed
learning opportunity in programming education.

Large language models offer a compelling solution — they can analyze
buggy code, generate fixes, and explain errors in natural language, at
scale and on demand. However, raw LLM outputs introduce risks that make
direct deployment irresponsible in an educational context: generated
fixes may be subtly incorrect, executing student code on shared
infrastructure poses security risks, and single-provider dependence
creates reliability vulnerabilities. Most critically, delivering a
corrected solution without explanation provides little lasting
pedagogical value.

DebugMentor addresses these concerns through a multi-agent architecture
that decomposes debugging into three distinct stages — analysis, fix
generation, and verification — each executed within a Docker-sandboxed
environment. The system supports Python, Java, C, and C++, provides
structured feedback including root cause analysis, reasoning chains, and
extracted learning concepts, and employs a fallback chain of three LLM
providers to ensure reliability. A preliminary deployment at PVP
Siddhartha Institute of Technology across 20 users and 265 submissions
demonstrates the platform's practical viability.

This paper contributes: a three-stage multi-agent debugging pipeline;
SmartComparator, a multi-strategy output comparison framework; an
enhanced few-shot prompting strategy with 35+ categorized examples and
reasoning chains; and a full-stack educational platform with role-based
access and Docker-sandboxed execution across four programming languages.

<img src="./muleumwp.png"
style="width:3.13611in;height:2.67194in" />

**2.** **Related** **Work**

**2.1Automated** **Program** **Repair**

The study of automated program repair research has remained active
because it has existed for more than ten years. Early approaches relied
on search-based techniques such as GenProg \[5\], which uses genetic
programming to evolve patches. Template-based approaches like PAR \[6\]
encode common fix patterns as transformation rules. Neural approaches
havedemonstrated theirabilityto solve problems
throughDeepFix\[7\],whichuses attention-based networks for predicting
compilation error fixes and BIFI \[8\], which uses a break-it-fix-it
strategy to create training data for program repair. The systems need
extensive labeled datasets that contain pairs of buggy code and their
corresponding fixes because they lack a process to verify the accuracy
of the implemented fixes.

**2.2** **LLM-Based** **Feedback** **in** **Programming** **Education**

Multiple systems have tested AI support to teach programming skills to
students. CodeHelp \[9\] delivers Socratic-style hints which avoid
providing complete answers to users. GitHub Copilot \[10\] enables users
to complete code but its system does not support teaching debugging
skills. AutoTutor \[11\] provides dialogue-based tutoring yet it lacks
the ability to execute and verify code. The research conducted by
Koutcheme et al. \[12\] and Phung et al. \[13\] investigated
LLM-generated feedback for beginner programmers, but their methods did
not provide complete testing capabilities and secure execution
environments.

**2.3** **Secure** **Code** **Execution** **in** **Education**

Online judges like Codeforces and LeetCode execute user code in
sandboxed environments but focus on competitive programming rather than
debugging education. JupyterHub uses containerization for notebook
execution but does not integrate AI-assisted debugging. The autograding
systems \[14\] use Docker-based sandboxing for security isolation but
they have not implemented this method to verify AI-generated fixes.

**2.4** **Output** **Comparison** **in** **Automated** **Assessment**

Exact string matching is brittle in automated assessment — differences
in whitespace, floating-point precision, or output formatting frequently
cause false negatives. Systems like MOSS \[15\] address plagiarism
detection but not output matching. Existing autograders that implement
custom comparators are typically ad-hoc and problem-specific, with no
general-purpose solution.

**2.5** **Positioning** **of** **DebugMentor**

DebugMentor differs from prior work in three ways. First, it uses
pre-trained LLMs with few-shot prompting rather than training
task-specific repair models, eliminating the need for labelled buggy-fix
datasets. Second, it integrates capabilities that prior work hasonly
studied in isolation — LLM-based fix generation, Docker-sandboxed
execution, multi-strategy output comparison, and structured educational
feedback — within a single deployable platform. Third, its closed-loop
verification architecture ensures that only confirmed correct fixes are
presented to students, a guarantee absent from most existing systems.

**3.** **SystemArchitecture**

**3.1** **Overview**

DebugMentor follows a three-level architecture. The client-side
single-page application handles user interaction and presents debugging
results. The application uses a server-side REST API to handle user
authentication and data storage and processing of user requests. TheAPI
in turn coordinates anAI agent pipeline that processes submissions
through analysis, fix generation, and Docker-sandboxed verification
before returning results. Figure 1 illustrates this structure.

Figure 1: DebugMentor SystemArchitecture

**3.2** **Frontend**

The frontend is a React 19 single-page application that uses Vite as its
bundling tool. The system provides two role-based interfaces which
includeastudent interfaceand an instructor interface that both use
CodeMirror 6 for syntax-aware code editing in all four supported
programming languages. The Vite development proxy system sends all
requests which start with /api/\* to the backend system, which allows
users to makeAPI requests from the same origin without facing CORS
issues.

The UI uses a dual-theme system (dark and light modes) implemented
entirely through inline JavaScript style objects, with no CSS framework
dependency. Two theme objects defines all colors and are propagated
through component props, making theme switching instantaneous and
eliminating class name conflicts.

**3.3** **Backend**

The backend uses FastAPI as its framework and Uvicorn as its ASGI server
to provide more than 25 RESTful web services through eightdifferentroute
modules.Thesystem uses SQLite database storage which operates in
Write-Ahead Logging mode to allow multiple users to read data
concurrently.The system implements sqlite3 module from Python as its
query execution method because it allows developers to use direct SQL
commands while maintaining educational deployment simplicity by avoiding
ORM frameworks. The system uses JWT tokens with HS256 encryption for
authentication purposes which expire after 24 hours and support
automatic refresh while

<img src="./zlnhlohe.png"
style="width:3.43056in;height:2.73333in" />

using bcrypt password hashing with 12 rounds and per-user random salts.
Three FastAPI dependency functions enforce tiered access control:
get_current_user, require_user, and require_instructor. EveryAPI input
goes through validation using Pydantic v2 schemas.

**3.4** **Database** **Design**

The schema comprises five application tables summarized in Table 1.

**Table** **1:** **Database** **Schema**

||
||
||
||
||
||
||
||

The database enforces three main relationships through three user
submission relations and problem submission relations and submission
result relations which useforeign keys as their enforcement mechanism.
Test cases are stored as aJSON arrayinthetest_cases_json column, with
each entry containing input, expected_output, and description fields.
The field buggy_code contains starter code which includes a function
signature and TODO comments and a placeholder return value. The choice
to include this specific implementation as a teaching tool requires
students to write their code and then debug it.

Figure 2: DebugMentor Database Entity-Relationship

**4.** **AI** **Debugging** **Agent** **Pipeline**

The core intellectual contribution of DebugMentor is its multi-agent
debuggingpipeline. Rather than using asingle monolithic LLM call, the
system decomposes debugging into three specialized stages — analysis,
fix generation, and verification — each implemented as an independent
agent with well-defined inputs and outputs, coordinated by a Terminal
Orchestrator with configurable retry limits (default: 3 for web
requests, 5 for CLI usage).

Figure 3: Agent Pipeline Flow

The three-stage debugging pipeline operations are controlled through the
main orchestration logic which Algorithm 1 describes.
TheTerminalOrchestrator controls the transitions between Analysis and
Fix Generation and Verification agents while it enables retry operations
through user-defined maximum retry attempts.

Algorithm 1: DebugMentor Multi-Agent Debugging

<img src="./apmhwlp0.png"
style="width:3.41667in;height:1.31944in" />Pipeline

> <img src="./s3gz4ruh.png"
> style="width:2.78333in;height:2.12472in" />**Explanation:** The
> pipeline starts its process through static analysis which it uses to
> determine error types and find code sections that contain issues. The
> Debugging Agent creates solutions through few-shot prompting with LLMs
> while the system moves through its looping structure. The generated
> solutions undergo testing against Docker sandbox test cases to confirm
> their accuracy.The Decision Engine assesses three options which
> include fix acceptance and modified parameter testing and process
> termination when success seems improbable. The system uses its
> configurable max_attempts setting which defaults to three attempts for
> web applications and five attempts

for CLI applications to create a balance between complete testing and
fast testing.

**4.1Analysis** **Agent**

The Analysis Agent conducts static code analysis to determine error
classification and discover potential problematic code segments. The
system takes input through source code and programming language and
problem description and initial execution results to generate an
AnalysisReport which includes error classification through five
different categories and failed test cases and marked line numbers and
extra information which the Debugging Agent will receive. The three
methods used inthestudyareASTparsingthroughPython whichdetects
structural problems likeunmatchedbrackets and invalid syntax and pattern
matching which finds common error patterns and compiler/runtime error
message parsing which extracts line numbers together with error
categories. The focused output decreases the area which needs to be
searched for generating fixes while it enhances the quality of the
generated prompts.

The Analysis Agent uses Algorithm 2 to perform its error

C, C++), and complexity (simple, moderate, complex). Each example
includes thebuggy-to-fixed transformation, a problem description, a root
cause classification, and a step-by-step reasoning chain — providing the
LLM with exemplars of the desired output format and reasoning depth,
significantly improving fix quality and consistency over zero-shot
prompting.

LLM calls are made via raw requests.post() calls rather than provider
SDKs, a deliberate choice that reduces dependency count and provides
uniform error handling. The system uses a fallback chain of three
providers, switching automatically on timeout, rate limiting, or server
error without user awareness.

<img src="./vvhgdngu.png"
style="width:3.21389in;height:2.79111in" />Figure 4: LLM Provider
Fallback Chain

detection and classification operations. The agent combines multiple
analysis techniques including AST parsing, pattern matching, and error
message parsing.

<img src="./154dwvll.png"
style="width:3.07986in;height:0.82639in" />Algorithm 2:AnalysisAgent
Error Detection

**Explanation:** The Analysis Agent uses multiple error detection
methods to find mistakes. AST parsing detects structural problems which
include unmatched brackets and invalid syntax. Pattern matching uses a
repository of common error patternsspecific toeach language (e.g.,
off-by-one errors, null pointer dereferences). Error message parsing
retrieves line numbers and error categories from compiler and runtime
output. Test case failure analysis determines whether failures stem from
logic errors, edge case handling, or output formatting issues. The
combined output enables the Debugging Agent to obtain specific
information for its search space which needs to be fixed.

**4.2** **Debugging** **Agent**

The Debugging Agent is the largest and most complex component
(1,975lines, 91KB). Itaccepts thebuggycode, AnalysisReport, programming
language, problem description, and test cases, and produces a FixAttempt
containing the corrected source code, a diff patch, a root cause
explanation, a step-by-step reasoning chain, a confidence score (0–100),
and an extracted educational concept such as "Hash map lookup for O(n)
two-sum solution."

Fix generation is driven by an enhanced few-shot strategy using 35+
categorized examples organized across three dimensions: error type
(syntax_error, logic_error, runtime_error, edge_case_error), language
(Python, Java,

**Table** **2:** **LLM** **Provider** **Chain**

||
||
||
||
||
||

The \_parse_llm_response_enhanced() function parses LLM responses
through a four-stage process which starts with JSON extraction from code
fences and proceeds to extract JSON candidates using three methods:
bracket-counting and regex patterns and fuzzy key-marker detection. The
development of this multi-strategy approach occurred because the
single-strategy parsing method proved ineffective for all LLM output
formats. The state machine process removes all inline comments together
with full-line comments from the generated fix which it outputs to
users. The structured explanation provides students with complete
understanding of the fix

<img src="./xhurxnjg.png"
style="width:3.175in;height:3.16667in" /><img src="./fkptbdrp.png"
style="width:3.44653in;height:1.38192in" />

which they need to comprehend through this process rather than through
the model's random inline comments.

**4.3** **VerificationAgent**

The Verification Agent (1,322 lines, 56KB) tests the generated fix
against the problem's test cases inside a Docker sandbox. The system
requires users to provide fixed code and test cases and select a
programming language which it uses to generate a VerificationResult that
shows pass/fail results and displays per-test results
(stdout,stderr,executiontime) andlists allfailingtests and all safety
violations that were found.

The system executes all processes within separate Docker containers
which have predetermined resource limits that are detailed in Table 3.

**Table** **3:** **Docker** **Sandbox** **Resource** **Limits**

||
||
||
||
||
||
||
||

Per-language images provide the necessary compilers and runtimes, as
summarized in Table 4.

**Table** **4:** **Docker** **Sandbox** **Images**

||
||
||
||
||
||
||

The system defaults to subprocess execution with enforced time limits
when Docker is not working because this method suits development needs
but should not be used in production environments. The agent detects two
test input formats through automatic regex-based detection. The
command-line format passes raw arguments as parameters (e.g., python3
file.py \[1,2,3\] 5). The function-call format requires users to write
explicit function calls using (e.g., search(\[1,2,3\], 5)), which runs
through wrapper code that calls the function and displays its output.
The system supports two problem-solving formats because different
problem types need distinct approaches to their solution without
changing the basic problem definition. The SmartComparator compares
outputs through its four comparison methods, which become more flexible
with each subsequent method. The first strategy conducts exact matching
tests after removing all leading and trailing whitespace from the text.
Strategy 2 collapses all contiguous whitespace into single spaces
beforecomparing, handling formattingdifferences such as "1 2 3" versus
"1 2 3". Strategy 3 extracts numeric values to compare them within a
configurable tolerance (default: 1e-6) which enables handling of
floating-point representation differences. The actual output must show

the expected output at its conclusion according to Strategy 4, which
manages situations where programs display a prompt prefix before their
actual answer. The substring matching system was eliminated because it
produced false positive results, which occurred when the program output
"12345" matched an expected output of "123". The four-strategy approach
provides sufficient flexibility while preserving correctness.

Figure 5: Five-Strategy Cascade

The test execution process of the Verification Agent in a
Docker-sandboxed environment with SmartComparator output comparison
framework verification is described in Algorithm 3.

Algorithm 3: Verification Agent Test Execution

**Explanation:** The Verification Agent executes generated fixes within
Docker containers that operate under specific resource restrictions
which include 512MB memory, 1.5 CPU cores, 60-second timeout, no network
access, and read-only filesystem access. The agent automatically detects
test input format through its ability to recognize command-linearguments
andfunctioncalls whichenables it to produce the correct wrapper code.
The SmartComparator framework implements four comparison strategies: (1)
exact match after whitespace trimming, (2) normalized whitespace
comparison, (3) numeric tolerancefor floating-point values (default:
1e-6), and (4) substring matching for output suffix verification.

The first strategy executes first and the second strategy

<img src="./hm0b3i5y.png" style="width:3.11597in;height:1in" />

follows after to add more options for execution. The substring strategy
was deliberately retained only for suffix matching to prevent false
positives.

**4.4** **Decision** **Engine**

The Decision Engine (12KB) determines whether to accept thecurrentfixor
initiateafurther attemptafter each verification cycle. It receives a
DecisionContext containing the attempt count, analysis report,
verification history, confidence score trend, and observed error
patterns.

**Table** **5:** **Decision** **Engine** **Factors**

||
||
||
||
||
||
||
||

This prevents unnecessary API calls on unfixable problems while allowing
retry when evidence suggests an alternative fix may succeed.

The Decision Engine uses verification history and confidence trends to
make three different choices which include accepting a fix and retrying
with changes and ending the debugging process according to the
guidelines found in Algorithm 5.

Algorithm 5: Decision Engine Retry Logic

**Explanation:** The Decision Engine uses five termination conditions to
achieve a balance between fix quality and resource efficiency. Immediate
acceptance occurs when all tests pass or the original code was correct.
The system stops first when users reach maximum attempts. The system
stops second when confidence scores drop below 50%. The system stops
third when test failures repeat across consecutive attempts. The engine
uses LLM parameters because it requires retry scenarios to increase
temperature for diversity and to adjust token limits based on code
complexity. The system builds additional context from verification
history to guide subsequent fix generation. The system prevents wasted
API calls on unfixable problems while it allows legitimate retries that
use different approaches to solve issues.

**4.5Algorithm** **Complexity** **Analysis**

Table 5.1 summarizes the computational complexity of

each algorithmic componentintheDebugMentorpipeline.

**Table** **5.1:** **Decision** **Engine** **Factors**

||
||
||
||
||
||
||

**5.** **Security** **and** **Authentication**

**5.1** **Password** **Security**

DebugMentor uses bcrypt with 12 rounds for password hashing. The system
creates unique user hashes through its implementation of per-user random
salt that is embedded within hash strings to generate different results
from identical passwords while blocking rainbow table attacks.

The system was migrated from an earlier SHA-256 implementation that used
a static salt (debugmentor-salt-2024), which was insecure because
identical passwords produced identical hashes. The system handles
migration through two functions: verify_password() determines the hash
format used (bcrypt or 64-character hex SHA-256) and
migrate_password_if_needed() re-hashes all legacy passwords through
bcrypt when users log in. The bulk-conversion process converted all
existing accounts during the migration.

**5.2** **JWT** **Token** **Management**

The system requires users to authenticate themselves through JSON Web
Tokens which employ the HS256 security algorithm and a user-defined
secret key, and the tokens maintain their validity for a period of 24
hours. The frontend system uses a timer to check token validity every 5
minutes which automatically refreshes tokens because it sends a POST
/api/auth/refresh request for a new token when there are less than 30
minutes of validity remaining. The system allows users to end their
sessions only when they stop using the system, which establishes a
specific time frame for terminating user sessions. The application
stores tokens in localStorage under the key dm_tok, and when the user
reloads the page, the frontend system sends a GET /api/auth/me request
to check the stored token validity and resume the user session.

**5.3** **Role-Based** **Access** **Control**

The two existing roles include student and instructor. The system
applies authorization protection through two separate security levels.
The backend system needs all endpoints to declare their authentication
methods through FastAPI dependencies which require_user() function
creates HTTP 401 errors when users attempt to access the system without
valid login information whereas require_instructor() function generates
HTTP 403 errors for users who do not possess instructor status. The
changePage() function in App.jsx controls user access to different pages
by checking their role-based permissions which protects the system from
displaying restricted content to unauthorized users. The backend
database

determines user roles through the users.role column. The frontend does
not provide users with role selection options because it uses the role
information that thebackend sends back during login authentication.

**5.4Account** **Blocking**

Instructors can block student accounts via PUT
/api/students/{id}/toggle-block, which toggles the users.status field
between active and blocked. Blocked users receive an HTTP 403 response
at login time, before any JWT is issued. The /api/auth/me endpoint also
checks account status, providing defense-in-depth against tokens issued
before blocking.

**5.5** **Code** **Execution** **Security**

All student-submitted code and AI-generated fixes are executed inside
Docker containers with strict resource limits — 512MB memory, 1.5 CPU
cores, 60-second timeout, no network access, and a read-only filesystem
except /tmp. This prevents resource exhaustion, network-based attacks,
and filesystem modification.

**5.6** **Security** **Summary**

**Table** **6:** **Security** **Threats** **and** **Mitigations**

||
||
||
||
||
||
||
||
||
||
||
||

**6.** **Educational** **Methodology**

**6.1** **Guided** **DebuggingApproach**

DebugMentor follows a guided debugging pedagogy rather than a
direct-answer approach. When a student submits buggy code, the system
provides five structured feedback components: fixed code presented
without comments, requiring the student to actively compare it against
their original submission to identify changes; a root cause analysis
classifying the error type (syntax, runtime, logic, edgecase) with
anexplanation of what was wrong; a step-by-step reasoning chain showing
how the error was diagnosed and what logical process led to the fix; an
extracted educational concept such as "Off-by-one errors
inloopbounds"or"Hash map forO(n) lookup"; and a confidence score (0–100)
indicating the AI's certainty, helping students calibrate their trust in
the suggestion.

The comprehensive feedback system teaches students debugging methods
through meta-cognitive debugging skills which help students learn both
problem-solving techniques and their underlying thought processes.

**6.2** **Skeleton** **Starter** **Code**

Problems provide skeleton starter code rather than buggy
implementations. Each starter contains only the function signature, TODO
comments indicating what needs to be implemented, and a placeholder
return value.This ensures students write their own code from scratch and
encounter their own bugsorganically — more closely mirroring real-world
debugging than fixing pre-written faulty code, which develops code
reading skills but not the debugging of self-authored programs.

**6.3** **Multi-Language** **Support**

DebugMentor supports Python, Java, C, and C++, reflecting the most
common languages in undergraduate CS curricula. Each language has a
dedicated CodeMirror syntax highlighting mode, a Docker sandbox image
with the appropriate compiler or runtime, and few-shot examples in the
debugging agent's prompt. A \_norm_lang() helper normalizes display
names such as "C++" to internal enum values such as "cpp" consistently
across the system. This multi-language support allows instructors to use
DebugMentor across different courses — introductory Python, data
structures in Java, and systems programming in C/C++.

**6.4** **Problem** **Design**

The platform currently hosts 14 problems spanning multiple languages and
difficulty levels (Easy, Medium, Hard). Each problem includes a title
and description, programming language, difficulty classification, time
limit, test cases (input/expected output pairs with descriptions), a
JSON array of progressive hints, and skeleton starter code. Instructors
use the "instructor interface" to create, edit, and delete problems.
It's a great way to have the problem set mimic the development of a
curriculum.

**6.5** **Performance** **Tracking**

The system tracks five metrics per student: cumulative score (+10 points
per first successful solution), number of unique problems solved,
activity streak (consecutive days with platforminteraction),
totalsubmission count, and last active date. Instructors use the
performance dashboard to monitor student metrics which helps them
identify students who struggle with their work and students who have
stopped participating in class.

**7.** **Implementation** **Details**

**7.1** **Technology** **Stack**

**Table** **7:** **Technology** **Stack**

||
||
||
||
||
||
||
||
||
||
||
||
||
||

**7.2** **BackendArchitecture**

The FastAPI application is organized into three layers — core modules,
route handlers, and the agent pipeline — as shown below.

backend/

||
||
||
||
||
||
||
||
||
||

routes/

||
||
||
||
||
||
||
||
||
||

agent/

||
||
||
||
||
||
||
||
||
||

The database.py module (654 lines) provides all data access functions
using Python's built-in sqlite3 module with parameterized queries. No
ORM is used — a deliberate choice for simplicity and direct SQL control
at educational deployment scale.

**7.3** **Frontend** **Architecture**

The frontend is a single-page application with no client-side router
library. Page navigation is managed entirely by App.jsx's changePage()
function, which validates the requested page against the user's role
before updating state, providing role-based access control at the UI
level to complement thebackend's endpoint-level authorization.

frontend/src/

||
||
||
||
||

config/

||
||
||
||

components/

||
||
||
||
||
||
||
||

pages/

||
||
||
||
||

**7.4** **Theme** **System**

The theme system implements its design through JavaScript objects
instead of using CSS classes or a CSS-in-JS framework. Two theme objects
define all colors — dark mode (D) with background \#1a1a1a, accent
\#89E900 (green), and text \#f0f0f0; and light mode (L) with background
\#ecedf5, accent \#27187E (indigo), and text \#383a42. The components
receive the active theme object T which they use to implement styles
through inline style={{}} props while using T.id === "dark" to express
theme-conditional logic. The solution solves CSS specificity conflicts
while enabling users to switch themes instantly and it maintains all
design elements within the component codebase without needing a CSS
framework.

**7.5** **Language** **Normalization**

A recurring implementation challenge was the
inconsistencybetweenlanguagerepresentations acrossthe system. The
frontend displays "C++" to users but must transmit "cpp" to the backend,
since "c++" is not a valid Python enum value. The \_norm_lang() helper
function maps display names to internal enum values — "c++" and "C++"
both map to "cpp", and "C" maps to "c" — and is applied consistently at
every point where language strings enter the system, preventing enum
validation errors.

**8.** **Preliminary** **Evaluation**

**8.1** **Deployment** **Context**

DebugMentor has been deployed at PVP Siddhartha Institute of Technology
for use in computer science courses, running on a single server accessed
via local network a[t
<u>http://100.84.196.56:5173/</u>.](http://100.84.196.56:5173/)

**8.2** **Usage** **Data**

Asof March2026, theplatformhas accumulated theusage data summarized in
Table 8.

**Table** **8:** **Platform** **Usage** **Data**

||
||
||
||
||
||
||
||
||
||
||

confidence score the number of test cases passed and the number of AI
attempts used together with the execution time and educational content
learned.

**8.5** **Observations**

The initial deployment of the project requires multiple qualitative
observations because the team cannot conduct a full controlled
experiment which requires complete experimental control. The multi-agent
pipeline generates automatic corrections which work for typical student
mistakes acrossallfour supportedlanguages byusingfew-shot examples that
demonstrate the most common bug patterns. The system maintains
operational capacity through its fallback LLM chain which automatically
switches to Gemini or NVIDIA when Groq experiences system failures
without requiring user intervention. SmartComparator uses four different
strategies to manage common output format changes because its earlier
substring matching system generated incorrect results. Docker sandboxing
creates complete operational separation between different student
submissions and between submissions and the main system. The skeleton
starter code approach encourages students to write their own
implementations whichresults in students developing uniquedebugging
methods that havepersonal significance to them.

**8.5.1** **Pipeline** **PerformanceAnalysis**

The section investigates how the multi-agent debugging pipeline performs
through its evaluation of debugging accuracy for different error types
and its measurement of execution delays throughout the pipeline and its
assessment of LLM provider usage through the fallback system.

**8.5.1.1** **Debugging** **Accuracy** **by** **Error** **Type**

The three metrics provideessential information about how the system
operates and its dependability and the way it distributes processing
expenses. The debugging pipeline shows success rates for different error
types which Figure 6 displays. The performance differences between
different error types provide information that helps us develop specific
improvements for both our prompting methods and agent specialization.

Figure 6: Debugging accuracy comparison across error

<img src="./4jwrjik5.png"
style="width:3.12472in;height:2.26181in" />categories.

**8.3** **Problem** **Coverage**

The 14 problems span multiple languages and difficulty levels, providing
coverage across common introductory CS topics. Problems use function
signature-only starters with test cases, allowing students to encounter
their own bugs rather than debugging pre-written code.

**8.4** **Submission** **Analysis**

The platform produced 263 debug results from 265 submissions which 20
users made to the system The two missing results show that two
submissions did not reach their testing stage. The results display the
corrected code without comments the root cause classification the

<img src="./vvu5ijhz.png"
style="width:3.07222in;height:2.29861in" />

**Analysis:** The debugging pipeline demonstrates different
effectiveness levels when handling different types of errors. The
success rate of syntax errors reaches 94.2% (n=52) because their
particular definitions enable the Analysis Agent to use compiler error
messages which provideclear guidance.Thesuccessrate for runtimeerrors
reaches 89.5% (n=38) because error messages together with execution
traces supply enough information to create solutions. Logic errors
present greater challenges with an 85.3% success rate (n=127), which
shows how difficult it becomes to understand program semantics when
failures remain hidden. The success rate for edge case errors reaches
its lowest point at 78.9% (n=46) because these errors need people to
grasp the underlying assumptions which exist in problem definitions but
do not appear in testing materials. These results suggest opportunities
for enhancing the few-shot example library with additional edge case
patterns to improve performance in this challenging category.

**8.5.1.2** **Pipeline** **Execution** **Latency**

Figure 7 illustrates the average execution time for each stage of the
multi-agent debugging pipeline. Latency analysis informs capacity
planning and user experience optimization.

Figure 7: Average latency across DebugMentor pipeline stages.

**Analysis:** Average latency across DebugMentor pipeline stages. The
total pipeline latency for debugging requests shows an average of 7.1
seconds which divides into three processing stages. The Debugging Agent
(LLM stage) consumes the majority of execution time at 3.8 seconds
(53.5%), reflecting the computational cost of large language model
inference. The Verification Agent needs 2.1 seconds (29.6%) to complete
its tasks of Docker container setup, code running, and output
validation. The Analysis Agent accomplishes its work in 1.2 seconds
(16.9%) by carrying out static analysis together with error
classification. Educational debugging tools show acceptable latency
because users need quick feedback but they can wait for AI solutions
which require some time to

produce results. The 7.1-second end-to-end latency

compares favorably with reported response times for similar LLM-based
educational tools, which typically range from 5-15 seconds.

**8.6** **Limitations**

The current system has five recognized constraints which limit its
performance. First, the user base of 20 does not provide sufficient data
to reach statistically significant educational results because a
controlled study with pre/post assessments is needed. The verification
step works effectively however it sometimes approves fixes which pass
all tests yet contain semantic errors that result from using hardcoded
expected outputs. The effectiveness of debugging feedback depends
entirely on the test cases which must provide complete coverage
including all necessary quality standards because incomplete test cases
will let incorrect solutions go through the verification process. The
SQLite-based single-server system lacks horizontal scaling capabilities
which require a PostgreSQL transition for expanded operational needs.
The research design lacks a control group which prevents researchers
from determining the specific impact of AI debugging feedback on
learning outcomes compared to other teaching methods.

**9.** **Future** **Work**

Thefollowingdevelopment paths willbepursuedas future work.

**Controlled** **Educational** **Study:** The researchers will create a
randomized controlled study to assess learning results between students
who use DebugMentor and students who use traditional debugging
techniques which include manual debugging and print-statement debugging
and debugger tools. The assessment results will be used to measure
students' debugging abilities.

**Adaptive** **Difficulty:** The system will use a recommendation engine
to provide problem assignments which match a student's tested abilities
and their observed mistakes. Students who frequently make logic errors,
for example, would receive more logic-focused problems at appropriate
difficulty levels.

**Plagiarism** **Detection:** The system will use code similarity
analysis to identify instances where students submit code which shows
high similarity to other submissions. This pattern indicates students
might have worked together more than they were allowed to.

**Expanded** **Language** **Support:** The system will
introduceJavaScriptandTypeScript supportbecausethese programming
languages have become more important in computer science education. The
existing Language enum and Docker sandbox system already support future
development.

**Improved** **LLM** **Prompting:** The study will investigate three
methods which include chain-of-thought prompting and self-consistency
decoding and retrieval-augmented generation (RAG) to enhance the quality
of fixed outputs. The domain-specific performance can be enhanced
through fine-tuning a smaller model with submission-fix pairs which have
been collected over time.

**Real-Time** **Collaboration:** WebSocket-based features will be added
to enable real-time instructor observation of

student debugging sessions which allows instructors to help students who
experience difficulties.

**Accessibility:** The system will achieve WCAG 2.1 compliance. This
includes support for screen readers. The system also provides keyboard
navigation and high-contrast theme options.

**10.** **Conclusion**

DebugMentor demonstrates that a multi-agent AI debugging pipeline can be
effectively integrated into a practical educational platform. By
decomposing the debugging task into three specialized stages — analysis,
fix generation, and verification — the system provides both correctness
guarantees through Docker-sandboxed test execution and pedagogical value
through structured explanations and root cause analysis.

The SmartComparator framework addresses the practical challenge of
output comparison with a principled multi-strategy approach that avoids
both false negatives from overly strict matching and false positives
from overly permissive matching. The deliberate removal of substring
matching exemplifies the system's design philosophy of preferring
correctness over convenience.

The system design shows its preference for accurate results through its
decision to remove matching substrings from execution. The security
model uses defense-in-depth to protect educational code execution
platforms by implementing bcrypt password hashing and JWT authentication
with automatic refresh and role-based access control and
Docker-sandboxed execution. The platform proves its viability through
preliminary deployment at PVP Siddhartha Institute of Technology which
tested 20 users and 265 submissions across 14 problems. The system
supports multiple programming languages and provides different user
interfaces based on roles and has an extensible design which makes it
suitable for AI-assisted debugging education research. Educational and
research purposes permit access to both the source code and
documentation.

**References**

\[1\] McCauley, R., Fitzgerald, S., Lewandowski, G., Murphy, L., Simon,
B., Thomas, L., & Zander, C. (2008). Debugging: Areview of the
literature from an educational perspective. *Computer* *Science*
*Education*, 18(2), 67–92.

\[2\] Beller, M., Gousios, G., Panichella,A., & Zaidman,A. (2018). When,
how, and why developers (do not) test in their IDEs. *Proceedings* *of*
*the* *2018* *ACM* *Joint* *Meeting* *on* *European* *Software*
*Engineering* *Conference* *and* *Symposium* *on* *the* *Foundations*
*of* *Software* *Engineering* *(ESEC/FSE)*, 179–190.

\[3\] Chen, M., Tworek, J., Jun, H., Yuan, Q., Pinto, H. P. O., Kaplan,
J., ... & Zaremba, W. (2021). Evaluating large language models trained
on code. *arXiv* *preprint* *arXiv:2107.03374*.

\[4\] Fan, Z., Gao, X., Mirchev, M., Roychoudhury, A., & Tan, S. H.
(2023). Automated program repair in the era of large pre-trained
language models. *Proceedings* *of* *the* *45th* *International*
*Conference* *on* *Software* *Engineering* *(ICSE)*, 1482–1494.

\[5\] Le Goues, C., Nguyen,T.V., Forrest, S., &Weimer,W. (2012).
GenProg: A generic method for automatic software repair. *IEEE*
*Transactions* *on* *Software* *Engineering*, 38(1), 54–72.

\[6\] Kim, D., Nam, J., Song, J., & Kim, S. (2013). Automatic patch
generation learned from human-written patches. *Proceedings* *of* *the*
*35th* *International* *Conference* *on* *Software* *Engineering*
*(ICSE)*, 802–811.

\[7\] Gupta, R., Pal, S., Kanade, A., & Shevade, S. (2017). DeepFix:
Fixing common C language errors by deep learning. *Proceedings* *of*
*the* *AAAI* *Conference* *on* *Artificial* *Intelligence*, 31(1),
1345–1351.

\[8\] Yasunaga, M., & Liang, P. (2021). Break-it-fix-it: Unsupervised
learning for program repair. *Proceedings* *of* *the* *38th*
*International* *Conference* *on* *Machine* *Learning* *(ICML)*,
11941–11952.

\[9\] Liffiton, M. H., Sheese, B. E., Saeedi, S., & Cao, D. (2023).
CodeHelp: Using large language models with guardrails for scalable
support in programming classes. *Proceedings* *of* *the* *23rd* *Koli*
*Calling* *International* *Conference* *on* *Computing* *Education*
*Research*, 1–11.

\[10\] Chen, M., et al. (2021). Evaluating large language models trained
on code. *arXiv* *preprint* *arXiv:2107.03374*.

\[11\] Nye, B. D., Graesser, A. C., & Hu, X. (2014). AutoTutor and
family: A review of 17 years of natural language tutoring.
*International* *Journal* *of* *Artificial* *Intelligence* *in*
*Education*, 24(4), 427–469.

\[12\] Koutcheme, C., Sarsa, S., Denny, P., Hellas, A., & Leinonen, J.
(2023). Automated program repair using generative models for code
infilling. *Proceedings* *of* *the* *2023* *ACM* *Conference* *on*
*International* *Computing* *Education* *Research* *(ICER)*, 798–804.

\[13\] Phung, T., Pădurean, V.A., Cambronero, J., Gulwani, S., Kohn, T.,
Majumdar, R., ... & Singla, A. (2023). Generating high-precision
feedback for programming syntax errors using large language models.
*Proceedings* *of* *the* *16th* *International* *Conference* *on*
*Educational* *Data* *Mining* *(EDM)*, 1–8.

\[14\] Ihantola, P., Ahoniemi, T., Karavirta, V., & Seppälä, O. (2010).
Review of recent systems for automatic assessment of programming
assignments. *Proceedings* *of* *the* *10th* *Koli* *Calling*
*International* *Conference* *on* *Computing* *Education* *Research*,
86–93.

\[15\] Schleimer, S., Wilkerson, D. S., & Aiken, A. (2003). Winnowing:
Local algorithms for document fingerprinting. *Proceedings* *of* *the*
*2003* *ACM* *SIGMOD* *International* *Conference* *on* *Management*
*of* *Data*, 76–85.
