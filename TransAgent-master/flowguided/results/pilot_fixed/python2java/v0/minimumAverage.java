import java.util.Arrays;
    static double minimumAverage(int[] nums) {
        Arrays.sort(nums);
        int sum = 0;
        for (int i = 0; i < nums.length / 2; i++) {
            sum += nums[i] + nums[nums.length - 1 - i];
        }
        return (double) sum / 2;
    }
