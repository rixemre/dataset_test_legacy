import java.util.ArrayList;
import java.util.Arrays;
    static int minDifference(int n, ArrayList<Integer> arr, int x) {
        int ans = n + 1;
        
        for (int i = 0; i < n - 1; i++) {
            
            for (int j = i + 1; j < n; j++) {
                
                if ((arr.get(i) ^ arr.get(j)) <= x) {
                    
                    ans = Math.min(ans, j - i);
                }
            }
        }
        
        return (ans == n + 1 ? -1 : ans);
    }
