import java.util.Arrays;

public class BinarySearch {
    
    public static int search(int[] nums, int target) {
        if (nums == null || nums.length == 0) {
            return -1;
        }
        
        int left = 0;
        int right = nums.length - 1;
        
        while (left <= right) {
            int mid = (left + right) / 2;
            
            if (nums[mid] == target) {
                return mid;
            } else if (nums[mid] < target) {
                left = mid + 1;
            } else {
                right = mid + 1;  // BUG: Should be mid - 1
            }
        }
        
        return -1;
    }
    
    public static void main(String[] args) {
        if (args.length != 2) {
            System.out.println("Usage: java BinarySearch <comma_separated_array> <target>");
            System.out.println("Example: java BinarySearch \"1,3,5,7,9\" 5");
            System.exit(1);
        }
        
        try {
            // Parse the array from command line
            String[] arrayStr = args[0].split(",");
            int[] nums = new int[arrayStr.length];
            
            for (int i = 0; i < arrayStr.length; i++) {
                nums[i] = Integer.parseInt(arrayStr[i].trim());
            }
            
            int target = Integer.parseInt(args[1]);
            
            int result = search(nums, target);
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