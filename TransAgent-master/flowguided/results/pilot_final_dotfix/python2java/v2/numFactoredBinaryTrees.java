import java.util.*;
    static int numFactoredBinaryTrees(int[] arr) {
        int n = arr.length;
        Arrays.sort(arr);
        long[] dp = new long[n];
        Arrays.fill(dp, 1);
        long res = 0, mod = (long)1e9 + 7;
        Map<Integer, Integer> idx = new HashMap<>();
        for (int i = 0; i < n; ++i) {
            idx.put(arr[i], i);
        }
        for (int i = 0; i < n; ++i) {
            for (int j = 0; j < i; ++j) {
                if (arr[i] % arr[j] == 0) {
                    int right = arr[i] / arr[j];
                    if (idx.containsKey(right)) {
                        dp[i] += dp[j] * dp[idx.get(right)];
                        dp[i] %= mod;
                    }
                }
            }
            res += dp[i];
            res %= mod;
        }
        return (int)res;
    }
