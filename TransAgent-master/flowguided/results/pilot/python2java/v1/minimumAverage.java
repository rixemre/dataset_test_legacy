import java.util.Arrays;
import java.util.Collections;
static float minimumAverage( Integer[] nums) {
  
  Arrays.sort(nums, Collections.reverseOrder());
  
  int sum = 0;
  for (int i = 0; i < nums.length / 2; i++) {
    sum += nums[i] + nums[nums.length - 1 - i];
  }
  
  
  return (float) sum / 2;
}
