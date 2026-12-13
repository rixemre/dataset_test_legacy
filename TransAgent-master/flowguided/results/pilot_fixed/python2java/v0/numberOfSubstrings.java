import java.util.*;
    static int numberOfSubstrings(String s) {
        int n = s.length();
        List<Integer> a = new ArrayList<>();
        for (int i = 0; i < n; i++) {
            if (s.charAt(i) == '0') {
                a.add(i);
            }
        }
        int tot1 = n - a.size();
        a.add(n);
        int ans = 0, i = 0;
        for (int left = 0; left < n; left++) {
            if (s.charAt(left) == '1') {
                ans += a.get(i) - left;
            }
            for (int k = i; k < a.size() - 1; k++) {
                int cnt0 = k - i + 1;
                if (cnt0 * cnt0 > tot1) {
                    break;
                }
                int cnt1 = a.get(k) - left - (k - i);
                ans += Math.max(a.get(k + 1) - a.get(k) - Math.max(cnt0 * cnt0 - cnt1, 0), 0);
            }
            if (s.charAt(left) == '0') {
                i += 1;
            }
        }
        return ans;
    }
