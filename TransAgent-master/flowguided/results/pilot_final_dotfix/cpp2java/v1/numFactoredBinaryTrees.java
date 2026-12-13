import java.util.Arrays;
    static long numFactoredBinaryTrees(int[] arr) {
        
        Arrays.sort(arr);
        int n = arr.length;
        long[] dp = new long[n];
        long res = 0, mod = (long)Math.pow(10, 9) + 7;
        
        for (int i = 0; i < n; i++) {
            
            dp[i] = 1;
            
            for (int left = 0, right = i - 1; left <= right; left++) {
                
                while (right >= left && (long)arr[left] * arr[right] > arr[i]) {
                    
                    right--;
                }
                
                if (right >= left && (long)arr[left] * arr[right] == arr[i]) {
                    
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
