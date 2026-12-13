import java.util.*;
    static int numFactoredBinaryTrees(int[] arr) {
        int n = arr.length;
        Arrays.sort(arr);
        int[] dp = new int[n];
        Arrays.fill(dp, 1);
        int res = 0, mod = (int)Math.pow(10, 9) + 7;
        for (int i = 0; i < n; i++) {
            int left = 0, right = i - 1;
            while (left <= right) {
                while (right >= left && arr[left] * arr[right] > arr[i])
                    right--;
                if (right >= left && arr[left] * arr[right] == arr[i]) {
                    if (right != left)
                        dp[i] = (dp[i] + dp[left] * dp[right] * 2) % mod;
                    else
                        dp[i] = (dp[i] + dp[left] * dp[right]) % mod;
                }
                left++;
            }
            res = (res + dp[i]) % mod;
        }
        return res;
    }
