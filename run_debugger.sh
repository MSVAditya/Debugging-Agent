#!/bin/bash
# AI Debugger Quick Start Script

echo "🤖 AI Debugger - Quick Start"
echo "============================="
echo ""

# Navigate to the correct directory
cd /home/msv/DebuggingProject/backend

echo "📁 Current directory: $(pwd)"
echo "📋 Available demos:"
echo "   - Demo2: Valid Parentheses (Boolean return bug)"  
echo "   - Demo3: Maximum Subarray (Return variable bug)"
echo "   - Demo4: Binary Search (Infinite loop bug)"
echo ""

echo "🚀 Choose a demo to run:"
echo "1) Demo2 - Valid Parentheses" 
echo "2) Demo3 - Maximum Subarray"
echo "3) Demo4 - Binary Search"
echo "4) Show command syntax"
echo ""

read -p "Enter choice (1-4): " choice

case $choice in
    1)
        echo "🧪 Running Demo2 - Valid Parentheses..."
        python agent/cli.py --question agent/demos/python/demo2/question.txt --code agent/demos/python/demo2/buggycode.py --tests agent/demos/python/demo2/testcases.json --verbose
        ;;
    2)
        echo "🧪 Running Demo3 - Maximum Subarray..."
        python agent/cli.py --question agent/demos/python/demo3/question.txt --code agent/demos/python/demo3/buggycode.py --tests agent/demos/python/demo3/testcases.json --verbose
        ;;
    3)
        echo "🧪 Running Demo4 - Binary Search..."
        python agent/cli.py --question agent/demos/python/demo4/question.txt --code agent/demos/python/demo4/buggycode.py --tests agent/demos/python/demo4/testcases.json --verbose
        ;;
    4)
        echo ""
        echo "💻 Command Syntax:"
        echo "python agent/cli.py --question QUESTION.txt --code BUGGY_CODE.py --tests TESTS.json --verbose"
        echo ""
        echo "📖 For full command reference, check: ai_debugger_commands.txt"
        ;;
    *)
        echo "❌ Invalid choice. Please run the script again."
        ;;
esac