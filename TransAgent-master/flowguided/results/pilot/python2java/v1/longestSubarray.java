import java.util.List;
    static int longestSubarray(int n, int[] arr) {
        int ans = -1;
        
        for (int i = 0; i < n; i++) {
            int count = 0;
            int total_sum = 0;
            
            for (int j = i; j < n; j++) {
                
                count += 1;
                
                total_sum += arr[j];
                
                if (count == total_sum) {
                    
                    ans = Math.max(ans, count);
                }
            }
        }
        
        return ans;
    }
