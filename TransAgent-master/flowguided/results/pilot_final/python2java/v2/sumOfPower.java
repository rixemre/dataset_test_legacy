import java.util.*;
    static int sumOfPower(int[] nums, int k) {
        int MOD = 1_000_000_007;
        int n = nums.length;
        int[][] f = new int[k + 1][n + 1];
        f[0][0] = 1;
        
        for (int i = 0; i < n; i++) {
            int x = nums[i];
            
            for (int j = k; j >= x; j--) {
                
                for (int c = i + 1; c > 0; c--) {
                    f[j][c] = (f[j][c] + f[j - x][c - 1]) % MOD;
                }
            }
        }
        int ans = 0;
        int pow2 = 1;
        
        for (int i = n; i > 0; i--) {
            ans = (ans + f[k][i] * pow2) % MOD;
            pow2 = pow2 * 2 % MOD;
        }
        return ans;
    }
