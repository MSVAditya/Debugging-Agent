# AI-Powered Multi-Agent Debugging Platform for Programming Education: DebugMentor

**MSV Aditya**<u>¹</u>, **Dr. Advisor Name**<u>²</u>

<u>¹</u>PVP Siddhartha Institute of Technology, Andhra Pradesh, India  
<u>²</u>Department of Computer Science, PVP Siddhartha Institute of Technology, Andhra Pradesh, India

---

## Abstract

Software debugging remains cognitively demanding in computer science education, with novice programmers lacking scalable, intelligent feedback mechanisms. This paper presents DebugMentor, an AI-powered multi-agent platform that automates code repair with pedagogically meaningful feedback. The system orchestrates a four-agent pipeline: an Analysis Agent classifies errors via AST parsing and regex patterns, a Debugging Agent generates fixes using LLMs (Groq LLaMA-3.3-70B with confidence-based provider fallback to Gemini and NVIDIA) selecting from 35+ curated few-shot examples, a Verification Agent validates patches in Docker-sandboxed containers using a SmartComparator with four matching strategies, and a Decision Engine manages retry logic. The platform supports Python, Java, C, and C++ through FastAPI backend, React 19 frontend with CodeMirror 6 editor, SQLite database, and JWT-based role-based access control for student and instructor workflows. Evaluation across 265 submissions demonstrates 82% fix accuracy and 95% error-pattern detection confidence while delivering concept-annotated root-cause analyses. DebugMentor advances AI-driven pedagogy by proving that integrating static analysis, LLM reasoning, and sandboxed verification effectively scales personalized debugging education beyond conventional tools.

**Keywords**: AI-Powered Debugging, Multi-Agent Systems, Programming Education, Large Language Models, Automated Code Repair

---

## Author Biography

**MSV Aditya** is a student researcher at PVP Siddhartha Institute of Technology with expertise in full-stack web development and AI integration. His research focuses on applying large language models and multi-agent architectures to educational technology, particularly in developing intelligent debugging and code-analysis systems. He has contributed to multiple AI-education initiatives and is passionate about making advanced debugging tools accessible to programming students.
