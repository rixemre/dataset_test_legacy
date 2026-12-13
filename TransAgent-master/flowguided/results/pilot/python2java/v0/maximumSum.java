import java.util.HashMap;
import java.util.List;
    public static int maximumSum(List<Integer> nums) {
        HashMap<Integer, Integer> d = new HashMap<>();
        int res = -1;
        for (int i : nums) {
            int digitsSum = sumOfDigits(i);
            if (d.containsKey(digitsSum)) {
                res = Math.max(res, d.get(digitsSum) + i);
                d.put(digitsSum, Math.max(d.get(digitsSum), i) : i);
            } else {
                d.put(digitsSum, i);
            }
        }
        return res;
    }
