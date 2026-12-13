import java.util.List;
    static long maxArrayValue(int[] nums) {
        
        long sum = nums[nums.length - 1];
        
        for (int i = nums.length - 2; i >= 0; i--) {
            
            if (nums[i] <= sum) {
                sum = nums[i] + sum;
            }
        }
        
        return sum;
    }
