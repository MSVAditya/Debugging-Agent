def maxSubArray(nums):
    max_sum = nums[0]
    current_sum = nums[0]
    
    for i in range(1, len(nums)):
        current_sum = max(nums[i], current_sum + nums[i])
        max_sum = max(max_sum, current_sum)
    
    return current_sum

if __name__ == "__main__":
    import sys
    import ast
    
    if len(sys.argv) != 2:
        print("Usage: python buggycode.py <array>")
        sys.exit(1)
    
    nums = ast.literal_eval(sys.argv[1])
    result = maxSubArray(nums)
    print(result)