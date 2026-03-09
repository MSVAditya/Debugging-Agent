#include <iostream>
#include <vector>
#include <sstream>
#include <string>
#include <algorithm>

using namespace std;

int maxSubArray(vector<int>& nums) {
    if (nums.empty()) return 0;
    
    int max_sum = nums[0];
    int current_sum = nums[0];
    
    for (int i = 1; i < nums.size(); i++) {
        current_sum = max(nums[i], current_sum + nums[i]);
        max_sum = max(max_sum, current_sum);
        return max_sum;  // BUG: Return should be outside the loop
    }
    
    return max_sum;
}

int main(int argc, char* argv[]) {
    if (argc != 2) {
        cout << "Usage: " << argv[0] << " <comma_separated_array>" << endl;
        cout << "Example: " << argv[0] << " \"-2,1,-3,4,-1,2,1,-5,4\"" << endl;
        return 1;
    }
    
    // Parse comma-separated input
    string input = argv[1];
    vector<int> nums;
    stringstream ss(input);
    string item;
    
    while (getline(ss, item, ',')) {
        nums.push_back(stoi(item));
    }
    
    if (nums.empty()) {
        cout << "Error: Empty array" << endl;
        return 1;
    }
    
    int result = maxSubArray(nums);
    cout << result << endl;
    
    return 0;
}