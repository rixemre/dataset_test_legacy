import java.util.*;
    static List<Integer> maxSumII(int n, int[] arr, int[] brr) {
        
        int[] ans = new int[n];
        Arrays.fill(ans, 0);
        int ma = 0;
        int[] brrReversed = new int[brr.length];
        for (int i = 0; i < brr.length; i++) {
            brrReversed[i] = brr[brr.length - 1 - i];
        }
        int[] v = new int[n];
        Arrays.fill(v, 0);
        int[][] vp = new int[n][2];
        for (int i = 0; i < n; i++) {
            Arrays.fill(vp[i], 0);
        }
        List<Integer> fans = new ArrayList<>();
        
        for (int i : brrReversed) {
            
            int b = i - 1;
            int temp = arr[b];
            int left = b;
            int right = b;
            
            if (b - 1 >= 0 && v[b - 1] != 0) {
                
                temp += ans[b - 1];
                left = Math.min(left, vp[b - 1][0]);
            }
            
            if (b + 1 < n && v[b + 1] != 0) {
                
                temp += ans[b + 1];
                right = Math.max(right, vp[b + 1][1]);
            }
            
            v[b] = arr[b];
            
            ans[left] = temp;
            ans[right] = temp;
            vp[left][0] = left;
            vp[left][1] = right;
            vp[right][0] = left;
            vp[right][1] = right;
            ma = Math.max(temp, ma);
            
            fans.add(0, ma);
        }
        return fans;
    }
