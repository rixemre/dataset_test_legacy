import java.util.Vector;
    static long maxArrayValue(Vector<Integer> nums) {
        long sum = nums.lastElement();
        for (int i = nums.size() - 2; i >= 0; i--) {
            
            sum = nums.get(i) <= sum ? nums.get(i) + sum : nums.get(i);
        }
        
        return sum;
    }
