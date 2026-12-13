import java.util.Arrays;
import java.util.List;
    static long numFactoredBinaryTrees(List<Integer> arr) {
        
        arr.sort(Integer::compareTo);
        int n = arr.size();
        long[] dp = new long[n];
        long res = 0, mod = (long)Math.pow(10, 9) + 7;
        
        for (int i = 0; i < n; i++) {
            
            dp[i] = 1;
            
            for (int left = 0, right = i - 1; left <= right; left++) {
                
                while (right >= left && (long)arr.get(left) * arr.get(right) > arr.get(i)) {
                    
                    right--;
                }
                
                if (right >= left && (long)arr.get(left) * arr.get(right) == arr.get(i)) {
                    
                    if (right != left) {
                        
                        dp[i] = (dp[i] + dp[left] * dp[right] * 2) % mod;
                    } else {
                        
                        dp[i] = (dp[i] + dp[left] * dp[right]) % mod;
                    }
                }
            }
            
            res = (res + dp[i]) % mod;
        }
        return res;
    }
