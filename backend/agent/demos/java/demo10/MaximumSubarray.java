public class MaximumSubarray {
    public static int maxSubArray(int[] nums) {
        if (nums.length == 0) {
            return 0;
        }
        
        int maxSum = nums[0];
        int currentSum = nums[0];
        
        for (int i = 1; i < nums.length; i++) {
            currentSum = Math.max(nums[i], currentSum + nums[i]);
            maxSum = Math.max(maxSum, currentSum);
            // Bug: return statement inside the loop instead of outside
            return maxSum;
        }
        
        return maxSum;
    }
    
    public static void main(String[] args) {
        if (args.length != 1) {
            System.out.println("Usage: java MaximumSubarray <comma_separated_array>");
            System.out.println("Example: java MaximumSubarray \"[-2,1,-3,4,-1,2,1,-5,4]\"");
            System.exit(1);
        }
        
        try {
            // Parse the array from command line
            String arrayStr = args[0];
            // Remove brackets and split by comma
            arrayStr = arrayStr.replaceAll("[\\[\\]]", "");
            String[] tokens = arrayStr.split(",");
            int[] nums = new int[tokens.length];
            
            for (int i = 0; i < tokens.length; i++) {
                nums[i] = Integer.parseInt(tokens[i].trim());
            }
            
            int result = maxSubArray(nums);
            System.out.println(result);
            
        } catch (NumberFormatException e) {
            System.err.println("Error: Invalid number format");
            System.exit(1);
        } catch (Exception e) {
            System.err.println("Error: " + e.getMessage());
            System.exit(1);
        }
    }
}