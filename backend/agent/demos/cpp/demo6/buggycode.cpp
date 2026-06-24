#include <iostream>
#include <stack>
#include <string>
#include <unordered_map>

using namespace std;

bool isValid(string s) {
    stack<char> stk;
    unordered_map<char, char> mapping = {
        {')', '('},
        {'}', '{'},
        {']', '['}
    };
    
    for (char c : s) {
        if (mapping.count(c)) {
            // Closing bracket
            if (stk.empty() || stk.top() != mapping[c]) {
                return false;
            }
            stk.pop();
        } else {
            // Opening bracket
            stk.push(c);
        }
    }
    
    return stk.size();  // BUG: Should return stk.empty() or stk.size() == 0
}

int main(int argc, char* argv[]) {
    if (argc != 2) {
        cout << "Usage: " << argv[0] << " <string>" << endl;
        cout << "Example: " << argv[0] << " \"()[]{}\"" << endl;
        return 1;
    }
    
    string input = argv[1];
    bool result = isValid(input);
    
    cout << (result ? "true" : "false") << endl;
    
    return 0;
}