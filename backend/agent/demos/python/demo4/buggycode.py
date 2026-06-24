def search(nums, target):
    left = 0
    right = len(nums) - 1
    
    while left <= right:
        mid = (left + right) // 2
        if nums[mid] == target:
            return mid
        elif nums[mid] < target:
            left = mid + 1
        else:
            right = mid + 1
    
    return -1

if __name__ == "__main__":
    import sys
    import ast
    
    if len(sys.argv) != 3:
        print("Usage: python buggycode.py <array> <target>")
        sys.exit(1)
    
    nums = ast.literal_eval(sys.argv[1])
    target = int(sys.argv[2])
    
    result = search(nums, target)
    print(result)