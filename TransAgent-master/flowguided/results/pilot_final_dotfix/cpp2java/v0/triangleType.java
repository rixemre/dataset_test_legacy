import java.util.Arrays;
static String triangleType(int[] nums) {
    Arrays.sort(nums);
    int x = nums[0], y = nums[1], z = nums[2];
    if (x + y <= z) { 
        return "none";
    }
    if (x == z) { 
        return "equilateral";
    }
    if (x == y || y == z) {
        return "isosceles";
    }
    return "scalene";
}
