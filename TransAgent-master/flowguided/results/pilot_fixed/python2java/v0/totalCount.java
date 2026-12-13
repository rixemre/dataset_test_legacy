import java.math.BigInteger;
    static long totalCount(int n, String s) {
        long mod = (long)Math.pow(10, 9) + 7;
        long ans = 0;
        for (int i = 0; i < n; i++) {
            if (s.charAt(i) == s.charAt(0)) {
                ans += (n - i);
                ans %= mod;
            }
        }
        return ans;
    }
