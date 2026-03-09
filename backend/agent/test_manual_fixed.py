def isValid(s):
    stack = []
    mapping = {')': '(', '}': '{', ']': '['}
    
    for char in s:
        if char in mapping:
            if not stack or stack.pop() != mapping[char]:
                return False
        else:
            stack.append(char)
    
    return len(stack) == 0  # Fixed: was `return len(stack)`

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) != 2:
        print("Usage: python buggycode.py <string>")
        sys.exit(1)
    
    s = sys.argv[1]
    result = isValid(s)
    print(result)