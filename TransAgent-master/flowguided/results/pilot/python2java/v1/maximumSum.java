import java.util.HashMap;
import java.util.List;
    static int maximumSum(List<Integer> nums) {
        HashMap<Integer, Integer> d = new HashMap<>();
        int res = -1;
        
        
        for (int i : nums) {
            
            int digitsSum = 0;
            for (char c : String.valueOf(i).toCharArray()) {
                digitsSum += Character.getNumericValue(c);
            }
            
            if (d.containsKey(digitsSum)) {
                
                res = Math.max(res, d.get(digitsSum) + i);
                d.put(digitsSum, Math.max(d.get(digitsSum), i));
            } else {
                
                d.put(digitsSum, i);
            }
        }
        
        return res;
    }
