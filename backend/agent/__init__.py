"""
Standalone Terminal Debugging Agent
===================================

A terminal-based AI agent that can debug code in multiple languages.

Supported Languages:
- Python (.py)
- Java (.java)
- C (.c)
- C++ (.cpp)

Usage:
    python -m agent.cli --question "Write a function to add two numbers" \
                        --code buggy_code.py \
                        --tests test_cases.json \
                        --language python
"""

__version__ = "1.0.0"
__author__ = "Debugging Agent Team"