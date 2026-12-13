import java.util.Arrays;
    static float minimumAverage( int[] nums ) {
        
        Arrays.sort(nums);
        
        float minAvg = Float.MAX_VALUE;
        for(int i = 0; i < nums.length / 2; i++) {
            minAvg = Math.min(minAvg, (nums[i] + nums[nums.length - 1 - i]) / 2.0f);
        }
        return minAvg;
    }
