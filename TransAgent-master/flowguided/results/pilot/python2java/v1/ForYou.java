import java.util.*;
    static int ForYou(int n, int[] arr, int m, int[][] order) {
        int[] diff = new int[n + 1];
        
        for (int[] it : order) {
            
            diff[it[0] - 1] += 1;
            diff[it[1]] -= 1;
        }
        
        for (int i = 1; i < n; i++) {
            
            diff[i] += diff[i - 1];
        }
        
        diff = Arrays.copyOf(diff, diff.length - 1);
        Arrays.sort(diff);
        Arrays.sort(arr);
        int ans = 0;
        int mod = (int)Math.pow(10, 9) + 7;
        
        for (int i = 0; i < n; i++) {
            
            ans += diff[i] * arr[i];
            ans %= mod;
        }
        return ans;
    }
