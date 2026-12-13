import java.util.List;
    public static int minOperations2(List<Integer> nums) {
        int ans = 0;
        for (int i = 0; i < nums.size() - 2; i++) {
            if (nums.get(i) == 0) {
                nums.set(i + 1, nums.get(i + 1) ^ 1);
                nums.set(i + 2, nums.get(i + 2) ^ 1);
                ans += 1;
           �}
        }
        return (nums.get(nums.size() - 2) == 1 && nums.get(nums.size() - 1) == 1) ? ans : -1;
    }
