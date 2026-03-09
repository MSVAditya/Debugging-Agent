#!/usr/bin/env python3
"""
Test the entire debugging flow with a mock LLM response
"""
import sys
import os
import json

# Add the agent directory to path
sys.path.append('/home/msv/New/DebuggingProject/backend/agent')

from debugging_agent import DebuggingAgent

def test_mock_debugging_flow():
    """Test the complete debugging flow with mock data"""
    agent = DebuggingAgent()
    
    # Mock a typical LLM response that would previously cause indentation issues
    mock_response = """{
    "root_cause": "Wrong return statement placement",
    "fix_recommendation": "Move return outside the for loop", 
    "fixed_code": "def maxSubArray(nums):\\n    max_sum = nums[0]\\n    current_sum = nums[0]\\n    \\n    for i in range(1, len(nums)):\\n        current_sum = max(nums[i], current_sum + nums[i])\\n        max_sum = max(max_sum, current_sum)\\n    \\n    return max_sum\\n\\nif __name__ == '__main__':\\n    import sys\\n    import ast\\n    \\n    if len(sys.argv) != 2:\\n        print('Usage: python buggycode.py <array>')\\n        sys.exit(1)\\n    \\n    nums = ast.literal_eval(sys.argv[1])\\n    result = maxSubArray(nums)\\n    print(result)"
}"""
    
    print("Testing LLM response parsing and formatting...")
    
    # Parse the mock response
    try:
        parsed = agent._parse_llm_response_enhanced(mock_response, "python")
        print("✅ Response parsed successfully")
        print(f"Keys in parsed response: {list(parsed.keys())}")
        print(f"Root cause: {parsed.get('root_cause', 'Not found')}")
        print(f"Fixed code available: {'fixed_code' in parsed}")
        
        # Test the cleaned code
        if 'fixed_code' in parsed:
            cleaned_code = parsed['fixed_code']
            print(f"\n🔍 Code validation: {agent._validate_python_syntax(cleaned_code)}")
            
            print("\n📝 Cleaned code:")
            print(cleaned_code)
        
        # Test that it can be compiled
        if 'fixed_code' in parsed:
            import ast
            try:
                ast.parse(parsed['fixed_code'])
                print("✅ Code compiles successfully!")
            except SyntaxError as e:
                print(f"❌ Syntax error: {e}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_mock_debugging_flow()