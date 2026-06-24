import java.util.Stack;

public class ValidParentheses {
    public static boolean isValid(String s) {
        Stack<Character> stack = new Stack<>();
        
        for (char c : s.toCharArray()) {
            if (c == '(' || c == '{' || c == '[') {
                stack.push(c);
            } else if (c == ')' || c == '}' || c == ']') {
                if (stack.isEmpty()) {
                    return false;
                }
                
                char top = stack.pop();
                if ((c == ')' && top != '(') ||
                    (c == '}' && top != '{') ||
                    (c == ']' && top != '[')) {
                    return false;
                }
            }
        }
        
        // Bug: should return stack.isEmpty() but returns stack.size() instead
        return stack.size() == 0 ? true : false;
    }
    
    public static void main(String[] args) {
        if (args.length != 1) {
            System.out.println("Usage: java ValidParentheses <string>");
            System.out.println("Example: java ValidParentheses \"()[]{}\"");
            System.exit(1);
        }
        
        String input = args[0];
        boolean result = isValid(input);
        System.out.println(result);
    }
}